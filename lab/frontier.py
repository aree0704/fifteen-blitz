"""Explore bucket ordering, deduplication and lazy rechecks of deferred nodes."""
import os
import sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main as base

A,B,C,D,E,F = base.A,base.B,base.C,base.D,base.E,base.F
steps = [[(edge//16,k,delta) for edge,k,delta in base.steps[17*z]] for z in range(16)]
early = int(os.getenv('EARLY','6'))
mode = os.getenv('ORDER','depth')
if os.getenv('NOGC'):
    import gc
    gc.disable()
if mode=='perimeter':
    with open('.work/perimeter','rb') as file:
        near=set(map(int,file.read().split()))

def breadth(state,z,x,y,u,v,bound,slack):
    # All paths in a layer have the same prefix length. A dict keeps one
    # arrival per board and the set contains only strictly earlier layers.
    while True:
        layer={x:(state,z,-1,y,u,v,slack)}
        expanded=set()
        for _ in range(bound):
            expanded.update(layer)
            layer={
                a:(s^ds,p,blank,b,c,d,left)
                for normal,(s,blank,prev,mirror,other,rev,budget) in layer.items()
                for p,k,delta in steps[blank] if p!=prev
                for up,dx,dy,du,dv,ds in (delta[s>>k&15],)
                if (a:=normal^dx) not in expanded
                and A[a>>40]+B[a>>20&1048575]+C[a&1048575]<=(left:=budget-up)
                and A[(b:=mirror^dy)>>40]+B[b>>20&1048575]+C[b&1048575]<=left
                and D[(c:=other^du)>>40]+E[c>>20&1048575]+F[c&1048575]<=left
                and D[(d:=rev^dv)>>40]+E[d>>20&1048575]+F[d&1048575]<=left
            }
            if not layer:
                break
        if layer:
            return bound
        bound+=2
        slack+=1

def postponed(state,z,x,y,u,v,bound,slack):
    queue=[(state,z,-1,x,y,u,v,0,slack)]
    seen={}
    while True:
        waiting=[[] for _ in range(bound+2)]
        while queue:
            state,z,prev,x,y,u,v,g,budget=queue.pop()
            if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>budget or
                A[y>>40]+B[y>>20&1048575]+C[y&1048575]>budget or
                D[u>>40]+E[u>>20&1048575]+F[u&1048575]>budget or
                D[v>>40]+E[v>>20&1048575]+F[v&1048575]>budget):
                waiting[g if g>early else -1].append(
                    (state,z,prev,x,y,u,v,g,budget+1))
                continue
            if seen.get(x,100)<=g:
                continue
            if g==bound:
                return bound
            seen[x]=g
            g+=1
            for p,k,delta in steps[z]:
                if p!=prev:
                    up,dx,dy,du,dv,ds=delta[state>>k&15]
                    queue.append((state^ds,p,z,x^dx,y^dy,u^du,v^dv,g,budget-up))
        bound+=2
        for row in waiting:
            queue.extend(row)

def perimeter(state,z,x,y,u,v,bound,slack):
    queue=[(state,z,-1,x,y,u,v,0,slack)]
    seen={}
    while True:
        waiting=[[] for _ in range(bound+2)]
        while queue:
            state,z,prev,x,y,u,v,g,budget=queue.pop()
            if seen.get(x,100)<=g:
                continue
            if g==bound-10 and state in near:
                return bound
            if (g==bound-10 or
                A[x>>40]+B[x>>20&1048575]+C[x&1048575]>budget or
                A[y>>40]+B[y>>20&1048575]+C[y&1048575]>budget or
                D[u>>40]+E[u>>20&1048575]+F[u&1048575]>budget or
                D[v>>40]+E[v>>20&1048575]+F[v&1048575]>budget):
                waiting[g if g>early else -1].append(
                    (state,z,prev,x,y,u,v,g,budget+1))
                continue
            if g==bound:
                return bound
            seen[x]=g
            g+=1
            for p,k,delta in steps[z]:
                if p!=prev:
                    up,dx,dy,du,dv,ds=delta[state>>k&15]
                    queue.append((state^ds,p,z,x^dx,y^dy,u^du,v^dv,g,budget-up))
        bound+=2
        for row in waiting:
            queue.extend(row)

def bucket(state,z,x,y,u,v,bound,slack):
    queue=[(state,z,-1,x,y,u,v,0,slack)]
    seen={}
    while True:
        waiting=[[] for _ in range(bound+2)]
        while queue:
            state,z,prev,x,y,u,v,g,budget=queue.pop()
            if seen.get(x,100)<=g:
                continue
            if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>budget or
                A[y>>40]+B[y>>20&1048575]+C[y&1048575]>budget or
                D[u>>40]+E[u>>20&1048575]+F[u&1048575]>budget or
                D[v>>40]+E[v>>20&1048575]+F[v&1048575]>budget):
                waiting[g if g>early else -1].append(
                    (state,z,prev,x,y,u,v,g,budget+1))
                continue
            if g==bound:
                return bound
            seen[x]=g
            g+=1
            for p,k,delta in steps[z]:
                if p!=prev:
                    up,dx,dy,du,dv,ds=delta[state>>k&15]
                    queue.append((state^ds,p,z,x^dx,y^dy,u^du,v^dv,g,budget-up))
        bound+=2
        for row in waiting:
            queue.extend(row)

def eager(state,z,x,y,u,v,bound,slack):
    queue=[(state,z,-1,x,y,u,v,0,slack)]
    seen={x:0}
    later={}
    while True:
        while queue:
            state,z,prev,x,y,u,v,g,budget=queue.pop()
            if seen[x]<g:
                continue
            if g==bound:
                return bound
            g+=1
            for p,k,delta in steps[z]:
                if p==prev:
                    continue
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                a=x^dx
                if seen.get(a,100)<=g:
                    continue
                seen[a]=g
                b=y^dy
                c=u^du
                d=v^dv
                h=max(A[a>>40]+B[a>>20&1048575]+C[a&1048575],
                      A[b>>40]+B[b>>20&1048575]+C[b&1048575],
                      D[c>>40]+E[c>>20&1048575]+F[c&1048575],
                      D[d>>40]+E[d>>20&1048575]+F[d&1048575])
                left=budget-up
                if h>left:
                    f=bound+2*(h-left)
                    if f not in later:
                        later[f]=[[] for _ in range(f+2)]
                    later[f][g if g>early else -1].append((state^ds,p,z,a,b,c,d,g,h))
                else:
                    queue.append((state^ds,p,z,a,b,c,d,g,left))
        bound=min(later)
        for row in later.pop(bound):
            queue.extend(row)

def cursor(state,z,x,y,u,v,bound,slack):
    # Record the first failed test. Previously passed tests stay passed.
    queue=[(state,17*z,x,y,u,v,0,0,0)]
    seen={}
    moves=base.steps
    while True:
        waiting=[[] for _ in range(bound+1)]
        while queue:
            state,edge,x,y,u,v,g,spent,index=queue.pop()
            left=slack-spent
            if not index and A[x>>40]+B[x>>20&1048575]+C[x&1048575]>left:
                waiting[g].append((state,edge,x,y,u,v,g,spent,0))
            elif index<=1 and A[y>>40]+B[y>>20&1048575]+C[y&1048575]>left:
                waiting[g].append((state,edge,x,y,u,v,g,spent,1))
            elif index<=2 and D[u>>40]+E[u>>20&1048575]+F[u&1048575]>left:
                waiting[g].append((state,edge,x,y,u,v,g,spent,2))
            elif D[v>>40]+E[v>>20&1048575]+F[v&1048575]>left:
                waiting[g].append((state,edge,x,y,u,v,g,spent,3))
            elif seen.get(x,100)>g:
                if g==bound:
                    return bound
                seen[x]=g
                g+=1
                for e,k,delta in moves[edge]:
                    up,dx,dy,du,dv,ds=delta[state>>k&15]
                    queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,g,spent+up,0))
        bound+=2
        slack+=1
        for row in waiting:
            queue.extend(row)
            row.clear()

