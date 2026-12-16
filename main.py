import os
from bisect import bisect_left, bisect_right
from math import gcd


def sums(values, start=0):
    table = [start]
    previous = None
    for x in values:
        # For another copy, extend only the sums using every earlier copy.
        base = table[boundary:] if x == previous else table
        boundary = len(table)
        table += [s + x for s in base]
        previous = x
    return table


def solve(a, target):
    if target == 0 or target in a:
        return True
    signed = sum(a)
    if signed == target:
        return True

    # Start with the negatives selected. Each toggle adds its magnitude.
    # The two complementary targets sum to total and differ by delta.
    delta = abs(signed - 2 * target)
    a = sorted([abs(x) for x in a if x])
    total = sum(a)
    target = (total - delta) // 2
    while target > 0 and a[-1] >= target:
        x = a.pop()
        if x == target:
            return True
        total -= x
        target = min(target, total - target)
    if target <= 0:
        return target == 0
    g = gcd(*a)
    if g > 1:
        if target % g:
            return False
        target //= g
        total //= g
        a = [x // g for x in a]

    n = len(a)
    if total <= 200000:
        # Intersect reachable sums of the small items with remainders
        # after taking a subset of the large ones. Negative bits drop out.
        m = n // 3
        bits = 1
        for x in a[:m]:
            bits |= bits << x
        need = 1 << target
        for x in reversed(a[m:]):
            need |= need >> x
            if need & bits:
                return True
        return False

    # Hash the smallest weights. A target close to an endpoint needs
    # fewer of them, since more of the larger sums can be skipped.
    k = min(14, n // 2 - (3 * target < total) - (4 * target < total)
            - (6 * target < total))
    m = max(0, k // 2 - 1)
    u = sums(a[:m])
    v = sorted(sums(a[m:k]))
    span = sum(a[:k])
    half = span // 2
    mid = (n + k + 2) // 2
    block = sorted(sums(a[k:mid]))

    # Complement the entire subset if the small weights contribute more
    # than half their sum. It suffices to search [0, half] for either target.
    delta = total - 2 * target
    offsets = [-x for x in a[mid:]]
    if delta:
        offsets.append(delta)

    # Try the dense center first. For each goal, save the slice boundary
    # so the second pass only probes the remaining tail.
    cut = span // 3 if n >= 22 else 0
    table = {x + y for x in u
             for y in v[bisect_left(v, cut - x):bisect_right(v, half - x)]}
    rest = []
    end = half + block[-1]
    for z in sums(offsets, target):
        if 0 <= z <= end:
            j = bisect_right(block, z - cut)
            for x in block[bisect_left(block, z - half):j]:
                if z - x in table:
                    return True
            if cut and j < len(block):
                rest.append((z, j))

    if not rest:
        return False
    del table
    table = {x + y for x in u for y in v[:bisect_left(v, cut - x)]}
    for z, j in rest:
        for x in block[j:bisect_right(block, z)]:
            if z - x in table:
                return True
    return False


def main():
    name, = os.listdir('/input')
    with open('/input/' + name, 'rb') as f:
        lines = iter(f.read().splitlines())
    answers = []
    for _ in range(int(next(lines))):
        target = int(next(lines).split()[1])
        line = next(lines)
        a = list(map(int, line.split())) if target else []
        answers.append(b'YES\n' if solve(a, target) else b'NO\n')
    with open('/output/' + name[:-2] + 'out', 'wb') as f:
        f.write(b''.join(answers))


if __name__ == '__main__':
    main()
    # Both files are closed. There is no buffered work left to finalize.
    os._exit(0)
