"""
Training loop for CVNet-RF.

Usage
-----
    # Train the complex model with defaults
    python training/train.py --model complex

    # Train the real baseline, override batch size
    python training/train.py --model real --batch_size 512

    # Resume from a checkpoint
    python training/train.py --model complex --resume outputs/checkpoints/complex_best.pt

The script:
  1. Builds stratified train / val / test splits.
  2. Trains with Adam + CosineAnnealingLR.
  3. Evaluates on the validation set every epoch.
  4. Saves the best checkpoint (by val accuracy) and the last checkpoint.
  5. Logs to Weights & Biases if cfg.use_wandb is True.
  6. Applies early stopping after cfg.patience epochs without improvement.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Sampler
from tqdm import tqdm

from models import build_model
from training.config import TrainConfig
from utils.dataset import make_splits
from utils.transforms import build_train_transform, build_eval_transform


# ---------------------------------------------------------------------------
# BlockShuffleSampler — sequential HDD reads with coarse inter-epoch shuffle
# ---------------------------------------------------------------------------


class BlockShuffleSampler(Sampler):
    """Yields dataset positions sorted by HDF5 index (= disk order), grouped
    into blocks.  Block order is re-shuffled every epoch.

    Rationale: sequential HDD reads are ~48× faster than random seeks on the
    RadioML HDF5 file (3041 vs 63 samples/s in benchmarks).  Shuffling whole
    blocks preserves training diversity while keeping individual reads nearly
    sequential.

    Parameters
    ----------
    dataset    : RadioMLDataset — must expose a ``.indices`` int64 array.
    block_size : number of consecutive disk-order samples per block (≈ 16 MB
                 at 8 KB/sample for block_size=2048).
    seed       : base RNG seed; epoch number is added each call to
                 ``set_epoch``.
    """

    def __init__(self, dataset, block_size: int = 2048, seed: int = 0) -> None:
        # Argsort maps dataset position → sorted-by-disk-order position
        self._sorted_pos: np.ndarray = np.argsort(dataset.indices).astype(np.int64)
        self.n          = len(dataset)
        self.block_size = block_size
        self._epoch     = seed

    def set_epoch(self, epoch: int) -> None:
        self._epoch = epoch

    def __iter__(self):
        rng = np.random.default_rng(self._epoch)
        n_blocks  = (self.n + self.block_size - 1) // self.block_size
        blk_order = rng.permutation(n_blocks)
        for b in blk_order:
            start = int(b) * self.block_size
            end   = min(start + self.block_size, self.n)
            yield from self._sorted_pos[start:end].tolist()

    def __len__(self) -> int:
        return self.n


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def get_device(cfg: TrainConfig) -> torch.device:
    return torch.device(cfg.resolve_device())


def save_checkpoint(
    state: dict,
    path: Path,
    is_best: bool,
    best_path: Optional[Path] = None,
) -> None:
    torch.save(state, path)
    if is_best and best_path is not None:
        import shutil
        shutil.copyfile(path, best_path)


def load_checkpoint(path: Path, model: nn.Module, optimizer=None, scheduler=None):
    """Load checkpoint; returns (epoch, best_val_acc)."""
    ckpt = torch.load(path, map_location="cpu")
    model.load_state_dict(ckpt["model_state"])
    if optimizer is not None and "optimizer_state" in ckpt:
        optimizer.load_state_dict(ckpt["optimizer_state"])
    if scheduler is not None and "scheduler_state" in ckpt:
        scheduler.load_state_dict(ckpt["scheduler_state"])
    return ckpt.get("epoch", 0), ckpt.get("best_val_acc", 0.0)


# ---------------------------------------------------------------------------
# One epoch of training
# ---------------------------------------------------------------------------


def train_one_epoch(
    model: nn.Module,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    criterion: nn.Module,
    device: torch.device,
    epoch: int,
    cfg: TrainConfig,
    wandb_run=None,
) -> Dict[str, float]:
    model.train()
    total_loss = 0.0
    total_correct = 0
    total_samples = 0

    pbar = tqdm(loader, desc=f"Epoch {epoch:3d} [train]", leave=False)
    for batch_idx, (x, y, _snr) in enumerate(pbar):
        x = x.to(device, non_blocking=True)
        y = y.to(device, non_blocking=True)

        optimizer.zero_grad(set_to_none=True)
        logits = model(x)
        loss = criterion(logits, y)
        loss.backward()
        # Gradient clipping: helps stabilise complex BN gradients early in training
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
        optimizer.step()

        batch_loss = loss.item()
        preds = logits.argmax(dim=1)
        batch_correct = (preds == y).sum().item()
        bs = y.size(0)

        total_loss += batch_loss * bs
        total_correct += batch_correct
        total_samples += bs

        if (batch_idx + 1) % cfg.log_interval == 0:
            running_acc = total_correct / total_samples
            pbar.set_postfix(loss=f"{batch_loss:.4f}", acc=f"{running_acc:.3f}")
            if wandb_run is not None:
                wandb_run.log(
                    {
                        "train/batch_loss": batch_loss,
                        "train/running_acc": running_acc,
                        "epoch": epoch,
                    }
                )

    return {
        "loss": total_loss / total_samples,
        "acc": total_correct / total_samples,
    }


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


@torch.no_grad()
def validate(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
    epoch: int,
) -> Dict[str, float]:
    model.eval()
    total_loss = 0.0
    total_correct = 0
    total_samples = 0

    for x, y, _snr in tqdm(loader, desc=f"Epoch {epoch:3d} [val  ]", leave=False):
        x = x.to(device, non_blocking=True)
        y = y.to(device, non_blocking=True)

        logits = model(x)
        loss = criterion(logits, y)

        bs = y.size(0)
        total_loss += loss.item() * bs
        total_correct += (logits.argmax(dim=1) == y).sum().item()
        total_samples += bs

    return {
        "loss": total_loss / total_samples,
        "acc": total_correct / total_samples,
    }


# ---------------------------------------------------------------------------
# Main training loop
# ---------------------------------------------------------------------------


def train(cfg: TrainConfig, resume: Optional[str] = None) -> None:
    device = get_device(cfg)
    print(f"Device: {device}")
    print(f"Model:  {cfg.model_type}")

    # ------------------------------------------------------------------
    # Data
    # ------------------------------------------------------------------
    transform_train = build_train_transform(
        use_phase_rotation=cfg.use_phase_rotation,
        use_awgn=cfg.use_awgn,
        awgn_snr_range=cfg.awgn_snr_range,
    )
    transform_eval = build_eval_transform()

    print("Building dataset splits …")
    train_ds, val_ds, _test_ds = make_splits(
        cfg.data_path,
        train_frac=cfg.train_frac,
        val_frac=cfg.val_frac,
        seed=cfg.seed,
        transform_train=transform_train,
        transform_eval=transform_eval,
    )
    print(f"  Train: {len(train_ds):,}  Val: {len(val_ds):,}  Test: {len(_test_ds):,}")

    train_loader = DataLoader(
        train_ds,
        batch_size=cfg.batch_size,
        shuffle=True,
        num_workers=cfg.num_workers,
        pin_memory=(str(device) != "mps"),  # pin_memory unsupported on MPS
        drop_last=True,
        persistent_workers=(cfg.num_workers > 0),
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=cfg.batch_size * 2,
        shuffle=False,
        num_workers=cfg.num_workers,
        pin_memory=(str(device) != "mps"),
        persistent_workers=(cfg.num_workers > 0),
    )

    # ------------------------------------------------------------------
    # Model
    # ------------------------------------------------------------------
    model = build_model(cfg.model_type, num_classes=cfg.num_classes, dropout=cfg.dropout)
    model = model.to(device)
    n_params = model.count_parameters()
    print(f"Parameters: {n_params:,}")

    # ------------------------------------------------------------------
    # Optimiser & scheduler
    # ------------------------------------------------------------------
    optimizer = torch.optim.Adam(
        model.parameters(), lr=cfg.learning_rate, weight_decay=cfg.weight_decay
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=cfg.num_epochs, eta_min=cfg.lr_min
    )
    criterion = nn.CrossEntropyLoss(label_smoothing=cfg.label_smoothing)

    # ------------------------------------------------------------------
    # Optional: Weights & Biases
    # ------------------------------------------------------------------
    wandb_run = None
    if cfg.use_wandb:
        try:
            import wandb
            wandb_run = wandb.init(
                project=cfg.wandb_project,
                name=cfg.run_name(),
                config=cfg.to_dict(),
                tags=list(cfg.wandb_tags),
            )
            wandb_run.watch(model, log="gradients", log_freq=200)
        except ImportError:
            print("wandb not installed — skipping experiment tracking.")

    # ------------------------------------------------------------------
    # Resume from checkpoint
    # ------------------------------------------------------------------
    start_epoch = 1
    best_val_acc = 0.0
    if resume:
        resume_path = Path(resume)
        if resume_path.exists():
            start_epoch, best_val_acc = load_checkpoint(
                resume_path, model, optimizer, scheduler
            )
            start_epoch += 1
            print(f"Resumed from {resume_path}  (epoch {start_epoch - 1})")

    ckpt_dir = Path(cfg.checkpoint_dir)
    best_ckpt = ckpt_dir / f"{cfg.model_type}_best.pt"
    last_ckpt = ckpt_dir / f"{cfg.model_type}_last.pt"

    # ------------------------------------------------------------------
    # Training loop
    # ------------------------------------------------------------------
    history: list[dict] = []
    no_improve_epochs = 0

    for epoch in range(start_epoch, cfg.num_epochs + 1):
        t0 = time.time()
        train_metrics = train_one_epoch(
            model, train_loader, optimizer, criterion, device, epoch, cfg, wandb_run
        )
        scheduler.step()

        val_metrics: Dict[str, float] = {}
        if epoch % cfg.eval_interval == 0:
            val_metrics = validate(model, val_loader, criterion, device, epoch)

        elapsed = time.time() - t0
        lr_now = scheduler.get_last_lr()[0]

        row = {
            "epoch": epoch,
            "lr": lr_now,
            "train_loss": train_metrics["loss"],
            "train_acc": train_metrics["acc"],
            **{f"val_{k}": v for k, v in val_metrics.items()},
            "elapsed_s": elapsed,
        }
        history.append(row)

        val_acc = val_metrics.get("acc", 0.0)
        is_best = val_acc > best_val_acc
        if is_best:
            best_val_acc = val_acc
            no_improve_epochs = 0
        else:
            no_improve_epochs += 1

        # Checkpoint
        ckpt_state = {
            "epoch": epoch,
            "model_state": model.state_dict(),
            "optimizer_state": optimizer.state_dict(),
            "scheduler_state": scheduler.state_dict(),
            "best_val_acc": best_val_acc,
            "config": cfg.to_dict(),
        }
        save_checkpoint(ckpt_state, last_ckpt, is_best=is_best, best_path=best_ckpt)

        # Console log
        val_str = f"  val_loss={val_metrics.get('loss', 0):.4f}  val_acc={val_acc:.3f}" if val_metrics else ""
        print(
            f"Epoch {epoch:3d}/{cfg.num_epochs}"
            f"  lr={lr_now:.2e}"
            f"  train_loss={train_metrics['loss']:.4f}"
            f"  train_acc={train_metrics['acc']:.3f}"
            + val_str
            + f"  [{elapsed:.1f}s]"
            + (" ✓ best" if is_best else "")
        )

        if wandb_run is not None:
            wandb_run.log({"epoch": epoch, "lr": lr_now, **row})

        # Early stopping
        if no_improve_epochs >= cfg.patience:
            print(f"Early stopping: no val improvement for {cfg.patience} epochs.")
            break

    # ------------------------------------------------------------------
    # Save training history
    # ------------------------------------------------------------------
    log_path = Path(cfg.log_dir) / f"{cfg.model_type}_history.json"
    with open(log_path, "w") as fh:
        json.dump(history, fh, indent=2)
    print(f"\nTraining complete. Best val acc: {best_val_acc:.4f}")
    print(f"Best checkpoint: {best_ckpt}")
    print(f"History saved:   {log_path}")

    if wandb_run is not None:
        wandb_run.finish()


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train CVNet-RF models")
    parser.add_argument("--model", default="complex", choices=["complex", "real"])
    parser.add_argument("--data_path", default=os.environ.get(
        "RADIOML_DATA_PATH",
        str(Path(__file__).resolve().parent.parent / "data" / "GOLD_XYZ_OSC.0001_1024.hdf5")
    ))
    parser.add_argument("--batch_size", type=int, default=256)
    parser.add_argument("--num_epochs", type=int, default=100)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--dropout", type=float, default=0.5)
    parser.add_argument("--no_phase_rotation", action="store_true")
    parser.add_argument("--no_awgn", action="store_true")
    parser.add_argument("--resume", default=None)
    parser.add_argument("--use_wandb", action="store_true")
    parser.add_argument("--device", default="auto")
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    cfg = TrainConfig(
        model_type=args.model,
        data_path=args.data_path,
        batch_size=args.batch_size,
        num_epochs=args.num_epochs,
        learning_rate=args.lr,
        dropout=args.dropout,
        use_phase_rotation=not args.no_phase_rotation,
        use_awgn=not args.no_awgn,
        use_wandb=args.use_wandb,
        device=args.device,
    )
    train(cfg, resume=args.resume)
