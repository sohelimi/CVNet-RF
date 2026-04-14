"""
Complex-Valued Neural Network (CVNN) for RF modulation classification.

All layers are built from PyTorch primitives — no external complex-ML
libraries are used.  This makes the implementation transparent and
directly inspectable.

Mathematical foundation
-----------------------
Complex numbers form the natural signal space for I/Q baseband data.
A complex-valued layer processes z = x_r + j·x_i as a unified entity rather
than treating the two channels independently.

The key algebraic identity used throughout is complex multiplication:
    (W_r + j·W_i)(x_r + j·x_i) = (W_r·x_r − W_i·x_i) + j·(W_r·x_i + W_i·x_r)

This is exploited in ComplexConv1d as four real convolutions.

Wirtinger calculus connection
------------------------------
Real-valued gradient descent cannot directly optimize functions of complex
variables unless the function is ℝ-differentiable (i.e., the Cauchy–Riemann
equations hold).  Most useful activation functions (ReLU, modReLU) are *not*
holomorphic but *are* ℝ-differentiable almost everywhere.

Wirtinger calculus provides the correct gradient rules for these functions.
For a real-valued loss L and a complex weight W = W_r + j·W_i:
    ∂L/∂W* = (1/2)(∂L/∂W_r + j·∂L/∂W_i)   (Wirtinger derivative)

PyTorch's autograd computes this automatically when we parameterise W_r and
W_i as separate real-valued parameters — the combined update is equivalent
to the Wirtinger gradient descent step.

References
----------
Trabelsi et al., "Deep Complex Networks", ICLR 2018.
    https://arxiv.org/abs/1705.09792
Amin & Murase, "Single-layered complex-valued neural network for real-valued
    classification problems", Neurocomputing 2009.
"""

from __future__ import annotations

import math
from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------------------
# ComplexConv1d
# ---------------------------------------------------------------------------


