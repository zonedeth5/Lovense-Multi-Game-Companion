"""Project-authored PyTorch neural architectures for Overwatch 2 HUD telemetry.

1. Ow2FastKillfeedDetector (Stage 1):
   Lightweight depthwise-separable FPN anchor-free detector (input 3x192x320,
   output 5x24x40 heatmap + box offsets/sizes). Designed for <15 ms CPU inference
   and <1 MB ONNX size.

2. Ow2RowSemanticsNet (Stage 2):
   CoordConv spatial CNN (input 3x48x224) with 4-bin horizontal spatial pooling
   (preserving left-attacker, center-icon, right-victim order) predicting:
     - 5 semantic classes: not_kill_row, ally_elimination, ultimate_or_crit_elim,
       enemy_kill, environmental_or_self_fall
     - 1 auxiliary binary head: self_highlight_logit
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

DET_IN_H = 192
DET_IN_W = 320
DET_STRIDE = 8
DET_GRID_H = DET_IN_H // DET_STRIDE  # 24
DET_GRID_W = DET_IN_W // DET_STRIDE  # 40

SEM_IN_H = 48
SEM_IN_W = 224
NUM_SEMANTIC_CLASSES = 5


class ConvBnSilu(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, k: int = 3, stride: int = 1, groups: int = 1):
        super().__init__()
        self.conv = nn.Conv2d(in_ch, out_ch, k, stride=stride, padding=k // 2, groups=groups, bias=False)
        self.bn = nn.BatchNorm2d(out_ch)
        self.act = nn.SiLU(inplace=True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.act(self.bn(self.conv(x)))


class DepthwiseSepRes(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, stride: int = 1):
        super().__init__()
        self.dw = ConvBnSilu(in_ch, in_ch, k=3, stride=stride, groups=in_ch)
        self.pw = ConvBnSilu(in_ch, out_ch, k=1, stride=1)
        self.use_res = stride == 1 and in_ch == out_ch

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.pw(self.dw(x))
        return x + out if self.use_res else out


class Ow2FastKillfeedDetector(nn.Module):
    """Anchor-free CenterNet-style killfeed row detector (192x320 -> 5x24x40)."""

    def __init__(self) -> None:
        super().__init__()
        self.stem = ConvBnSilu(3, 24, k=3, stride=2)  # 96x160
        self.stage2 = nn.Sequential(
            DepthwiseSepRes(24, 40, stride=2),      # 48x80
            DepthwiseSepRes(40, 40, stride=1),
        )
        self.stage3 = nn.Sequential(
            DepthwiseSepRes(40, 64, stride=2),      # 24x40
            DepthwiseSepRes(64, 64, stride=1),
            DepthwiseSepRes(64, 64, stride=1),
        )
        self.stage4 = nn.Sequential(
            DepthwiseSepRes(64, 96, stride=2),      # 12x20
            DepthwiseSepRes(96, 96, stride=1),
        )
        self.lat4 = nn.Conv2d(96, 64, kernel_size=1, bias=False)
        self.lat3 = nn.Conv2d(64, 64, kernel_size=1, bias=False)
        self.fpn_smooth = DepthwiseSepRes(64, 64, stride=1)
        self.head = nn.Sequential(
            ConvBnSilu(64, 32, k=3, stride=1),
            nn.Conv2d(32, 5, kernel_size=1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.stem(x)
        x = self.stage2(x)
        p3 = self.stage3(x)
        p4 = self.stage4(p3)
        p4_up = F.interpolate(self.lat4(p4), size=(DET_GRID_H, DET_GRID_W), mode="bilinear", align_corners=False)
        fused = self.fpn_smooth(self.lat3(p3) + p4_up)
        return self.head(fused)


class Ow2RowSemanticsNet(nn.Module):
    """CoordConv spatial classifier for individual killfeed rows (3x48x224 -> 5 logits + self logit)."""

    def __init__(self, num_classes: int = NUM_SEMANTIC_CLASSES) -> None:
        super().__init__()
        xx = torch.linspace(-1.0, 1.0, SEM_IN_W).view(1, 1, 1, SEM_IN_W).expand(1, 1, SEM_IN_H, SEM_IN_W).clone()
        yy = torch.linspace(-1.0, 1.0, SEM_IN_H).view(1, 1, SEM_IN_H, 1).expand(1, 1, SEM_IN_H, SEM_IN_W).clone()
        self.register_buffer("coord_x", xx)
        self.register_buffer("coord_y", yy)

        self.features = nn.Sequential(
            ConvBnSilu(5, 24, k=3, stride=2),   # 24x112
            ConvBnSilu(24, 48, k=3, stride=2),  # 12x56
            ConvBnSilu(48, 64, k=3, stride=2),  # 6x28
            ConvBnSilu(64, 96, k=3, stride=2),  # 3x14
        )
        # Preserve 4 horizontal spatial regions: (B, 96, 3, 14) -> (B, 96, 1, 4) using fixed AvgPool2d for clean ONNX export
        self.pool = nn.AvgPool2d(kernel_size=(3, 5), stride=(1, 3))
        self.fc = nn.Sequential(
            nn.Dropout(0.15),
            nn.Linear(96 * 4, 64),
            nn.SiLU(inplace=True),
        )
        self.semantic_head = nn.Linear(64, num_classes)
        self.self_head = nn.Linear(64, 1)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        b = x.shape[0]
        coords_x = self.coord_x.expand(b, -1, -1, -1)
        coords_y = self.coord_y.expand(b, -1, -1, -1)
        feat = self.features(torch.cat([x, coords_x, coords_y], dim=1))
        pooled = self.pool(feat).flatten(1)
        hidden = self.fc(pooled)
        return self.semantic_head(hidden), self.self_head(hidden)
