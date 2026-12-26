"""Optimal 15-puzzle distances with a bucketed search on four pattern bounds."""
import gc
import os
from binascii import a2b_base64
from zlib import decompress

gc.disable()
# The two packed arrays hold groups A,B,F and C,D,E respectively.
# Read each base-six digit on demand instead of expanding six arrays.
low, mid, high = [bytes(i // p % 6 for i in range(256)) for p in (1, 6, 36)]
with open(os.path.dirname(__file__) + '/patterns.txt', 'rb') as stream:
    # Encoded line lengths including the LF, printed by lab/pack.py.
    P = decompress(a2b_base64(stream.read(284645)), bufsize=1048576)
    Q = decompress(a2b_base64(stream.read(213737)), bufsize=1048576)

flip = [i % 4 * 4 + i // 4 for i in range(16)]
first = '0125637abe489cd'
second = '01234589cd67abe'
sx = [56 - 4 * first.index(format(i, 'x')) for i in range(15)]
su = [56 - 4 * second.index(format(i, 'x')) for i in range(15)]


def distance(i, j):
    return abs(i // 4 - j // 4) + abs(i % 4 - j % 4)


def words(i, p):
    # The first ordering is also the 60-bit duplicate check. Pack the
    # remaining three orderings together above the 64-bit board.
    j = flip[i]
    q = flip[p]
    return p << sx[i], q << (184 + sx[j]) | p << (124 + su[i]) | q << (64 + su[j])


steps = []
for z in range(16):
    row = []
    for p in range(16):
        if distance(p, z) == 1:
            # Transposition swaps two bit pairs, so it distributes over XOR.
            changes = [None]
            for i in range(15):
                dx, dy = words(i, p ^ z)
                up = int(distance(i, z) > distance(i, p))
                dy |= ((i + 1) << (4 * z)) | ((i + 1) << (4 * p))
                changes.append((up, dx, dy))
            row.append((16 * p + z, 4 * p, changes))
    for previous in range(16):
        steps.append([edge for edge in row if edge[0] // 16 != previous])


def solve(tiles, P=P, Q=Q, low=low, mid=mid, high=high):
    x = y = bound = slack = 0
    for p, t in enumerate(tiles):
        if t:
            bound += distance(t - 1, p)
            dx, dy = words(t - 1, p)
            x |= dx
            y |= dy | t << (4 * p)
    queue = [(x, y, 17 * tiles.index(0), 0, 0)]
    current = []
    seen = {}
    moves = steps
    while True:
        limit = bound + 1
        waiting = [[] for _ in range(limit)]
        while queue or current:
            if not queue:
                # Reuse the deepest pending bucket as the expansion stack.
                queue = current.pop()
                continue
            node = queue.pop()
            x, y, edge, depth, spent = node
            # Excess and slack are both measured in pairs of moves.
            left = slack - spent
            if (low[P[x >> 40]] + mid[P[x >> 20 & 1048575]] + low[Q[x & 1048575]] > left or
                low[P[y >> 224]] + mid[P[y >> 204 & 1048575]] + low[Q[y >> 184 & 1048575]] > left or
                mid[Q[y >> 164 & 1048575]] + high[Q[y >> 144 & 1048575]] + high[P[y >> 124 & 1048575]] > left or
                mid[Q[y >> 104 & 1048575]] + high[Q[y >> 84 & 1048575]] + high[P[y >> 64 & 1048575]] > left):
                waiting[depth].append(node)
                continue
            # The numbered tile positions in x determine the blank as well.
            if seen.get(x, limit) <= depth:
                continue
            # Manhattan at most one implies solved or a single forced slide.
            if depth >= bound - 1:
                return bound
            seen[x] = depth
            depth += 1
            for next_edge, shift, changes in moves[edge]:
                up, dx, dy = changes[y >> shift & 15]
                queue.append((x ^ dx, y ^ dy, next_edge, depth, spent + up))
        slack += 1
        bound += 2
        current = waiting


if __name__ == '__main__':
    folder = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    output = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(folder)
    with open(folder + '/' + name, 'rb') as source:
        values = list(map(int, source.read().split()))
    with open(output + '/' + name[:-3] + '.out', 'w') as target:
        for i in range(0, len(values), 16):
            print(solve(values[i:i + 16]), file=target)
    os._exit(0)
