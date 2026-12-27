"""python cat.py <out.png> <picture ...>: side by side"""
import sys
from PIL import Image
K=[Image.open(f).convert("RGB") for f in sys.argv[2:]]; n=640; S=Image.new("RGB",(n*len(K),n)); [S.paste(k.resize((n,n),Image.LANCZOS),(i*n,0)) for i,k in enumerate(K)]; S.save(sys.argv[1])
