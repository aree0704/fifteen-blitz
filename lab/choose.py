"""Create experiment lists from connected divisions, and identify table reuse."""
from shapes import canonical, catalogue, partitions, transpose
import sys
from itertools import combinations

def describe(div):
    return ','.join(''.join('%x'%i for i in sorted(s)) for s in div)

def choices():
    groups = catalogue()
    for div in partitions(groups):
        mirror = sorted(sorted(map(transpose,s)) for s in div)
        if sorted(sorted(s) for s in div)<=mirror:
            yield describe(div),{groups[s][0] for s in div}

if __name__=='__main__':
    choices_by_name=dict(choices())
    with open(sys.argv[1]) as f:
        ranked = sorted((int(row[0]),row[-1]) for line in f if (row:=line.split()))
    order = [s for score,s in ranked[:int(sys.argv[2])]]
    for extra in sys.argv[5:]:
        if extra not in order:
            order.append(extra)
    for selected in combinations(order,int(sys.argv[3])):
        names=set.union(*(choices_by_name[s] for s in selected))
        if len(names)<=int(sys.argv[4]):
            print(*selected)
