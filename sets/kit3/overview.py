"""python kit3/overview.py <set> <piece ...>: the named sheets of a set two by two on one picture, work/all.png"""
import os, sys
from PIL import Image
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", sys.argv[1], "work"); K = sys.argv[2:]; n = len(K); c = 2 if n > 1 else 1; s = Image.new("RGB", (900 * c, 900 * ((n + c - 1) // c)))
for i, k in enumerate(K): f = os.path.join(W, k + "_sheet.png"); f = f if os.path.exists(f) else os.path.join(W, k + "_tex.png"); s.paste(Image.open(f).convert("RGB").resize((900, 900)), (i % c * 900, i // c * 900))
s.save(os.path.join(W, "all.png"))
