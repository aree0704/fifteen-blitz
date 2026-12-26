import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

root = Path(__file__).resolve().parents[1]
examples = root/'tests'/'examples'
work = root/'.work'
work.mkdir(exist_ok=True)

def files(folder):
    if folder.resolve()==examples:
        paths = sorted((folder/'input').glob('*.in'))
        if len(paths)!=7 or any(not (folder/'reference'/p.with_suffix('.out').name).is_file() for p in paths):
            sys.exit('Copy the kit examples directory (input and reference) to tests/examples/.')
        return [(p,folder/'reference'/p.with_suffix('.out').name) for p in paths]
    paths = sorted(folder.glob('*.in'))
    if not paths:
        sys.exit(f'No inputs in {folder}. Run tests/generate.py first.')
    return [(p,p.with_suffix('.out')) for p in paths]

def environment(src, folder, output):
    (folder/src.name).write_bytes(src.read_bytes())
    return dict(os.environ,MAKEFUN_INPUT_DIR=str(folder.resolve()),
                MAKEFUN_OUTPUT_DIR=str(output.resolve()))

def validate(path, expected):
    data = path.read_bytes()
    if data.rstrip(b'\n')!=expected.read_bytes().rstrip(b'\n'):
        sys.exit(f'{path.name} differs from {expected}')
    return data

def check(program, folder, repeats, output):
    output.mkdir(parents=True,exist_ok=True)
    count = 0
    worst = (0,'')
    for src,answer in files(folder):
        path = output/answer.name
        previous = None
        for _ in range(repeats):
            with tempfile.TemporaryDirectory(dir=work) as temp:
                directory = Path(temp)
                env = environment(src,directory,output)
                path.unlink(missing_ok=True)
                start = time.perf_counter()
                subprocess.run([sys.executable,'-P','-s',program.resolve()],env=env,cwd=directory,check=True)
                worst = max(worst,(time.perf_counter()-start,src.name))
                data = validate(path,answer)
                if previous is not None and previous!=data:
                    sys.exit(f'{src.name} outputs differ')
                previous = data
        count += len(data.splitlines())
    print(folder.name,count,'boards x',repeats,'OK, max wall',worst,flush=True)

if __name__=='__main__':
    program = Path(sys.argv[1]) if len(sys.argv)>1 else root/'main.py'
    targets = [Path(x) for x in sys.argv[2:]] or [examples]
    for folder in targets:
        check(program,folder,2,Path(os.getenv('MAKEFUN_OUTPUT_DIR',root/'out')))
