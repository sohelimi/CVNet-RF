"""
Unit tests for utils/dataset.py and utils/transforms.py.

These tests do NOT require the actual HDF5 file.  They mock the h5py access
or work on synthetic data so the CI pipeline can run without the full dataset.

Run with:
    pytest tests/test_dataset.py -v
"""

from __future__ import annotations

import math
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
import torch

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.transforms import (
    AWGNAugmentation,
    Compose,
    Normalize,
    PhaseRotation,
    build_eval_transform,
    build_train_transform,
)


# ---------------------------------------------------------------------------
# Transform tests (no dataset file needed)
# ---------------------------------------------------------------------------


class TestNormalize:
    def test_zero_mean_unit_std(self) -> None:
        """Each channel must have zero mean and unit std after normalisation."""
        torch.manual_seed(0)
        x = torch.randn(2, 1024) * 5.0 + 3.0   # deliberately offset
        norm = Normalize()
        out = norm(x)
        for ch in range(2):
            mean = out[ch].mean().item()
            std = out[ch].std().item()
            assert abs(mean) < 1e-5, f"Channel {ch} mean not zero: {mean}"
            assert abs(std - 1.0) < 1e-4, f"Channel {ch} std not 1: {std}"

    def test_shape_preserved(self) -> None:
        x = torch.randn(2, 256)
        out = Normalize()(x)
        assert out.shape == x.shape

    def test_constant_channel_no_nan(self) -> None:
        """A zero-variance channel must not produce NaN (eps guard)."""
        x = torch.zeros(2, 64)
        x[0] = 1.0   # one channel constant but non-zero
        out = Normalize()(x)
        assert not torch.isnan(out).any()


class TestPhaseRotation:
    def test_output_shape(self) -> None:
        x = torch.randn(2, 1024)
        out = PhaseRotation()(x)
        assert out.shape == x.shape

    def test_preserves_magnitude(self) -> None:
        """
        A phase rotation is an isometry: it must preserve the instantaneous
        magnitude I² + Q² at every sample.
        """
        torch.manual_seed(1)
        x = torch.randn(2, 256)
        mag_before = (x[0] ** 2 + x[1] ** 2)

        # Fix the angle to 45°
        rot = PhaseRotation(degrees=(45.0, 45.0))
        out = rot(x)

        mag_after = (out[0] ** 2 + out[1] ** 2)
        assert torch.allclose(mag_before, mag_after, atol=1e-5), \
            "Phase rotation changed signal magnitude"

    def test_full_circle_returns_original(self) -> None:
        """Rotating by 360° must return the original signal."""
        torch.manual_seed(2)
        x = torch.randn(2, 128)
        rot = PhaseRotation(degrees=(360.0, 360.0))
        out = rot(x)
        assert torch.allclose(out, x, atol=1e-5), "360° rotation did not return original"

    def test_rotation_is_correct(self) -> None:
        """
        Rotate by exactly 90°:
            I' = −Q,  Q' = I
        Verify on a known signal.
        """
        I = torch.tensor([1.0, 0.0, -1.0, 0.0])
        Q = torch.tensor([0.0, 1.0, 0.0, -1.0])
        x = torch.stack([I, Q])
        rot = PhaseRotation(degrees=(90.0, 90.0))
        out = rot(x)

        expected_I = -Q
        expected_Q = I
        assert torch.allclose(out[0], expected_I, atol=1e-5)
        assert torch.allclose(out[1], expected_Q, atol=1e-5)


class TestAWGNAugmentation:
    def test_output_shape(self) -> None:
        x = torch.randn(2, 1024)
        out = AWGNAugmentation()(x)
        assert out.shape == x.shape

    def test_noise_is_added(self) -> None:
        """Output should differ from input (noise was added)."""
        torch.manual_seed(42)
        x = torch.randn(2, 1024) * 10.0   # large signal
        aug = AWGNAugmentation(snr_db_range=(0.0, 1.0))  # very low SNR → lots of noise
        out = aug(x)
        assert not torch.allclose(out, x), "AWGN augmentation returned unchanged tensor"

    def test_high_snr_preserves_signal(self) -> None:
        """At very high SNR the added noise should be negligible."""
        torch.manual_seed(3)
        x = torch.randn(2, 1024) * 100.0   # very large signal
        aug = AWGNAugmentation(snr_db_range=(100.0, 100.0))   # 100 dB SNR
        out = aug(x)
        rel_diff = (out - x).norm() / x.norm()
        assert rel_diff < 0.01, f"High-SNR noise too large: rel_diff={rel_diff:.4f}"

    def test_snr_calibration(self) -> None:
        """
        Measured output SNR should be within a few dB of the target.
        We inject noise at 20 dB and measure the actual SNR.
        """
        torch.manual_seed(5)
        target_snr_db = 20.0
        x = torch.randn(2, 4096) * 10.0   # fixed signal
        aug = AWGNAugmentation(snr_db_range=(target_snr_db, target_snr_db))

        # Average over multiple trials
        measured_snrs = []
        for _ in range(50):
            out = aug(x)
            noise = out - x
            p_signal = x.pow(2).mean().item()
            p_noise = noise.pow(2).mean().item()
            measured_snrs.append(10 * math.log10(p_signal / max(p_noise, 1e-20)))

        mean_snr = float(np.mean(measured_snrs))
        # Accept ±3 dB tolerance
        assert abs(mean_snr - target_snr_db) < 3.0, \
            f"SNR calibration off: target={target_snr_db} dB, measured={mean_snr:.1f} dB"


class TestCompose:
    def test_chains_correctly(self) -> None:
        """Compose must apply transforms in order."""
        calls = []

        class TrackTransform:
            def __init__(self, name):
                self.name = name
            def __call__(self, x):
                calls.append(self.name)
                return x

        pipe = Compose([TrackTransform("A"), TrackTransform("B"), TrackTransform("C")])
        pipe(torch.zeros(2, 64))
        assert calls == ["A", "B", "C"]

    def test_build_train_transform(self) -> None:
        """build_train_transform must run without error on a [2, 1024] tensor."""
        t = build_train_transform(use_phase_rotation=True, use_awgn=True)
        x = torch.randn(2, 1024)
        out = t(x)
        assert out.shape == (2, 1024)
        assert not torch.isnan(out).any()

    def test_build_eval_transform(self) -> None:
        t = build_eval_transform()
        x = torch.randn(2, 1024)
        out = t(x)
        assert out.shape == (2, 1024)
