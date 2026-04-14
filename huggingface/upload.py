"""
Upload CVNet-RF model to HuggingFace Hub
=========================================
Usage:
    export HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxx"
    python huggingface/upload.py

The token is read from the environment — never hardcoded.
"""

import os
import sys
from pathlib import Path
from huggingface_hub import HfApi, create_repo

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
REPO_ID    = "sohelimi/cvnet-rf"
REPO_TYPE  = "model"
PROJECT    = Path(__file__).resolve().parent.parent

FILES_TO_UPLOAD = [
    # (local path,                              path in HF repo)
    (PROJECT / "outputs/checkpoints/complex_best.pt",  "complex_best.pt"),
    (PROJECT / "outputs/checkpoints/real_best.pt",     "real_best.pt"),
    (PROJECT / "huggingface/inference.py",             "inference.py"),
    (PROJECT / "huggingface/config.json",              "config.json"),
    (PROJECT / "huggingface/README.md",                "README.md"),
]

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    token = os.environ.get("HF_TOKEN")
    if not token:
        print("ERROR: HF_TOKEN environment variable not set.")
        print("Run:  export HF_TOKEN='hf_xxxxxxxxxxxxxxxxxxxx'")
        sys.exit(1)

    api = HfApi(token=token)

    # Create repo if it doesn't exist
    print(f"Creating / verifying repo: {REPO_ID} ...")
    create_repo(repo_id=REPO_ID, repo_type=REPO_TYPE, exist_ok=True, token=token)
    print("Repo ready.")

    # Upload files
    for local_path, repo_path in FILES_TO_UPLOAD:
        if not Path(local_path).exists():
            print(f"  SKIP (not found): {local_path}")
            continue
        size_mb = Path(local_path).stat().st_size / 1e6
        print(f"  Uploading {repo_path}  ({size_mb:.1f} MB) ...")
        api.upload_file(
            path_or_fileobj=str(local_path),
            path_in_repo=repo_path,
            repo_id=REPO_ID,
            repo_type=REPO_TYPE,
        )
        print(f"  Done: {repo_path}")

    print(f"\nAll files uploaded successfully!")
    print(f"View your model at: https://huggingface.co/{REPO_ID}")


if __name__ == "__main__":
    main()
