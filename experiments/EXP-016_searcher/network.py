#!/usr/bin/env python3
"""EXP-016: the new model. Is the liver cancer back, and where?

    new scan  -> encoder \\
    last scan -> encoder  > compare (every place looks at its neighbourhood in the last scan) + memory map -> decoder -> answers
                (same encoder, same weights)

Encoder: residual 3D CNN, features at 1, 2, 4, 8 and 16 mm. Compare: local attention; a place of the new scan looks at the places
around the same position of the last scan (2 mm level: 1 cell = 2 mm; 4 mm level: 2 cells = 8 mm; 8 mm level: 1 cell = 8 mm),
because a breathing liver is never aligned perfectly. Memory map (2 channels: tumour still visible on the last scan / was here and
is gone) enters at every compare step; without it the channels are zero. Decoder: small CNN back to 2 mm. Answers per 2 mm cell:
centre of a new tumour, centre of a tumour that was already there, its radius, and a rough outline (nothing / new / old).
Practice (no labels): the same encoder with a light decoder rebuilds hidden 8 mm cubes of single scans.
"""
import math

import torch
import torch.nn as nn
import torch.nn.functional as F

WIDTH, BLOCKS = (32, 64, 128, 256, 320), (1, 2, 2, 3, 2)


def norm(c):
    return nn.InstanceNorm3d(c, affine=True)


class Res(nn.Module):
    def __init__(self, a, b, stride=1):
        super().__init__()
        self.c1, self.n1 = nn.Conv3d(a, b, 3, stride, 1, bias=False), norm(b)
        self.c2, self.n2 = nn.Conv3d(b, b, 3, 1, 1, bias=False), norm(b)
        self.skip = nn.Identity() if a == b and stride == 1 else nn.Sequential(
            nn.AvgPool3d(stride) if stride > 1 else nn.Identity(), nn.Conv3d(a, b, 1, bias=False), norm(b))

    def forward(self, x):
        y = F.leaky_relu(self.n1(self.c1(x)), 0.01, inplace=True)
        return F.leaky_relu(self.n2(self.c2(y)) + self.skip(x), 0.01, inplace=True)


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.stem = nn.Sequential(nn.Conv3d(1, WIDTH[0], 3, 1, 1, bias=False), norm(WIDTH[0]), nn.LeakyReLU(0.01, inplace=True))
        self.stages = nn.ModuleList()
        for k, (w, n) in enumerate(zip(WIDTH, BLOCKS)):
            first = Res(WIDTH[max(k - 1, 0)], w, 1 if k == 0 else 2)
            self.stages.append(nn.Sequential(first, *[Res(w, w) for _ in range(n - 1)]))

    def forward(self, x):
        x, out = self.stem(x), []
        for s in self.stages:
            x = s(x)
            out.append(x)
        return out                                                  # 1, 2, 4, 8, 16 mm


class Look(nn.Module):
    """Local attention: what does the last scan show around this place?"""

    def __init__(self, c, reach, d=32):
        super().__init__()
        self.reach, self.d = reach, d
        self.q, self.k, self.v = nn.Conv3d(c, d, 1), nn.Conv3d(c, d, 1), nn.Conv3d(c, c, 1)
        r = range(-reach, reach + 1)
        self.offsets = [(z, y, x) for z in r for y in r for x in r]
        self.bias = nn.Parameter(torch.tensor([-0.5 * math.sqrt(z * z + y * y + x * x) for z, y, x in self.offsets]))

    def forward(self, new, last):
        r, (Z, Y, X) = self.reach, new.shape[2:]
        q, k, v = self.q(new), F.pad(self.k(last), (r,) * 6), F.pad(self.v(last), (r,) * 6)
        cut = lambda t, o: t[:, :, r + o[0]:r + o[0] + Z, r + o[1]:r + o[1] + Y, r + o[2]:r + o[2] + X]  # noqa: E731
        w = torch.stack([(q * cut(k, o)).sum(1) / math.sqrt(self.d) + b for o, b in zip(self.offsets, self.bias)], 1).softmax(1)
        out = 0
        for i, o in enumerate(self.offsets):
            out = out + w[:, i:i + 1] * cut(v, o)
        return out


class Compare(nn.Module):
    def __init__(self, c, reach):
        super().__init__()
        self.look = Look(c, reach) if reach else None
        self.mix = nn.Sequential(nn.Conv3d(3 * c + 2, c, 1, bias=False), norm(c), nn.LeakyReLU(0.01, inplace=True), Res(c, c))

    def forward(self, new, last, memory):
        seen = self.look(new, last) if self.look is not None else last
        return self.mix(torch.cat([new, seen, new - seen, F.adaptive_max_pool3d(memory, new.shape[2:])], 1))


class Up(nn.Module):
    def __init__(self, a, b):
        super().__init__()
        self.up, self.mix = nn.ConvTranspose3d(a, b, 2, 2), Res(2 * b, b)

    def forward(self, x, skip):
        return self.mix(torch.cat([self.up(x), skip], 1))


class Model(nn.Module):
    def __init__(self, look=True):
        """look=False (ablation): the last scan is compared at exactly the same place only, not in the neighbourhood"""
        super().__init__()
        self.encoder = Encoder()
        self.compare = nn.ModuleList([Compare(w, r if look else 0) for w, r in zip(WIDTH[1:], (1, 2, 1, 0))])
        self.ups = nn.ModuleList([Up(WIDTH[4], WIDTH[3]), Up(WIDTH[3], WIDTH[2]), Up(WIDTH[2], WIDTH[1])])
        self.points = nn.Sequential(Res(WIDTH[1], WIDTH[1]), nn.Conv3d(WIDTH[1], 3, 1))      # new, already there, log radius (mm)
        self.outline = nn.Conv3d(WIDTH[1], 3, 1)                                              # nothing, new, already there
        nn.init.constant_(self.points[1].bias, -4.6)
        with torch.no_grad():
            self.points[1].bias[2] = math.log(5.0)

    def forward(self, new, last, memory):
        """new, last (B, 1, Z, Y, X), memory (B, 2, Z, Y, X), sides divisible by 16 -> points, outline at half resolution"""
        a, b = self.encoder(new), self.encoder(last)
        c = [m(x, y, memory) for m, x, y in zip(self.compare, a[1:], b[1:])]
        x = c[3]
        for up, s in zip(self.ups, (c[2], c[1], c[0])):
            x = up(x, s)
        return self.points(x), self.outline(x)


class Practice(nn.Module):
    """The encoder with a light decoder that is thrown away afterwards."""

    def __init__(self):
        super().__init__()
        self.encoder = Encoder()
        self.ups = nn.ModuleList([Up(WIDTH[4], WIDTH[3]), Up(WIDTH[3], WIDTH[2]), Up(WIDTH[2], WIDTH[1])])
        self.out = nn.Conv3d(WIDTH[1], 1, 1)

    def forward(self, x):
        f = self.encoder(x)
        y = f[4]
        for up, s in zip(self.ups, (f[3], f[2], f[1])):
            y = up(y, s)
        return self.out(y)
