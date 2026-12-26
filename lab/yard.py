"""Two-reading 5-5-5 bucket A* baseline."""
import os
import binascii
import zlib

base = os.path.dirname(__file__) + '/../.work/'
raw = zlib.decompress(binascii.a2b_base64(open(base+'yard.txt','rb').read()))
size = 1 << 20
A,B,C = raw[:size],raw[size:2*size],raw[2*size:]
transpose = [i//4+4*(i%4) for i in range(16)]
shift = [0]*16
for i,t in enumerate((1,2,3,4,6,5,9,10,13,14,7,8,11,12,15)):
    shift[t] = 4*(14-i)

def edges(z):
    order = []
    for j in range(16):
        if abs(z//4-j//4)+abs(z%4-j%4)==1:
            changes = [(0,0,0)]
            for t in range(1,16):
                a = (z^j)<<shift[t]
                b = (transpose[z]^transpose[j])<<shift[transpose[t-1]+1]
                changes.append((a,b,t<<(4*z) ^ t<<(4*j)))
            order.append((j,4*j,changes))
    return order

steps = [edges(z) for z in range(16)]

def solve(tiles):
    normal = mirror = board = 0
    for i,t in enumerate(tiles):
        board |= t<<(4*i)
        if t:
            normal |= i<<shift[t]
            mirror |= transpose[i]<<shift[transpose[t-1]+1]
    limit = max(A[normal>>40]+B[(normal>>20)&1048575]+C[normal&1048575],
                A[mirror>>40]+B[(mirror>>20)&1048575]+C[mirror&1048575])
    buckets = [[] for _ in range(82)]
    buckets[limit//2].append((normal,mirror,board,tiles.index(0),-1,0))
    seen = {}
    while True:
        early = []
        deep = [[] for _ in range(limit+1)]
        top = 0
        for node in buckets[limit//2]:
            depth = node[-1]
            if depth<=6:
                early.append(node)
            else:
                deep[depth].append(node)
                if depth>top:
                    top = depth
        buckets[limit//2].clear()
        while early or top:
            if early:
                x,y,state,z,previous,g = early.pop()
            elif deep[top]:
                x,y,state,z,previous,g = deep[top].pop()
            else:
                top -= 1
                continue
            if g==limit:
                return limit
            if seen.get(x,100)<=g:
                continue
            seen[x] = g
            g += 1
            for p,k,changes in steps[z]:
                if p==previous:
                    continue
                dx,dy,ds = changes[state>>k&15]
                u,v = x^dx,y^dy
                a = A[u>>40]+B[(u>>20)&1048575]+C[u&1048575]
                b = A[v>>40]+B[(v>>20)&1048575]+C[v&1048575]
                f = g+(a if a>b else b)
                node = (u,v,state^ds,p,z,g)
                if f>limit:
                    buckets[f//2].append(node)
                elif g<=6:
                    early.append(node)
                else:
                    deep[g].append(node)
                    if g>top:
                        top = g
        limit += 2

if __name__=='__main__':
    folder = os.getenv('MAKEFUN_INPUT_DIR','/input')
    target = os.getenv('MAKEFUN_OUTPUT_DIR','/output')
    name, = os.listdir(folder)
    values = list(map(int,open(folder+'/'+name,'rb').read().split()))
    with open(target+'/'+name[:-3]+'.out','w') as out:
        for offset in range(0,len(values),16):
            print(solve(values[offset:offset+16]),file=out)
