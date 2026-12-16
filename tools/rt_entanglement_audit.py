#!/usr/bin/env python3
"""Discrete Ryu-Takayanagi / Hyperbolic-Network Entanglement Inequality & Null-Control Auditor.

Aligned with `docs/roadmap.md` Track T/N (`SocrateAI-Scientific-CondensedMatterTheory`):
1. Verifies subadditivity `I(A:B) = S(A) + S(B) - S(AB) >= 0` and Strong Subadditivity (SSA)
   `S(AB) + S(BC) - S(B) - S(ABC) >= 0` for exact graph min-cut Ryu-Takayanagi entropies.
2. Evaluates hyperbolic-tree boundary cut scaling vs a degree-preserving shuffled null control.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import random
from typing import Iterable


@dataclass(frozen=True)
class EntanglementInequalityAudit:
    s_a: float
    s_b: float
    s_c: float
    s_ab: float
    s_bc: float
    s_abc: float
    mutual_info_ab: float
    ssa_margin: float
    subadditivity_ok: bool
    ssa_ok: bool


def exact_min_cut_capacity(
    n_nodes: int,
    edges: Iterable[tuple[int, int, int]],
    sources: set[int],
    sinks: set[int],
) -> int:
    """Exact Edmonds-Karp max-flow / min-cut capacity on an undirected integer-weighted graph."""
    if sources & sinks:
        raise ValueError("Source and sink boundary regions must be disjoint")
    if not sources or not sinks:
        return 0

    src = n_nodes
    snk = n_nodes + 1
    total_v = n_nodes + 2
    cap = [[0] * total_v for _ in range(total_v)]
    inf_cap = 10**9

    for u, v, w in edges:
        if w < 0:
            raise ValueError("Edge capacities must be non-negative")
        cap[u][v] += w
        cap[v][u] += w
    for s in sources:
        cap[src][s] = inf_cap
    for t in sinks:
        cap[t][snk] = inf_cap

    flow = 0
    while True:
        parent = [-1] * total_v
        parent[src] = src
        q: deque[int] = deque([src])
        while q and parent[snk] == -1:
            u = q.popleft()
            for v in range(total_v):
                if parent[v] == -1 and cap[u][v] > 0:
                    parent[v] = u
                    q.append(v)
        if parent[snk] == -1:
            break
        bottleneck = inf_cap
        v = snk
        while v != src:
            u = parent[v]
            bottleneck = min(bottleneck, cap[u][v])
            v = u
        v = snk
        while v != src:
            u = parent[v]
            cap[u][v] -= bottleneck
            cap[v][u] += bottleneck
            v = u
        flow += bottleneck
    return flow


def audit_rt_inequalities(
    n_nodes: int,
    edges: list[tuple[int, int, int]],
    boundary: set[int],
    reg_a: set[int],
    reg_b: set[int],
    reg_c: set[int],
) -> EntanglementInequalityAudit:
    """Audit exact Ryu-Takayanagi subadditivity and Strong Subadditivity on boundary partition `(A, B, C)`."""
    def cut(sub: set[int]) -> float:
        comp = boundary - sub
        return float(exact_min_cut_capacity(n_nodes, edges, sub, comp))

    s_a = cut(reg_a)
    s_b = cut(reg_b)
    s_c = cut(reg_c)
    s_ab = cut(reg_a | reg_b)
    s_bc = cut(reg_b | reg_c)
    s_abc = cut(reg_a | reg_b | reg_c)

    mi_ab = s_a + s_b - s_ab
    ssa = s_ab + s_bc - s_b - s_abc
    return EntanglementInequalityAudit(
        s_a=s_a,
        s_b=s_b,
        s_c=s_c,
        s_ab=s_ab,
        s_bc=s_bc,
        s_abc=s_abc,
        mutual_info_ab=mi_ab,
        ssa_margin=ssa,
        subadditivity_ok=(mi_ab >= -1e-12),
        ssa_ok=(ssa >= -1e-12),
    )


def build_binary_hyperbolic_tree(depth: int) -> tuple[int, list[tuple[int, int, int]], set[int]]:
    """Construct a depth-`depth` rooted binary bulk tree (`2^(depth+1) - 1` nodes) with leaf boundary."""
    if depth < 2:
        raise ValueError("depth must be >= 2")
    n_nodes = (1 << (depth + 1)) - 1
    edges: list[tuple[int, int, int]] = []
    for u in range((1 << depth) - 1):
        edges.append((u, 2 * u + 1, 1))
        edges.append((u, 2 * u + 2, 1))
    boundary = set(range((1 << depth) - 1, n_nodes))
    return n_nodes, edges, boundary


def boundary_locality_vs_shuffled_null(depth: int = 4, *, seed: int = 42) -> tuple[float, float]:
    """Compare contiguous boundary half-interval RT cut against a random shuffled boundary subset of equal size."""
    n_nodes, edges, boundary = build_binary_hyperbolic_tree(depth)
    ordered = sorted(boundary)
    half = len(ordered) // 2
    contiguous_cut = float(exact_min_cut_capacity(n_nodes, edges, set(ordered[:half]), set(ordered[half:])))
    rng = random.Random(seed)
    shuffled = list(ordered)
    rng.shuffle(shuffled)
    shuffled_cut = float(exact_min_cut_capacity(n_nodes, edges, set(shuffled[:half]), set(shuffled[half:])))
    return contiguous_cut, shuffled_cut
