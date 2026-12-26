"""Export d and the sixteen tile values, one case per line."""
from run_public import files,examples,work
import sys
for arg in sys.argv[1:]:
    name,_,size = arg.partition(':')
    cases = files(examples if name=='public' else work/name)
    for src,ref in cases[:int(size) if size else None]:
        nums = src.read_text().split()
        for i,d in enumerate(ref.read_text().split()):
            print(d,*nums[i*16:i*16+16])
