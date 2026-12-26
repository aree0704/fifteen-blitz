"""Compare storage costs of dense, compact and hole-filled byte arrays."""
from pathlib import Path
import sys
import time
import zlib
import binascii
from statistics import median

def test(name, raw):
    packed = binascii.b2a_base64(zlib.compress(raw,5))
    times=[]
    for _ in range(17):
        t = time.process_time_ns()
        decoded = zlib.decompress(binascii.a2b_base64(packed))
        times.append(time.process_time_ns()-t)
        assert decoded==raw
    print(name,len(raw),len(packed),median(times)/1e6,flush=True)

def prepare(name):
    raw = Path('.work',name+'.dense').read_bytes()
    delta = Path('.work',name+'.compact').read_bytes()
    it = iter(delta)
    extra = bytes(next(it) if c!=255 else 0 for c in raw)
    filled = bytearray(raw)
    for i,v in enumerate(raw):
        if v==255:
            filled[i] = filled[i-1]
    return dict(raw=raw,compact=raw.replace(b'\xff',b''),extra=extra,
                filled=filled,delta=delta)

if __name__=='__main__':
    parts = list(map(prepare,sys.argv[1:]))
    for name in parts[0]:
        test(name,b''.join(d[name] for d in parts))
    values=b''.join(d['delta'] for d in parts)
    table=bytes(i%5 for i in range(256))
    encoded=bytes(a+5*b+33 for a,b in zip(values[::2],values[1::2]))
    table=bytes((i-33)%5 for i in range(256))
    high=bytes((i-33)//5%5 for i in range(256))
    times=[]
    for _ in range(17):
        t=time.process_time_ns()
        lo,hi=encoded.translate(table),encoded.translate(high)
        times.append(time.process_time_ns()-t)
        assert lo==values[::2] and hi==values[1::2]
    print('paired',len(encoded),median(times)/1e6)
