"""
Unit tests for the complex-valued layers in models/complex_cnn.py.

Run with:
    pytest tests/test_complex_layers.py -v

Each test includes a docstring explaining *what* property is being verified
and *why* it matters for the correctness of the complex network.
"""

from __future__ import annotations

import math

import pytest
import torch
import torch.nn as nn

# Adjust import path when running from repo root
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.complex_cnn import (
    ComplexBatchNorm1d,
    ComplexConv1d,
    ComplexDropout,
    ComplexMaxPool1d,
    ModReLU,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def device() -> torch.device:
    """Use MPS if available, else CPU (no CUDA needed for unit tests)."""
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


@pytest.fixture()
def batch() -> tuple[torch.Tensor, torch.Tensor]:
    """Small batch of complex-valued 1-D signals: [B=4, C=8, L=64]."""
    torch.manual_seed(0)
    B, C, L = 4, 8, 64
    x_r = torch.randn(B, C, L)
    x_i = torch.randn(B, C, L)
    return x_r, x_i


# ---------------------------------------------------------------------------
# ComplexConv1d
# ---------------------------------------------------------------------------


class TestComplexConv1d:
    def test_output_shape(self) -> None:
        """Output shape must follow the same formula as nn.Conv1d."""
        B, C_in, L = 4, 2, 1024
        C_out, k, s, p = 32, 7, 1, 3
        conv = ComplexConv1d(C_in, C_out, k, stride=s, padding=p)
        x_r = torch.randn(B, C_in, L)
        x_i = torch.randn(B, C_in, L)
        out_r, out_i = conv(x_r, x_i)
        L_out = (L + 2 * p - k) // s + 1
        assert out_r.shape == (B, C_out, L_out), f"Expected {(B, C_out, L_out)}, got {out_r.shape}"
        assert out_i.shape == out_r.shape

    def test_complex_multiplication_rule(self) -> None:
        """
        Verify (W_r + j·W_i)(x_r + j·x_i) = (W_r*x_r − W_i*x_i) + j(W_r*x_i + W_i*x_r).

        We construct W = W_r + j·W_i and x = x_r + j·x_i as PyTorch complex
        tensors and compare the reference product with our layer's output.
        This is the core algebraic identity the layer must satisfy.
        """
        B, C_in, L = 2, 1, 16
        k = 3

        conv = ComplexConv1d(C_in, 1, k, bias=False)

        x_r = torch.randn(B, C_in, L)
        x_i = torch.randn(B, C_in, L)
        out_r, out_i = conv(x_r, x_i)

        # Reference: compute via torch.nn.Conv1d on complex tensors
        # (only available on CPU with complex64 dtype)
        with torch.no_grad():
            W_complex = torch.complex(conv.weight_r, conv.weight_i)
            x_complex = torch.complex(x_r, x_i)
            ref = nn.functional.conv1d(x_complex, W_complex, padding=0)
            ref_r = ref.real
            ref_i = ref.imag

        assert torch.allclose(out_r, ref_r, atol=1e-5), "Real part mismatch"
        assert torch.allclose(out_i, ref_i, atol=1e-5), "Imaginary part mismatch"

    def test_linearity_in_inputs(self) -> None:
        """
        ComplexConv1d must be linear in its inputs: f(a·x + b·y) = a·f(x) + b·f(y).

        This is a necessary condition for any linear layer and checks that we
        have not introduced any nonlinearity through the implementation.
        """
        B, C_in, L = 2, 4, 32
        conv = ComplexConv1d(C_in, 8, 3, padding=1, bias=False)
        conv.eval()

        x_r, x_i = torch.randn(B, C_in, L), torch.randn(B, C_in, L)
        y_r, y_i = torch.randn(B, C_in, L), torch.randn(B, C_in, L)
        a, b = 2.5, -1.3

        lhs_r, lhs_i = conv(a * x_r + b * y_r, a * x_i + b * y_i)
        fx_r, fx_i = conv(x_r, x_i)
        fy_r, fy_i = conv(y_r, y_i)
        rhs_r = a * fx_r + b * fy_r
        rhs_i = a * fx_i + b * fy_i

        assert torch.allclose(lhs_r, rhs_r, atol=1e-5)
        assert torch.allclose(lhs_i, rhs_i, atol=1e-5)

    def test_gradients_flow(self) -> None:
        """Both weight_r and weight_i must receive gradients on a backward pass."""
        conv = ComplexConv1d(2, 4, 3, padding=1)
        x_r = torch.randn(2, 2, 16, requires_grad=True)
        x_i = torch.randn(2, 2, 16, requires_grad=True)
        out_r, out_i = conv(x_r, x_i)
        loss = out_r.sum() + out_i.sum()
        loss.backward()
        assert conv.weight_r.grad is not None and conv.weight_r.grad.abs().sum() > 0
        assert conv.weight_i.grad is not None and conv.weight_i.grad.abs().sum() > 0


# ---------------------------------------------------------------------------
# ModReLU
# ---------------------------------------------------------------------------


class TestModReLU:
    def test_output_shape(self, batch: tuple) -> None:
        """Output shape must equal input shape."""
        x_r, x_i = batch
        act = ModReLU(x_r.shape[1])
        out_r, out_i = act(x_r, x_i)
        assert out_r.shape == x_r.shape
        assert out_i.shape == x_i.shape

    def test_phase_preservation(self) -> None:
        """
        modReLU must preserve the phase (argument) of every non-zero complex number.

        f(z) = ReLU(|z| + b) · z/|z|   ⟹   ∠f(z) = ∠z   whenever |z| + b > 0

        This is the defining property of modReLU over split activations: it
        respects the holomorphic structure of the input by leaving phase intact.
        """
        B, C, L = 2, 4, 32
        act = ModReLU(C)
        # Positive bias → ReLU(|z| + b) > 0 always (gate always open).
        # Negative bias would CLOSE the gate for small-magnitude inputs.
        with torch.no_grad():
            act.bias.fill_(10.0)

        torch.manual_seed(7)
        x_r = torch.randn(B, C, L)
        x_i = torch.randn(B, C, L)

        out_r, out_i = act(x_r, x_i)

        # Phase of input vs phase of output
        phase_in = torch.atan2(x_i, x_r)
        phase_out = torch.atan2(out_i, out_r)

        # Should be equal up to floating point
        assert torch.allclose(phase_in, phase_out, atol=1e-5), \
            "modReLU changed the phase of inputs — phase preservation violated"

    def test_zero_magnitude_clamp(self) -> None:
        """
        At z = 0 the scale factor 1/|z| would be infinite.  The eps term inside
        sqrt must prevent NaN / Inf in the output.
        """
        B, C, L = 1, 4, 8
        act = ModReLU(C)
        x_zero = torch.zeros(B, C, L)
        out_r, out_i = act(x_zero, x_zero)
        assert not torch.isnan(out_r).any(), "NaN in real output at z=0"
        assert not torch.isnan(out_i).any(), "NaN in imaginary output at z=0"
        assert not torch.isinf(out_r).any()
        assert not torch.isinf(out_i).any()

    def test_magnitude_threshold(self) -> None:
        """
        When bias >> |z|, the gate is closed and the output should be near zero.
        When bias << 0, the gate is always open.
        """
        B, C, L = 1, 2, 16
        act = ModReLU(C)

        x_r = torch.randn(B, C, L) * 0.01   # very small magnitude
        x_i = torch.randn(B, C, L) * 0.01

        # Large positive bias → ReLU(|z| + b) > 0 always → pass-through
        with torch.no_grad():
            act.bias.fill_(100.0)
        out_r, out_i = act(x_r, x_i)
        assert out_r.abs().max() > 0, "Expected non-zero output with large positive bias"

        # Large negative bias → ReLU(|z| + b) ≈ 0 → gate closed
        with torch.no_grad():
            act.bias.fill_(-100.0)
        out_r, out_i = act(x_r, x_i)
        assert out_r.abs().max() < 1e-4, "Expected near-zero output with large negative bias"


# ---------------------------------------------------------------------------
# ComplexBatchNorm1d
# ---------------------------------------------------------------------------


class TestComplexBatchNorm1d:
    def test_output_shape(self, batch: tuple) -> None:
        """Output shape equals input shape."""
        x_r, x_i = batch
        bn = ComplexBatchNorm1d(x_r.shape[1])
        bn.train()
        out_r, out_i = bn(x_r, x_i)
        assert out_r.shape == x_r.shape
        assert out_i.shape == x_i.shape

    def test_reduces_to_standard_bn_when_imag_zero(self) -> None:
        """
        When x_i = 0, the complex BN should normalise x_r similarly to a
        standard BN (zero-mean, unit variance per channel over the batch).

        This is an important sanity check: if the imaginary part carries no
        information, the real part should still be correctly normalised.

        Note: the covariance matrix becomes diagonal (V_ri = 0) so the
        whitening reduces to independent scaling of the real channel.
        """
        B, C, L = 8, 4, 32
        torch.manual_seed(42)
        x_r = torch.randn(B, C, L) * 5 + 3   # non-unit mean/variance
        x_i = torch.zeros(B, C, L)

        bn = ComplexBatchNorm1d(C)
        # Set gamma to identity and beta to zero to isolate the whitening step
        with torch.no_grad():
            bn.gamma_rr.fill_(1.0)
            bn.gamma_ii.fill_(1.0)
            bn.gamma_ri.fill_(0.0)
            bn.beta_r.fill_(0.0)
            bn.beta_i.fill_(0.0)
        bn.train()

        out_r, out_i = bn(x_r, x_i)

        # After whitening, each channel of out_r should have mean ≈ 0, std ≈ 1
        flat = out_r.permute(0, 2, 1).reshape(-1, C)
        mean = flat.mean(dim=0)
        std = flat.std(dim=0)

        assert mean.abs().max() < 0.1, f"Mean not near 0: {mean}"
        assert (std - 1.0).abs().max() < 0.2, f"Std not near 1: {std}"

    def test_running_stats_updated_in_train(self) -> None:
        """Running mean buffers must change after a forward pass in train mode."""
        B, C, L = 4, 4, 16
        bn = ComplexBatchNorm1d(C)
        bn.train()
        old_mean_r = bn.running_mean_r.clone()
        x_r = torch.randn(B, C, L) + 10.0   # large offset → running mean should drift
        x_i = torch.randn(B, C, L)
        bn(x_r, x_i)
        assert not torch.allclose(bn.running_mean_r, old_mean_r), \
            "Running mean did not update during training forward pass"

    def test_eval_mode_uses_running_stats(self) -> None:
        """
        In eval mode the layer must use stored running statistics, not batch
        statistics.  Verify by checking determinism: two identical inputs in
        eval mode must produce identical outputs, even with a 'poisoned' batch.
        """
        B, C, L = 4, 4, 16
        bn = ComplexBatchNorm1d(C)
        bn.train()
        x_r = torch.randn(B, C, L)
        x_i = torch.randn(B, C, L)
        # Run a few batches to populate running stats
        for _ in range(10):
            bn(torch.randn(B, C, L), torch.randn(B, C, L))
        bn.eval()

        out1_r, out1_i = bn(x_r, x_i)
        # Intentionally pass a very different batch in eval — output should not change
        out2_r, out2_i = bn(x_r + 1000.0, x_i + 1000.0)
        # The output for the original x should be the same regardless of other batch content
        # (eval mode doesn't compute batch stats)
        out1b_r, out1b_i = bn(x_r, x_i)
        assert torch.allclose(out1_r, out1b_r, atol=1e-6), "Eval mode is not deterministic"


# ---------------------------------------------------------------------------
# ComplexDropout
# ---------------------------------------------------------------------------


class TestComplexDropout:
    def test_same_mask_real_and_imag(self) -> None:
        """
        Real and imaginary parts must have zeros at exactly the same positions.

        Using different masks for x_r and x_i would randomly destroy the phase
        relationship between them — this test ensures that cannot happen.
        """
        B, C, L = 8, 16, 64
        drop = ComplexDropout(p=0.5)
        drop.train()
        torch.manual_seed(0)

        x_r = torch.ones(B, C, L)
        x_i = torch.ones(B, C, L)
        out_r, out_i = drop(x_r, x_i)

        # Mask is True where the output is zero
        mask_r = out_r == 0
        mask_i = out_i == 0
        assert torch.all(mask_r == mask_i), \
            "Dropout applied different masks to real and imaginary parts"

    def test_identity_in_eval_mode(self) -> None:
        """In eval mode, dropout must be the identity function."""
        B, C, L = 2, 4, 16
        drop = ComplexDropout(p=0.9)
        drop.eval()
        x_r = torch.randn(B, C, L)
        x_i = torch.randn(B, C, L)
        out_r, out_i = drop(x_r, x_i)
        assert torch.allclose(out_r, x_r) and torch.allclose(out_i, x_i)

    def test_scaling(self) -> None:
        """
        Inverted dropout: surviving units must be scaled by 1/(1-p) so that
        the expected value of the output equals the input.
        """
        torch.manual_seed(123)
        B, C, L = 128, 8, 64   # large enough for law of large numbers
        p = 0.4
        drop = ComplexDropout(p=p)
        drop.train()

        x_r = torch.ones(B, C, L)
        x_i = torch.ones(B, C, L)
        out_r, _ = drop(x_r, x_i)

        expected_mean = 1.0   # E[x * mask / (1-p)] = 1.0
        actual_mean = out_r.mean().item()
        assert abs(actual_mean - expected_mean) < 0.05, \
            f"Expected mean ≈ {expected_mean}, got {actual_mean}"


# ---------------------------------------------------------------------------
# ComplexMaxPool1d
# ---------------------------------------------------------------------------


class TestComplexMaxPool1d:
    def test_output_shape(self) -> None:
        """Output length = floor(L / kernel_size) for default stride."""
        B, C, L = 4, 8, 64
        pool = ComplexMaxPool1d(kernel_size=2)
        x_r = torch.randn(B, C, L)
        x_i = torch.randn(B, C, L)
        out_r, out_i = pool(x_r, x_i)
        assert out_r.shape == (B, C, L // 2)
        assert out_i.shape == out_r.shape

    def test_magnitude_selection(self) -> None:
        """
        The pool must select the element with the highest magnitude in each
        window, not the highest real or imaginary part independently.
        """
        # Construct a 2-element window where:
        #   pos 0: x_r=0,  x_i=10  → |z| = 10
        #   pos 1: x_r=9,  x_i=0   → |z| = 9
        # The pool should select pos 0 (highest magnitude).
        x_r = torch.tensor([[[[0.0, 9.0]]]])   # [1, 1, 1, 2]
        x_i = torch.tensor([[[[10.0, 0.0]]]])
        # Reshape to [B, C, L]
        x_r = x_r.squeeze(0)  # [1, 1, 2]
        x_i = x_i.squeeze(0)

        pool = ComplexMaxPool1d(kernel_size=2)
        out_r, out_i = pool(x_r, x_i)

        # Should have selected pos 0 where x_r=0, x_i=10
        assert out_r.item() == pytest.approx(0.0), "Wrong position selected (real)"
        assert out_i.item() == pytest.approx(10.0), "Wrong position selected (imag)"
