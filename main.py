"""Optimal 15-puzzle distances by additive pattern search."""
import os
import gc
from binascii import a2b_base64
from zlib import decompress

directory = os.path.dirname(__file__)
# Search nodes are acyclic and released by reference counts.
gc.disable()
# Each byte encodes three Manhattan excesses at identical slot indices.
digits = [bytes(i // place % 6 for i in range(256)) for place in (1, 6, 36)]
with open(directory + '/patterns.txt', 'rb') as stream:
    A, B, F, C, D, E = (packed.translate(digit)
                         for line in stream
                         for packed in (decompress(a2b_base64(line)),)
                         for digit in digits)

# Hex digits name home cells, starting at zero. Each run of five positions
# becomes a 20-bit index. The high, middle and low indices use separate tables.
transpose = [i % 4 * 4 + i // 4 for i in range(16)]
first = '0125637abe489cd'
second = '01234589cd67abe'
offsets = [(56 - 4 * first.index(format(i, 'x')),
            56 - 4 * second.index(format(i, 'x'))) for i in range(15)]


def distance(i, j):
    return abs(i // 4 - j // 4) + abs(i % 4 - j % 4)


def coordinates(t, p):
    a, c = offsets[t - 1]
    b, d = offsets[transpose[t - 1]]
    q = transpose[p]
    return p << a, q << b, p << c, q << d


def changes(blank, source):
    # Transposition swaps bit pairs, so it distributes over XOR.
    return [None] + [
        (int(distance(t - 1, blank) > distance(t - 1, source)),
         *coordinates(t, blank ^ source),
         (t << (4 * blank)) ^ (t << (4 * source))) for t in range(1, 16)]


steps = []
# An edge is 16 * current blank + previous blank. Start with both equal.
for z in range(16):
    edges = [(16 * p + z, 4 * p, changes(z, p))
             for p in range(16) if distance(z, p) == 1]
    for previous in range(16):
        steps.append([edge for edge in edges if edge[0] // 16 != previous])


def solve(tiles):
    x = y = u = v = manhattan = state = 0
    for p, t in enumerate(tiles):
        if t:
            state |= t << (4 * p)
            a, b, c, d = coordinates(t, p)
            x |= a
            y |= b
            u |= c
            v |= d
            manhattan += distance(p, t - 1)
    start = tiles.index(0)
    moves = steps
    seen = {}
    slack = max(A[x >> 40] + B[x >> 20 & 1048575] + C[x & 1048575],
                A[y >> 40] + B[y >> 20 & 1048575] + C[y & 1048575],
                D[u >> 40] + E[u >> 20 & 1048575] + F[u & 1048575],
                D[v >> 40] + E[v >> 20 & 1048575] + F[v & 1048575])
    bound = manhattan + 2 * slack
    queue = [(state, 17 * start, x, y, u, v, 0, 0)]
    while True:
        buckets = [[] for _ in range(bound + 1)]
        unseen = bound + 1
        while queue:
            node = queue.pop()
            state, edge, x, y, u, v, depth, spent = node
            # One step away from home costs two units of path length
            # relative to Manhattan. Both sides below use pairs of steps.
            left = slack - spent
            if (A[x >> 40] + B[x >> 20 & 1048575] + C[x & 1048575] > left or
                A[y >> 40] + B[y >> 20 & 1048575] + C[y & 1048575] > left or
                D[u >> 40] + E[u >> 20 & 1048575] + F[u & 1048575] > left or
                D[v >> 40] + E[v >> 20 & 1048575] + F[v & 1048575] > left):
                buckets[depth].append(node)
                continue
            if seen.get(x, unseen) <= depth:
                continue
            if depth == bound:
                return bound
            # Record the best arrival depth, independent of the current round.
            seen[x] = depth
            depth += 1
            for next_edge, shift, delta in moves[edge]:
                up, dx, dy, du, dv, ds = delta[state >> shift & 15]
                queue.append((state ^ ds, next_edge, x ^ dx, y ^ dy, u ^ du,
                              v ^ dv, depth, spent + up))
        bound += 2
        slack += 1
        # The deepest waiting nodes go on the stack last and run first.
        for bucket in buckets:
            queue.extend(bucket)
            bucket.clear()


if __name__ == '__main__':
    folder = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    output = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(folder)
    with open(folder + '/' + name, 'rb') as source:
        numbers = list(map(int, source.read().split()))
    with open(output + '/' + name[:-3] + '.out', 'w') as target:
        for offset in range(0, len(numbers), 16):
            print(solve(numbers[offset:offset + 16]), file=target)
