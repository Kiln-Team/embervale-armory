import json, struct, numpy as np
def rd(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; c = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4, 'MAT4': 16}[a['type']]; return np.frombuffer(B, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], c)
    q = j['meshes'][0]['primitives'][0]; A = q['attributes']; return j, {**{k: acc(v) for k, v in A.items()}, 'idx': acc(q['indices']).reshape(-1, 3), 'ibm': acc(j['skins'][0]['inverseBindMatrices']) if j.get('skins') else None}
