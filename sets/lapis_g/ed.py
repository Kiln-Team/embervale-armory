import sys; sys.path.insert(0,'lapis_g')
from sub import sub
def edit(f,fn):
    t=open(f,encoding='utf8').read(); u=fn(t); assert t!=u,f; open(f,'w',encoding='utf8',newline='\n').write(u)
def one(t,a,b): assert t.count(a)==1,(t.count(a),a); return t.replace(a,b)
