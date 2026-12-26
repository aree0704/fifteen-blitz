"""Expand a small batch from the deepest end of the waiting list."""
import os
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ['MODE']='expanded'
from pages import A,B,C,D,E,F,steps,initial,run

size=int(os.getenv('CHUNK','16'))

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
            batch=queue[-size:]
            del queue[-size:]
            passed=[]
            for node in batch:
                state,edge,x,y,u,v,depth,spent=node
                left=slack-spent
                if (A[x>>40]+B[x>>20&1048575]+C[x&1048575]>left or
                    A[y>>40]+B[y>>20&1048575]+C[y&1048575]>left or
                    D[u>>40]+E[u>>20&1048575]+F[u&1048575]>left or
                    D[v>>40]+E[v>>20&1048575]+F[v&1048575]>left):
                    buckets[depth].append(node)
                elif seen.get(x,unseen)>depth:
                    if depth>=bound-1:
                        return bound
                    seen[x]=depth
                    passed.append(node)
            queue.extend([(state^ds,e,x^dx,y^dy,u^du,v^dv,depth+1,spent+up)
                          for state,edge,x,y,u,v,depth,spent in passed
                          for e,k,delta in moves[edge]
                          for up,dx,dy,du,dv,ds in (delta[state>>k&15],)])
        bound+=2
        slack+=1
        for row in buckets:
            queue.extend(row)
            row.clear()

if __name__=='__main__':
    run(solve)
