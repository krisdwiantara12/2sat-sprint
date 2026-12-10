#!/usr/bin/env python3
"""Fast 2-SAT solver for "The 64-Instance 2-SAT Sprint" (make.fun).

Reads a batch from stdin, writes one line per instance to stdout.
Input:  T, then per instance: N M followed by M lines "a b"
        (literal a OR literal b; negative means negated).
Output: "SAT" or "UNSAT" per instance.

Method: implication graph + two-pass Kosaraju SCC (iterative DFS,
iterator-stack so edge traversal runs through C-level list
iterators). A formula is UNSAT iff some variable and its negation
land in the same SCC; that is detected while a component is
flood-filled, so an instance can be abandoned as soon as a
conflict is found.

Speed: input parsing and implication-graph construction are
vectorised with NumPy when it is importable (C tokenizer, argsort
grouping); a pure-stdlib path with the same output is used otherwise,
so the solver stays correct on a bare Python 3.13.
"""

import sys


def _load():
    """Return (kind, data): kind 'np' with a NumPy int64 array, or
    kind 'py' with a plain list of ints."""
    buf = sys.stdin.buffer.read()
    if not buf:
        return "py", []
    try:
        import numpy as np
        return "np", np.fromstring(buf, dtype=np.int64, sep=" ")
    except Exception:
        return "py", list(map(int, buf.split()))


def _build_py(nums, p, n, m):
    """Build forward + reverse implication graphs; return (g, rg, p)."""
    nn = n << 1
    graph = [[] for _ in range(nn)]
    revgraph = [[] for _ in range(nn)]
    p += 2  # skip the 'N M' header
    for _ in range(m):
        a = nums[p]
        b = nums[p + 1]
        p += 2
        if a > 0:
            na = (a - 1) << 1
            av = na | 1
        else:
            av = (-a - 1) << 1
            na = av | 1
        if b > 0:
            nb = (b - 1) << 1
            bv = nb | 1
        else:
            bv = (-b - 1) << 1
            nb = bv | 1
        graph[na].append(bv)
        graph[nb].append(av)
        revgraph[bv].append(na)
        revgraph[av].append(nb)
    return graph, revgraph, p


def _build_np(np, arr, p, n, m):
    """Build forward + reverse implication graphs with NumPy.

    Edges (not a -> b) and (not b -> a) are computed vectorised and
    grouped by source with argsort, then sliced into per-node lists.
    The reverse graph reuses the same edge arrays (argsort on dst).
    Literal x maps to node 2*(|x|-1)+1 if x > 0 else 2*(|x|-1);
    negation is node ^ 1. Returns (graph, revgraph, p).
    """
    nn = n << 1
    seg = arr[p + 2:p + 2 + 2 * m]
    p += 2 + 2 * m
    a = seg[0::2]
    b = seg[1::2]
    av = np.where(a > 0, (a - 1) * 2 + 1, (-a - 1) * 2)
    bv = np.where(b > 0, (b - 1) * 2 + 1, (-b - 1) * 2)
    src = np.concatenate((av ^ 1, bv ^ 1))
    dst = np.concatenate((bv, av))

    def _csr(keys, vals):
        order = np.argsort(keys)
        tgt = vals[order].tolist()
        off = np.empty(nn + 1, dtype=np.int64)
        off[0] = 0
        np.cumsum(np.bincount(keys, minlength=nn), out=off[1:])
        offl = off.tolist()
        return [tgt[offl[i]:offl[i + 1]] for i in range(nn)]

    return _csr(src, dst), _csr(dst, src), p


def _is_sat(graph, revgraph, nn):
    """Two-pass Kosaraju SCC; True iff no variable shares an SCC
    with its negation (checked while a component is flood-filled)."""
    visited = bytearray(nn)
    order = []
    for root in range(nn):
        if visited[root]:
            continue
        visited[root] = 1
        vstack = [root]
        itstack = [iter(graph[root])]
        while vstack:
            v = vstack[-1]
            advanced = False
            for w in itstack[-1]:
                if not visited[w]:
                    visited[w] = 1
                    vstack.append(w)
                    itstack.append(iter(graph[w]))
                    advanced = True
                    break
            if not advanced:
                vstack.pop()
                itstack.pop()
                order.append(v)
    comp = [-1] * nn
    c = 0
    for v in reversed(order):
        if comp[v] >= 0:
            continue
        comp[v] = c
        stack = [v]
        while stack:
            x = stack.pop()
            for w in revgraph[x]:
                if comp[w] < 0:
                    comp[w] = c
                    if comp[w ^ 1] == c:
                        return False
                    stack.append(w)
        c += 1
    return True


def solve() -> None:
    kind, data = _load()
    if len(data) == 0:
        return
    out = []
    if kind == "np":
        import numpy as np
        arr = data
        t = int(arr[0])
        p = 1
        for _ in range(t):
            n = int(arr[p])
            m = int(arr[p + 1])
            graph, revgraph, p = _build_np(np, arr, p, n, m)
            out.append("SAT" if _is_sat(graph, revgraph, n << 1) else "UNSAT")
    else:
        nums = data
        t = nums[0]
        p = 1
        for _ in range(t):
            n = nums[p]
            m = nums[p + 1]
            graph, revgraph, p = _build_py(nums, p, n, m)
            out.append("SAT" if _is_sat(graph, revgraph, n << 1) else "UNSAT")
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    solve()
