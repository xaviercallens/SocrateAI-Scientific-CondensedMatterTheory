"""Unit and null-control tests for `tools/rt_entanglement_audit.py`."""

from __future__ import annotations

import pytest

from tools.rt_entanglement_audit import (
    audit_rt_inequalities,
    boundary_locality_vs_shuffled_null,
    build_binary_hyperbolic_tree,
    exact_min_cut_capacity,
)


def test_rt_subadditivity_and_strong_subadditivity_on_hyperbolic_tree() -> None:
    n_nodes, edges, boundary = build_binary_hyperbolic_tree(depth=3)
    leaves = sorted(boundary)
    assert len(leaves) == 8
    rep = audit_rt_inequalities(
        n_nodes,
        edges,
        boundary,
        reg_a={leaves[0], leaves[1]},
        reg_b={leaves[2], leaves[3]},
        reg_c={leaves[4], leaves[5]},
    )
    assert rep.subadditivity_ok is True
    assert rep.ssa_ok is True
    assert rep.s_a == 1.0  # Sibling pair collapses through 1 parent bulk edge!
    assert rep.s_ab == 1.0  # Left subtree collapses through 1 root edge!
    assert rep.mutual_info_ab == 1.0


def test_contiguous_area_law_strictly_beats_shuffled_volume_null() -> None:
    contig_cut, shuf_cut = boundary_locality_vs_shuffled_null(depth=4, seed=17)
    assert contig_cut == 1.0
    assert shuf_cut > contig_cut * 3.0


def test_negative_controls_reject_overlapping_regions_and_negative_weights() -> None:
    with pytest.raises(ValueError):
        exact_min_cut_capacity(3, [(0, 1, 1)], {0}, {0})
    with pytest.raises(ValueError):
        exact_min_cut_capacity(3, [(0, 1, -2)], {0}, {2})
