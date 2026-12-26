"""Compare upper-bit planes with six or nine databases."""
import os
import gc
from binascii import a2b_base64
from zlib import decompress

gc.disable()
third = os.getenv('THIRD')
location = os.path.dirname(__file__)+'/../.work/'
unpack = [bytes(i>>shift & 3 for i in range(256)) for shift in (0,2,4,6)]

def table(line):
    packed=decompress(a2b_base64(line))
    return b''.join(packed.translate(lut) for lut in unpack)

with open(location+('nine.txt' if third else 'six.txt'),'rb') as stream:
    if third:
        A,B,C,D,E,F,G,H,I=map(table,stream)
    else:
        A,B,C,D,E,F=map(table,stream)

flip=[i%4*4+i//4 for i in range(16)]
groups=['0125637abe489cd','01234589cd67abe']
if third:
    groups.append('023671458c9abde')

def project(tile,p):
    coords=[]
    for order in groups:
        coords.extend((p<<(56-4*order.index(format(tile-1,'x'))),
                       flip[p]<<(56-4*order.index(format(flip[tile-1],'x')))))
    return coords

def md(i,j):
    return abs(i//4-j//4)+abs(i%4-j%4)

steps=[]
for z in range(16):
    neighbors=[]
    for p in range(16):
        if md(p,z)==1:
            delta=[None]+[(int(md(t-1,z)>md(t-1,p)),*project(t,p^z),t<<(4*z)^t<<(4*p))
                          for t in range(1,16)]
            neighbors.append((16*p+z,4*p,delta))
    for prev in range(16):
        steps.append([edge for edge in neighbors if edge[0]//16!=prev])

def four(state,edge,x,y,u,v,bound,slack):
    queue=[(state,edge,x,y,u,v,0,0)]
    seen={}
    while True:
        waiting=[[] for _ in range(bound+1)]
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,g,spent=node
            left=slack-spent
            if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>left or
                A[y>>40]+B[y>>20&1048575]+C[y&1048575]>left or
                D[u>>40]+E[u>>20&1048575]+F[u&1048575]>left or
                D[v>>40]+E[v>>20&1048575]+F[v&1048575]>left):
                waiting[g].append(node)
                continue
            if seen.get(x,100)<=g:
                continue
            if g==bound:
                return bound
            seen[x]=g
            g+=1
            for e,k,delta in steps[edge]:
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,g,spent+up))
        bound+=2
        slack+=1
        for row in waiting:
            queue.extend(row)
            row.clear()

def six(state,edge,x,y,u,v,w,r,bound,slack):
    queue=[(state,edge,x,y,u,v,w,r,0,0)]
    seen={}
    while True:
        waiting=[[] for _ in range(bound+1)]
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,w,r,g,spent=node
            left=slack-spent
            if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>left or
                A[y>>40]+B[y>>20&1048575]+C[y&1048575]>left or
                D[u>>40]+E[u>>20&1048575]+F[u&1048575]>left or
                D[v>>40]+E[v>>20&1048575]+F[v&1048575]>left or
                G[w>>40]+H[w>>20&1048575]+I[w&1048575]>left or
                G[r>>40]+H[r>>20&1048575]+I[r&1048575]>left):
                waiting[g].append(node)
                continue
            if seen.get(x,100)<=g:
                continue
            if g==bound:
                return bound
            seen[x]=g
            g+=1
            for e,k,delta in steps[edge]:
                up,dx,dy,du,dv,dw,dr,ds=delta[state>>k&15]
                queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,w^dw,r^dr,g,spent+up))
        bound+=2
        slack+=1
        for row in waiting:
            queue.extend(row)
            row.clear()

def solve(board):
    state=sum(t<<(4*i) for i,t in enumerate(board))
    m=sum(md(i,t-1) for i,t in enumerate(board) if t)
    positions=[project(t,i) for i,t in enumerate(board) if t]
    packed=list(map(sum,zip(*positions)))
    start=17*board.index(0)
    if third:
        return six(state,start,*packed,m,0)
    return four(state,start,*packed,m,0)

if __name__=='__main__':
    folder=os.getenv('MAKEFUN_INPUT_DIR','/input')
    output=os.getenv('MAKEFUN_OUTPUT_DIR','/output')
    name,=os.listdir(folder)
    values=list(map(int,open(folder+'/'+name,'rb').read().split()))
    with open(output+'/'+name[:-3]+'.out','w') as out:
        for i in range(0,len(values),16):
            print(solve(values[i:i+16]),file=out)
