"""Downloads, once, the small pretrained models used in the volume's executed examples (folder `models/`, ignored
by git). After that the book runs OFFLINE: the Makefile sets HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1.

    python build/download_models.py

Models (pinned revisions):
  - sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2  (multilingual sentence embeddings, about 470 MB, Apache-2.0 license)
  - HuggingFaceTB/SmolLM2-135M-Instruct                           (small conversational language model, about 270 MB, Apache-2.0)
  - torchvision ResNet-18, ImageNet weights (IMAGENET1K_V1)       (transfer learning, about 45 MB, BSD-3)
These models are small: the quality of their answers is limited, and the book says so.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["HF_HOME"] = os.path.join(ROOT, "models", "hf")
os.environ["TORCH_HOME"] = os.path.join(ROOT, "models", "torch")
os.environ.pop("HF_HUB_OFFLINE", None)
os.environ.pop("TRANSFORMERS_OFFLINE", None)
from huggingface_hub import snapshot_download  # noqa: E402

MODELS = {
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2": "e8f8c211226b894fcb81acc59f3b34ba3efd5f42",
    "HuggingFaceTB/SmolLM2-135M-Instruct": "12fd25f77366fa6b3b4b768ec3050bf629380bac",
}
for repo, rev in MODELS.items():
    path = snapshot_download(repo, revision=rev, allow_patterns=["*.json", "*.safetensors", "*.txt", "*.model", "*.py"])
    # "main" pointer -> pinned revision: lets the model be loaded by NAME, offline
    refs = os.path.join(os.environ["HF_HOME"], "hub", "models--" + repo.replace("/", "--"), "refs")
    os.makedirs(refs, exist_ok=True)
    open(os.path.join(refs, "main"), "w").write(rev)
    print("OK", repo, "->", path)
import torchvision  # noqa: E402
torchvision.models.resnet18(weights=torchvision.models.ResNet18_Weights.IMAGENET1K_V1)
print("OK resnet18 ->", os.environ["TORCH_HOME"])
