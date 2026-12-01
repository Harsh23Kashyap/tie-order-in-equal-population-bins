"""Count aggregates, the Section 5 pixel rule and the Section 6 image and group scores."""
from itertools import combinations

import numpy as np

B = 128
PARTITIONS = 4


def red_intensity(image):
    s = image.sum() / image.size
    if s == 0:
        return np.zeros(image.shape)
    return np.clip(image / s - 1.0, 0.0, 1.0)


def blue_intensity(image):
    s = image.sum() / image.size
    if s == 0:
        return np.zeros(image.shape)
    return np.clip(1.0 - image / s, 0.0, 1.0)


def image_score(image):
    """Mean red value over all pixels."""
    return float(red_intensity(image).mean())


def aggregate(bins_by_dim, a, b, c):
    key = bins_by_dim[a].astype(np.int32) * (B * B)
    key += bins_by_dim[b].astype(np.int32) * B
    key += bins_by_dim[c]
    return np.bincount(key, minlength=B ** 3).reshape(B, B, B)


def images_of(agg, dims):
    """Twelve images per aggregate: each dimension in turn is z, cut into 4 partitions of 32 bins."""
    step = B // PARTITIONS
    out = []
    for z_axis in range(3):
        xy = tuple(d for i, d in enumerate(dims) if i != z_axis)
        for p in range(PARTITIONS):
            sl = [slice(None)] * 3
            sl[z_axis] = slice(p * step, (p + 1) * step)
            out.append((dims[z_axis], p, xy, agg[tuple(sl)].sum(axis=z_axis)))
    return out


def score_all(bins_by_dim, progress=None):
    """Score every image of every 3-dimensional aggregate; returns image rows and group scores."""
    n_dims = len(bins_by_dim)
    rows = []
    for a, b, c in combinations(range(n_dims), 3):
        agg = aggregate(bins_by_dim, a, b, c)
        for z, p, xy, img in images_of(agg, (a, b, c)):
            rows.append({"agg": [a, b, c], "z": z, "partition": p, "x": xy[0], "y": xy[1], "score": image_score(img)})
        if progress is not None:
            progress((a, b, c))
    groups = {}
    for r in rows:
        groups.setdefault((r["x"], r["y"]), []).append(r["score"])
    group_scores = {k: float(sum(v)) for k, v in groups.items()}
    return rows, group_scores, {k: len(v) for k, v in groups.items()}


def top_groups(group_scores, m):
    return [k for k, _ in sorted(group_scores.items(), key=lambda kv: (-kv[1], kv[0]))[:m]]
