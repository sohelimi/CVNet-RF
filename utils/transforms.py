"""
Signal transforms and augmentations for I/Q tensors.

All transforms operate on a tensor of shape [2, L] where
    dim 0, index 0 → I (real) component
    dim 0, index 1 → Q (imaginary) component
    dim 1           → time / sample index

Transforms can be composed with torchvision.transforms.Compose or any
callable chain, since each transform is a callable that accepts and returns
a [2, L] float32 tensor.

Augmentations relevant to RF signal processing
-----------------------------------------------
PhaseRotation
    Multiplies the complex signal by exp(j·θ) for a random angle θ.
    In matrix form:
        [I']   =  [ cos θ  -sin θ ] [I]
        [Q']      [ sin θ   cos θ ] [Q]
    This is the single most important augmentation for RF data because
    carrier-phase offset (CFO) is always present in real receivers.  A
    well-trained model must be invariant (or equivariant) to it.

AWGNAugmentation
    Injects complex AWGN calibrated to a target signal-to-noise ratio.
    SNR_dB = 10 · log10( E[|s|²] / σ² )  →  σ² = E[|s|²] / 10^(SNR/10)
    During training this acts as regularisation and teaches the model to
    work across the full SNR range seen at test time.

Normalize
    Per-sample channel-wise normalisation so each channel has zero mean and
    unit variance.  Recommended as the first step in any transform chain.
"""

from __future__ import annotations

import math
from typing import Optional, Tuple, Union

import numpy as np
import torch


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------


class Normalize:
    """
    Per-sample, per-channel zero-mean / unit-variance normalisation.

    Each of the 2 channels (I and Q) is independently centred and scaled so
    that the model receives inputs with consistent magnitude regardless of
    receiver gain.

    Parameters
    ----------
    eps : float
        Small constant added to the standard deviation to prevent division
        by near-zero values (e.g. when a channel is constant).
    """

    def __init__(self, eps: float = 1e-8) -> None:
        self.eps = eps

    def __call__(self, x: torch.Tensor) -> torch.Tensor:
        # x: [2, L]
        mean = x.mean(dim=1, keepdim=True)           # [2, 1]
        std = x.std(dim=1, keepdim=True).clamp(min=self.eps)  # [2, 1]
        return (x - mean) / std

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(eps={self.eps})"


# ---------------------------------------------------------------------------
# Phase rotation augmentation
# ---------------------------------------------------------------------------


class PhaseRotation:
    """
    Randomly rotates the complex phase of an I/Q signal by angle θ ~ U(0, 2π).

    Motivation
    ----------
    A real receiver has an unknown carrier-frequency offset that manifests as
    a phase rotation of the baseband signal.  Training with random phase
    rotations teaches the network to be invariant to this offset, which is
    essential for robust modulation recognition in the wild.

    The rotation is a 2-D matrix multiplication on the (I, Q) vector:
        I' = I·cos(θ) − Q·sin(θ)
        Q' = I·sin(θ) + Q·cos(θ)

    Parameters
    ----------
    degrees : float or (float, float)
        Range of rotation angles in *degrees*.  ``360.0`` (default) draws
        uniformly from the full circle.  Pass a tuple to restrict the range,
        e.g. ``(-45, 45)``.
    """

    def __init__(
        self,
        degrees: Union[float, Tuple[float, float]] = 360.0,
    ) -> None:
        if isinstance(degrees, (int, float)):
            self.low = 0.0
            self.high = float(degrees)
        else:
            self.low, self.high = float(degrees[0]), float(degrees[1])

    def __call__(self, x: torch.Tensor) -> torch.Tensor:
        # x: [2, L]
        theta_deg = torch.empty(1).uniform_(self.low, self.high).item()
        theta = math.radians(theta_deg)
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)

        I = x[0]  # [L]
        Q = x[1]  # [L]
        I_rot = cos_t * I - sin_t * Q
        Q_rot = sin_t * I + cos_t * Q
        return torch.stack([I_rot, Q_rot], dim=0)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(low={self.low}°, high={self.high}°)"


# ---------------------------------------------------------------------------
# AWGN augmentation
# ---------------------------------------------------------------------------


class AWGNAugmentation:
    """
    Injects complex additive white Gaussian noise (AWGN) at a random SNR.

    The noise power is calibrated to the instantaneous signal power of each
    sample:
        σ² = P_signal / 10^(SNR_dB / 10)

    where P_signal = mean(I² + Q²) is estimated from the sample.

    Parameters
    ----------
    snr_db_range : (low, high)
        SNR range in dB.  A value is drawn uniformly from this interval for
        each sample.  Lower values inject more noise (harder examples).
        Typical training range: (0, 30) dB.
    """

    def __init__(self, snr_db_range: Tuple[float, float] = (0.0, 30.0)) -> None:
        self.snr_low, self.snr_high = snr_db_range

    def __call__(self, x: torch.Tensor) -> torch.Tensor:
        # x: [2, L]
        snr_db = torch.empty(1).uniform_(self.snr_low, self.snr_high).item()
        snr_linear = 10.0 ** (snr_db / 10.0)

        # Instantaneous signal power: mean of I² + Q²
        p_signal = x.pow(2).mean().clamp(min=1e-10)

        # σ² per component = P_signal / SNR_linear
        # p_signal is already averaged over both I and Q elements, so
        # p_noise = noise.pow(2).mean() = σ², giving SNR = p_signal / σ² = SNR_linear.
        sigma = torch.sqrt(p_signal / snr_linear)
        noise = torch.randn_like(x) * sigma
        return x + noise

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}"
            f"(snr_db_range=({self.snr_low}, {self.snr_high}))"
        )


# ---------------------------------------------------------------------------
# Compose
# ---------------------------------------------------------------------------


class Compose:
    """Minimal compose that chains callable transforms (no torchvision dep)."""

    def __init__(self, transforms: list) -> None:
        self.transforms = transforms

    def __call__(self, x: torch.Tensor) -> torch.Tensor:
        for t in self.transforms:
            x = t(x)
        return x

    def __repr__(self) -> str:
        lines = [f"{self.__class__.__name__}(["]
        for t in self.transforms:
            lines.append(f"    {t},")
        lines.append("])")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Pre-built transform pipelines
# ---------------------------------------------------------------------------


def build_train_transform(
    use_phase_rotation: bool = True,
    use_awgn: bool = True,
    awgn_snr_range: Tuple[float, float] = (0.0, 30.0),
) -> Compose:
    """Return the standard training transform pipeline."""
    steps = [Normalize()]
    if use_phase_rotation:
        steps.append(PhaseRotation())
    if use_awgn:
        steps.append(AWGNAugmentation(snr_db_range=awgn_snr_range))
    return Compose(steps)


def build_eval_transform() -> Compose:
    """Return the evaluation transform pipeline (normalisation only)."""
    return Compose([Normalize()])
