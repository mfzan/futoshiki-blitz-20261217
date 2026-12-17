#!/usr/bin/env python3
"""Futoshiki Blitz solver.

Bitmask domains per cell, queue propagation of three rules:
  * a fixed value leaves its row and column,
  * inequality bounds travel through empty cells
    (a < b forces b above min(a) and a below max(b)),
  * hidden singles in every row and column.
Initial domains also carry the longest inequality chain through
each cell. Search branches on the smallest remaining domain.
"""

import os
import sys

# MASKS[v] helpers, built for values 1..8 (bit v-1 set means value v).
GT = [0] * 10  # GT[v]: values strictly greater than v
LT = [0] * 10  # LT[v]: values strictly smaller than v
for _v in range(0, 10):
    GT[_v] = sum(1 << (u - 1) for u in range(_v + 1, 10))
    LT[_v] = sum(1 << (u - 1) for u in range(1, _v))
POP = [bin(i).count("1") for i in range(256)]
LOWBIT = [0] * 256
HIGHBIT = [0] * 256
for _i in range(1, 256):
    LOWBIT[_i] = (_i & -_i).bit_length()  # smallest value present
    HIGHBIT[_i] = _i.bit_length()         # largest value present


STRUCTURES = {}


def build_structures(n):
    rows = [[r * n + c for c in range(n)] for r in range(n)]
    cols = [[r * n + c for r in range(n)] for c in range(n)]
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append([x for x in rows[r] + cols[c] if x != r * n + c])
    STRUCTURES[n] = (rows + cols, peers)
    return STRUCTURES[n]


def solve_one(n, givens, pairs):
    cells = n * n
    full = (1 << n) - 1

    succ = [[] for _ in range(cells)]   # succ[a]: cells that must exceed a
    pred = [[] for _ in range(cells)]   # pred[b]: cells that must stay below b
    for a, b in pairs:
        succ[a].append(b)
        pred[b].append(a)

    # Longest inequality chain ending / starting at each cell bounds
    # its value before search even starts.
    depth = [0] * cells
    order = []
    state = [0] * cells

    def visit(x):
        state[x] = 1
        best = 0
        for p in pred[x]:
            if not state[p]:
                visit(p)
            if depth[p] >= best:
                best = depth[p] + 1
        depth[x] = best
        order.append(x)

    for x in range(cells):
        if not state[x]:
            visit(x)
    height = [0] * cells
    for x in reversed(order):
        best = 0
        for s in succ[x]:
            if height[s] >= best:
                best = height[s] + 1
        height[x] = best

    dom = [0] * cells
    for i in range(cells):
        lo = depth[i] + 1
        hi = n - height[i]
        mask = full & GT[lo - 1] & LT[hi + 1]
        g = givens[i]
        if g:
            mask &= 1 << (g - 1)
        dom[i] = mask

    units, peers = STRUCTURES.get(n) or build_structures(n)
    degree = [len(succ[i]) + len(pred[i]) for i in range(cells)]

    def propagate(dom, stack):
        in_stack = bytearray(cells)
        for x in stack:
            in_stack[x] = True
        while True:
            while stack:
                x = stack.pop()
                in_stack[x] = False
                dx = dom[x]
                if not dx:
                    return None
                if dx & (dx - 1) == 0:
                    for p in peers[x]:
                        if dom[p] & dx:
                            nd = dom[p] & ~dx
                            if not nd:
                                return None
                            dom[p] = nd
                            if not in_stack[p]:
                                stack.append(p)
                                in_stack[p] = True
                gt = GT[LOWBIT[dx]]
                for s in succ[x]:
                    nd = dom[s] & gt
                    if nd != dom[s]:
                        if not nd:
                            return None
                        dom[s] = nd
                        if not in_stack[s]:
                            stack.append(s)
                            in_stack[s] = True
                lt = LT[HIGHBIT[dx]]
                for p in pred[x]:
                    nd = dom[p] & lt
                    if nd != dom[p]:
                        if not nd:
                            return None
                        dom[p] = nd
                        if not in_stack[p]:
                            stack.append(p)
                            in_stack[p] = True
            # Hidden singles: a value with one home left in a unit.
            pushed = False
            for unit in units:
                seen_once = 0
                seen_twice = 0
                for x in unit:
                    seen_twice |= seen_once & dom[x]
                    seen_once |= dom[x]
                singles = seen_once & ~seen_twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for x in unit:
                        if dom[x] & bit:
                            if dom[x] != bit:
                                dom[x] = bit
                                if not in_stack[x]:
                                    stack.append(x)
                                    in_stack[x] = True
                                pushed = True
                            break
            if not pushed:
                return dom

    sys.setrecursionlimit(10000)

    def search(dom):
        # Branch on the smallest domain with more than one value.
        best = -1
        best_size = 99
        best_degree = -1
        for i in range(cells):
            size = POP[dom[i]]
            if 1 < size < best_size or (
                    size == best_size and degree[i] > best_degree):
                best = i
                best_size = size
                best_degree = degree[i]
        if best < 0:
            return dom
        bits = []
        rest = dom[best]
        while rest:
            bit = rest & -rest
            rest ^= bit
            bits.append(bit)
        # A cell many others must stay below wants a large value
        # first; a cell that must stay below many wants a small one.
        if len(pred[best]) > len(succ[best]):
            bits.reverse()
        for bit in bits:
            trial = dom[:]
            trial[best] = bit
            if propagate(trial, [best]) is not None:
                done = search(trial)
                if done is not None:
                    return done
        return None

    dom = propagate(dom, list(range(cells)))
    if dom is None:
        return None
    return search(dom)


def render(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        pairs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            pairs.append((r1 * n + c1, r2 * n + c2))
        dom = solve_one(n, givens, pairs)
        for r in range(n):
            out_lines.append(" ".join(
                str(LOWBIT[dom[r * n + c]]) for c in range(n)))
    return "\n".join(out_lines) + "\n"


def main():
    names = []
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            text = render(fh.read())
        os.makedirs("/output", exist_ok=True)
        path = os.path.join("/output", name[:-3] + ".out")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        try:
            os.chmod(path, 0o644)
        except OSError:
            pass
    else:
        sys.stdout.write(render(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
