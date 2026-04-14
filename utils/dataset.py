"""
PyTorch Dataset for the RadioML 2018.01A HDF5 dataset.

HDF5 layout
-----------
X : (2_555_904, 1024, 2)  float32  — raw I/Q samples, last dim = [I, Q]
Y : (2_555_904, 24)       float32  — one-hot class labels
Z : (2_555_904,)          float64  — SNR value per sample (dB)

The dataset contains 24 modulation classes across 26 SNR levels
(-20 dB to +30 dB in 2 dB steps), with 4 096 examples per cell.

Modulation classes (index → name)
----------------------------------
0  OOK          6  BPSK          12  AM-DSB-SC    18  FM
1  4ASK         7  QPSK          13  AM-SSB-WC    19  GMSK
2  8ASK         8  8PSK          14  AM-SSB-SC    20  OQPSK
3  16ASK        9  16PSK         15  WBFM         21  (reserved)
4  32ASK        10 32PSK         16  AM-DSB-WC    22  (reserved)
5  64ASK        11 128PSK        17  AM-DSB        23  (reserved)
(Exact names come from the official metadata; indices 21-23 vary by release.)
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, Optional, Sequence, Tuple

import h5py
import numpy as np
import torch
from torch.utils.data import Dataset, random_split

# Official class names in label-index order (RadioML 2018.01A)
MODULATION_CLASSES: list[str] = [
    "OOK", "4ASK", "8ASK", "16ASK", "32ASK", "64ASK",
    "BPSK", "QPSK", "8PSK", "16PSK", "32PSK", "128PSK",
    "16APSK", "32APSK", "64APSK", "128APSK", "256APSK",
    "AM-DSB-WC", "AM-DSB-SC", "FM", "GMSK", "OQPSK",
    "AM-SSB-WC", "AM-SSB-SC",
]

NUM_CLASSES: int = len(MODULATION_CLASSES)  # 24
SNR_VALUES: list[int] = list(range(-20, 32, 2))  # -20 … +30 dB


class RadioMLDataset(Dataset):
    """
    Lazy-loading PyTorch Dataset for RadioML 2018.01A.

    Each item returns:
        x   : Tensor [2, 1024]  — I channel (index 0) and Q channel (index 1)
        y   : int               — class index in [0, 23]
        snr : float             — SNR in dB

    Parameters
    ----------
    hdf5_path : str | Path
        Path to ``GOLD_XYZ_OSC.0001_1024.hdf5``.
    indices : sequence of int, optional
        Subset of sample indices to expose.  If *None* the whole dataset is used.
    transform : callable, optional
        Applied to the raw ``[2, 1024]`` float32 tensor before returning.
    snr_range : (low, high) dB inclusive, optional
        If provided, only samples whose SNR falls in [low, high] are included.
        Applies BEFORE the *indices* filter.
    """

    def __init__(
        self,
        hdf5_path: str | Path,
        indices: Optional[Sequence[int]] = None,
        transform: Optional[Callable[[torch.Tensor], torch.Tensor]] = None,
        snr_range: Optional[Tuple[int, int]] = None,
        # Pre-computed metadata (passed from make_splits to avoid re-reading disk)
        _labels: Optional[np.ndarray] = None,   # int64 argmax labels, shape (N_total,)
        _snr_all: Optional[np.ndarray] = None,  # float32 SNR array, shape (N_total,)
    ) -> None:
        self.hdf5_path = Path(hdf5_path)
        if not self.hdf5_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.hdf5_path}\n"
                "Run  python data/download_data.py  for instructions."
            )

        self.transform = transform

        if _labels is not None and _snr_all is not None:
            # Fast path: caller already read metadata — no disk I/O needed here.
            total   = len(_labels)
            snr_all = _snr_all
            self._labels: np.ndarray = _labels
        else:
            # Standalone construction: read Z and Y once from disk.
            with h5py.File(self.hdf5_path, "r") as hf:
                total   = hf["X"].shape[0]
                snr_all = hf["Z"][:].squeeze().astype(np.float32)
                # Pre-load all class labels into RAM (~20 MB after argmax).
                # Avoids per-sample HDF5 label reads in __getitem__.
                self._labels = hf["Y"][:].argmax(axis=1).astype(np.int64)

        # Build the base index pool (optionally filtered by SNR)
        base_indices = np.arange(total, dtype=np.int64)
        if snr_range is not None:
            lo, hi = snr_range
            mask = (snr_all >= lo) & (snr_all <= hi)
            base_indices = base_indices[mask]

        if indices is not None:
            self.indices: np.ndarray = np.asarray(indices, dtype=np.int64)
        else:
            self.indices = base_indices

        self._snr_all = snr_all  # full SNR array — used for stratified splits

    # ------------------------------------------------------------------
    # Dataset protocol
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self.indices)

    def __getitem__(self, item: int) -> Tuple[torch.Tensor, int, float]:
        idx = int(self.indices[item])

        # Persistent file handle: opened once per worker, reused for all calls.
        # Eliminates open/close overhead and keeps OS disk-cache blocks warm.
        if not hasattr(self, "_hf") or not self._hf.id.valid:
            self._hf = h5py.File(self.hdf5_path, "r")

        x_np: np.ndarray = self._hf["X"][idx]          # (1024, 2)  float32

        # Reshape to [2, 1024]: channel 0 = I, channel 1 = Q
        x = torch.from_numpy(x_np.T.copy())            # [2, 1024]
        y = int(self._labels[idx])                     # pre-loaded label (no HDF5 read)
        snr = float(self._snr_all[idx])

        if self.transform is not None:
            x = self.transform(x)

        return x, y, snr

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    def get_snr_values(self) -> np.ndarray:
        """Return SNR (dB) for every sample in this split."""
        return self._snr_all[self.indices]

    def get_labels(self) -> np.ndarray:
        """Return integer class labels for every sample in this split."""
        return self._labels[self.indices]

    @classmethod
    def class_name(cls, idx: int) -> str:
        """Return the modulation name for a given class index."""
        return MODULATION_CLASSES[idx]


# ---------------------------------------------------------------------------
# Split factory
# ---------------------------------------------------------------------------

def make_splits(
    hdf5_path: str | Path,
    train_frac: float = 0.80,
    val_frac: float = 0.10,
    seed: int = 42,
    transform_train: Optional[Callable] = None,
    transform_eval: Optional[Callable] = None,
) -> Tuple[RadioMLDataset, RadioMLDataset, RadioMLDataset]:
    """
    Create stratified train / val / test splits.

    Stratification is over (class × SNR) cells so each split has the same
    class-by-SNR distribution as the full dataset.

    Returns
    -------
    train_dataset, val_dataset, test_dataset
    """
    rng = np.random.default_rng(seed)

    # Read Y labels and Z once and share them across all three splits.
    # This avoids 3× re-reads at dataset construction time.
    with h5py.File(Path(hdf5_path), "r") as hf:
        Z_all: np.ndarray = hf["Z"][:].squeeze().astype(np.float32)
        # Materialise all labels into RAM (~20 MB after argmax).
        Y_all: np.ndarray = hf["Y"][:].argmax(axis=1).astype(np.int64)

    train_idx, val_idx, test_idx = [], [], []

    # Stratify over every (class, snr) cell
    for cls in range(NUM_CLASSES):
        for snr in SNR_VALUES:
            cell = np.where((Y_all == cls) & (Z_all == snr))[0]
            if len(cell) == 0:
                continue
            cell = rng.permutation(cell)
            n = len(cell)
            n_train = int(n * train_frac)
            n_val = int(n * val_frac)
            train_idx.append(cell[:n_train])
            val_idx.append(cell[n_train : n_train + n_val])
            test_idx.append(cell[n_train + n_val :])

    train_indices = np.concatenate(train_idx)
    val_indices = np.concatenate(val_idx)
    test_indices = np.concatenate(test_idx)

    # Construct datasets sharing the pre-loaded metadata (no extra disk reads)
    shared = dict(_labels=Y_all, _snr_all=Z_all)
    train_ds = RadioMLDataset(hdf5_path, indices=train_indices, transform=transform_train, **shared)
    val_ds   = RadioMLDataset(hdf5_path, indices=val_indices,   transform=transform_eval,  **shared)
    test_ds  = RadioMLDataset(hdf5_path, indices=test_indices,  transform=transform_eval,  **shared)

    return train_ds, val_ds, test_ds
