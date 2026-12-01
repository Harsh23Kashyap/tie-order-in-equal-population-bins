import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from tiebin import binning  # noqa: E402
from tiebin.images import B, aggregate, image_score, images_of  # noqa: E402


def test_ceil_rule_leaves_trailing_bins_empty_for_small_subsets():
    bins = binning.bins_from_ranks(np.arange(1000), 128)
    assert bins.max() == 124


def test_tie_orders_differ_only_inside_ties():
    col = np.array([2, 1, 2, 1, 2, 0, 2, 2])
    key = np.array([7, 6, 5, 4, 3, 2, 1, 0])
    for order in (binning.order_file(col), binning.order_random(col, 3, 0), binning.order_by_key(col, key)):
        assert np.all(np.diff(col[order]) >= 0)
    assert list(binning.order_file(col)) == [5, 1, 3, 0, 2, 4, 6, 7]
    assert list(binning.order_by_key(col, key)) == [5, 3, 1, 7, 6, 4, 2, 0]


def test_random_order_is_seeded():
    col = np.zeros(50)
    assert list(binning.order_random(col, 1, 0)) == list(binning.order_random(col, 1, 0))
    assert list(binning.order_random(col, 1, 0)) != list(binning.order_random(col, 2, 0))


def test_random_ties_are_independent_across_columns():
    const = np.zeros(128 * 200)
    a = binning.bins_from_ranks(binning.ranks_from_order(binning.order_random(const, 1, 0)), 128)
    b = binning.bins_from_ranks(binning.ranks_from_order(binning.order_random(const, 1, 1)), 128)
    assert np.mean(a == b) < 0.05


def test_histogram_matches_sort_when_every_bucket_holds_one_rank():
    ranks = binning.ranks_from_order(np.random.default_rng(0).permutation(5000))
    assert np.array_equal(binning.histogram_bins(ranks, 5000, 128), binning.bins_from_ranks(ranks, 128))


def test_histogram_bins_a_subset_to_bucket_granularity():
    n = 1 << 22
    subset = np.sort(np.random.default_rng(1).choice(n, size=128 * 100, replace=False))
    pop = np.bincount(binning.histogram_bins(subset, n, 128), minlength=128)
    assert pop.sum() == 12800 and np.abs(pop - 100).max() <= 3


def test_frequent_value_fills_its_share_of_bins():
    col = np.concatenate([np.zeros(3000), np.arange(1, 7001)])
    bins = binning.bins_from_ranks(binning.ranks_from_order(binning.order_file(col)), 128)
    frac = np.bincount(bins[col == 0], minlength=128) / np.maximum(np.bincount(bins, minlength=128), 1)
    assert int(np.sum(frac > 0.5)) == round(0.3 * 128)


def test_pixel_rule_scores():
    assert image_score(np.full((B, B), 5)) == 0.0
    one = np.zeros((B, B))
    one[3, 4] = 10
    assert image_score(one) == 1.0 / (B * B)
    half = np.full((B, B), 2.0)
    half[0, :] = 3.0
    s = half.sum() / half.size
    assert abs(image_score(half) - B * (3.0 / s - 1.0) / (B * B)) < 1e-12


def test_twelve_images_per_aggregate_with_quarter_totals():
    rng = np.random.default_rng(2)
    bins = [binning.bins_from_ranks(binning.ranks_from_order(binning.order_random(rng.random(4096), 0, 0)), B) for _ in range(3)]
    agg = aggregate(bins, 0, 1, 2)
    imgs = images_of(agg, (0, 1, 2))
    assert len(imgs) == 12
    assert {img.sum() for _, _, _, img in imgs} == {1024}
    assert sorted({xy for _, _, xy, _ in imgs}) == [(0, 1), (0, 2), (1, 2)]
