"""
Evaluation script for CVNet-RF.

Produces:
  • Accuracy vs. SNR curve (both models on the same axes)
  • Confusion matrices at low SNR (−4 dB) and high SNR (+18 dB)
  • Per-class F1 score table (JSON + console)
  • Parameter count and inference-time comparison
  • All plots saved to outputs/plots/

Usage
-----
    # Evaluate a single checkpoint
    python training/evaluate.py --model complex --ckpt outputs/checkpoints/complex_best.pt

    # Compare both models side-by-side
    python training/evaluate.py --compare \
        --real_ckpt  outputs/checkpoints/real_best.pt  \
        --cmplx_ckpt outputs/checkpoints/complex_best.pt
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from tqdm import tqdm

from models import build_model
from training.config import TrainConfig
from utils.dataset import make_splits, RadioMLDataset, MODULATION_CLASSES, SNR_VALUES
from utils.transforms import build_eval_transform
from utils import plotting


# ---------------------------------------------------------------------------
# Core evaluation
# ---------------------------------------------------------------------------


@torch.no_grad()
def evaluate_full(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    num_classes: int = 24,
) -> Dict:
    """
    Run the model over the full test set and collect per-sample predictions.

    Returns a dict with:
        all_preds   : np.ndarray [N]   — predicted class indices
        all_labels  : np.ndarray [N]   — true class indices
        all_snrs    : np.ndarray [N]   — SNR values in dB
        accuracy    : float            — overall accuracy
        elapsed_ms  : float            — total inference time in ms
        throughput  : float            — samples / second
    """
    model.eval()
    all_preds: List[int] = []
    all_labels: List[int] = []
    all_snrs: List[float] = []

    t_start = time.perf_counter()
    for x, y, snr in tqdm(loader, desc="Evaluating", leave=False):
        x = x.to(device, non_blocking=True)
        logits = model(x)
        preds = logits.argmax(dim=1).cpu().numpy()
        all_preds.extend(preds.tolist())
        all_labels.extend(y.numpy().tolist())
        all_snrs.extend(snr.numpy().tolist() if hasattr(snr, "numpy") else snr)
    t_end = time.perf_counter()

    all_preds_arr = np.array(all_preds, dtype=np.int64)
    all_labels_arr = np.array(all_labels, dtype=np.int64)
    all_snrs_arr = np.array(all_snrs, dtype=np.float32)

    n = len(all_labels_arr)
    accuracy = float((all_preds_arr == all_labels_arr).mean())
    elapsed_ms = (t_end - t_start) * 1000.0
    throughput = n / (t_end - t_start)

    return {
        "all_preds": all_preds_arr,
        "all_labels": all_labels_arr,
        "all_snrs": all_snrs_arr,
        "accuracy": accuracy,
        "elapsed_ms": elapsed_ms,
        "throughput": throughput,
        "n_samples": n,
    }


def accuracy_vs_snr(results: Dict) -> Dict[int, float]:
    """
    Compute per-SNR accuracy from full-evaluation results.

    Returns
    -------
    dict mapping SNR (int dB) → accuracy (float in [0, 1])
    """
    preds = results["all_preds"]
    labels = results["all_labels"]
    snrs = results["all_snrs"].astype(int)

    snr_acc: Dict[int, float] = {}
    for snr_val in sorted(set(snrs.tolist())):
        mask = snrs == snr_val
        snr_acc[int(snr_val)] = float((preds[mask] == labels[mask]).mean())
    return snr_acc


def confusion_matrix_at_snr(
    results: Dict, snr_target: int, num_classes: int = 24
) -> np.ndarray:
    """Return the [num_classes × num_classes] confusion matrix for a given SNR."""
    from sklearn.metrics import confusion_matrix

    snrs = results["all_snrs"].astype(int)
    mask = snrs == snr_target
    cm = confusion_matrix(
        results["all_labels"][mask],
        results["all_preds"][mask],
        labels=list(range(num_classes)),
    )
    return cm


def per_class_f1(results: Dict, num_classes: int = 24) -> Dict[str, float]:
    """Return F1 score for each modulation class."""
    from sklearn.metrics import f1_score

    f1_scores = f1_score(
        results["all_labels"],
        results["all_preds"],
        labels=list(range(num_classes)),
        average=None,
        zero_division=0,
    )
    return {MODULATION_CLASSES[i]: float(f1_scores[i]) for i in range(num_classes)}


def measure_inference_time(
    model: nn.Module,
    device: torch.device,
    batch_size: int = 256,
    seq_len: int = 1024,
    n_warmup: int = 20,
    n_repeats: int = 100,
) -> Dict[str, float]:
    """
    Benchmark single-forward-pass latency.

    Returns
    -------
    dict with keys: mean_ms, std_ms, throughput (samples/s)
    """
    model.eval()
    x = torch.randn(batch_size, 2, seq_len, device=device)
    times: List[float] = []

    with torch.no_grad():
        # Warmup
        for _ in range(n_warmup):
            _ = model(x)

        # Timing
        for _ in range(n_repeats):
            t0 = time.perf_counter()
            _ = model(x)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000.0)

    mean_ms = float(np.mean(times))
    std_ms = float(np.std(times))
    return {
        "mean_ms": mean_ms,
        "std_ms": std_ms,
        "throughput": batch_size / (mean_ms / 1000.0),
    }


# ---------------------------------------------------------------------------
# Single-model evaluation pipeline
# ---------------------------------------------------------------------------


def run_evaluation(
    model_type: str,
    ckpt_path: Path,
    data_path: str,
    device: torch.device,
    batch_size: int = 512,
    num_workers: int = 4,
    plot_dir: Path = Path("outputs/plots"),
    log_dir: Path = Path("outputs/metrics"),
    seed: int = 42,
) -> Dict:
    """Load a checkpoint and run the full evaluation suite."""
    # Load model
    ckpt = torch.load(ckpt_path, map_location="cpu")
    cfg_dict = ckpt.get("config", {})
    num_classes = cfg_dict.get("num_classes", 24)
    dropout = cfg_dict.get("dropout", 0.0)

    model = build_model(model_type, num_classes=num_classes, dropout=dropout)
    model.load_state_dict(ckpt["model_state"])
    model = model.to(device).eval()

    n_params = model.count_parameters()
    print(f"\n{'='*60}")
    print(f"Model: {model_type}  |  Parameters: {n_params:,}")
    print(f"Checkpoint: {ckpt_path}")
    print(f"{'='*60}")

    # Dataset
    transform_eval = build_eval_transform()
    _train_ds, _val_ds, test_ds = make_splits(
        data_path,
        train_frac=0.80,
        val_frac=0.10,
        seed=seed,
        transform_eval=transform_eval,
    )
    test_loader = DataLoader(
        test_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=(str(device) != "mps"),
    )

    # Full evaluation
    results = evaluate_full(model, test_loader, device, num_classes=num_classes)
    print(f"Overall accuracy: {results['accuracy']:.4f}  ({results['n_samples']:,} samples)")
    print(f"Inference time: {results['elapsed_ms']:.0f} ms  ({results['throughput']:.0f} samples/s)")

    # Accuracy vs SNR
    snr_acc = accuracy_vs_snr(results)

    # Confusion matrices
    cm_low = confusion_matrix_at_snr(results, snr_target=-4, num_classes=num_classes)
    cm_high = confusion_matrix_at_snr(results, snr_target=18, num_classes=num_classes)

    # Per-class F1
    f1_dict = per_class_f1(results, num_classes=num_classes)
    print("\nPer-class F1:")
    for cls_name, score in sorted(f1_dict.items(), key=lambda x: -x[1]):
        print(f"  {cls_name:15s}: {score:.4f}")

    # Inference timing benchmark
    timing = measure_inference_time(model, device)
    print(f"\nInference benchmark ({timing['mean_ms']:.2f} ± {timing['std_ms']:.2f} ms/batch)")

    # Plots
    plot_dir.mkdir(parents=True, exist_ok=True)
    plotting.plot_accuracy_vs_snr(
        {model_type: snr_acc},
        save_path=plot_dir / f"{model_type}_acc_vs_snr.png",
    )
    plotting.plot_confusion_matrix(
        cm_low,
        class_names=MODULATION_CLASSES,
        title=f"{model_type} — Confusion Matrix @ −4 dB",
        save_path=plot_dir / f"{model_type}_cm_low_snr.png",
    )
    plotting.plot_confusion_matrix(
        cm_high,
        class_names=MODULATION_CLASSES,
        title=f"{model_type} — Confusion Matrix @ +18 dB",
        save_path=plot_dir / f"{model_type}_cm_high_snr.png",
    )
    plotting.plot_f1_table(
        f1_dict,
        title=f"{model_type} — Per-class F1",
        save_path=plot_dir / f"{model_type}_f1_table.png",
    )

    # Save metrics JSON
    log_dir.mkdir(parents=True, exist_ok=True)
    metrics = {
        "model_type": model_type,
        "n_params": n_params,
        "overall_accuracy": results["accuracy"],
        "acc_vs_snr": {str(k): v for k, v in snr_acc.items()},
        "per_class_f1": f1_dict,
        "inference_timing": timing,
    }
    metrics_path = log_dir / f"{model_type}_metrics.json"
    with open(metrics_path, "w") as fh:
        json.dump(metrics, fh, indent=2)
    print(f"Metrics saved: {metrics_path}")

    return metrics


# ---------------------------------------------------------------------------
# Side-by-side comparison
# ---------------------------------------------------------------------------


def run_comparison(
    real_ckpt: Path,
    cmplx_ckpt: Path,
    data_path: str,
    device: torch.device,
    batch_size: int = 512,
    num_workers: int = 4,
    plot_dir: Path = Path("outputs/plots"),
    log_dir: Path = Path("outputs/metrics"),
    seed: int = 42,
) -> None:
    """Evaluate both models and produce combined comparison plots."""
    real_metrics = run_evaluation(
        "real", real_ckpt, data_path, device, batch_size, num_workers, plot_dir, log_dir, seed
    )
    cmplx_metrics = run_evaluation(
        "complex", cmplx_ckpt, data_path, device, batch_size, num_workers, plot_dir, log_dir, seed
    )

    # Combined accuracy vs SNR
    real_snr_acc = {int(k): v for k, v in real_metrics["acc_vs_snr"].items()}
    cmplx_snr_acc = {int(k): v for k, v in cmplx_metrics["acc_vs_snr"].items()}

    plotting.plot_accuracy_vs_snr(
        {"RealCNN": real_snr_acc, "ComplexCNN": cmplx_snr_acc},
        save_path=plot_dir / "comparison_acc_vs_snr.png",
        title="Accuracy vs. SNR: RealCNN vs. ComplexCNN",
    )

    # Summary table
    print("\n" + "=" * 60)
    print(f"{'Metric':<30} {'RealCNN':>12} {'ComplexCNN':>12}")
    print("-" * 60)
    print(f"{'Parameters':<30} {real_metrics['n_params']:>12,} {cmplx_metrics['n_params']:>12,}")
    print(f"{'Overall accuracy':<30} {real_metrics['overall_accuracy']:>12.4f} {cmplx_metrics['overall_accuracy']:>12.4f}")
    for snr_db in [-20, -10, 0, 10, 18, 30]:
        key = str(snr_db)
        r_acc = real_metrics["acc_vs_snr"].get(key, float("nan"))
        c_acc = cmplx_metrics["acc_vs_snr"].get(key, float("nan"))
        print(f"{'Acc @ ' + str(snr_db) + ' dB':<30} {r_acc:>12.4f} {c_acc:>12.4f}")
    print("=" * 60)


# ---------------------------------------------------------------------------
# Training log parser
# ---------------------------------------------------------------------------


def parse_training_log(log_path: str) -> List[Dict]:
    """
    Parse a training log file produced by train.py and return a list of
    per-epoch dicts with keys: epoch, train_loss, train_acc, val_loss, val_acc.

    Handles the tqdm-overwritten CR lines by normalising to newlines first.
    """
    p = Path(log_path)
    if not p.exists():
        return []

    text = p.read_text(errors="replace").replace("\r", "\n")
    epoch_re = re.compile(
        r"Epoch\s+(\d+)/\d+"
        r".*?train_loss=([\d.]+)"
        r".*?train_acc=([\d.]+)"
        r"(?:.*?val_loss=([\d.]+))?"
        r"(?:.*?val_acc=([\d.]+))?"
    )
    history = []
    for m in epoch_re.finditer(text):
        history.append({
            "epoch":      int(m.group(1)),
            "train_loss": float(m.group(2)),
            "train_acc":  float(m.group(3)),
            "val_loss":   float(m.group(4)) if m.group(4) else None,
            "val_acc":    float(m.group(5)) if m.group(5) else None,
        })
    return history


# ---------------------------------------------------------------------------
# Portfolio summary figure
# ---------------------------------------------------------------------------


def run_portfolio_figure(
    real_metrics: Dict,
    cmplx_metrics: Dict,
    real_results: Dict,
    cmplx_results: Dict,
    plot_dir: Path,
    num_classes: int = 24,
) -> None:
    """Generate the 4-panel portfolio summary figure for interview/portfolio use."""
    from utils.dataset import MODULATION_CLASSES

    real_snr_acc  = {int(k): v for k, v in real_metrics["acc_vs_snr"].items()}
    cmplx_snr_acc = {int(k): v for k, v in cmplx_metrics["acc_vs_snr"].items()}

    real_history  = parse_training_log("/tmp/cvnet_real_train.log")
    cmplx_history = parse_training_log("/tmp/cvnet_complex_train.log")

    cm_complex_high = confusion_matrix_at_snr(cmplx_results, snr_target=18, num_classes=num_classes)
    cm_real_high    = confusion_matrix_at_snr(real_results,  snr_target=18, num_classes=num_classes)

    plotting.plot_portfolio_summary(
        model_snr_accs={"ComplexCNN": cmplx_snr_acc, "RealCNN": real_snr_acc},
        model_metrics={"ComplexCNN": cmplx_metrics, "RealCNN": real_metrics},
        history_dict={"ComplexCNN": cmplx_history, "RealCNN": real_history},
        cm_complex=cm_complex_high,
        cm_real=cm_real_high,
        class_names=MODULATION_CLASSES,
        save_path=plot_dir / "portfolio_summary.png",
    )
    print(f"  Portfolio figure saved: {plot_dir / 'portfolio_summary.png'}")

    plotting.plot_parameter_efficiency(
        {"ComplexCNN": cmplx_metrics, "RealCNN": real_metrics},
        save_path=plot_dir / "parameter_efficiency.png",
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate CVNet-RF checkpoints")
    parser.add_argument("--model", choices=["complex", "real"], default="complex")
    parser.add_argument("--ckpt", default=None)
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--portfolio", action="store_true",
                        help="Generate 4-panel portfolio summary figure (requires --compare)")
    parser.add_argument("--real_ckpt", default="outputs/checkpoints/real_best.pt")
    parser.add_argument("--cmplx_ckpt", default="outputs/checkpoints/complex_best.pt")
    parser.add_argument("--data_path", default=os.environ.get(
        "RADIOML_DATA_PATH",
        str(Path(__file__).resolve().parent.parent / "data" / "GOLD_XYZ_OSC.0001_1024.hdf5")
    ))
    parser.add_argument("--batch_size", type=int, default=512)
    parser.add_argument("--device", default="auto")
    parser.add_argument("--num_workers", type=int, default=4)
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()

    _cfg = TrainConfig(device=args.device)
    _device = torch.device(_cfg.resolve_device())
    print(f"Device: {_device}")

    _plot_dir = Path(_cfg.plot_dir)
    _log_dir  = Path(_cfg.log_dir)

    if args.compare or args.portfolio:
        real_metrics  = run_evaluation("real",    Path(args.real_ckpt),  args.data_path,
                                       _device, args.batch_size, args.num_workers,
                                       _plot_dir, _log_dir)
        cmplx_metrics = run_evaluation("complex", Path(args.cmplx_ckpt), args.data_path,
                                       _device, args.batch_size, args.num_workers,
                                       _plot_dir, _log_dir)

        # Combined SNR comparison plot
        real_snr_acc  = {int(k): v for k, v in real_metrics["acc_vs_snr"].items()}
        cmplx_snr_acc = {int(k): v for k, v in cmplx_metrics["acc_vs_snr"].items()}
        plotting.plot_accuracy_vs_snr(
            {"RealCNN": real_snr_acc, "ComplexCNN": cmplx_snr_acc},
            save_path=_plot_dir / "comparison_acc_vs_snr.png",
            title="Accuracy vs. SNR: RealCNN vs. ComplexCNN",
        )

        # Summary table
        print("\n" + "=" * 60)
        print(f"{'Metric':<30} {'RealCNN':>12} {'ComplexCNN':>12}")
        print("-" * 60)
        print(f"{'Parameters':<30} {real_metrics['n_params']:>12,} {cmplx_metrics['n_params']:>12,}")
        print(f"{'Overall accuracy':<30} {real_metrics['overall_accuracy']:>12.4f} {cmplx_metrics['overall_accuracy']:>12.4f}")
        for snr_db in [-20, -10, 0, 10, 18, 30]:
            key = str(snr_db)
            r = real_metrics["acc_vs_snr"].get(key, float("nan"))
            c = cmplx_metrics["acc_vs_snr"].get(key, float("nan"))
            print(f"{'Acc @ ' + str(snr_db) + ' dB':<30} {r:>12.4f} {c:>12.4f}")
        print("=" * 60)

        if args.portfolio:
            # Need raw results for confusion matrices — re-evaluate to get them
            # (metrics JSON doesn't store per-sample predictions)
            from utils.dataset import make_splits, MODULATION_CLASSES
            from utils.transforms import build_eval_transform

            def _load_results(model_type, ckpt_path):
                ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
                cfg_d = ckpt.get("config", {})
                m = build_model(model_type, num_classes=cfg_d.get("num_classes", 24),
                                dropout=cfg_d.get("dropout", 0.0))
                m.load_state_dict(ckpt["model_state"])
                m = m.to(_device).eval()
                _, _, test_ds = make_splits(args.data_path, train_frac=0.80,
                                            val_frac=0.10, seed=42,
                                            transform_eval=build_eval_transform())
                loader = DataLoader(test_ds, batch_size=args.batch_size,
                                    shuffle=False, num_workers=args.num_workers,
                                    pin_memory=(str(_device) != "mps"))
                return evaluate_full(m, loader, _device,
                                     num_classes=cfg_d.get("num_classes", 24))

            print("\nLoading predictions for portfolio figure...")
            real_results  = _load_results("real",    Path(args.real_ckpt))
            cmplx_results = _load_results("complex", Path(args.cmplx_ckpt))
            run_portfolio_figure(real_metrics, cmplx_metrics,
                                 real_results, cmplx_results, _plot_dir)
    else:
        ckpt = args.ckpt or f"outputs/checkpoints/{args.model}_best.pt"
        run_evaluation(
            model_type=args.model,
            ckpt_path=Path(ckpt),
            data_path=args.data_path,
            device=_device,
            batch_size=args.batch_size,
            num_workers=args.num_workers,
        )
