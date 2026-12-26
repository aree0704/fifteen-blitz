"""Render dense byte tables into single-line text for the baseline."""
from pathlib import Path
from binascii import b2a_base64
from zlib import compress
import sys

def palette(names):
    """Store six simultaneous admissible excesses as a single code."""
    from collections import Counter
    arrays = list(map(dense,names))
    counts = Counter(zip(*arrays,strict=True))
    common = [row for row,n in counts.most_common(256)]
    codes = {row:i for i,row in enumerate(common)}
    lost = 0
    for row,n in counts.items():
        if row not in codes:
            valid = (item for item in common if all(a<=b for a,b in zip(item,row)))
            lower = max(valid,key=sum)
            codes[row] = codes[lower]
            lost += n*(sum(row)-sum(lower))
    packed = bytes(map(codes.__getitem__,zip(*arrays,strict=True)))
    header = b''
    for values,original in zip(zip(*common),arrays,strict=True):
        lut = bytes(values)
        assert all(x<=y for x,y in zip(packed.translate(lut),original,strict=True))
        header += lut
    print('distinct vectors',len(counts),'lost excess',lost)
    return b2a_base64(header)+b2a_base64(compress(packed,9))

def dense(name):
    return (Path('.work')/(name if '.' in name else name+'.dense')).read_bytes()

def render(names):
    data = b''.join(map(dense,names))
    return b2a_base64(compress(data,9))

def quartets(name):
    raw = dense(name)
    values = raw.translate(bytes(min(i,3) for i in range(256)))
    n = len(values)//4
    planes = [int.from_bytes(values[i:i+n],'little') for i in range(0,len(values),n)]
    packed = sum(x<<(2*i) for i,x in enumerate(planes)).to_bytes(n,'little')
    for j in range(4):
        unpack = bytes(i>>(2*j)&3 for i in range(256))
        assert packed.translate(unpack)==values[n*j:n*j+n]
    return b2a_base64(compress(packed,9))

def triple(names):
    fields = list(map(dense,names))
    assert len(fields)==3 and all(max(field)<6 for field in fields)
    packed = bytes(x + 6*y + 36*z for x,y,z in zip(*fields,strict=True))
    encoded = b2a_base64(compress(packed,9))
    for j,field in enumerate(fields):
        lut = bytes(i//(6**j)%6 for i in range(256))
        assert packed.translate(lut)==field
    return encoded

if __name__=='__main__':
    names = sys.argv[2:]
    if names[0]=='palette':
        data = palette(names[1:])
    elif names[0]=='triples':
        data = triple(names[1:4])+triple(names[4:])
        print('encoded lengths',*[len(x) for x in data.splitlines(keepends=True)])
    elif names[0]=='quartets':
        data = b''.join(quartets(name) for name in names[1:])
    elif names[0].endswith('.delta'):
        data = b''.join(render([name]) for name in names)
    else:
        data = render(names)
    Path(sys.argv[1]).write_bytes(data)
