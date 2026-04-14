"""
Download and verify the RadioML 2018.01A dataset.

The dataset is hosted by DeepSig and requires a free account registration at:
    https://www.deepsig.ai/datasets

Manual download steps:
    1. Register at https://www.deepsig.ai/datasets
    2. Download: 2018.01A.tar.bz2  (~8 GB compressed, ~25 GB decompressed)
    3. Extract the archive — you need: GOLD_XYZ_OSC.0001_1024.hdf5
    4. Place the HDF5 file at:  data/GOLD_XYZ_OSC.0001_1024.hdf5

Dataset structure (HDF5):
    X : (2_555_904, 1024, 2)  float32  — I/Q pairs, last dim is [I, Q]
    Y : (2_555_904, 24)       float32  — one-hot class labels
    Z : (2_555_904,)          float64  — SNR values in dB

Statistics:
    • 24 modulation classes
    • 26 SNR levels: -20 dB to +30 dB in 2 dB steps
    • 4 096 examples per (class, SNR) combination
    • Total: 24 × 26 × 4096 = 2 555 904 samples
"""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

DEFAULT_HDF5_PATH = Path(
    os.environ.get(
        "RADIOML_PATH",
        "/Volumes/2025_HDD/Data/GOLD_XYZ_OSC.0001_1024.hdf5",
    )
)

# MD5 of the canonical HDF5 file (update if DeepSig releases a corrected version)
EXPECTED_MD5 = None  # set to the hex digest string once you have the file


def verify_file(path: Path, expected_md5: str | None = EXPECTED_MD5) -> bool:
    """Return True if *path* exists and (optionally) its MD5 matches *expected_md5*."""
    if not path.exists():
        return False
    if expected_md5 is None:
        return True
    print(f"Verifying MD5 of {path} …")
    md5 = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            md5.update(chunk)
    digest = md5.hexdigest()
    if digest == expected_md5:
        print("  MD5 OK")
        return True
    print(f"  MD5 MISMATCH — expected {expected_md5}, got {digest}")
    return False


def print_dataset_info(path: Path) -> None:
    """Print shape and dtype information for each key in the HDF5 file."""
    try:
        import h5py
    except ImportError:
        print("h5py is not installed. Run:  pip install h5py")
        return

    with h5py.File(path, "r") as hf:
        print(f"\nDataset: {path}")
        print("-" * 60)
        for key in hf:
            ds = hf[key]
            print(f"  {key:5s}  shape={ds.shape}  dtype={ds.dtype}")
        print("-" * 60)
        # Quick sanity: total samples must equal 24 classes × 26 SNR levels × 4096
        n = hf["X"].shape[0]
        expected = 24 * 26 * 4096
        status = "OK" if n == expected else f"WARNING — expected {expected}"
        print(f"  Total samples: {n:,}  [{status}]")


def main() -> None:
    target = Path(os.environ.get("RADIOML_PATH", DEFAULT_HDF5_PATH))

    if verify_file(target):
        print(f"Dataset found at {target}")
        print_dataset_info(target)
        return

    print(
        "\n"
        "RadioML 2018.01A dataset not found.\n"
        "\n"
        "The dataset must be downloaded manually from DeepSig:\n"
        "  1.  Visit  https://www.deepsig.ai/datasets\n"
        "  2.  Create a free account and download  2018.01A.tar.bz2\n"
        "  3.  Extract the archive:\n"
        "        tar -xjf 2018.01A.tar.bz2\n"
        "  4.  Move the HDF5 file:\n"
        f"        mv GOLD_XYZ_OSC.0001_1024.hdf5  {target}\n"
        "\n"
        "Alternatively, set the RADIOML_PATH environment variable to point\n"
        "to an existing copy of the file.\n"
    )
    sys.exit(1)


if __name__ == "__main__":
    main()
