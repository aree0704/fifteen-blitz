"""Paired net process CPU, with a t interval over repeated complete sweeps."""
import os
import statistics as stats
import sys
import tempfile
import time
from pathlib import Path
from run_public import files, environment, validate, examples, work

def measure(program,env,folder):
    args = [sys.executable,'-P','-s',str(program.resolve())]
    start = time.perf_counter()
    pid = os.posix_spawn(args[0],args,env)
    _,status,u = os.wait4(pid,0)
    elapsed = time.perf_counter()-start
    if status:
        sys.exit(f'{program} failed {status}')
    return (u.ru_utime+u.ru_stime)*1000,elapsed*1000

def interval(samples):
    n=len(samples)
    t=[0,0,12.707,4.303,3.183,2.777,2.571,2.447,2.365,2.307,2.263][n] if n<=10 else (2.229 if n<=30 else 2.043)
    return '%.3f ± %.3f'%(stats.mean(samples),t*stats.stdev(samples)/n**0.5 if n>1 else 0)

def compare(a,b,rounds,suites):
    null = work/'empty.py'
    null.write_bytes(b'')
    print('CPUs',os.sched_getaffinity(0),a,b,rounds,'sweeps')
    with tempfile.TemporaryDirectory(dir=work) as temp:
        output = Path(temp)
        for name,inputs in suites:
            samples = []
            worst = [(0,''),(0,'')]
            for r in range(rounds):
                row = [0.,0.,0.]
                for i,(src,expected) in enumerate(inputs):
                    with tempfile.TemporaryDirectory(dir=work) as directory:
                        env = environment(src,Path(directory),output)
                        first = (r+i)%2
                        for j in [first,2,1-first]:
                            path = output/expected.name
                            path.unlink(missing_ok=True)
                            cpu,wall = measure((a,b,null)[j],env,output)
                            if j!=2:
                                validate(path,expected)
                                worst[j] = max(worst[j],(wall,src.name))
                            row[j] += cpu/len(inputs)
                x,y,z = row
                samples.append((x-z,y-z,x-y,z))
            print(name,len(inputs),'net A, net B, paired A-B, null ms/file',
                  *(interval(col) for col in zip(*samples)),'max wall',worst,flush=True)

if __name__=='__main__':
    if len(os.sched_getaffinity(0))!=1:
        cpu = str(min(os.sched_getaffinity(0)))
        os.execvp('taskset',['taskset','-c',cpu,sys.executable,*sys.argv])
    a,b = map(Path,sys.argv[1:3])
    rounds = int(sys.argv[3]) if len(sys.argv)>3 else 9
    suites = [('public',files(examples))]
    for arg in sys.argv[4:] or ['train:15']:
        name,_,size = arg.partition(':')
        if name=='practice':
            suites.append((name,files(examples)[2:]))
        else:
            suites.append((name,files(work/name)[:int(size) if size else None]))
    compare(a,b,rounds,suites)
