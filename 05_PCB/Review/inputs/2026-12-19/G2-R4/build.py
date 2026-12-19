"""Generate only a new project copy, never overwrite R3."""
from pathlib import Path
import sys,shutil
src=Path(__file__).resolve().parent.parent/'G2-R3/Numpad-V1'
dest=Path(sys.argv[1])
shutil.copytree(src,dest)
p=dest/'sch/Schematic1/02_USB_IO.esch2'
s=p.read_bytes().decode()
assert s.count('340fa9cd8f891a2a')==3
s=s.replace('340fa9cd8f891a2a','4f317ec110410abc').replace('EC11E15244G1_ALPS_G2','EC11E15244G1_ALPS_R4')
a=s.index('4f317ec110410abc')
b=s.index('{"type":"DOCHEAD"',a)
block=s[a:b]
for old,new,n in [('118.11,"height":59.056','161.41732,"height":59.056',2),
                  ('157.48,"height":90.551','200.78740,"height":90.551',2),
                  ('-75.659','-112.202',1),('-75.662','-112.202',1),
                  ('95.349','131.892',1),('95.352','131.892',1)]:
    assert block.count(old)==n,old
    block=block.replace(old,new)
p.write_bytes((s[:a]+block+s[b:]).encode())
