"""Compare updating a single group with recomputing, including safe skips."""
import sys
import os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ['MODE']='expanded'
from pages import steps as moves,initial,A,B,C,D,E,F,run

method=os.getenv('UPDATE','delta')
steps=[]
for row in moves if method=='delta' else ():
    extended=[]
    for e,k,delta in row:
        group=[None]
        for up,dx,dy,du,dv,ds in delta[1:]:
            terms=[]
            for mask,tables in zip((dx,dy,du,dv),((C,B,A),(C,B,A),(F,E,D),(F,E,D))):
                i=(mask.bit_length()-1)//20
                terms.append((tables[i],20*i,mask>>20*i))
            group.append((up,dx,dy,du,dv,ds,*terms))
        extended.append((e,k,group))
    steps.append(extended)

def delta_search(tiles):
    state,edge,x,y,u,v,bound=initial(tiles)
    h1=A[x>>40]+B[x>>20&1048575]+C[x&1048575]
    h2=A[y>>40]+B[y>>20&1048575]+C[y&1048575]
    h3=D[u>>40]+E[u>>20&1048575]+F[u&1048575]
    h4=D[v>>40]+E[v>>20&1048575]+F[v&1048575]
    slack=max(h1,h2,h3,h4)
    bound+=2*slack
    queue=[(state,edge,x,y,u,v,0,0,h1,h2,h3,h4)]
    seen={}
    while True:
        buckets=[[] for _ in range(bound+1)]
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,g,cost,h1,h2,h3,h4=node
            left=slack-cost
            if h1>left or h2>left or h3>left or h4>left:
                buckets[g].append(node)
                continue
            if seen.get(x,100)<=g:
                continue
            if g>=bound-1:
                return bound
            seen[x]=g
            g+=1
            for e,k,delta in steps[edge]:
                up,dx,dy,du,dv,ds,r1,r2,r3,r4=delta[state>>k&15]
                table,shift,mask=r1
                pos=x>>shift&1048575
                a=h1-table[pos]+table[pos^mask]
                table,shift,mask=r2
                pos=y>>shift&1048575
                b=h2-table[pos]+table[pos^mask]
                table,shift,mask=r3
                pos=u>>shift&1048575
                c=h3-table[pos]+table[pos^mask]
                table,shift,mask=r4
                pos=v>>shift&1048575
                d=h4-table[pos]+table[pos^mask]
                queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,g,cost+up,a,b,c,d))
        bound+=2
        slack+=1
        for row in buckets:
            queue.extend(row)
            row.clear()

def skip_search(tiles):
    state,edge,x,y,u,v,bound=initial(tiles)
    queue=[(state,edge,x,y,u,v,0,0,100,100,100,100)]
    seen={}
    slack=0
    while True:
        buckets=[[] for _ in range(bound+1)]
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,g,cost,h1,h2,h3,h4=node
            left=slack-cost
            # A carried upper bound may discharge a test, never prune.
            if ((h1>left and (h1:=A[x>>40]+B[x>>20&1048575]+C[x&1048575])>left) or
                (h2>left and (h2:=A[y>>40]+B[y>>20&1048575]+C[y&1048575])>left) or
                (h3>left and (h3:=D[u>>40]+E[u>>20&1048575]+F[u&1048575])>left) or
                (h4>left and (h4:=D[v>>40]+E[v>>20&1048575]+F[v&1048575])>left)):
                buckets[g].append(node)
                continue
            if seen.get(x,100)<=g:
                continue
            if g>=bound-1:
                return bound
            seen[x]=g
            g+=1
            for e,k,delta in moves[edge]:
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,g,cost+up,
                              h1+3,h2+3,h3+3,h4+3))
        slack+=1
        bound+=2
        for row in buckets:
            queue.extend(row)
            row.clear()

def rank(tiles):
    state,edge,x,y,u,v,bound=initial(tiles)
    queue=[(state,edge,x,y,u,v,0,0)]
    seen={}
    slack=0
    stats=[0]*16
    while True:
        buckets=[[] for _ in range(bound+1)]
        while queue:
            node=queue.pop()
            state,edge,x,y,u,v,g,cost=node
            left=slack-cost
            failures=((A[x>>40]+B[x>>20&1048575]+C[x&1048575]>left) +
                      2*(A[y>>40]+B[y>>20&1048575]+C[y&1048575]>left) +
                      4*(D[u>>40]+E[u>>20&1048575]+F[u&1048575]>left) +
                      8*(D[v>>40]+E[v>>20&1048575]+F[v&1048575]>left))
            stats[failures]+=1
            if failures:
                buckets[g].append(node)
            elif seen.get(x,100)>g:
                if g>=bound-1:
                    return stats
                seen[x]=g
                for e,k,delta in moves[edge]:
                    up,dx,dy,du,dv,ds=delta[state>>k&15]
                    queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,g+1,cost+up))
        slack+=1
        bound+=2
        for row in buckets:
            queue.extend(row)
            row.clear()

solve=skip_search if method=='skip' else delta_search
if __name__=='__main__':
    if method=='rank':
        from itertools import permutations
        stats=[0]*16
        for line in sys.stdin:
            result=rank(list(map(int,line.split()[1:])))
            stats=[x+y for x,y in zip(stats,result)]
        print(stats)
        print([sum(n for i,n in enumerate(stats) if i&bit) for bit in (1,2,4,8)])
        def reads(mask,order):
            return next((i+1 for i,bit in enumerate(order) if mask&bit),4)
        print(sorted((sum(n*reads(i,p) for i,n in enumerate(stats)),p) for p in permutations([1,2,4,8])))
    else:
        run(solve)
