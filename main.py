# SPDX-License-Identifier: MIT
import os


def component(rows, by_bit):
    """Solve one connected component of the reduced incidence graph."""
    n = len(by_bit)
    if rows[0].bit_count() == n:
        return 1
    if len(rows) == 2:
        return 2

    # Prefer rare elements with few possible co-covered neighbors.
    def cost(bit):
        union = 0
        group = by_bit[bit]
        for row in group:
            union |= row
        return union.bit_count() + 2 * len(group), len(group), bit

    order = sorted(by_bit, key=cost)
    masks = dict.fromkeys(rows, 0)
    for i, bit in enumerate(order):
        for row in by_bit[bit]:
            masks[row] |= 1 << i

    full = (1 << n) - 1
    inverse = []
    incompatible = []
    for bit in order:
        group = [full ^ masks[row] for row in by_bit[bit]]
        inverse.append(group)
        common = full
        for complement in group:
            common &= complement
        incompatible.append(common)

    # Even disjoint rows cannot exceed the sum of the largest sizes.
    caps = [0]
    for row in rows:
        caps.append(caps[-1] + row.bit_count())
    limit = 2
    while caps[limit] < n:
        limit += 1
    a, b = masks[rows[0]], masks[rows[1]]
    threshold = rows[2].bit_count()
    uneven = a.bit_count() > threshold
    failed = {}

    def visit(left, slots):
        if failed.get(left, 0) >= slots:
            return False
        pivot = (left & -left).bit_length() - 1
        group = inverse[pivot]
        slots -= 1

        # Pack elements pairwise unable to share a row, starting with pivot.
        free = left & incompatible[pivot]
        count = slots
        while free:
            free &= incompatible[(free & -free).bit_length() - 1]
            count -= 1
            if not count and free:
                failed[left] = slots + 1
                return False

        capacity = caps[slots]
        if uneven and slots > 1:
            # Only the first two rows can beat the third-largest size.
            capacity = min(capacity, slots * threshold
                        + max(0, (a & left).bit_count() - threshold)
                        + max(0, (b & left).bit_count() - threshold))
        if slots == 1:
            # Finish the last two choices without allocating recursive frames.
            for s in group:
                rest = left & s
                if not rest:
                    return True
                if rest.bit_count() <= capacity:
                    i = (rest & -rest).bit_length() - 1
                    if not rest & incompatible[i]:
                        for t in inverse[i]:
                            if not rest & t:
                                return True
            return False

        if slots >= 3:
            children = []
            for s in group:
                rest = left & s
                if rest.bit_count() <= capacity:
                    children.append(rest)
            children.sort(key=int.bit_count)
            for rest in children:
                if not rest or visit(rest, slots):
                    return True
        else:
            for s in group:
                rest = left & s
                if not rest or (rest.bit_count() <= capacity and visit(rest, slots)):
                    return True
        failed[left] = slots + 1
        return False

    while not visit(full, limit):
        limit += 1
    return limit


def solve(n, rows):
    left = (1 << n) - 1
    once = twice = answer = 0
    for s in rows:
        twice |= once & s
        once |= s
    if once != left:
        return -1

    while True:
        if left in rows:
            return answer + 1
        forced = left ^ twice
        if forced:
            for s in rows:
                if s & forced:
                    answer += 1
                    left &= ~s
            if not left:
                return answer

        # Any superset must already have been indexed at the lowest set bit.
        kept = []
        buckets = {}
        once = twice = 0
        for s in sorted({s & left for s in rows}, key=int.bit_count, reverse=True):
            if not s:
                break
            bucket = buckets.get(s & -s)
            if bucket and any(s & t == s for t in bucket):
                continue
            kept.append(s)
            twice |= once & s
            once |= s
            bits = s
            while bits:
                bit = bits & -bits
                buckets.setdefault(bit, []).append(s)
                bits ^= bit
        rows = kept
        if twice == left:
            break

    # Grow a component to closure. No row can cross its boundary.
    while left:
        part = left & -left
        while True:
            old = part
            for s in rows:
                if part & s:
                    part |= s
            if old == part or part == left:
                break
        if part == left:
            return answer + component(rows, buckets)
        answer += component([s for s in rows if s & part],
                            {b: g for b, g in buckets.items() if b & part})
        left ^= part
        rows = [s for s in rows if s & left]
        buckets = {b: g for b, g in buckets.items() if b & left}


BITS = {str(i).encode(): 1 << i for i in range(40)}


def batch(data):
    lines = iter(data.splitlines())
    result = []
    for _ in range(int(next(lines))):
        n, m = map(int, next(lines).split())
        rows = [sum(map(BITS.__getitem__, next(lines).split()[1:])) for _ in range(m)]
        result.append(str(solve(n, rows)))
    return ('\n'.join(result) + '\n').encode()


if __name__ == '__main__':
    source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    target = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    for name in os.listdir(source):
        if name.endswith('.in'):
            with open(os.path.join(source, name), 'rb') as f:
                out = batch(f.read())
            with open(os.path.join(target, name[:-3] + '.out'), 'wb') as f:
                f.write(out)