def direct(state,z,x,y,u,v,bound,slack):
    # Evaluate while generating children and keep the accepted nodes on a stack.
    queue=[(state,17*z,x,y,u,v,0,0)]
    seen={}
    moves=base.steps
    waiting=[[] for _ in range(bound+1)]
    while True:
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,g,spent=node
            if seen.get(x,100)<=g:
                continue
            if g==bound:
                return bound
            seen[x]=g
            g+=1
            for e,k,delta in moves[edge]:
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                a=x^dx
                b=y^dy
                c=u^du
                d=v^dv
                cost=spent+up
                left=slack-cost
                child=(state^ds,e,a,b,c,d,g,cost)
                if (A[a>>40]+B[a>>20&1048575]+C[a&1048575]>left or
                    A[b>>40]+B[b>>20&1048575]+C[b&1048575]>left or
                    D[c>>40]+E[c>>20&1048575]+F[c&1048575]>left or
                    D[d>>40]+E[d>>20&1048575]+F[d&1048575]>left):
                    waiting[g].append(child)
                else:
                    queue.append(child)
        bound+=2
        slack+=1
        previous=waiting
        waiting=[[] for _ in range(bound+1)]
        for row in previous:
            for node in row:
                state,edge,x,y,u,v,g,spent=node
                left=slack-spent
                if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>left or
                    A[y>>40]+B[y>>20&1048575]+C[y&1048575]>left or
                    D[u>>40]+E[u>>20&1048575]+F[u&1048575]>left or
                    D[v>>40]+E[v>>20&1048575]+F[v&1048575]>left):
                    waiting[g].append(node)
                else:
                    queue.append(node)
            row.clear()

