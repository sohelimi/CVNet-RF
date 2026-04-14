"""
Real-valued CNN baseline for RF modulation classification.

Architecture
------------
The baseline treats the I and Q channels as two independent real-valued input
channels — identical to how a conventional image classifier would see a 2-band
spectral image.  This is the standard approach in the literature and serves as
the lower bound that the CVNN should aim to outperform.

Input  [B, 2, 1024]  (channel 0 = I, channel 1 = Q)

Stem   Conv1d(2, 64, k=7, s=2, p=3) + BN + ReLU → [B, 64, 512]

Block 1: ResBlock(64  → 64,  k=3, stride=1)      → [B, 64,  512]
Block 2: ResBlock(64  → 128, k=3, stride=2)       → [B, 128, 256]
Block 3: ResBlock(128 → 256, k=3, stride=2)       → [B, 256, 128]
Block 4: ResBlock(256 → 256, k=3, stride=2)       → [B, 256,  64]

Global Average Pool                                → [B, 256]
FC(256 → 128) + ReLU + Dropout(0.5)
FC(128 → num_classes)

Approximate parameter count: ~490 K

Design notes
------------
• Residual shortcuts allow gradients to flow directly to the stem, mitigating
  vanishing gradients in the 1-D temporal domain.
• Stride-2 convolutions in blocks 2-4 replace MaxPool, giving the network a
  learnable downsampling operator.
• The depth (4 blocks) and approximate parameter budget (~500 K) match the
  ComplexCNN to make the comparison as fair as possible.
"""

from __future__ import annotations

from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------------------
# Building block
# ---------------------------------------------------------------------------


class ResBlock1d(nn.Module):
    """
    1-D residual block with optional strided downsampling.

    Structure:
        Conv(k=3) → BN → ReLU → Conv(k=3) → BN  +  shortcut → ReLU

    When ``in_channels != out_channels`` or ``stride > 1`` the shortcut is a
    1×1 convolution with matching stride; otherwise it is the identity.
    """

    def __init__(
        self,
        in_channels: int,
        out_channels: int,
        kernel_size: int = 3,
        stride: int = 1,
        dropout: float = 0.0,
    ) -> None:
        super().__init__()
        self.conv1 = nn.Conv1d(
            in_channels, out_channels, kernel_size,
            stride=stride, padding=kernel_size // 2, bias=False,
        )
        self.bn1 = nn.BatchNorm1d(out_channels)

        self.conv2 = nn.Conv1d(
            out_channels, out_channels, kernel_size,
            stride=1, padding=kernel_size // 2, bias=False,
        )
        self.bn2 = nn.BatchNorm1d(out_channels)

        # Shortcut connection
        if stride != 1 or in_channels != out_channels:
            self.shortcut: nn.Module = nn.Sequential(
                nn.Conv1d(in_channels, out_channels, 1, stride=stride, bias=False),
                nn.BatchNorm1d(out_channels),
            )
        else:
            self.shortcut = nn.Identity()

        self.drop = nn.Dropout(p=dropout) if dropout > 0 else nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        identity = self.shortcut(x)

        out = F.relu(self.bn1(self.conv1(x)), inplace=True)
        out = self.drop(out)
        out = self.bn2(self.conv2(out))

        return F.relu(out + identity, inplace=True)


# ---------------------------------------------------------------------------
# RealCNN
# ---------------------------------------------------------------------------


class RealCNN(nn.Module):
    """
    Real-valued ResNet-style baseline for RF modulation classification.

    Parameters
    ----------
    num_classes : int
        Number of output modulation classes (default 24).
    dropout : float
        Dropout probability applied in the FC head.
    """

    def __init__(self, num_classes: int = 24, dropout: float = 0.5) -> None:
        super().__init__()
        self.num_classes = num_classes

        # Stem: quick downsampling from 1024 → 512
        self.stem = nn.Sequential(
            nn.Conv1d(2, 64, kernel_size=7, stride=2, padding=3, bias=False),
            nn.BatchNorm1d(64),
            nn.ReLU(inplace=True),
        )

        # Residual blocks
        self.block1 = ResBlock1d(64,  64,  kernel_size=3, stride=1)   # → [B,  64, 512]
        self.block2 = ResBlock1d(64,  128, kernel_size=3, stride=2)   # → [B, 128, 256]
        self.block3 = ResBlock1d(128, 256, kernel_size=3, stride=2)   # → [B, 256, 128]
        self.block4 = ResBlock1d(256, 256, kernel_size=3, stride=2)   # → [B, 256,  64]

        # Classifier head
        self.gap = nn.AdaptiveAvgPool1d(1)          # → [B, 256, 1]
        self.dropout = nn.Dropout(p=dropout)
        self.fc1 = nn.Linear(256, 128)
        self.fc2 = nn.Linear(128, num_classes)

        self._init_weights()

    def _init_weights(self) -> None:
        """Kaiming (He) initialisation for all Conv1d layers."""
        for m in self.modules():
            if isinstance(m, nn.Conv1d):
                nn.init.kaiming_normal_(m.weight, mode="fan_out", nonlinearity="relu")
            elif isinstance(m, nn.BatchNorm1d):
                nn.init.ones_(m.weight)
                nn.init.zeros_(m.bias)
            elif isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
                nn.init.zeros_(m.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Parameters
        ----------
        x : Tensor [B, 2, 1024]

        Returns
        -------
        logits : Tensor [B, num_classes]
        """
        x = self.stem(x)           # [B, 64, 512]
        x = self.block1(x)         # [B,  64, 512]
        x = self.block2(x)         # [B, 128, 256]
        x = self.block3(x)         # [B, 256, 128]
        x = self.block4(x)         # [B, 256,  64]

        x = self.gap(x).squeeze(2) # [B, 256]
        x = self.dropout(x)
        x = F.relu(self.fc1(x), inplace=True)
        logits = self.fc2(x)       # [B, num_classes]
        return logits

    def count_parameters(self) -> int:
        """Return total number of trainable parameters."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)
