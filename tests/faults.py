"""Alternate fresh processes, checking results and reporting gross minor faults."""
from run_public import files, examples, work, validate, environment
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
import os
import sys

def measure(program,env):
    args=[sys.executable,'-P','-s',str(program.resolve())]
    pid=os.posix_spawn(args[0],args,env)
    _,status,u=os.wait4(pid,0)
    if status:
        sys.exit(status)
    return (u.ru_utime+u.ru_stime)*1000, u.ru_stime*1000, u.ru_minflt

null=work/'empty.py'
null.write_bytes(b'')
scripts=[null,*map(Path,sys.argv[2:])]
cases=files(examples)
rows={p:[[] for _ in cases] for p in scripts}
with TemporaryDirectory(dir=work) as folder:
    target=Path(folder)
    for rep in range(int(sys.argv[1])):
        for j,(src,expected) in enumerate(cases):
            with TemporaryDirectory(dir=work) as tmp:
                env=environment(src,Path(tmp),target)
                for p in scripts[::1 if (rep+j)%2 else -1]:
                    out=target/expected.name
                    out.unlink(missing_ok=True)
                    rows[p][j].append(measure(p,env))
                    if p!=null:
                        validate(out,expected)
print('net total CPU ms | system ms | gross faults | CPU ms by file')
for p,groups in rows.items():
    cpu,system,faults=zip(*[tuple(map(mean,zip(*g))) for g in groups])
    if p==null:
        base=cpu
    else:
        cpu=[a-b for a,b in zip(cpu,base)]
    print(p,round(sum(cpu),1),round(sum(system),1),'|',*map(round,faults),'|',*map(round,cpu))
