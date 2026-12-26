"""Memory experiments. MODE selects packed, sized or original allocation."""
import os
import gc
from binascii import a2b_base64
from zlib import decompress

gc.disable()
directory=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mode=os.getenv('MODE','packed')
digits=[bytes(i//place%6 for i in range(256)) for place in (1,6,36)]
filename = '/.work/palette.txt' if mode=='palette' else '/patterns.txt'
with open(directory+filename,'rb') as stream:
    if mode=='palette':
        header=a2b_base64(stream.readline())
        A,B,C,D,E,F=(header[i:i+256] for i in range(0,1536,256))
        T=decompress(a2b_base64(stream.readline()),bufsize=1048576)
    elif mode in ('packed','exact'):
        P,Q=(decompress(a2b_base64(line),bufsize=1048576 if mode=='exact' else 1048577) for line in stream)
        L,M,N=digits
    else:
        size={'exit':16384,'sized':1048577}.get(mode,1048576)
        A,B,F,C,D,E=(packed.translate(digit) for line in stream
                     for packed in (decompress(a2b_base64(line),bufsize=size),)
                     for digit in digits)

transpose=[i%4*4+i//4 for i in range(16)]
first='0125637abe489cd'
second='01234589cd67abe'
offsets=[(56-4*first.index(format(i,'x')),56-4*second.index(format(i,'x'))) for i in range(15)]

def distance(i,j):
    return abs(i//4-j//4)+abs(i%4-j%4)

def coordinates(t,p):
    a,c=offsets[t-1]
    b,d=offsets[transpose[t-1]]
    q=transpose[p]
    return p<<a,q<<b,p<<c,q<<d

def changes(z,p):
    return [None]+[(int(distance(t-1,z)>distance(t-1,p)),*coordinates(t,z^p),
                    (t<<(4*z))^(t<<(4*p))) for t in range(1,16)]

steps=[]
for z in range(16):
    edges=[(16*p+z,4*p,changes(z,p)) for p in range(16) if distance(z,p)==1]
    for previous in range(16):
        steps.append([e for e in edges if e[0]//16!=previous])

def initial(tiles):
    state=x=y=u=v=md=0
    for p,t in enumerate(tiles):
        if t:
            state|=t<<(4*p)
            a,b,c,d=coordinates(t,p)
            x|=a
            y|=b
            u|=c
            v|=d
            md+=distance(p,t-1)
    return state,17*tiles.index(0),x,y,u,v,md

def packed(tiles):
    state,edge,x,y,u,v,bound=initial(tiles)
    slack=0
    queue=[(state,edge,x,y,u,v,0,0)]
    seen={}
    while True:
        buckets=[[] for _ in range(bound+1)]
        unseen=bound+1
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,depth,spent=node
            left=slack-spent
            if (L[P[x>>40]]+M[P[x>>20&1048575]]+L[Q[x&1048575]]>left or
                L[P[y>>40]]+M[P[y>>20&1048575]]+L[Q[y&1048575]]>left or
                M[Q[u>>40]]+N[Q[u>>20&1048575]]+N[P[u&1048575]]>left or
                M[Q[v>>40]]+N[Q[v>>20&1048575]]+N[P[v&1048575]]>left):
                buckets[depth].append(node)
                continue
            if seen.get(x,unseen)<=depth:
                continue
            if depth==bound:
                return bound
            seen[x]=depth
            depth+=1
            for e,k,delta in steps[edge]:
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,depth,spent+up))
        bound+=2
        slack+=1
        for bucket in buckets:
            queue.extend(bucket)
            bucket.clear()

def palette(tiles):
    state,edge,x,y,u,v,bound=initial(tiles)
    slack=0
    queue=[(state,edge,x,y,u,v,0,0)]
    seen={}
    while True:
        buckets=[[] for _ in range(bound+1)]
        unseen=bound+1
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,depth,spent=node
            left=slack-spent
            if (A[T[x>>40]]+B[T[x>>20&1048575]]+C[T[x&1048575]]>left or
                A[T[y>>40]]+B[T[y>>20&1048575]]+C[T[y&1048575]]>left or
                D[T[u>>40]]+E[T[u>>20&1048575]]+F[T[u&1048575]]>left or
                D[T[v>>40]]+E[T[v>>20&1048575]]+F[T[v&1048575]]>left):
                buckets[depth].append(node)
                continue
            if seen.get(x,unseen)<=depth:
                continue
            if depth==bound:
                return bound
            seen[x]=depth
            depth+=1
            for e,k,delta in steps[edge]:
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,depth,spent+up))
        bound+=2
        slack+=1
        for bucket in buckets:
            queue.extend(bucket)
            bucket.clear()

def plain(tiles):
    state,edge,x,y,u,v,bound=initial(tiles)
    slack=0
    queue=[(state,edge,x,y,u,v,0,0)]
    seen={}
    while True:
        buckets=[[] for _ in range(bound+1)]
        unseen=bound+1
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,depth,spent=node
            left=slack-spent
            if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>left or
                A[y>>40]+B[y>>20&1048575]+C[y&1048575]>left or
                D[u>>40]+E[u>>20&1048575]+F[u&1048575]>left or
                D[v>>40]+E[v>>20&1048575]+F[v&1048575]>left):
                buckets[depth].append(node)
                continue
            if seen.get(x,unseen)<=depth:
                continue
            if depth==bound:
                return bound
            seen[x]=depth
            depth+=1
            for e,k,delta in steps[edge]:
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,depth,spent+up))
        bound+=2
        slack+=1
        for bucket in buckets:
            queue.extend(bucket)
            bucket.clear()

def run(solve):
    folder=os.getenv('MAKEFUN_INPUT_DIR','/input')
    output=os.getenv('MAKEFUN_OUTPUT_DIR','/output')
    name,=os.listdir(folder)
    with open(folder+'/'+name,'rb') as f:
        numbers=list(map(int,f.read().split()))
    with open(output+'/'+name[:-3]+'.out','w') as target:
        for offset in range(0,len(numbers),16):
            print(solve(numbers[offset:offset+16]),file=target)
    os._exit(0)

solve={'packed':packed,'exact':packed,'palette':palette}.get(mode,plain)
if __name__=='__main__':
    run(solve)
