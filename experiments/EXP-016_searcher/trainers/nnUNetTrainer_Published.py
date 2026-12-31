"""EXP-016, step 4: the published methods as nnU-Net trainers, so that every method learns from the same pairs, with the same data variation,
loss, schedule (1,000 epochs) and patch as our nnU-Net on both scans; only the network differs. Found by nnU-Net through the environment
variable nnUNet_extTrainer (folder of this file); nothing in the installed environment is changed.

  nnUNetTrainer_DiffWeighting  Dataset521 (new scan, last scan). Rokuss, Kirchhoff et al., MICCAI 2024 (arXiv 2409.13416): one encoder for
        both scans; at every level x_new * InstanceNorm(x_new - x_last) + x_new goes to the decoder. Same formula and wiring as the
        authors' code (github.com/MIC-DKFZ/Longitudinal-Difference-Weighting, v0.2.1, Apache-2.0); backbone = our ResEnc M.
  nnUNetTrainer_SimUNet        Dataset521. Szeskin et al., Medical Image Analysis 2023 (SimU-Net): 3D R2U-Net (recurrent residual
        convolution units, two recurrences) on the two aligned scans as channels. No public code. The full paper was NOT open to us: rebuilt
        from its abstract, the authors' open follow-up paper (PMC10876809: a 3D U-Net whose first layer takes both scans) and the public
        R2U-Net code (Alom et al. 2018); widths, depth and training are nnU-Net's, not theirs. Instance instead of batch normalisation
        (batches of 2). Theirs outlines all lesions on both scans and then matches them; ours learns "new" and "already there" directly.
  nnUNetTrainer_LiFENet        Dataset522 (new scan, last scan, outlines of the last scan; the fourth channel, our "gone" places, is NOT given to
        it: the method knows one earlier scan). Yassine et al., PMLR 301, 2026: separate encoders (3 levels from 8 filters),
        outline of the last scan weighted by 0.3, self-attention over both deepest maps, joint encoder (128, 256), decoder with all skips; in
        training the features of the last scan are switched off for half of the samples. The authors' repository holds no code: rebuilt
        from the paper's section 2 and appendix B. Left out: the liver mask channels (our scans are already cut around the liver). Different:
        real instead of synthetic tumours; nnU-Net's loss and optimiser (theirs: focal + 0.5 Dice, Adam); the outlines of the last scan are
        drawn by people (theirs at test time: found by an AI, which is harder).
  nnUNetTrainer_Finder         Dataset521, new scan only; "new" and "already there" are one class: finds every tumour on one scan. The tumour
        finder in front of Auto-MBT (Karunanayake et al., Eur Radiol Exp 2026), which itself only matches finished outlines.
"""
from typing import List, Tuple, Union

import torch
import torch.nn as nn
from nnunetv2.training.nnUNetTrainer.nnUNetTrainer import nnUNetTrainer


def norm(c):
    return nn.InstanceNorm3d(c, affine=True, eps=1e-5)


def two(a, b, stride=1):
    return nn.Sequential(nn.Conv3d(a, b, 3, stride, 1, bias=False), norm(b), nn.LeakyReLU(0.01, inplace=True),
                         nn.Conv3d(b, b, 3, 1, 1, bias=False), norm(b), nn.LeakyReLU(0.01, inplace=True))


class Decoder(nn.Module):
    """U-Net decoder with nnU-Net's deep supervision: outputs from full resolution downwards, without the deepest level."""

    def __init__(self, widths, classes, deep_supervision, block):
        super().__init__()
        self.deep_supervision = deep_supervision
        pairs = list(zip(widths[::-1][:-1], widths[::-1][1:]))
        self.up = nn.ModuleList([nn.ConvTranspose3d(a, b, 2, 2) for a, b in pairs])
        self.mix = nn.ModuleList([block(2 * b, b) for _, b in pairs])
        self.seg = nn.ModuleList([nn.Conv3d(b, classes, 1) for _, b in pairs])

    def forward(self, skips):
        x, out = skips[-1], []
        for up, mix, seg, s in zip(self.up, self.mix, self.seg, skips[::-1][1:]):
            x = mix(torch.cat([up(x), s], 1))
            out.append(seg(x))
        return out[::-1] if self.deep_supervision else out[-1]


# ---------------------------------------------------------------- Difference Weighting
class DiffWeighting(nn.Module):
    def __init__(self, backbone, widths):
        super().__init__()
        self.backbone = backbone
        self.norms = nn.ModuleList([norm(w) for w in widths])

    @property
    def decoder(self):                                               # nnU-Net switches deep supervision through net.decoder
        return self.backbone.decoder

    def forward(self, x):
        new, last = self.backbone.encoder(x[:, :1]), self.backbone.encoder(x[:, 1:2])
        return self.backbone.decoder([a * n(a - b) + a for a, b, n in zip(new, last, self.norms)])


class nnUNetTrainer_DiffWeighting(nnUNetTrainer):
    @staticmethod
    def build_network_architecture(plans_manager, configuration_manager, num_input_channels, num_output_channels, enable_deep_supervision=True):
        net = nnUNetTrainer.build_network_architecture(plans_manager, configuration_manager, 1, num_output_channels, enable_deep_supervision)
        return DiffWeighting(net, configuration_manager.network_arch_init_kwargs["features_per_stage"])


