"""
Training hyperparameters and paths as a frozen dataclass.

Usage
-----
    from training.config import TrainConfig

    cfg = TrainConfig()                      # all defaults
    cfg = TrainConfig(model_type="real", batch_size=512)
    cfg = TrainConfig.from_dict({"lr": 5e-4, "model_type": "complex"})
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional, Tuple


@dataclass
class TrainConfig:
    # -----------------------------------------------------------------------
    # Data
    # -----------------------------------------------------------------------
    data_path: str = os.environ.get(
        "RADIOML_DATA_PATH",
        str(Path(__file__).resolve().parent.parent / "data" / "GOLD_XYZ_OSC.0001_1024.hdf5")
    )
    """Path to the RadioML 2018.01A HDF5 file.
    Override with:  export RADIOML_DATA_PATH=/path/to/GOLD_XYZ_OSC.0001_1024.hdf5
    """

    num_workers: int = 4
    """DataLoader worker processes.  Set to 0 to debug on CPU without forking."""

    train_frac: float = 0.80
    val_frac: float = 0.10
    # test_frac is implicitly 1 − train_frac − val_frac = 0.10

    seed: int = 42

    # -----------------------------------------------------------------------
    # Model
    # -----------------------------------------------------------------------
    model_type: str = "complex"
    """'complex' → ComplexCNN,  'real' → RealCNN."""

    num_classes: int = 24
    dropout: float = 0.5

    # -----------------------------------------------------------------------
    # Training
    # -----------------------------------------------------------------------
    batch_size: int = 256
    """MPS-friendly default.  Increase to 512 if VRAM permits."""

    num_epochs: int = 100
    learning_rate: float = 1e-3
    weight_decay: float = 1e-4
    label_smoothing: float = 0.1
    """Label smoothing for cross-entropy — reduces over-confidence on noisy labels."""

    # Learning-rate schedule: CosineAnnealingLR
    lr_min: float = 1e-6
    """Minimum LR at the end of cosine annealing."""

    # Early stopping
    patience: int = 15
    """Number of epochs with no validation improvement before stopping."""

    # -----------------------------------------------------------------------
    # Augmentation
    # -----------------------------------------------------------------------
    use_phase_rotation: bool = True
    use_awgn: bool = True
    awgn_snr_range: Tuple[float, float] = field(default_factory=lambda: (0.0, 30.0))

    # -----------------------------------------------------------------------
    # Checkpointing & logging
    # -----------------------------------------------------------------------
    checkpoint_dir: str = str(Path(__file__).resolve().parent.parent / "outputs" / "checkpoints")
    log_dir: str = str(Path(__file__).resolve().parent.parent / "outputs" / "metrics")
    plot_dir: str = str(Path(__file__).resolve().parent.parent / "outputs" / "plots")

    log_interval: int = 100
    """Log loss/accuracy every N batches."""

    eval_interval: int = 1
    """Run full validation every N epochs."""

    # -----------------------------------------------------------------------
    # Weights & Biases (optional)
    # -----------------------------------------------------------------------
    use_wandb: bool = False
    wandb_project: str = "cvnet-rf"
    wandb_run_name: str = ""
    """Auto-generated from model_type if empty."""

    wandb_tags: Tuple[str, ...] = field(default_factory=tuple)

    # -----------------------------------------------------------------------
    # Device
    # -----------------------------------------------------------------------
    device: str = "auto"
    """'auto' selects MPS > CUDA > CPU.  Override with 'cpu', 'mps', 'cuda'."""

    # -----------------------------------------------------------------------
    # Helpers
    # -----------------------------------------------------------------------

    def resolve_device(self) -> str:
        """Return the concrete device string to pass to torch.device()."""
        if self.device != "auto":
            return self.device
        import torch
        if torch.backends.mps.is_available():
            return "mps"
        if torch.cuda.is_available():
            return "cuda"
        return "cpu"

    def run_name(self) -> str:
        """Generate a run name if wandb_run_name is empty."""
        if self.wandb_run_name:
            return self.wandb_run_name
        return f"{self.model_type}_bs{self.batch_size}_lr{self.learning_rate}"

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "TrainConfig":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})

    def __post_init__(self) -> None:
        # Ensure output directories exist
        for attr in ("checkpoint_dir", "log_dir", "plot_dir"):
            os.makedirs(getattr(self, attr), exist_ok=True)
