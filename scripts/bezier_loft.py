"""Artist-authored cubic Bezier guide -> closed variable-profile hair lock.

This pure-Python geometry core has no scene, bpy, NumPy or network dependency.
The optional Blender adapter is loaded only when used. It never generates the
artist's guide placement, claims skinning, or overwrites an input Blender file.
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
import sys

EPS = 1e-10
LAYERS = {'primary','secondary','tertiary'}

def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def scale(a,k): return tuple(x*k for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def length(a): return math.sqrt(dot(a,a))
def unit(a, eps=EPS):
    n=length(a)
    if not math.isfinite(n) or n<=eps:
        raise ValueError('Zero or nonfinite directional vector')
    return scale(a,1/n)
def project_perp(v,t): return sub(v,scale(t,dot(v,t)))
def lerp(a,b,t): return a*(1-t)+b*t
def smoothstep(t): return t*t*(3-2*t)

def vec(value,label):
    if not isinstance(value,(list,tuple)) or len(value)!=3:
        raise ValueError(f'{label}: expected finite XYZ vector')
    if not all(isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x) for x in value):
        raise ValueError(f'{label}: expected finite XYZ vector')
    return tuple(float(x) for x in value)

def scalar(value,label,low=None,high=None):
    if not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value):
        raise ValueError(f'{label}: expected finite numeric value')
    if low is not None and value<=low:
        raise ValueError(f'{label}: must be > {low}')
    if high is not None and value>high:
        raise ValueError(f'{label}: must be <= {high}')
    return float(value)

def integer(value,label,low,high):
    if type(value)!=int or not low<=value<=high:
        raise ValueError(f'{label}: integer must be in {low}..{high}')
    return value

def angle(a,b):
    return math.degrees(math.acos(max(-1.,min(1.,dot(unit(a),unit(b))))))

def cubic(p0,p1,p2,p3,t):
    u=1-t
    return add(add(scale(p0,u*u*u),scale(p1,3*u*u*t)),add(scale(p2,3*u*t*t),scale(p3,t*t*t)))

def derivative(p0,p1,p2,p3,t):
    u=1-t
    return add(add(scale(sub(p1,p0),3*u*u),scale(sub(p2,p1),6*u*t)),scale(sub(p3,p2),3*t*t))

def validate_guide(guide):
    """Return normalized, validated explicit guide. No automatic shape synthesis.

    Each knot includes absolute positions and explicit left/right handles;
    first-left/last-right are preserved for editor import but are not sampled.
    A configurable join-angle gate catches accidental hard kinks.
    """
    if not isinstance(guide,dict):
        raise ValueError('guide must be an object')
    name=guide.get('name')
    if not isinstance(name,str) or not name.strip():
        raise ValueError('name must be a nonempty string')
    if guide.get('layer') not in LAYERS:
        raise ValueError('layer must be primary/secondary/tertiary')
    raw=guide.get('knots')
    if not isinstance(raw,list) or not 2<=len(raw)<=64:
        raise ValueError('at least 2 and at most 64 knots required')
    knots=[]
    for i,k in enumerate(raw):
        if not isinstance(k,dict):
            raise ValueError(f'knot {i}: expected object')
        q={}
        for key in ('co','handle_left','handle_right'):
            q[key]=vec(k.get(key),f'knot {i}.{key}')
        q['half_width']=scalar(k.get('half_width'),f'knot {i}.half_width',0.)
        q['half_thickness']=scalar(k.get('half_thickness'),f'knot {i}.half_thickness',0.)
        q['twist_deg']=scalar(k.get('twist_deg',0.),f'knot {i}.twist_deg')
        knots.append(q)
    up=vec(guide.get('up',(0,0,1)),'up')
    unit(up)
    sec=integer(guide.get('profile_sections',12),'profile_sections',6,128)
    steps=guide.get('steps_per_segment',16)
    if type(steps)==int:
        steps=[integer(steps,'steps_per_segment',4,512)]*(len(knots)-1)
    elif isinstance(steps,list) and len(steps)==len(knots)-1:
        steps=[integer(k,f'steps_per_segment[{i}]',4,512) for i,k in enumerate(steps)]
    else:
        raise ValueError('steps_per_segment must be an integer or one sampling count per segment')
    if (sum(steps)+1)*sec>400000:
        raise ValueError('sampled guide exceeds 400,000 vertices; adjust tessellation')
    exp=scalar(guide.get('section_exponent',1.),'section_exponent',0.249999,4.)
    join_max=scalar(guide.get('max_join_angle_deg',20.),'max_join_angle_deg',-EPS,179.)
    raw_normal=guide.get('normal_profile',{})
    if not isinstance(raw_normal,dict):
        raise ValueError('normal_profile must be an object')
    normal_profile={
        'positive_scale':scalar(raw_normal.get('positive_scale',1.),'normal_profile.positive_scale',0.,4.),
        'negative_scale':scalar(raw_normal.get('negative_scale',1.),'normal_profile.negative_scale',0.,4.),
        'positive_exponent':scalar(raw_normal.get('positive_exponent',1.),'normal_profile.positive_exponent',.249999,4.),
        'negative_exponent':scalar(raw_normal.get('negative_exponent',1.),'normal_profile.negative_exponent',.249999,4.),
        'positive_lateral_bias':scalar(raw_normal.get('positive_lateral_bias',0.),'normal_profile.positive_lateral_bias'),
    }
    if abs(normal_profile['positive_lateral_bias'])>.75:
        raise ValueError('normal_profile.positive_lateral_bias must be within -0.75..0.75')
    interp=guide.get('profile_interp','smooth')
    if interp not in ('smooth','linear'):
        raise ValueError('profile_interp must be smooth or linear')
    cap_uv_atlas=guide.get('cap_uv_atlas',True)
    if type(cap_uv_atlas)!=bool:
        raise ValueError('cap_uv_atlas must be boolean')
    # Strictly separate cusp/kink diagnostics from nominal positive profiles.
    joins=[]
    for i in range(len(knots)-1):
        a,b=knots[i:i+2]
        if length(sub(b['co'],a['co']))<=EPS:
            raise ValueError(f'segment {i}: identical consecutive positions')
        for label,v in (('start',sub(a['handle_right'],a['co'])),
                        ('end',sub(b['co'],b['handle_left']))):
            if length(v)<=EPS:
                raise ValueError(f'segment {i}: {label} tangent handle has zero length')
    for i,k in enumerate(knots[1:-1],1):
        incoming=sub(k['co'],k['handle_left'])
        outgoing=sub(k['handle_right'],k['co'])
        a=angle(incoming,outgoing)
        joins.append(a)
        if a>join_max+1e-9:
            raise ValueError(f'knot {i}: tangent kink {a:.3f} degrees exceeds {join_max:.3f}; edit handles or deliberately set the gate')
    return {'name':name,'layer':guide['layer'],'knots':knots,'up':up,
            'profile_sections':sec,'steps_per_segment':steps,'section_exponent':exp,
            'max_join_angle_deg':join_max,'join_angles_deg':joins,'profile_interp':interp,
            'cap_uv_atlas':cap_uv_atlas,'normal_profile':normal_profile}

def sample_guide(normalized):
    """Sample cubic segments, exact knots once, unit tangent and artist profile."""
    knots=normalized['knots']; samples=[]
    for i,count in enumerate(normalized['steps_per_segment']):
        a,b=knots[i:i+2]
        controls=(a['co'],a['handle_right'],b['handle_left'],b['co'])
        for j in range(count+1):
            if i and j==0:
                continue
            t=j/count
            center=cubic(*controls,t)
            d=derivative(*controls,t)
            if length(d)<=EPS:
                raise ValueError(f'segment {i} sample {j}: cubic derivative degenerates; edit handles or resample')
            tangent=unit(d)
            if j==count and i<len(knots)-2:
                # At a shared knot use bisector of checked incoming/outgoing tangent.
                nxt=unit(sub(b['handle_right'],b['co']))
                tangent=unit(add(tangent,nxt))
            f=smoothstep(t) if normalized['profile_interp']=='smooth' else t
            samples.append({
                'center':center,'tangent':tangent,'segment':i,'t':t,
                'half_width':lerp(a['half_width'],b['half_width'],f),
                'half_thickness':lerp(a['half_thickness'],b['half_thickness'],f),
                'twist_deg':lerp(a['twist_deg'],b['twist_deg'],f)
            })
    arc=[0.]
    for a,b in zip(samples,samples[1:]):
        l=length(sub(b['center'],a['center']))
        if not math.isfinite(l) or l<=EPS:
            raise ValueError('Coincident consecutive sampled rings; edit the guide')
        arc.append(arc[-1]+l)
    for s,l in zip(samples,arc):
        s['arc_length']=l
        s['flow_v']=l/arc[-1]
    return samples

def transport(previous_t,t,side):
    """Rotation-minimizing frame update using minimal tangent rotation."""
    c=max(-1.,min(1.,dot(previous_t,t)))
    k=cross(previous_t,t); sn=length(k)
    if sn<=EPS:
        if c<0:
            raise ValueError('Opposite adjacent tangents: guide cusp or insufficient samples')
        x=side
    else:
        axis=scale(k,1/sn)
        # Rodrigues formula. Do not add artist twist to the transported basis.
        x=add(add(scale(side,c),scale(cross(axis,side),sn)),scale(axis,dot(axis,side)*(1-c)))
    return unit(project_perp(x,t))

def frames(samples,up):
    basis=None; prev=None
    for s in samples:
        t=s['tangent']
        if basis is None:
            p=project_perp(up,t)
            if length(p)<=EPS:
                # Choose least aligned canonical axis deterministically.
                candidates=[(1.,0.,0.),(0.,1.,0.),(0.,0.,1.)]
                ref=min(candidates,key=lambda x:abs(dot(x,t)))
                p=project_perp(ref,t)
            basis=unit(p)
        else:
            basis=transport(prev,t,basis)
        base_normal=unit(cross(t,basis))
        phi=math.radians(s['twist_deg'])
        twisted=unit(add(scale(basis,math.cos(phi)),scale(base_normal,math.sin(phi))))
        s['transport_side']=basis
        s['side']=twisted
        s['normal']=unit(cross(t,twisted))
        prev=t
    return samples

def power_signed(a,p):
    return math.copysign(abs(a)**p,a)

def loft_mesh(guide):
    """Generate mesh and per-face-loop UV arrays. No automatic placement/skin.

    Frame side spans artist half_width. Orthogonal normal spans half_thickness.
    End disks distinct from wall UVs; wall V is cumulative centerline arclength.
    Default end radii are explicitly nonzero to avoid zero-area triangle fans.
    """
    g=validate_guide(guide)
    samples=frames(sample_guide(g),g['up'])
    num=g['profile_sections']; p=g['section_exponent']; rings=len(samples); normal_profile=g['normal_profile']
    vertices=[]; faces=[]; loop_uvs=[]
    for s in samples:
        for j in range(num):
            a=2*math.pi*j/num
            x=power_signed(math.cos(a),p); y=power_signed(math.sin(a),p)
            if y>=0:
                y=normal_profile['positive_scale']*(y**normal_profile['positive_exponent'])*(1+normal_profile['positive_lateral_bias']*x)
            else:
                y=-normal_profile['negative_scale']*((-y)**normal_profile['negative_exponent'])
            xx=x*s['half_width']; yy=y*s['half_thickness']
            vertices.append(add(s['center'],add(scale(s['side'],xx),scale(s['normal'],yy))))
    def wall_v(i): return .1+.8*samples[i]['flow_v'] if g['cap_uv_atlas'] else samples[i]['flow_v']
    for i in range(rings-1):
        v0,v1=wall_v(i),wall_v(i+1)
        for j in range(num):
            k=(j+1)%num
            faces.append((i*num+j,i*num+k,(i+1)*num+k,(i+1)*num+j))
            # UV loops explicitly include u=1 at the seam; no vertex duplication needed.
            u0,u1=j/num,(j+1)/num
            loop_uvs.append(((u0,v0),(u1,v0),(u1,v1),(u0,v1)))
    side_face_count=len(faces)
    caps=(tuple(reversed(range(num))),tuple((rings-1)*num+j for j in range(num)))
    for idx,f in enumerate(caps):
        faces.append(f)
        # End disks consume reserved margins, with circular normalized disk UV.
        cy=.05 if idx==0 else .95
        uv=[]
        for vi in f:
            a=2*math.pi*(vi%num)/num
            uv.append((.5+.04*math.cos(a),cy+.04*math.sin(a)))
        loop_uvs.append(tuple(uv))
    # Curvature/width warning only: actual BVH and visual checks required.
    bend=[]
    for i,(a,b) in enumerate(zip(samples,samples[1:])):
        theta=math.radians(angle(a['tangent'],b['tangent']))
        ds=b['arc_length']-a['arc_length']
        thickness_factor=max(normal_profile['positive_scale']*(1+abs(normal_profile['positive_lateral_bias'])),normal_profile['negative_scale'])
        widest=math.hypot(max(a['half_width'],b['half_width']),max(a['half_thickness'],b['half_thickness'])*thickness_factor)
        if theta>EPS:
            radius=ds/theta
            if radius<=widest:
                bend.append({'ring_pair':[i,i+1], 'estimated_bend_radius':radius,'max_profile_radius':widest})
    # Catch geometric invalidity on an emitted face prior to Blender import.
    for i,f in enumerate(faces):
        v0=vertices[f[0]]
        # Sum fan triangle areas; no false closure check for intentionally nonplanar quads.
        a=sum(length(cross(sub(vertices[f[j]],v0),sub(vertices[f[j+1]],v0)))*.5 for j in range(1,len(f)-1))
        if not math.isfinite(a) or a<=0:
            raise ValueError(f'generated face {i} has no finite area; inspect width/twist/sampling')
    return {'name':g['name'],'layer':g['layer'],'vertices':vertices,'faces':faces,
            'loop_uvs':loop_uvs,'side_face_count':side_face_count,'samples':samples,
            'summary':{'rings':rings,'section_count':num,'centerline_length':samples[-1]['arc_length'],
                       'join_angles_deg':g['join_angles_deg'],'normal_profile':normal_profile,'bend_radius_warnings':bend,
                       'note':'Estimate only; no body contact, inter-lock contact, or dynamic simulation performed.'}}

def create_mesh_object(guide, collection=None, bpy_module=None):
    """Blender adapter for explicitly supplied guide; never modifies source objects."""
    if bpy_module is None:
        import bpy as bpy_module
    b=bpy_module
    data=loft_mesh(guide)
    if data['name'] in b.data.objects:
        raise ValueError(f"Object {data['name']!r} already exists; choose unique name")
    mesh=b.data.meshes.new(data['name'])
    mesh.from_pydata(data['vertices'],[],data['faces'])
    if mesh.validate(verbose=False,clean_customdata=False):
        b.data.meshes.remove(mesh)
        raise ValueError('Blender validation mutated generated mesh; reject')
    mesh.update()
    uvs=mesh.uv_layers.new(name='HairFlow')
    for p,uv in zip(mesh.polygons,data['loop_uvs']):
        if len(p.loop_indices)!=len(uv):
            b.data.meshes.remove(mesh)
            raise ValueError('Face/loop mapping changed unexpectedly')
        p.use_smooth=p.index<data['side_face_count']
        for j,x in zip(p.loop_indices,uv):
            uvs.data[j].uv=x
    obj=b.data.objects.new(data['name'],mesh)
    if collection is None:
        collection=b.context.scene.collection
    collection.objects.link(obj)
    obj['hair_layer']=data['layer']
    obj['hair_guide_json']=json.dumps(guide,separators=(',',':'),ensure_ascii=False)
    obj['hair_centerline_length']=data['summary']['centerline_length']
    return obj,data

def create_editable_curve(guide,collection,bpy_module=None):
    """Optional non-rendering Blender Bezier centerline; original handles remain editable.

    This is construction evidence; editing the curve alone does not rebuild the
    baked mesh. Update/re-export guide JSON and regenerate explicitly.
    """
    if bpy_module is None:
        import bpy as bpy_module
    b=bpy_module;g=validate_guide(guide)
    name=g['name']+'_GUIDE'
    if name in b.data.objects:
        raise ValueError(f"Guide object {name!r} already exists")
    c=b.data.curves.new(name,'CURVE');c.dimensions='3D'
    s=c.splines.new('BEZIER');s.bezier_points.add(len(g['knots'])-1)
    for q,k in zip(s.bezier_points,g['knots']):
        q.handle_left_type='FREE';q.handle_right_type='FREE'
        q.co=k['co'];q.handle_left=k['handle_left'];q.handle_right=k['handle_right']
        q.tilt=math.radians(k['twist_deg'])
        q.radius=k['half_width']
    o=b.data.objects.new(name,c);collection.objects.link(o)
    o.hide_render=True
    o.display_type='WIRE'
    o['hair_guide_json']=json.dumps(guide,separators=(',',':'),ensure_ascii=False)
    return o

def read_guides(path):
    raw=json.loads(Path(path).read_text())
    guides=raw.get('guides') if isinstance(raw,dict) else raw
    if not isinstance(guides,list) or not 1<=len(guides)<=256:
        raise ValueError('manifest must contain 1..256 explicit guides')
    normalized=[validate_guide(g) for g in guides]
    names=[q['name'] for q in normalized]
    if len(names)!=len(set(names)):
        raise ValueError('Guide names must be unique')
    budget=sum((sum(g['steps_per_segment'])+1)*g['profile_sections'] for g in normalized)
    if budget>1000000:
        raise ValueError('manifest exceeds 1,000,000 generated vertices; partition a review batch')
    return guides

def main():
    """CLI: Blender -b -Y -P ... -- --guides input.json --output review.blend."""
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--guides',required=True)
    a.add_argument('--output',required=True,help='New Blender output project path')
    a.add_argument('--source',help='Optional input .blend, never overwritten')
    a.add_argument('--collection',default='AuthoredHair')
    a.add_argument('--editable-curves',action='store_true')
    a.add_argument('--report',help='Optional new construction JSON report')
    args=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    output_path=Path(args.output).resolve()
    if output_path.exists():
        a.error('Refusing to overwrite existing project')
    if args.report and Path(args.report).exists():
        a.error('Refusing to overwrite existing report')
    guides=read_guides(args.guides)
    import bpy as b
    if args.source:
        b.ops.wm.open_mainfile(filepath=str(Path(args.source).resolve()))
    else:
        b.ops.wm.read_factory_settings(use_empty=True)
    collection_names={args.collection,*{args.collection+'_'+x for x in LAYERS}}
    if args.editable_curves:
        collection_names.add(args.collection+'_CONSTRUCTION')
    colliding_collections=collection_names & {c.name for c in b.data.collections}
    if colliding_collections:
        a.error('Collection already exists; choose a unique collection prefix: '+','.join(sorted(colliding_collections)))
    generated_names={x['name'] for x in guides}
    if args.editable_curves:
        curve_names={x['name']+'_GUIDE' for x in guides}
        if generated_names & curve_names:
            a.error('Guide object names collide with generated mesh names')
        generated_names |= curve_names
    collisions=generated_names & {o.name for o in b.data.objects}
    if collisions:
        a.error('Existing source object names collide: '+','.join(sorted(collisions)))
    c=b.data.collections.new(args.collection)
    b.context.scene.collection.children.link(c)
    by_layer={}
    for layer in sorted(LAYERS):
        cc=b.data.collections.new(args.collection+'_'+layer)
        c.children.link(cc);by_layer[layer]=cc
    guide_collection=None
    if args.editable_curves:
        guide_collection=b.data.collections.new(args.collection+'_CONSTRUCTION')
        c.children.link(guide_collection)
        guide_collection.hide_render=True
    result=[]
    for guide in guides:
        obj,mesh=create_mesh_object(guide,by_layer[guide['layer']],b)
        if guide_collection is not None:
            create_editable_curve(guide,guide_collection,b)
        result.append({'name':obj.name,'layer':guide['layer'],'vertices':len(mesh['vertices']),
                       'faces':len(mesh['faces']),'summary':mesh['summary'],'samples':mesh['samples']})
    b.ops.wm.save_as_mainfile(filepath=str(output_path),compress=True)
    if args.report:
        Path(args.report).write_text(json.dumps({'guides':result},indent=2,allow_nan=False)+'\n')
    print('Generated',len(guides),'artist-authored guide meshes in new project')

if __name__=='__main__':
    main()