# ---------------------------------------------------------------- SimU-Net
class Recurrent(nn.Module):
    """One convolution applied t + 1 times to its own output plus the input (R2U-Net)."""

    def __init__(self, c, t=2):
        super().__init__()
        self.t, self.f = t, nn.Sequential(nn.Conv3d(c, c, 3, 1, 1, bias=False), norm(c), nn.LeakyReLU(0.01))

    def forward(self, x):
        y = self.f(x)
        for _ in range(self.t):
            y = self.f(x + y)
        return y


class R2(nn.Module):
    def __init__(self, a, b, stride=1):
        super().__init__()
        self.inp = nn.Sequential(nn.MaxPool3d(2) if stride == 2 else nn.Identity(), nn.Conv3d(a, b, 1))
        self.body = nn.Sequential(Recurrent(b), Recurrent(b))

    def forward(self, x):
        x = self.inp(x)
        return x + self.body(x)


class SimUNet(nn.Module):
    def __init__(self, channels, classes, deep_supervision, widths=(32, 64, 128, 256, 320, 320)):
        super().__init__()
        self.stages = nn.ModuleList([R2(a, b, 1 if i == 0 else 2) for i, (a, b) in enumerate(zip((channels,) + widths[:-1], widths))])
        self.decoder = Decoder(widths, classes, deep_supervision, R2)

    def forward(self, x):
        skips = []
        for s in self.stages:
            x = s(x)
            skips.append(x)
        return self.decoder(skips)


class nnUNetTrainer_SimUNet(nnUNetTrainer):
    @staticmethod
    def build_network_architecture(plans_manager, configuration_manager, num_input_channels, num_output_channels, enable_deep_supervision=True):
        return SimUNet(2, num_output_channels, enable_deep_supervision)


# ---------------------------------------------------------------- LiFE-Net
class LiFENet(nn.Module):
    SOFT, SWITCH_OFF = 0.3, 0.5

    def __init__(self, classes, deep_supervision):
        super().__init__()
        w = (8, 16, 32)
        self.stem_new, self.stem_last = two(1, w[0]), two(2, w[0])
        self.new = nn.ModuleList([two(a, b, 2) for a, b in ((w[0], w[0]), (w[0], w[1]), (w[1], w[2]))])
        self.last = nn.ModuleList([two(a, b, 2) for a, b in ((w[0], w[0]), (w[0], w[1]), (w[1], w[2]))])
        self.look = nn.MultiheadAttention(2 * w[2], 4, batch_first=True)
        self.norm = nn.LayerNorm(2 * w[2])
        self.joint = nn.ModuleList([two(2 * w[2], 128, 2), two(128, 256, 2)])
        self.decoder = Decoder((2 * w[0], 2 * w[0], 2 * w[1], 2 * w[2], 128, 256), classes, deep_supervision, two)

    def forward(self, x):
        a, b = self.stem_new(x[:, :1]), self.stem_last(torch.cat([x[:, 1:2], self.SOFT * x[:, 2:3]], 1))
        new, last = [a], [b]
        for f, g in zip(self.new, self.last):
            new.append(f(new[-1])), last.append(g(last[-1]))
        if self.training:                                            # stochastic masking of the earlier scan
            on = (torch.rand(len(x), 1, 1, 1, 1, device=x.device) >= self.SWITCH_OFF).to(a.dtype)
            last = [t * on for t in last]
        skips = [torch.cat([p, q], 1) for p, q in zip(new, last)]
        d = skips[-1]
        t = d.flatten(2).transpose(1, 2)
        n = self.norm(t)
        d = (t + self.look(n, n, n, need_weights=False)[0]).transpose(1, 2).reshape(d.shape)
        skips[-1] = d
        for j in self.joint:
            d = j(d)
            skips.append(d)
        return self.decoder(skips)


class nnUNetTrainer_LiFENet(nnUNetTrainer):
    @staticmethod
    def build_network_architecture(plans_manager, configuration_manager, num_input_channels, num_output_channels, enable_deep_supervision=True):
        return LiFENet(num_output_channels, enable_deep_supervision)


# ---------------------------------------------------------------- tumour finder for Auto-MBT
class OneScan(nn.Module):
    def __init__(self, backbone):
        super().__init__()
        self.backbone = backbone

    @property
    def decoder(self):
        return self.backbone.decoder

    def forward(self, x):
        return self.backbone(x[:, :1])


class nnUNetTrainer_Finder(nnUNetTrainer):
    @staticmethod
    def build_network_architecture(plans_manager, configuration_manager, num_input_channels, num_output_channels, enable_deep_supervision=True):
        return OneScan(nnUNetTrainer.build_network_architecture(plans_manager, configuration_manager, 1, num_output_channels, enable_deep_supervision))

    @staticmethod
    def one_class(batch: dict) -> dict:
        """Already-there tumours (2) become the same class as new ones (1); unsure (3 = ignore) stays."""
        t: Union[torch.Tensor, List[torch.Tensor], Tuple[torch.Tensor, ...]] = batch["target"]
        merge = lambda y: torch.where(y == 2, torch.ones_like(y), y)  # noqa: E731
        batch["target"] = [merge(y) for y in t] if isinstance(t, (list, tuple)) else merge(t)
        return batch

    def train_step(self, batch: dict) -> dict:
        return super().train_step(self.one_class(batch))

    def validation_step(self, batch: dict) -> dict:
        return super().validation_step(self.one_class(batch))
