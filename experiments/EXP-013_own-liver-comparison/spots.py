#!/usr/bin/env python3
"""EXP-013, the finder: dark spots in the liver, without any training and without any tumour mask.

What: (1) search area = the automatic (TotalSegmentator) liver, closed over small gaps, without fat / air at its edge;
(2) multi-scale Laplacian of Gaussian (dark blobs of about 5-25 mm) on the scan, everything outside the area set to the
liver's median so that the liver's border makes no blob, bright vessels flattened; (3) local maxima, strongest first;
(4) "healthy" reference places of the same liver: random places far inside the area with ordinary brightness (within one
noise SD of the liver's median) and no strong blob near them. They are chosen from the scan and the automatic liver only,
never from the tumour masks, in training as in testing (a mask would leak the answer).
Why: nnU-Net never marks 21-25 % of the small tumours although most can be told from the liver around them; a finder that
is not trained cannot share its blind spots. It proposes far too many spots on purpose; judge.py compares and ranks them.
"""
import numpy as np
from scipy import ndimage as nd

SIGMAS = (2.0, 3.0, 4.5, 6.5)          # blob radius = sqrt(3) x sigma = 3.5, 5.2, 7.8, 11.3 mm
GROW = 1.25                            # a spot is drawn as a ball of 1.25 x its blob radius: 96 % of the reached small
#                                        tumours then meet the hit rule IoU >= 0.1 (1.0: 91 %; 48 development cases)
KEEP, EDGE_MM, N_REF = 400, 3.0, 32   # chosen on 32 training pairs of EXP-011b (25 Dec 2026), then fixed for papers A and B


def area_of(img, liver):
    """Search area on the given (cropped) arrays, the liver's median and noise, and the smoothed scan."""
    a = nd.binary_closing(np.pad(liver, 8), iterations=6)[8:-8, 8:-8, 8:-8] | liver
    med = float(np.median(img[liver]))
    noise = max(3.0, 1.4826 * float(np.median(np.abs(img[liver] - med))))
    smooth = nd.gaussian_filter(img, 1.5)
    return a & (smooth > med - 75), med, noise, smooth


def find(img, liver, sigmas=SIGMAS, keep=KEEP, edge_mm=EDGE_MM, n_ref=N_REF, seed=0):
    """img: HU (z, y, x), 1 mm; liver: bool. Returns spots (n, 5: z, y, x, radius_mm, strength), healthy places (m, 3),
    and a dict with the liver's median, noise and the size of the search area. Empty arrays when there is no liver."""
    none = np.zeros((0, 5), np.float32), np.zeros((0, 3), np.int32), {"median": 0.0, "noise": 0.0, "area_ml": 0.0}
    if liver.sum() < 1000:
        return none
    box = tuple(slice(max(0, s.start - 8), s.stop + 8) for s in nd.find_objects(liver.astype(np.uint8))[0])
    x, liv, off = img[box].astype(np.float32), liver[box], np.array([s.start for s in box])
    area, med, noise, smooth = area_of(x, liv)
    depth = nd.distance_transform_edt(area)
    x = np.where(area, np.clip(x, med - 90, med + 30), med).astype(np.float32)
    best, scale = np.full(x.shape, -np.inf, np.float32), np.zeros(x.shape, np.uint8)
    for k, s in enumerate(sigmas):
        r = s * s * nd.gaussian_laplace(x, s, truncate=3.0)
        up = r > best
        best[up], scale[up] = r[up], k
    ok = depth >= edge_mm
    resp = np.where(ok, best, -np.inf)
    peak = (resp == nd.maximum_filter(resp, 7)) & (resp > 0)
    p = np.argwhere(peak)
    order = np.argsort(-resp[peak], kind="stable")[:keep]
    p = p[order]
    v = tuple(p.T)
    spots = np.column_stack([p + off, np.sqrt(3) * np.array(sigmas)[scale[v]], resp[v] / noise]).astype(np.float32)
    # healthy places: ordinary brightness, weak blob response, at least 8 mm inside
    weak = np.quantile(best[ok], 0.6) if ok.any() else 0
    good = np.argwhere(((depth >= 8) & (np.abs(smooth - med) < noise) & (best < weak))[::2, ::2, ::2]) * 2
    if len(good) == 0:
        good = np.argwhere((depth >= 4)[::2, ::2, ::2]) * 2
    pick = np.random.default_rng(seed).permutation(len(good))[:n_ref]
    return spots, (good[pick] + off).astype(np.int32), {"median": med, "noise": noise, "area_ml": float(area.sum()) / 1000}


def ball(shape, c, r):
    """Index arrays of the voxels of a ball that lie inside the grid."""
    n = int(np.ceil(r))
    g = np.stack(np.meshgrid(*[np.arange(-n, n + 1)] * 3, indexing="ij"), -1).reshape(-1, 3)
    v = g[(g ** 2).sum(1) <= r * r] + np.round(c).astype(int)
    return tuple(v[((v >= 0) & (v < np.array(shape))).all(1)].T)


def answers(spots, ins, lab):
    """For training and reports only: per spot (code, tumour id). Codes: 0 nothing; 1 / 2 on a tumour of class 1 / 2 that
    the spot's ball would hit (IoU >= 0.1); 4 inside a class 1 / 2 tumour that is too large for the ball; 3 left out
    (ignore region, closer than 4 mm to an outline without lying on it, or a ball far larger than the tumour)."""
    out = np.zeros((len(spots), 2), np.int32)
    if not len(spots) or not lab.any():
        return out
    border = nd.generate_binary_structure(3, 1)
    near_i, near_l = nd.grey_dilation(ins, footprint=border), nd.grey_dilation(lab, footprint=border)
    dist = nd.distance_transform_edt(lab == 0)
    size = np.bincount(ins.ravel())
    for n, s in enumerate(spots):
        p = tuple(np.round(s[:3]).astype(int))
        k, i = int(near_l[p]), int(near_i[p])
        if k in (1, 2) and i:
            v = ball(ins.shape, s[:3], s[3] * GROW)
            h = int((ins[v] == i).sum())
            if h / (size[i] + len(v[0]) - h) < 0.1:
                k = 4 if size[i] > len(v[0]) else 3
        elif k == 0 and dist[p] < 4:
            k = 3
        out[n] = k, i
    return out
