"""Futoshiki Blitz solver: MRV backtracking with inequality pruning.

Reads puzzles from /input/*.in (writing /output/<id>.out), or from stdin
when no input files exist (public sample format).
"""
import os
import sys
sys.setrecursionlimit(10000)


def solve_one(n, grid, cons):
    # less[a] = cells that must be greater than a; greater[a] = cells smaller.
    less = [[] for _ in range(n * n)]
    greater = [[] for _ in range(n * n)]
    for r1, c1, r2, c2 in cons:
        a, b = r1 * n + c1, r2 * n + c2
        less[a].append(b)
        greater[b].append(a)
    full = (1 << (n + 1)) - 2  # bits 1..n
    cand = [full] * (n * n)
    for i, v in enumerate(grid):
        if v:
            cand[i] = 1 << v

    def propagate(cand):
        # Arc consistency: row/col uniqueness + inequality bounds, to fixpoint.
        changed = True
        while changed:
            changed = False
            for i in range(n * n):
                m = cand[i]
                if m == 0:
                    return None
                if m & (m - 1) == 0:  # assigned: remove from peers
                    r, c = divmod(i, n)
                    for j in range(n):
                        for k in (r * n + j, j * n + c):
                            if k != i and cand[k] & m:
                                cand[k] &= ~m
                                if cand[k] == 0:
                                    return None
                                changed = True
                # i < b  =>  i <= max(b)-1 ; b > i => b >= min(i)+1
                lo = (m & -m).bit_length() - 1
                hi = m.bit_length() - 1
                for b in less[i]:
                    bhi = cand[b].bit_length() - 1
                    allow = (1 << bhi) - 2
                    if cand[i] & ~allow:
                        cand[i] &= allow
                        if cand[i] == 0:
                            return None
                        changed = True
                        m = cand[i]
                        lo = (m & -m).bit_length() - 1
                        hi = m.bit_length() - 1
                for a in greater[i]:
                    alo = (cand[a] & -cand[a]).bit_length() - 1
                    allow = full & ~((1 << (alo + 1)) - 1)
                    if cand[i] & ~allow:
                        cand[i] &= allow
                        if cand[i] == 0:
                            return None
                        changed = True
            # Hidden singles per row/col.
            for unit in units(n):
                for v in range(1, n + 1):
                    bit = 1 << v
                    spots = [i for i in unit if cand[i] & bit]
                    if not spots:
                        return None
                    if len(spots) == 1 and cand[spots[0]] != bit:
                        cand[spots[0]] = bit
                        changed = True
        return cand

    def search(cand):
        cand = propagate(cand)
        if cand is None:
            return None
        # MRV cell.
        best, best_count = -1, 99
        for i, m in enumerate(cand):
            cnt = bin(m).count("1")
            if 1 < cnt < best_count:
                best, best_count = i, cnt
        if best < 0:
            return cand
        m = cand[best]
        while m:
            bit = m & -m
            m ^= bit
            nxt = cand[:]
            nxt[best] = bit
            got = search(nxt)
            if got is not None:
                return got
        return None

    solved = search(cand)
    return [m.bit_length() - 1 for m in solved]


_UNITS = {}


def units(n):
    if n not in _UNITS:
        rows = [[r * n + c for c in range(n)] for r in range(n)]
        cols = [[r * n + c for r in range(n)] for c in range(n)]
        _UNITS[n] = rows + cols
    return _UNITS[n]


def run_text(text):
    nums = list(map(int, text.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]; pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]; pos += 2
        grid = nums[pos:pos + n * n]; pos += n * n
        cons = []
        for _ in range(k):
            cons.append(tuple(nums[pos:pos + 4])); pos += 4
        sol = solve_one(n, grid, cons)
        for r in range(n):
            out_lines.append(" ".join(str(sol[r * n + c]) for c in range(n)))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir, out_dir = "/input", "/output"
    files = []
    if os.path.isdir(in_dir):
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if files:
        os.makedirs(out_dir, exist_ok=True)
        for name in files:
            with open(os.path.join(in_dir, name)) as fh:
                result = run_text(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(run_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
