"""Fail-closed physics-only VRM1 audit, parameterized by explicitly allowed spring names."""
import argparse, json, struct, hashlib
from pathlib import Path
def read_glb(path):
    data=Path(path).read_bytes()
    magic,version,length=struct.unpack_from('<4sII',data)
    if magic!=b'glTF' or version!=2 or length!=len(data):raise ValueError('Invalid GLB')
    n,kind=struct.unpack_from('<I4s',data,12)
    if kind!=b'JSON':raise ValueError('Missing JSON')
    m,k=struct.unpack_from('<I4s',data,20+n)
    if k!=b'BIN\0' or 28+n+m!=len(data):raise ValueError('Unexpected chunks')
    return json.loads(data[20:20+n]),data[28+n:],hashlib.sha256(data).hexdigest()
def audit(before,after,allowed):
    a,ab,ah=read_glb(before);b,bb,bh=read_glb(after)
    if ab!=bb:raise ValueError('Binary geometry/texture buffers changed')
    sa=a['extensions'].pop('VRMC_springBone');sb=b['extensions'].pop('VRMC_springBone')
    if a!=b:raise ValueError('Nonphysics JSON changed')
    if {k:v for k,v in sa.items() if k!='springs'}!={k:v for k,v in sb.items() if k!='springs'}:raise ValueError('Collider/group or other spring extension changed')
    if len(sa['springs'])!=len(sb['springs']):raise ValueError('Chain count changed')
    changed=0
    for x,y in zip(sa['springs'],sb['springs']):
        if x==y:continue
        if x.get('name') not in allowed or {k:v for k,v in x.items() if k!='joints'}!={k:v for k,v in y.items() if k!='joints'}:raise ValueError('Unauthorized chain changed')
        if len(x['joints'])!=len(y['joints']):raise ValueError('Changed joint count')
        for q,z in zip(x['joints'],y['joints']):
            if {k:v for k,v in q.items() if k not in ('stiffness','dragForce')}!={k:v for k,v in z.items() if k not in ('stiffness','dragForce')}:raise ValueError('Only stiffness and dragForce changes allowed')
            if q!=z:
                if not (z.get('stiffness',0)>=0 and 0<=z.get('dragForce',0)<=1):raise ValueError('Invalid spring parameters')
                changed+=1
    return {'source_sha256':ah,'candidate_sha256':bh,'binary_exact':True,'nonphysics_json_exact':True,'colliders_groups_exact':True,'changed_joint_settings':changed}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('before');p.add_argument('after');p.add_argument('--allow-spring',action='append',required=True)
    a=p.parse_args();print(json.dumps(audit(a.before,a.after,set(a.allow_spring)),indent=2))
