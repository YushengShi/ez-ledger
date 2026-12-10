import modal

app = modal.App("ez-ledger-cuda-smoke")
image = modal.Image.debian_slim(python_version="3.12").pip_install("torch")

@app.function(image=image, gpu="L4", timeout=120)
def check_cuda():
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("PyTorch cannot access CUDA.")

    values = torch.tensor([1,2,3], device="cuda")
    result = ( values * 2 ).sum()

    print("GPU:", torch.cuda.get_device_name(0))
    print("PyTorch CUDA version:", torch.version.cuda)
    print("Result device:", result.device)
    print("Result:", result.item())

@app.local_entrypoint()
def main():
    check_cuda.remote()