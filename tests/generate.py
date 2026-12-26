"""Build a reproducible corpus with a work proxy, then obtain independent distances."""
from pathlib import Path
from random import Random
from subprocess import Popen, PIPE, run
import sys

goal = tuple(range(1, 16)) + (0,)
def distance(x, y):
    return abs(x//4-y//4) + abs(x%4-y%4)

adj = [[j for j in range(16) if distance(i,j)==1] for i in range(16)]
def move(b, z, p):
    a = list(b)
    a[z], a[p] = a[p], a[z]
    return tuple(a)

def plain(b):
    return sum(distance(i,t-1) for i,t in enumerate(b) if t)

def ask(b, mode='h'):
    print(mode, *b, file=engine.stdin, flush=True)
    return list(map(int, engine.stdout.readline().split()))

def natural():
    a = list(goal)
    rng.shuffle(a)
    inv = sum(t>v>0 for i,t in enumerate(a) for v in a[i+1:])
    if (inv+a.index(0)//4)%2==0:
        i,j = a.index(1), a.index(2)
        a[i],a[j] = a[j],a[i]
    return tuple(a)

def walk():
    b,z,old = goal,15,-1
    for _ in range(rng.randint(25,100)):
        p = rng.choice([i for i in adj[z] if i!=old])
        b,z,old = move(b,z,p),p,z
    return b

def astray(h):
    b,z,old = goal,15,-1
    steps = rng.randint(15,42)
    back = rng.randint(3,9)
    for i in range(steps+back):
        options = [p for p in adj[z] if p!=old]
        rng.shuffle(options)
        for p in options:
            a = move(b,z,p)
            if h(a)==min(i+1,2*steps-i-1):
                b,z,old = a,p,z
                break
        else:
            if i>=steps+3:
                return b,i
            return None,0
    return b,steps+back

def candidate(kind):
    while True:
        target = None
        if kind<2:
            b = natural()
            if kind==0 and (plain(b)<40 or ask(b)[0]<48):
                continue
        elif kind==2:
            b = walk()
        else:
            b,target = astray(plain if kind==3 else lambda a: ask(a)[0])
        if not b or b in used:
            continue
        d,w = ask(b,'s')
        if 60<=w<=16000 and 0<=d<=60 and (target is None or target==d) and (kind or d>=55):
            used.add(b)
            return b,d,w,kind

def pack(folder, cases):
    folder.mkdir(parents=True,exist_ok=True)
    boards = []
    for i,group in enumerate(cases):
        dest = folder/f'b{i:04}.in'
        with dest.open('w') as out:
            for b,d,w,k in group:
                boards.append((b,d,w,k))
                for j in range(0,16,4):
                    print(*b[j:j+4],file=out)
    content = ''.join(' '.join(map(str,b))+'\n' for b,*_ in boards)
    answers = run(['.work/oracle'], input=content, text=True, capture_output=True, check=True)
    assert list(map(int,answers.stdout.split()))==[d for _,d,_,_ in boards]
    start = 0
    for i,group in enumerate(cases):
        (folder/f'b{i:04}.out').write_text(''.join(f'{d}\n' for _,d,_,_ in group))
        start += len(group)
    (folder/'stats').write_text(''.join(f'{k} {d} {w}\n' for _,d,w,k in boards))
    print(folder,len(boards),sum(d>=55 for _,d,_,_ in boards),'long',flush=True)

def shallow():
    levels = [[goal]]
    reached = {goal}
    for _ in range(12):
        nxt = []
        for b in levels[-1]:
            z = b.index(0)
            for p in adj[z]:
                a = move(b,z,p)
                if a not in reached:
                    reached.add(a)
                    nxt.append(a)
        levels.append(nxt)
    items = [(b,d,0,5) for d,l in enumerate(levels) for b in l]
    pack(Path('.work/near'),[items[i:i+14] for i in range(0,len(items),14)])

def edges():
    # One blank per square along exact monotone paths from the goal. Include
    # repeated boards, row boundaries and a longer perimeter walk.
    examples=[]
    for p in range(16):
        b,z=goal,15
        while z!=p:
            j=z-1 if z%4!=p%4 else z-4
            b,z=move(b,z,j),j
        examples.append((b,plain(b),0,6))
    around=goal
    for j in (14,13,12,8,4,0,1,2,3,7,11,15):
        around=move(around,around.index(0),j)
    ring=(around,12,0,6)
    pack(Path('.work/edges'),[[examples[0]],examples[:14],examples[14:],
                               [ring,examples[-1]]*7,[examples[-1]]*14])

if __name__=='__main__':
    if sys.argv[1]=='near':
        shallow()
    elif sys.argv[1]=='edges':
        edges()
    else:
        rng = Random(int(sys.argv[2]))
        used = set()
        cases = []
        with Popen(['.work/filter'],stdin=PIPE,stdout=PIPE,text=True) as engine:
            for i in range(int(sys.argv[3])):
                kinds = [0,1,1,1,1,1,2,2,3,4]+[1,2,3,4][:i%5]
                rng.shuffle(kinds)
                cases.append([candidate(k) for k in kinds])
                if i%5==4:
                    print(i+1,flush=True)
            engine.stdin.close()
        pack(Path('.work')/sys.argv[1],cases)
