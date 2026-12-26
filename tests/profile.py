"""Measure compile, setup and uninstrumented search. Count expansions separately."""
from pathlib import Path
from statistics import median
from time import process_time_ns as now
import sys
from run_public import files, examples, work

def load(path):
    t = now()
    code = compile(path.read_bytes(),str(path),'exec')
    u = now()
    env = dict(__name__='profile',__file__=str(path.resolve()))
    exec(code,env)
    return env,(u-t)/1e6,(now()-u)/1e6

class Meter:
    def __init__(self, steps):
        self.steps = steps
        self.n = 0

    def __getitem__(self, index):
        self.n += 1
        return self.steps[index]

def measure(path,inputs,rounds):
    results = [load(path)[1:] for _ in range(rounds)]
    print('compile, setup ms',*map(median,zip(*results)))
    env,*_ = load(path)
    solve = env['solve']
    steps = env['steps']
    total = nodes = 0
    print('file board d expanded cpu_us ns/expanded')
    for src,expected in inputs:
        values = list(map(int,src.read_bytes().split()))
        boards = [values[i:i+16] for i in range(0,len(values),16)]
        for i,(board,d) in enumerate(zip(boards,map(int,expected.read_bytes().split()),strict=True)):
            elapsed = []
            for _ in range(rounds):
                t = now()
                result = solve(board)
                elapsed.append(now()-t)
                assert result==d
            cpu = median(elapsed)
            counter = Meter(steps)
            env['steps'] = counter
            assert solve(board)==d
            env['steps'] = steps
            n = counter.n
            total += cpu
            nodes += n
            print(src.stem,i,d,n,round(cpu/1000,2),round(cpu/max(1,n)))
    print('mean search ms/file, nodes/file, ns/node',total/len(inputs)/1e6,nodes/len(inputs),total/max(1,nodes))

if __name__=='__main__':
    cases = files(examples)
    if len(sys.argv)>3:
        cases = files(work/sys.argv[3])[:int(sys.argv[4])]
    measure(Path(sys.argv[1]),cases,int(sys.argv[2]))
