"""Evaluate one or two slides per expansion with optional intermediate bounds."""
import os
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ['MODE']='sized'
from pages import A,B,C,D,E,F,steps,initial,run

checks=int(os.getenv('CHECKS','0'))

def solve(tiles):
    state,edge,x,y,u,v,bound=initial(tiles)
    slack=0
    queue=[(state,edge,x,y,u,v,0,0)]
    seen={}
    moves=steps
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
            if depth>=bound-1:
                return bound
            seen[x]=depth
            if depth&1:
                for e,k,delta in moves[edge]:
                    up,dx,dy,du,dv,ds=delta[state>>k&15]
                    queue.append((state^ds,e,x^dx,y^dy,u^du,v^dv,depth+1,spent+up))
                continue
            depth+=2
            for e,k,delta in moves[edge]:
                up,dx,dy,du,dv,ds=delta[state>>k&15]
                a,b,c,d,s,w=x^dx,y^dy,u^du,v^dv,state^ds,spent+up
                if checks and (A[a>>40]+B[a>>20&1048575]+C[a&1048575]>slack-w or
                               checks>=2 and A[b>>40]+B[b>>20&1048575]+C[b&1048575]>slack-w or
                               checks>=3 and D[c>>40]+E[c>>20&1048575]+F[c&1048575]>slack-w or
                               checks>=4 and D[d>>40]+E[d>>20&1048575]+F[d&1048575]>slack-w):
                    buckets[depth-1].append((s,e,a,b,c,d,depth-1,w))
                    continue
                for j,h,change in moves[e]:
                    more,i1,i2,i3,i4,board=change[state>>h&15]
                    queue.append((s^board,j,a^i1,b^i2,c^i3,d^i4,depth,w+more))
        bound+=2
        slack+=1
        for row in buckets:
            queue.extend(row)
            row.clear()

if __name__=='__main__':
    run(solve)