class ComplexConv1d(nn.Module):
    """
    Complex-valued 1-D convolution.

    Implements the algebraic complex convolution:
        out_r = conv(x_r, W_r) − conv(x_i, W_i)
        out_i = conv(x_r, W_i) + conv(x_i, W_r)

    This is realised as *four* real convolutions that share the same two
    weight tensors (W_r, W_i), giving the correct complex arithmetic at the
    cost of 2× the multiply-accumulate operations vs. a real conv of the
    same size — a favourable trade-off because a single complex weight
    encodes both amplitude and phase.

    Weight initialisation follows Trabelsi et al. (2018) §3.6:
    weights are drawn in polar form with magnitude from a Rayleigh
    distribution scaled to preserve variance, and phase from U(0, 2π).
    This ensures var(out_r) = var(out_i) = 1/fan_in at initialisation.

    Parameters
    ----------
    in_channels, out_channels, kernel_size, stride, padding, dilation, groups
        Same semantics as ``nn.Conv1d``.
    bias : bool
        If True, adds learnable complex bias (b_r + j·b_i).
    """

    def __init__(
        self,
        in_channels: int,
        out_channels: int,
        kernel_size: int,
        stride: int = 1,
        padding: int = 0,
        dilation: int = 1,
        groups: int = 1,
        bias: bool = True,
    ) -> None:
        super().__init__()
        self.in_channels = in_channels
        self.out_channels = out_channels
        self.kernel_size = kernel_size
        self.stride = stride
        self.padding = padding
        self.dilation = dilation
        self.groups = groups

        # Two real weight matrices that together represent a complex weight
        self.weight_r = nn.Parameter(
            torch.empty(out_channels, in_channels // groups, kernel_size)
        )
        self.weight_i = nn.Parameter(
            torch.empty(out_channels, in_channels // groups, kernel_size)
        )

        if bias:
            self.bias_r = nn.Parameter(torch.zeros(out_channels))
            self.bias_i = nn.Parameter(torch.zeros(out_channels))
        else:
            self.register_parameter("bias_r", None)
            self.register_parameter("bias_i", None)

        self._init_weights()

    def _init_weights(self) -> None:
        """
        Initialise in polar form (Trabelsi et al. 2018 §3.6).

        For fan_in = in_channels * kernel_size, the Rayleigh scale is:
            σ = 1 / sqrt(2 * fan_in)
        This gives E[|W|²] = 2σ² = 1/fan_in, matching the He initialisation
        criterion for complex linear maps.
        """
        fan_in = self.in_channels * self.kernel_size
        sigma = 1.0 / math.sqrt(2.0 * fan_in)

        magnitude = torch.empty_like(self.weight_r).exponential_().sqrt_() * sigma
        # Rayleigh = sqrt(−σ² · ln(U))  ≡  σ · sqrt(Exp(1))
        phase = torch.empty_like(self.weight_r).uniform_(0.0, 2.0 * math.pi)

        with torch.no_grad():
            self.weight_r.copy_(magnitude * torch.cos(phase))
            self.weight_i.copy_(magnitude * torch.sin(phase))

    def forward(
        self, x_r: torch.Tensor, x_i: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Parameters
        ----------
        x_r, x_i : Tensor [B, C_in, L]
            Real and imaginary parts of the input.

        Returns
        -------
        out_r, out_i : Tensor [B, C_out, L']
        """
        conv_kwargs = dict(
            stride=self.stride,
            padding=self.padding,
            dilation=self.dilation,
            groups=self.groups,
        )
        # (W_r + j·W_i)(x_r + j·x_i) = (W_r*x_r − W_i*x_i) + j·(W_r*x_i + W_i*x_r)
        out_r = (
            F.conv1d(x_r, self.weight_r, None, **conv_kwargs)
            - F.conv1d(x_i, self.weight_i, None, **conv_kwargs)
        )
        out_i = (
            F.conv1d(x_r, self.weight_i, None, **conv_kwargs)
            + F.conv1d(x_i, self.weight_r, None, **conv_kwargs)
        )

        if self.bias_r is not None:
            out_r = out_r + self.bias_r.view(1, -1, 1)
            out_i = out_i + self.bias_i.view(1, -1, 1)

        return out_r, out_i

    def extra_repr(self) -> str:
        return (
            f"in={self.in_channels}, out={self.out_channels}, "
            f"k={self.kernel_size}, s={self.stride}, p={self.padding}"
        )


# ---------------------------------------------------------------------------
# ComplexBatchNorm1d
# ---------------------------------------------------------------------------


class ComplexBatchNorm1d(nn.Module):
    """
    Complex-valued batch normalisation (Trabelsi et al. 2018 §3.5).

    Unlike independent BN on the two real channels, this layer *jointly*
    normalises the (x_r, x_i) distribution by whitening with the 2×2
    empirical covariance matrix:

        V = [[V_rr, V_ri],    V_rr = Var(x_r)
             [V_ri, V_ii]]    V_ii = Var(x_i)
                              V_ri = Cov(x_r, x_i)

    Whitening removes the correlation between I and Q (which represents the
    elliptical distortion that accumulates after many complex layers) and
    ensures each axis contributes equally to the downstream activations.

    V^{−½} is computed in closed form via the Cayley–Hamilton theorem for 2×2
    symmetric positive-definite matrices:

        det  = V_rr·V_ii − V_ri²
        s    = √det
        t    = √(V_rr + V_ii + 2s)
        V^{−½} = (1 / (s·t)) · [[V_ii + s, −V_ri],
                                  [−V_ri,   V_rr + s]]

    The learnable affine parameters are a 2×2 positive-definite scaling matrix
    Γ (3 parameters per feature: γ_rr, γ_ri, γ_ii) and a complex bias β (2
    parameters per feature: β_r, β_i).

    Parameters
    ----------
    num_features : int
        Number of complex channels C.
    eps : float
        Numerical stabiliser added to the diagonal of V before inversion.
    momentum : float
        Exponential moving-average coefficient for running statistics.
    """

    def __init__(
        self,
        num_features: int,
        eps: float = 1e-5,
        momentum: float = 0.1,
    ) -> None:
        super().__init__()
        self.num_features = num_features
        self.eps = eps
        self.momentum = momentum

        # Learnable scale matrix Γ (initialised to identity: γ_rr=γ_ii=1/√2, γ_ri=0)
        # 1/√2 is used so that Γ·Γ^T ≈ I at init, matching BN convention.
        self.gamma_rr = nn.Parameter(torch.full((num_features,), 1.0 / math.sqrt(2)))
        self.gamma_ii = nn.Parameter(torch.full((num_features,), 1.0 / math.sqrt(2)))
        self.gamma_ri = nn.Parameter(torch.zeros(num_features))

        # Learnable shift β
        self.beta_r = nn.Parameter(torch.zeros(num_features))
        self.beta_i = nn.Parameter(torch.zeros(num_features))

        # Running statistics (not learnable — updated in-place during training)
        self.register_buffer("running_mean_r", torch.zeros(num_features))
        self.register_buffer("running_mean_i", torch.zeros(num_features))
        self.register_buffer("running_Vrr", torch.ones(num_features))
        self.register_buffer("running_Vii", torch.ones(num_features))
        self.register_buffer("running_Vri", torch.zeros(num_features))
        self.register_buffer("num_batches_tracked", torch.tensor(0, dtype=torch.long))

    def _whiten(
        self,
        x_r_c: torch.Tensor,  # [B, C, L]  centred real part
        x_i_c: torch.Tensor,  # [B, C, L]  centred imaginary part
        Vrr: torch.Tensor,    # [C]
        Vii: torch.Tensor,    # [C]
        Vri: torch.Tensor,    # [C]
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Apply V^{−½} whitening to centred inputs in [B, C, L] format.

        V^{-1/2} is the Cayley–Hamilton closed-form inverse square root of the
        2×2 covariance matrix. Each channel has its own scalar W_rr/W_ri/W_ii;
        they are broadcast over the (B, L) dimensions via view(1, C, 1).
        """
        # Analytical inverse square root of the 2×2 SPD covariance matrix.
        # det(V) = V_rr·V_ii − V_ri²
        det = (Vrr * Vii - Vri * Vri).clamp(min=self.eps)
        s = torch.sqrt(det)                              # [C]
        t = torch.sqrt(Vrr + Vii + 2.0 * s + self.eps)  # [C]
        inv_st = 1.0 / (s * t + self.eps)                # [C]

        # V^{−½} elements — reshaped to [1, C, 1] for broadcasting over [B, C, L]
        W_rr = ((Vii + s) * inv_st).view(1, -1, 1)
        W_ri = (-Vri * inv_st).view(1, -1, 1)
        W_ii = ((Vrr + s) * inv_st).view(1, -1, 1)

        # Apply: [y_r, y_i] = W @ [x_r_c, x_i_c]
        y_r = W_rr * x_r_c + W_ri * x_i_c  # [B, C, L]
        y_i = W_ri * x_r_c + W_ii * x_i_c  # [B, C, L]
        return y_r, y_i

    def forward(
        self, x_r: torch.Tensor, x_i: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Parameters / Returns
        --------------------
        x_r, x_i : Tensor [B, C, L]
        Returns   : Tensor [B, C, L]

        Implementation note
        -------------------
        Statistics are computed directly over (B, L) dims without permute/reshape.
        This avoids non-contiguous tensors in the backward pass, which caused
        MPS ConvolutionBackward to fail with "view size incompatible" errors.
        """
        # Per-channel mean over the (batch, length) dimensions
        if self.training:
            mu_r = x_r.mean(dim=(0, 2))   # [C]
            mu_i = x_i.mean(dim=(0, 2))

            xr_c = x_r - mu_r.view(1, -1, 1)  # [B, C, L]
            xi_c = x_i - mu_i.view(1, -1, 1)

            Vrr = (xr_c ** 2).mean(dim=(0, 2)) + self.eps  # [C]
            Vii = (xi_c ** 2).mean(dim=(0, 2)) + self.eps
            Vri = (xr_c * xi_c).mean(dim=(0, 2))

            # Update exponential moving averages
            self.running_mean_r.lerp_(mu_r.detach(), self.momentum)
            self.running_mean_i.lerp_(mu_i.detach(), self.momentum)
            self.running_Vrr.lerp_(Vrr.detach(), self.momentum)
            self.running_Vii.lerp_(Vii.detach(), self.momentum)
            self.running_Vri.lerp_(Vri.detach(), self.momentum)
            self.num_batches_tracked += 1
        else:
            mu_r = self.running_mean_r
            mu_i = self.running_mean_i
            Vrr = self.running_Vrr
            Vii = self.running_Vii
            Vri = self.running_Vri

            xr_c = x_r - mu_r.view(1, -1, 1)  # [B, C, L]
            xi_c = x_i - mu_i.view(1, -1, 1)

        # Whiten: [B, C, L]
        yr, yi = self._whiten(xr_c, xi_c, Vrr, Vii, Vri)

        # Learnable affine: Γ @ y + β
        # Γ = [[γ_rr, γ_ri], [γ_ri, γ_ii]]  (symmetric, not necessarily PD post-init)
        g_rr = self.gamma_rr.view(1, -1, 1)
        g_ri = self.gamma_ri.view(1, -1, 1)
        g_ii = self.gamma_ii.view(1, -1, 1)
        b_r  = self.beta_r.view(1, -1, 1)
        b_i  = self.beta_i.view(1, -1, 1)
        z_r = g_rr * yr + g_ri * yi + b_r  # [B, C, L]
        z_i = g_ri * yr + g_ii * yi + b_i
        return z_r, z_i

    def extra_repr(self) -> str:
        return f"num_features={self.num_features}, eps={self.eps}, momentum={self.momentum}"


# ---------------------------------------------------------------------------
# modReLU
# ---------------------------------------------------------------------------


class ModReLU(nn.Module):
    """
    Modulus ReLU activation (Arjovsky et al. 2016).

    For a complex input z = x_r + j·x_i:
        f(z) = ReLU(|z| + b) · exp(j·∠z)
             = ReLU(|z| + b) · z / |z|       (when |z| > 0)

    Properties
    ----------
    Phase preservation
        Multiplying by z/|z| keeps the argument ∠z unchanged.  Only the
        magnitude is thresholded, so the network retains phase information
        which encodes timing and Doppler shift in RF signals.

    Wirtinger-differentiability
        f(z) is ℝ-differentiable everywhere except at z = 0 (measure zero).
        The Wirtinger derivative ∂f/∂z* is well-defined and PyTorch computes
        it automatically via the real-parameter parameterisation.

    Learnable bias
        The threshold b is a per-channel learnable parameter.  At init b = 0,
        which makes modReLU behave like a pure magnitude thresholding.  It can
        learn a negative value (always pass) or positive value (hard gate).

    Parameters
    ----------
    num_features : int
        Number of complex channels (one bias per channel).
    eps : float
        Small constant added inside sqrt to avoid division by zero at |z| = 0.
    """

    def __init__(self, num_features: int, eps: float = 1e-8) -> None:
        super().__init__()
        self.num_features = num_features
        self.eps = eps
        # Initialise bias to zero — effectively no gating at the start
        self.bias = nn.Parameter(torch.zeros(num_features))

    def forward(
        self, x_r: torch.Tensor, x_i: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Parameters / Returns
        --------------------
        x_r, x_i : Tensor [B, C, L]
        """
        magnitude = torch.sqrt(x_r ** 2 + x_i ** 2 + self.eps)  # [B, C, L]

        # Broadcast bias over (B, L) dimensions: b has shape [C]
        b = self.bias.view(1, -1, 1)                              # [1, C, 1]
        activated = torch.relu(magnitude + b)                     # [B, C, L]

        # Phase-preserving scale factor: f(z)/z = activated / magnitude
        scale = activated / magnitude                             # [B, C, L]
        return scale * x_r, scale * x_i

    def extra_repr(self) -> str:
        return f"num_features={self.num_features}"


# ---------------------------------------------------------------------------
# ComplexDropout
# ---------------------------------------------------------------------------


class ComplexDropout(nn.Module):
    """
    Dropout for complex-valued tensors.

    A *single* binary mask is generated and applied identically to both the
    real and imaginary parts.  This is critical: dropping x_r and x_i
    independently would destroy the phase relationship between them, breaking
    the complex structure and disrupting phase-sensitive features.

    Parameters
    ----------
    p : float
        Probability of zeroing a unit.  Remaining units are scaled by 1/(1−p)
        to preserve expected activation magnitude (inverted dropout).
    """

    def __init__(self, p: float = 0.5) -> None:
        super().__init__()
        if not 0.0 <= p < 1.0:
            raise ValueError(f"Dropout probability must be in [0, 1), got {p}")
        self.p = p

    def forward(
        self, x_r: torch.Tensor, x_i: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        if not self.training or self.p == 0.0:
            return x_r, x_i
        # Shared mask: same shape as x_r, applied to both parts
        mask = (
            torch.bernoulli(torch.full_like(x_r, 1.0 - self.p)) / (1.0 - self.p)
        )
        return x_r * mask, x_i * mask

    def extra_repr(self) -> str:
        return f"p={self.p}"


# ---------------------------------------------------------------------------
# ComplexMaxPool1d
# ---------------------------------------------------------------------------


class ComplexMaxPool1d(nn.Module):
    """
    Magnitude-based max-pooling for complex-valued feature maps.

    For each pooling window the position with the *largest magnitude* |z|
    is selected, and the complex value at that position is passed through.
    This is more principled than pooling real and imaginary parts independently
    (which would select different positions for each and destroy phase coherence).

    Parameters
    ----------
    kernel_size, stride, padding
        Same semantics as ``nn.MaxPool1d``.
    """

    def __init__(
        self,
        kernel_size: int,
        stride: Optional[int] = None,
        padding: int = 0,
    ) -> None:
        super().__init__()
        self.kernel_size = kernel_size
        self.stride = stride if stride is not None else kernel_size
        self.padding = padding

    def forward(
        self, x_r: torch.Tensor, x_i: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        # x_r, x_i: [B, C, L]
        magnitude = torch.sqrt(x_r ** 2 + x_i ** 2 + 1e-8)  # [B, C, L]

        # Find indices of max-magnitude positions in each window
        _, indices = F.max_pool1d(
            magnitude,
            self.kernel_size,
            self.stride,
            self.padding,
            return_indices=True,
        )  # indices: [B, C, L_out]

        B, C, L_out = indices.shape
        idx_flat = indices.reshape(B * C, L_out)

        # Gather real and imaginary values at the selected positions.
        # .contiguous() is required: gather's backward on MPS produces a
        # non-contiguous grad tensor that causes ConvolutionBackward to fail.
        out_r = x_r.reshape(B * C, -1).gather(1, idx_flat).reshape(B, C, L_out).contiguous()
        out_i = x_i.reshape(B * C, -1).gather(1, idx_flat).reshape(B, C, L_out).contiguous()
        return out_r, out_i

    def extra_repr(self) -> str:
        return f"kernel_size={self.kernel_size}, stride={self.stride}"


# ---------------------------------------------------------------------------
# Building block: ComplexConvBlock
# ---------------------------------------------------------------------------


class ComplexConvBlock(nn.Module):
    """ComplexConv1d → ComplexBatchNorm1d → ModReLU → ComplexMaxPool1d."""

    def __init__(
        self,
        in_ch: int,
        out_ch: int,
        kernel_size: int = 3,
        pool_size: int = 2,
        dropout: float = 0.0,
    ) -> None:
        super().__init__()
        self.conv = ComplexConv1d(in_ch, out_ch, kernel_size, padding=kernel_size // 2)
        self.bn = ComplexBatchNorm1d(out_ch)
        self.act = ModReLU(out_ch)
        self.pool = ComplexMaxPool1d(pool_size)
        self.drop = ComplexDropout(dropout) if dropout > 0 else None

    def forward(
        self, x_r: torch.Tensor, x_i: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        x_r, x_i = self.conv(x_r, x_i)
        x_r, x_i = self.bn(x_r, x_i)
        x_r, x_i = self.act(x_r, x_i)
        if self.drop is not None:
            x_r, x_i = self.drop(x_r, x_i)
        x_r, x_i = self.pool(x_r, x_i)
        return x_r, x_i


# ---------------------------------------------------------------------------
# ComplexCNN  (main model)
# ---------------------------------------------------------------------------


class ComplexCNN(nn.Module):
    """
    Complex-valued CNN for RF modulation classification.

    Architecture summary
    --------------------
    Input  [B, 2, 1024]  (channel 0 = I, channel 1 = Q)
      ↓  split to (x_r, x_i) each [B, 1, 1024]

    Block 1: ComplexConv1d(1  → 32,  k=7) + CBN + modReLU + CMaxPool(2) → [B, 32, 512]
    Block 2: ComplexConv1d(32 → 64,  k=7) + CBN + modReLU + CMaxPool(2) → [B, 64, 256]
    Block 3: ComplexConv1d(64 → 128, k=7) + CBN + modReLU + CMaxPool(2) → [B, 128, 128]
    Block 4: ComplexConv1d(128→ 128, k=7) + CBN + modReLU + CMaxPool(2) → [B, 128,  64]

    Magnitude: |z| = √(x_r² + x_i²)         → [B, 128, 64]
    Global Average Pool                        → [B, 128]
    Dropout(0.5)
    FC(128 → num_classes)
    (softmax applied externally in loss / during inference)

    Design rationale
    ----------------
    • Four blocks match the real baseline in depth for a fair comparison.
    • Kernel size 7 captures ~14 samples of temporal context per layer,
      appropriate for symbol-rate features in 1024-sample bursts.
    • The magnitude projection before the classifier discards phase and
      retains only amplitude envelope features, which are sufficient for
      identifying modulation *type* (as opposed to demodulating the signal).
    • The complex layers see ~2× fewer parameters than the real baseline
      would need to represent the same set of linear maps, because complex
      convolution constrains the weight structure.

    Parameters
    ----------
    num_classes : int
        Number of output modulation classes.
    dropout : float
        Dropout probability applied before the output FC layer.
    """

    def __init__(self, num_classes: int = 24, dropout: float = 0.5) -> None:
        super().__init__()
        self.num_classes = num_classes

        # Four complex convolutional blocks
        self.block1 = ComplexConvBlock(1, 32, kernel_size=7, pool_size=2)
        self.block2 = ComplexConvBlock(32, 64, kernel_size=7, pool_size=2)
        self.block3 = ComplexConvBlock(64, 128, kernel_size=7, pool_size=2)
        self.block4 = ComplexConvBlock(128, 128, kernel_size=7, pool_size=2)

        # Real-valued head (after magnitude projection)
        self.dropout = nn.Dropout(p=dropout)
        self.fc = nn.Linear(128, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Parameters
        ----------
        x : Tensor [B, 2, 1024]
            Channel 0 = I,  channel 1 = Q.

        Returns
        -------
        logits : Tensor [B, num_classes]
        """
        # Split real / imaginary (I / Q) channels
        # .contiguous() required: slice produces non-contiguous tensor;
        # MPS conv1d backward calls .view() on grad which fails otherwise.
        x_r = x[:, 0:1, :].contiguous()  # [B, 1, 1024]
        x_i = x[:, 1:2, :].contiguous()  # [B, 1, 1024]

        # Four complex convolutional blocks
        x_r, x_i = self.block1(x_r, x_i)   # → [B, 32,  512]
        x_r, x_i = self.block2(x_r, x_i)   # → [B, 64,  256]
        x_r, x_i = self.block3(x_r, x_i)   # → [B, 128, 128]
        x_r, x_i = self.block4(x_r, x_i)   # → [B, 128,  64]

        # Project to magnitude (discard phase — sufficient for class-level ID)
        magnitude = torch.sqrt(x_r ** 2 + x_i ** 2 + 1e-8)  # [B, 128, 64]

        # Global average pool over time dimension
        features = magnitude.mean(dim=2)   # [B, 128]

        # Classifier
        features = self.dropout(features)
        logits = self.fc(features)         # [B, num_classes]
        return logits

    def count_parameters(self) -> int:
        """Return total number of trainable parameters."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)
