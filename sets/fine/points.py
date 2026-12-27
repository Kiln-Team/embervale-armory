"""python fine/points.py [piece]: how many points each finished piece has (the game's limit is 65,535)"""
import glob, json, struct, sys
for f in sorted(glob.glob('*_f/glb/*.glb')):
    if len(sys.argv) > 1 and sys.argv[1] not in f.split('glb')[1]: continue
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); c = sum(j['accessors'][p['attributes']['POSITION']]['count'] for m in j['meshes'] for p in m['primitives'])
    if c > 45000: print(f.replace('\\', '/').replace('/glb/', ' '), c, 'TOO MANY' if c > 65535 else '')