def solve(tiles):
    x=y=u=v=state=md=0
    for i,t in enumerate(tiles):
        state |= t<<(4*i)
        if t:
            a,b,c,d = base.coordinates(t,i)
            x |= a
            y |= b
            u |= c
            v |= d
            md += base.distance(i,t-1)
    slack=max(A[x>>40]+B[x>>20&1048575]+C[x&1048575],
              A[y>>40]+B[y>>20&1048575]+C[y&1048575],
              D[u>>40]+E[u>>20&1048575]+F[u&1048575],
              D[v>>40]+E[v>>20&1048575]+F[v&1048575])
    bound=md+2*slack
    if mode in ('direct','cursor'):
        return globals()[mode](state,tiles.index(0),x,y,u,v,bound,slack)
    if mode in ('bucket','eager','postponed','perimeter','breadth'):
        return globals()[mode](state,tiles.index(0),x,y,u,v,bound,slack)
    current=[(state,tiles.index(0),-1,x,y,u,v,bound,slack)]
    seen={}
    while True:
        waiting=[]
        if mode=='depth':
            current.sort(key=lambda node: 100 if node[-2]+early>=bound else -node[-2])
        elif mode=='layers':
            current.sort(key=lambda node:node[-2])
        elif mode=='fifo':
            current.reverse()
        while current:
            state,z,prev,x,y,u,v,left,budget=current.pop()
            if seen.get(x,100)<=bound-left:
                continue
            if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>budget or
                A[y>>40]+B[y>>20&1048575]+C[y&1048575]>budget or
                D[u>>40]+E[u>>20&1048575]+F[u&1048575]>budget or
                D[v>>40]+E[v>>20&1048575]+F[v&1048575]>budget):
                waiting.append((state,z,prev,x,y,u,v,left+2,budget+1))
                continue
            if not left:
                return bound
            seen[x]=bound-left
            left-=1
            for p,k,delta in steps[z]:
                if p!=prev:
                    up,dx,dy,du,dv,ds=delta[state>>k&15]
                    current.append((state^ds,p,z,x^dx,y^dy,u^du,v^dv,left,budget-up))
        current=waiting
        bound+=2

if __name__=='__main__':
    folder=os.getenv('MAKEFUN_INPUT_DIR','/input')
    output=os.getenv('MAKEFUN_OUTPUT_DIR','/output')
    name,=os.listdir(folder)
    values=list(map(int,open(folder+'/'+name,'rb').read().split()))
    with open(output+'/'+name[:-3]+'.out','w') as out:
        for i in range(0,len(values),16):
            print(solve(values[i:i+16]),file=out)
