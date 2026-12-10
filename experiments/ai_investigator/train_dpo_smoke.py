from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

import modal

BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"

app = modal.App("ez-ledger-dpo-smoke")
image = modal.Image.debian_slim(python_version="3.12").pip_install(
    "torch==2.15.0",
    "transformers",
    "datasets",
    "trl",
    "peft",
)

@app.function(image=image, gpu="L4", timeout=600)
def train_on_gpu(pairs):
    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import DPOConfig, DPOTrainer

    if not torch.cuda.is_available():
        raise RuntimeError("PyTorch cannot access CUDA.")

    print("GPU:", torch.cuda.get_device_name(0))
    print("PyTorch CUDA version:", torch.version.cuda)

    # Represent each pair as a user message and two possible assistant replies.
    dataset = Dataset.from_list([
        {
            "prompt": [{"role": "user", "content": pair["prompt"]}],
            "chosen": [{"role": "assistant", "content": pair["chosen"]}],
            "rejected": [{"role":"assistant", "content": pair["rejected"]}],
        }
        for pair in pairs
    ])

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, dtype=torch.bfloat16)

    with TemporaryDirectory() as work_dir:
        work = Path(work_dir)
        trainer = DPOTrainer(
            model=model,
            processing_class=tokenizer,
            train_dataset=dataset,
            peft_config=LoraConfig(
                task_type="CAUSAL_LM",
                r=8,
                lora_alpha=16,
                target_modules=["q_proj", "v_proj"],
            ),
            args=DPOConfig(
                output_dir=str(work / "training"),
                max_steps=6,
                per_device_train_batch_size=1,
                max_length=512,
                learning_rate=5e-5,
                bf16=True,
                logging_steps=1,
                save_strategy="no",
                report_to="none",
            ),
        )

        trainer.train()
        trainable = next(param for param in trainer.model.parameters() if param.requires_grad)
        print("Trainable parameter device:", trainable.device)
        print("Optimizer steps:", trainer.state.global_step)

        adapter_dir = work / "adapter"
        trainer.save_model(str(adapter_dir))
        archive = shutil.make_archive(str(work / "adapter"), "zip", root_dir=adapter_dir)
        return Path(archive).read_bytes()

@app.local_entrypoint()
def main():
    from experiments.ai_investigator.load_preferences import load_preferences

    directory = Path(__file__).resolve().parent
    pairs = load_preferences(directory / "preferences.jsonl")
    archive = train_on_gpu.remote(pairs)

    output = directory / "dpo-six-pair-adapter.zip"
    output.write_bytes(archive)
    print(f"saved adapter to {output}")