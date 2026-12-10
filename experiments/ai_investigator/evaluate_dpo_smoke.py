import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import modal

from experiments.ai_investigator.train_dpo_smoke import BASE_MODEL, image

app = modal.App("ez-ledger-dpo-eval")

@app.function(image=image, gpu="L4", timeout=600)
def compare_reports(prompt, adapter_zip):
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    base = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL, dtype=torch.bfloat16,
    ).to("cuda")

    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}],
        add_generation_prompt=True,
        tokenize=True,
        return_dict=True,
        return_tensors="pt",
    ).to("cuda")
    prompt_length = inputs["input_ids"].shape[1]

    def generate_report(model):
        model.eval()
        with torch.inference_mode():
            output = model.generate(**inputs, max_new_tokens=350, do_sample=False)
            return tokenizer.decode(output[0, prompt_length:], skip_special_tokens=True)

    original = generate_report(base)

    with TemporaryDirectory() as work_dir:
        archive = Path(work_dir) / "adapter.zip"
        archive.write_bytes(adapter_zip)
        adapter_dir = Path(work_dir) / "adapter"
        shutil.unpack_archive(archive, adapter_dir, format="zip")
        tuned = PeftModel.from_pretrained(base, str(adapter_dir))
        return original, generate_report(tuned)

@app.local_entrypoint()
def main(case_number: int = 1, adapter_name: str = "dpo-smoke-adapter.zip"):
    directory = Path(__file__).resolve().parent
    lines = (directory / "eval_cases.jsonl").read_text(encoding="utf-8").splitlines()

    if not 1 <= case_number <= len(lines):
        raise ValueError(f"Case number must be between 1 and {len(lines)}.")

    case = json.loads(lines[case_number-1])
    archive = (directory / adapter_name).read_bytes()

    original, tuned = compare_reports.remote(case["prompt"], archive)
    print(f"Case: {case['case_id']}")
    print(f"\nOriginal Qwen\n{original}")
    print(f"\nQwen with DPO adapter\n{tuned}")
    print("\nGrading checklist")
    for check in case["checks"]:
        print(f"- {check}")