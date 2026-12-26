"""Enumerate partitions and canonical square symmetries."""
from itertools import combinations
from collections import Counter

def transpose(i):
    return 4*(i%4)+i//4

def transform(i,t):
    return (transpose(i) if t&1 else i) ^ ((t>>1)*3 if t<4 else (12 if t<6 else 15))

def adjacent(a,b):
    return abs(a%4-b%4)+abs(a//4-b//4)==1

def flood(cells,z):
    visited = {z}
    while True:
        new = {p for p in cells if any(adjacent(p,q) for q in visited)}
        if new<=visited:
            return visited
        visited |= new

def canonical(group):
    for_t = []
    for t in range(8):
        g = {transform(i,t) for i in group}
        if 15 not in g and transform(15,t) in flood(set(range(16))-g,15):
            for_t.append((''.join('%x'%p for p in sorted(g)),t))
    return min(for_t)

def catalogue(k=5,connected=True):
    groups = {}
    for cells in combinations(range(15),k):
        if connected and len(flood(cells,cells[0]))!=k:
            continue
        groups[frozenset(cells)] = canonical(cells)
    return groups

def partitions(groups):
    allcells = frozenset(range(15))
    out = []
    for a in groups:
        if 0 in a:
            for b in groups:
                if min(b) in a or a&b:
                    continue
                c = allcells-a-b
                if c in groups and min(b)<min(c):
                    out.append((a,b,c))
    return out

if __name__=='__main__':
    groups = catalogue()
    parts = partitions(groups)
    print(len(groups),len(parts),Counter(x for x,t in groups.values()))
    for div in parts:
        if tuple(sorted(sorted(g) for g in div))<=tuple(sorted(sorted(map(transpose,g)) for g in div)):
            print(' '.join(''.join('%x'%x for x in sorted(g)) for g in div),
                  ' '.join('%s:%s'%groups[g] for g in div))
