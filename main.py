import os
from _bisect import bisect_left, bisect_right
from math import gcd


def sums(values, start=0):
    """Subset sums of sorted values, including the empty selection."""
    table = [start]
    previous = None
    boundary = 0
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
    # Either selection or its complement works, so take the smaller goal.
    delta = abs(signed - 2 * target)
    a = sorted(map(abs, a))
    if not a[0]:
        a = a[bisect_right(a, 0):]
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
    # The bitset always covers n > 30. For shorter lists the break-even
    # width grows roughly like the number of sums in a half-list.
    if target <= 100_000 or total <= 128 << (n // 2):
        # Intersect reachable sums of the small items with remainders
        # after taking a subset of the large ones. Negative bits drop out.
        m = n // 2 if total <= 3 * target else n // 3
        bits = 1
        for x in a[:m]:
            bits |= bits << x
        need = 1 << target
        for x in reversed(a[m:]):
            need |= need >> x
            if need & bits:
                return True
        return False

    # Adding the difference between the complementary goals makes this
    # an equal partition. The side with delta needs exactly the original
    # target. The other side needs target + delta.
    delta = total - 2 * target
    if delta:
        a.append(delta)
        a.sort()

    # Near the endpoints few large sums survive. Spend less on the table.
    k = min(14, n // 2 - (3 * target < total) - (4 * target < total)
            - (6 * target < total))
    divisor = 0
    if n >= 24 and 4 * delta <= total:
        # Near the center a range test alone admits most sums. If enough
        # weights share a factor, the remaining sums must also match mod d.
        for d in (4, 3, 2):
            multiples = [x for x in a if x % d == 0]
            if len(multiples) >= k:
                divisor = d
                small = [x // d for x in multiples[:k]]
                large = sorted(multiples[k:] + [x for x in a if x % d])
                break
    if not divisor:
        small, large = a[:k], a[k:]

    m = max(0, k // 2 - 1)
    u = sums(small[:m])
    v = sorted(sums(small[m:]))
    span = sum(small)
    half = span // 2
    mid = (len(large) + 1 + (3 * target >= total)) // 2
    # Sort one block for bisection and subtract the other from the goal.
    block = sums(large[:mid])
    goals = sums([-x for x in large[mid:]], target + delta)

    if divisor:
        # Each pair of lists uses the same remainder, so the difference
        # of their quotients is the exact sum to look up.
        groups = [([], []) for _ in range(divisor)]
        for x in block:
            groups[x % divisor][0].append(x // divisor)
        for z in goals:
            groups[z % divisor][1].append(z // divisor)
    else:
        groups = [(block, goals)]

    # One side of a partition takes at most half the small weights' sum.
    # Search the denser interval [cut, half] first. Save the start of
    # each remaining slice so the second pass checks exactly [0, cut).
    cut = span * 3 // 8 if k >= 12 and 4 * target >= total else 0
    table = {x + y for x in u
             for y in v[bisect_left(v, cut - x):bisect_right(v, half - x)]}
    rest = []
    for block, goals in groups:
        if not block:
            continue
        block.sort()
        end = half + block[-1]
        for z in goals:
            if z < 0 or z > end:
                continue
            j = bisect_right(block, z - cut)
            for x in block[bisect_left(block, z - half, 0, j):j]:
                if z - x in table:
                    return True
            if cut and j < len(block):
                rest.append((z, j, block))

    if not rest:
        return False
    del table
    table = {x + y for x in u for y in v[:bisect_left(v, cut - x)]}
    for z, j, block in rest:
        for x in block[j:bisect_right(block, z, j)]:
            if z - x in table:
                return True
    return False


def main():
    src = os.getenv('MAKEFUN_INPUT_DIR', '/input') + '/'
    dst = os.getenv('MAKEFUN_OUTPUT_DIR', '/output') + '/'
    name, = os.listdir(src)
    with open(src + name, 'rb') as f:
        lines = iter(f)
        answers = []
        for _ in range(int(next(lines))):
            target = int(next(lines).split()[1])
            line = next(lines)
            found = not target or solve(list(map(int, line.split())), target)
            answers.append(b'YES\n' if found else b'NO\n')
    with open(dst + name[:-2] + 'out', 'wb') as f:
        f.write(b''.join(answers))


if __name__ == '__main__':
    main()
    # Both files are closed. There is no buffered work left to finalize.
    os._exit(0)
