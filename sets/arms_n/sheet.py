"""python sheet.py <out.png> <height> <picture ...>: the pictures beside each other"""
import sys
from PIL import Image
o=sys.argv[1]; I=[Image.open(f).convert("RGB") for f in sys.argv[3:]]; h=int(sys.argv[2]); I=[i.resize((int(i.width*h/i.height),h)) for i in I]; s=Image.new("RGB",(sum(i.width for i in I),h)); x=0
for i in I: s.paste(i,(x,0)); x+=i.width
s.save(o); print(s.size)
