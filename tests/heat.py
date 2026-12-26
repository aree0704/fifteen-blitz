"""Paired fresh processes inside runsc, using the cumulative child CPU clock."""
import os
import sys
import resource
import tempfile
import time

def child_ms():
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    return (usage.ru_utime+usage.ru_stime)*1000

def interval(values):
    n=len(values)
    avg=sum(values)/n
    variance=sum((value-avg)**2 for value in values)/(n-1)
    critical={3:4.303,4:3.183,5:2.777,6:2.571,7:2.447,8:2.365,9:2.307,10:2.263,
              11:2.229,13:2.179,15:2.145,21:2.086,31:2.043,41:2.022,51:2.009,61:2.001,81:1.991}
    t=critical[max(k for k in critical if k<=n)]
    return '%.3f ± %.3f'%(avg,t*(variance/n)**0.5)

def compare(label,count,inputs,answers,scripts):
    names=sorted(name for name in os.listdir(inputs) if name.endswith('.in'))
    cases=[]
    for name in names:
        dest=name[:-3]+'.out'
        with open(os.path.join(inputs,name),'rb') as f:
            payload=f.read()
        with open(os.path.join(answers,dest),'rb') as f:
            cases.append((name,dest,payload,f.read().rstrip(b'\n')))
    results=[]
    peak=[(0,''),(0,'')]
    raw=[]
    for iteration in range(count):
        cpu=[0.,0.,0.]
        for i,(name,dest,payload,answer) in enumerate(cases):
            with tempfile.TemporaryDirectory() as folder:
                inp=folder+'/in'
                out=folder+'/out'
                os.mkdir(inp)
                os.mkdir(out)
                with open(inp+'/'+name,'wb') as f:
                    f.write(payload)
                env=dict(os.environ,MAKEFUN_INPUT_DIR=inp,MAKEFUN_OUTPUT_DIR=out)
                order=(0,1,2) if (i+iteration)%2 else (2,1,0)
                actual=None
                for j in order:
                    argv=[sys.executable,'-P','-s',scripts[j]]
                    start=time.monotonic()
                    mark=child_ms()
                    status=os.spawnve(os.P_WAIT,sys.executable,argv,env)
                    cpu[j]+=child_ms()-mark
                    elapsed=(time.monotonic()-start)*1000
                    if status:
                        sys.exit(f'failed {name} {j} {status}')
                    if j:
                        peak[j-1]=max(peak[j-1],(round(elapsed,2),name))
                        with open(out+'/'+dest,'rb') as f:
                            data=f.read()
                        if data.rstrip(b'\n')!=answer or (actual is not None and data!=actual):
                            sys.exit(f'difference in {name} {j}')
                        actual=data
                        os.unlink(out+'/'+dest)
        z,x,y=cpu
        n=len(names)
        results.append(((x-z)/n,(y-z)/n,(x-y)/n,z/n))
        raw.append((round(z),round(x-z),round(y-z)))
    print(label,count,len(names),'ms/file V1 V2 gain null',*(interval(col) for col in zip(*results)),
          'wall peaks',peak,flush=True)
    print('sweep totals in ms (null, net V1, net V2)',raw,flush=True)

if __name__=='__main__':
    scripts=[os.path.abspath(s) for s in sys.argv[1:4]]
    for arg in sys.argv[4:]:
        label,count=arg.split('=')
        inp,ref=('tests/examples/input','tests/examples/reference') if label=='public' else ('.work/'+label,)*2
        compare(label,int(count),inp,ref,scripts)
