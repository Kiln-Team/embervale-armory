import numpy as np,sys; from PIL import Image
A,B,p=sys.argv[1:4]
for f in ("base_color","normal","metallic","roughness"):
    a,b=(np.asarray(Image.open(d+f"/tex_src/{p}/{f}.png")).astype(int) for d in (A,B)); e=np.abs(a-b); e=e.max(-1) if e.ndim>2 else e; print(p,f,a.shape,b.shape,"over 4: %.4f over 30: %.4f"%((e>4).mean(),(e>30).mean()))
