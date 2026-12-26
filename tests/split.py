"""Attribute process CPU using a fresh interpreter per file, including a null probe."""
import os
import sys
from time import process_time_ns as clock

if sys.argv[1]=='child':
    import builtins
    original=builtins.__import__
    imports=0
    def measure_import(*args,**kwargs):
        global imports
        t=clock()
        module=original(*args,**kwargs)
        imports+=clock()-t
        return module

    program,source,out=sys.argv[2:]
    t0=clock()
    if program!='empty':
        with open(program,'rb') as file:
            code=compile(file.read(),program,'exec')
        t1=clock()
        scope=dict(__file__=program,__name__='probe',__builtins__=dict(vars(builtins),__import__=measure_import))
        exec(code,scope)
        t2=clock()
        with open(source,'rb') as file:
            nums=list(map(int,file.read().split()))
        t3=clock()
        answers=[scope['solve'](nums[i:i+16]) for i in range(0,len(nums),16)]
        t4=clock()
        with open(out,'w') as file:
            print(*answers,sep='\n',file=file)
    else:
        t1=t2=t3=t4=t0
    t5=clock()
    print(t0,t1-t0+imports,t2-t1-imports,t4-t3,t3-t2+t5-t4,t5,flush=True)
    if program!='empty' and '_exit' in code.co_names:
        os._exit(0)
    sys.exit()

from pathlib import Path
from statistics import mean
from run_public import examples,files,work,validate

def measure(program,src,expected):
    out=work/'split.out'
    receive,send=os.pipe()
    args=[sys.executable,'-P','-s',__file__,'child',str(program),str(src),str(out)]
    pid=os.posix_spawn(args[0],args,os.environ,file_actions=[(os.POSIX_SPAWN_DUP2,send,1)])
    os.close(send)
    _,status,u=os.wait4(pid,0)
    assert status==0
    with os.fdopen(receive) as pipe:
        start,compile_time,setup,search,io,end=[int(v)/1e6 for v in pipe.read().split()]
    if program!='empty':
        validate(out,expected)
    total=(u.ru_utime+u.ru_stime)*1000
    return start,compile_time,setup,search,io,total-end,total

a,b=map(lambda arg:Path(arg).resolve(),sys.argv[1:3])
results={a:[],b:[],'empty':[]}
for r in range(int(sys.argv[3])):
    for j,(src,expected) in enumerate(files(examples)):
        for program in ([a,'empty',b] if (j+r)%2 else [b,'empty',a]):
            results[program].append(measure(program,src,expected))
print('start compile+imports tables+setup search io exit total (ms)')
for name,rows in results.items():
    print(name,*(round(mean(col),3) for col in zip(*rows)))
