"""
CVNet-RF model loader + inference logic.
Imports the real model architectures from the project's models/ directory.
"""

import sys
import os
from pathlib import Path
from typing import List

import numpy as np
import torch
import torch.nn.functional as F

# Resolve models/ — works both locally (3 levels up) and in Docker (/app/models)
_here = Path(__file__).resolve().parent
_candidates = [
    _here / "models",                          # Docker: /app/models
    _here.parent.parent.parent / "models",     # Local dev: CVNet-RF/models
]
for _p in _candidates:
    if _p.exists():
        sys.path.insert(0, str(_p.parent))
        break

from models.complex_cnn import ComplexCNN
from models.real_cnn import RealCNN

PROJECT_ROOT = _p.parent if _p.exists() else _here.parent.parent.parent

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CLASSES = [
    "OOK", "4ASK", "8ASK", "BPSK", "QPSK", "8PSK", "16PSK", "32PSK",
    "16APSK", "32APSK", "64APSK", "128APSK", "16QAM", "32QAM", "64QAM",
    "128QAM", "256QAM", "AM-SSB-WC", "AM-SSB-SC", "AM-DSB-WC", "AM-DSB-SC",
    "FM", "GMSK", "OQPSK"
]

HF_REPO = "sohelimi/cvnet-rf"

# ---------------------------------------------------------------------------
# Model loader
# ---------------------------------------------------------------------------

def _resolve_checkpoint(model_type: str) -> str:
    """Return local checkpoint path, downloading from HF if not found."""
    # Check next to this file first (for local dev)
    local = Path(__file__).parent / f"{model_type}_best.pt"
    if local.exists():
        return str(local)
    # Check project outputs/checkpoints
    project_ckpt = PROJECT_ROOT / "outputs" / "checkpoints" / f"{model_type}_best.pt"
    if project_ckpt.exists():
        return str(project_ckpt)
    # Download from HuggingFace
    from huggingface_hub import hf_hub_download
    print(f"Downloading {model_type}_best.pt from HuggingFace...")
    return hf_hub_download(repo_id=HF_REPO, filename=f"{model_type}_best.pt")


def load_model(model_type: str, device: torch.device):
    model = ComplexCNN() if model_type == "complex" else RealCNN()
    ckpt_path = _resolve_checkpoint(model_type)
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    model.load_state_dict(ckpt["model_state"])
    model.to(device).eval()
    print(f"Loaded {model_type} model  epoch={ckpt.get('epoch')}  "
          f"best_val_acc={ckpt.get('best_val_acc', 0):.4f}")
    return model


# ---------------------------------------------------------------------------
# Preprocessing + inference
# ---------------------------------------------------------------------------

def preprocess(iq: np.ndarray) -> torch.Tensor:
    if iq.shape == (1024, 2):
        iq = iq.T
    if iq.shape != (2, 1024):
        raise ValueError(f"Expected shape (2,1024) or (1024,2), got {iq.shape}")
    iq = iq.astype(np.float32)
    iq = (iq - iq.mean(axis=1, keepdims=True)) / (iq.std(axis=1, keepdims=True) + 1e-8)
    return torch.tensor(iq).unsqueeze(0)   # (1, 2, 1024)


def predict(model, iq: np.ndarray, device: torch.device, top_k: int = 5) -> List[dict]:
    tensor = preprocess(iq).to(device)
    with torch.no_grad():
        probs = F.softmax(model(tensor), dim=-1).squeeze().cpu().numpy()
    top_idx = probs.argsort()[::-1][:top_k]
    return [{"label": CLASSES[i], "confidence": float(probs[i])} for i in top_idx]


# ---------------------------------------------------------------------------
# Synthetic signal generator
# ---------------------------------------------------------------------------

def generate_signal(modulation: str, snr_db: float = 10.0) -> np.ndarray:
    """Generate a synthetic I/Q sample for the given modulation at given SNR."""
    n = 1024
    t = np.linspace(0, 1, n)
    rng = np.random.default_rng()
    mod = modulation.upper().replace("-", "")

    if mod == "BPSK":
        bits  = rng.integers(0, 2, n // 64).repeat(64)[:n]
        phase = bits * np.pi
        iq = np.array([np.cos(phase), np.sin(phase)])

    elif mod == "QPSK":
        syms  = rng.integers(0, 4, n // 64).repeat(64)[:n]
        phase = syms * np.pi / 2 + np.pi / 4
        iq = np.array([np.cos(phase), np.sin(phase)])

    elif mod == "8PSK":
        syms  = rng.integers(0, 8, n // 64).repeat(64)[:n]
        phase = syms * np.pi / 4
        iq = np.array([np.cos(phase), np.sin(phase)])

    elif mod in ("16QAM",):
        grid  = np.array([-3, -1, 1, 3]) / 3
        syms  = rng.integers(0, 4, (2, n // 32)).repeat(32, axis=1)[:, :n]
        iq = np.array([grid[syms[0]], grid[syms[1]]])

    elif mod in ("64QAM",):
        grid  = np.array([-7, -5, -3, -1, 1, 3, 5, 7]) / 7
        syms  = rng.integers(0, 8, (2, n // 32)).repeat(32, axis=1)[:, :n]
        iq = np.array([grid[syms[0]], grid[syms[1]]])

    elif mod == "FM":
        msg   = np.sin(2 * np.pi * 5 * t)
        phase = 2 * np.pi * np.cumsum(msg) / n
        iq = np.array([np.cos(phase), np.sin(phase)])

    elif mod in ("AMDSB", "AMDSBBWC", "AMDSBC", "AMDSBWC"):
        msg = np.sin(2 * np.pi * 5 * t)
        carrier = (1 + 0.8 * msg)
        iq = np.array([carrier, np.zeros(n)])

    elif mod == "GMSK":
        bits  = rng.integers(0, 2, n // 32) * 2 - 1
        phase = np.cumsum(bits.repeat(32)[:n]) * np.pi / (2 * 32)
        iq = np.array([np.cos(phase), np.sin(phase)])

    else:
        # Default: QPSK
        syms  = rng.integers(0, 4, n // 64).repeat(64)[:n]
        phase = syms * np.pi / 2 + np.pi / 4
        iq = np.array([np.cos(phase), np.sin(phase)])

    # Add AWGN noise at the specified SNR
    snr_linear   = 10 ** (snr_db / 10)
    signal_power = np.mean(iq ** 2)
    noise_std    = np.sqrt(signal_power / snr_linear)
    iq = iq + rng.normal(0, noise_std, iq.shape)

    return iq.astype(np.float32)
