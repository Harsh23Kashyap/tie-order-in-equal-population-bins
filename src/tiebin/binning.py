"""Equal-population binning (DIVAN Sections 3.1 and 3.2) with the tie order as an explicit argument."""
import math

import numpy as np

HISTO_SIZE = 1 << 20


def order_file(col):
    return np.argsort(col, kind="stable")


def order_numpy_default(col):
    return np.argsort(col)


def order_random(col, seed, stream):
    """Ties in a seeded random order; each column needs its own stream, or tie blocks line up across columns."""
    perm = np.random.default_rng([seed, stream]).permutation(len(col))
    return perm[np.argsort(col[perm], kind="stable")]


def order_by_key(col, key):
    pre = np.argsort(key, kind="stable")
    return pre[np.argsort(col[pre], kind="stable")]


def ranks_from_order(order):
    ranks = np.empty(len(order), dtype=np.int64)
    ranks[order] = np.arange(len(order), dtype=np.int64)
    return ranks


def tuples_per_bin(n, bins):
    return math.ceil(n / bins)


def bins_from_ranks(ranks, bins=128):
    """Section 3.1: sort position divided by ceil(n / bins), as in the Section 3.2 pseudocode."""
    return (ranks // tuples_per_bin(len(ranks), bins)).astype(np.uint8)


def histogram_bins(ranks_subset, total_rows, bins=128):
    """Section 3.2 pseudocode on the preprocessed ranks of a subset."""
    idx_bits = math.ceil(math.log2(total_rows))
    shift = max(idx_bits - 20, 0)
    buckets = ranks_subset >> shift
    hist = np.bincount(buckets, minlength=HISTO_SIZE)
    seen_before = np.cumsum(hist) - hist
    bucket_bin = seen_before // tuples_per_bin(len(ranks_subset), bins)
    return bucket_bin[buckets].astype(np.uint8)
