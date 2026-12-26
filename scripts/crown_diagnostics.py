"""Measure roots/flow and topology of explicitly selected Blender hair surfaces.

Read-only input, JSON output. Root anchors must be explicitly supplied in a
manifest in a common coordinate frame (or measured via a named vertex group);
never infer a 'root' from arbitrary import ordering. Blender 4.3 tested.
"""
import argparse
from collections import defaultdict
from itertools import combinations
import json
import math
from pathlib import Path
import statistics
import sys
from fnmatch import fnmatchcase


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def norm(v):
    return math.sqrt(dot(v, v))


def unit(v):
    if not all(math.isfinite(x) for x in v):
        return None
    n = norm(v)
    return tuple(x/n for x in v) if math.isfinite(n) and n > 1e-12 else None


def finite_point(p):
    return len(p) == 3 and all(isinstance(x, (int, float)) and math.isfinite(x) for x in p)


def quantiles(values):
    values = sorted(values)
    if not values:
        return None
    return {
        'min': values[0], 'median': statistics.median(values),
        'p90': values[round((len(values)-1)*.9)], 'max': values[-1]
    }


def center(points):
    return tuple(statistics.fmean(p[k] for p in points) for k in range(3))


def root_flow_metrics(guides, span, axes=(0, 1)):
    """Input: [{'name': ..., 'root': [x,y,z], 'next': optional [x,y,z]}].

    Coordinates must share units/frame. span is a caller-measured reference
    (e.g. head width). The radial alignment is absolute projected cosine:
    1 = line points radially in or out of the mean root center, 0 = tangent.
    A small cluster plus high radial cosine is a clue, not an aesthetic gate.
    """
    if not math.isfinite(span) or span <= 0:
        raise ValueError('reference span must be positive')
    if len(axes) != 2 or len(set(axes)) != 2 or not all(0 <= k <= 2 for k in axes):
        raise ValueError('provide two distinct axes in 0..2')
    if not guides:
        return {'count': 0, 'note': 'no explicit roots; distribution unmeasured'}
    roots = [g['root'] for g in guides]
    if not all(finite_point(p) for p in roots):
        raise ValueError('root coordinates must be finite 3-vectors')
    c = center(roots)
    extents = [max(p[k] for p in roots)-min(p[k] for p in roots) for k in range(3)]
    project = lambda p: tuple(p[k] for k in axes)
    nearest = []
    radial = []
    for i, g in enumerate(guides):
        p = project(g['root'])
        if len(roots) > 1:
            nearest.append(min(norm(sub(p, project(r))) for j, r in enumerate(roots) if i != j)/span)
        q = g.get('next')
        if q is not None:
            if not finite_point(q):
                raise ValueError('next coordinates must be finite 3-vectors')
            d = unit(sub(project(q), p))
            rv = unit(sub(p, project(c)))
            if d is not None and rv is not None:
                radial.append(abs(dot(d, rv)))
    return {
        'count': len(roots), 'axes': axes, 'centroid': c,
        'projected_extent_over_ref_span': [extents[k]/span for k in axes],
        'projected_box_area_over_ref_span_squared': math.prod(extents[k] for k in axes)/span**2,
        'projected_nearest_root_distance_over_ref_span': quantiles(nearest),
        'projected_radius_over_ref_span': quantiles([norm(sub(project(p), project(c)))/span for p in roots]),
        'radial_tangents_count': len(radial),
        'absolute_radial_alignment': quantiles(radial),
        'note': 'Compare in fixed coordinate frame; no universal aesthetic threshold.'
    }


def join_metrics(matches, span):
    """Compare explicit corresponding points/tangents across a proposed seam.

    Input records: {'a':[...], 'b':[...],
                    'a_tangent':[...], 'b_tangent':[...]}.
    Tangents must point in the same *flow direction* across the join, not outward
    from each of two surfaces. Positional and direction mismatches are reported
    separately; the caller must establish actual correspondence.
    """
    if not math.isfinite(span) or span <= 0:
        raise ValueError('reference span must be positive')
    gaps, turns = [], []
    for m in matches:
        a,b = m['a'],m['b']
        if not finite_point(a) or not finite_point(b):
            raise ValueError('seam positions must be finite 3-vectors')
        gaps.append(norm(sub(a,b))/span)
        ta,tb = m.get('a_tangent'),m.get('b_tangent')
        if ta is not None and tb is not None:
            if not finite_point(ta) or not finite_point(tb):
                raise ValueError('seam tangents must be finite 3-vectors')
            q=angle(ta,tb)
            if q is not None:
                turns.append(q)
    return {'count':len(matches),'gap_over_ref_span':quantiles(gaps),
            'directed_turn_deg':quantiles(turns),'valid_tangent_pairs':len(turns),
            'note':'Explicit correspondence; not an arbitrary nearest-surface match.'}


def segment_distance(point, a, b):
    """Euclidean distance to a finite segment. Coincident endpoints are a sphere center."""
    if not all(finite_point(v) for v in (point,a,b)):
        raise ValueError('distance inputs must be finite 3-vectors')
    ab=sub(b,a); d=dot(ab,ab)
    t=max(0.,min(1.,dot(sub(point,a),ab)/d)) if d>1e-24 else 0.
    q=tuple(x+t*y for x,y in zip(a,ab))
    return norm(sub(point,q))


def collider_coverage(surface_points, colliders):
    """Static sampled surface coverage in one coordinate frame.

    Points supplied by caller must represent the intended protected region.
    Capsule = {name, a,b,radius}; sphere = {name, a,radius}, b defaults to a.
    This measures whether *at least one collider* covers each sample; it is not
    a mesh-triangle or dynamic-spring simulation.
    """
    if not colliders:
        raise ValueError('at least one sized collider is required')
    for c in colliders:
        if not isinstance(c['radius'], (int,float)) or not math.isfinite(c['radius']) or c['radius']<0:
            raise ValueError('radius must be finite and nonnegative')
        if not finite_point(c['a']) or not finite_point(c.get('b',c['a'])):
            raise ValueError('collider endpoints must be finite 3-vectors')
    if not all(finite_point(p) for p in surface_points):
        raise ValueError('surface samples must be finite 3-vectors')
    misses=[]
    for p in surface_points:
        signed=min(segment_distance(p,c['a'],c.get('b',c['a']))-c['radius'] for c in colliders)
        misses.append(max(0.,signed))
    return {'sample_count':len(surface_points),
            'outside_union_count':sum(d>1e-12 for d in misses),
            'max_outside_distance':max(misses,default=0.),
            'note':'Sampled static union coverage, not mesh contact or continuous collision proof.'}


def spring_distances(samples):
    """Aggregate signed distance-minus-radius samples by joint/collider pair.

    Input records: {'joint': ..., 'collider': ..., 'frame': number,
                    'distance': >=0, 'radius': >=0}; signed depth is radius-distance.
    The caller must measure each pair in a common frame in actual runtime.
    """
    result = {}
    for s in samples:
        key = (str(s['joint']), str(s['collider']))
        distance, radius = s['distance'], s['radius']
        if not isinstance(s['frame'], (int,float)) or not math.isfinite(s['frame']):
            raise ValueError('frame must be a finite number')
        if not all(math.isfinite(x) and x >= 0 for x in (distance, radius)):
            raise ValueError('distances and radii must be finite and nonnegative')
        r = result.setdefault(key, {'checks': 0, 'inside_count': 0, 'max_depth': 0.0, 'frames': set()})
        r['checks'] += 1
        if distance < radius:
            r['inside_count'] += 1
            r['max_depth'] = max(r['max_depth'], radius-distance)
            r['frames'].add(s['frame'])
    groups = [{'joint': j, 'collider': c, 'checks': r['checks'],
               'inside_count': r['inside_count'], 'max_depth': r['max_depth'],
               'affected_frames': sorted(r['frames'])} for (j, c), r in sorted(result.items())]
    return {
        'checks': sum(r['checks'] for r in groups),
        'inside_count': sum(r['inside_count'] for r in groups),
        'max_depth': max((r['max_depth'] for r in groups), default=0.),
        'groups': groups,
        'note': 'Endpoint/collider sphere residual, not triangle or garment contact.'
    }


def angle(a, b):
    na, nb = unit(a), unit(b)
    if na is None or nb is None:
        return None
    return math.degrees(math.acos(max(-1., min(1., dot(na, nb)))))


def uv_area(uvs):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(uvs, uvs[1:]+uvs[:1])))*.5


def mesh_metrics(obj, area_epsilon, uv_epsilon, self_contacts=False):
    """Source mesh metrics. Specified world-area epsilon uses scene-coordinate squared units."""
    from mathutils.bvhtree import BVHTree
    m = obj.data
    mw = obj.matrix_world
    xyz = [mw @ v.co for v in m.vertices]
    m.calc_loop_triangles()
    nmat = mw.to_3x3().inverted_safe().transposed()
    uv = m.uv_layers.active
    normals = m.corner_normals
    bad_uv = 0
    uv_degenerate = 0
    bad_area = 0
    nonfinite_area = 0
    finite_normals = sum(not finite_point(tuple(c.vector)) for c in normals)
    singular_uv = 0
    skew = []
    for tri in m.loop_triangles:
        a,b,c = [xyz[i] for i in tri.vertices]
        surf = (b-a).cross(c-a).length*.5
        if not math.isfinite(surf):
            nonfinite_area += 1
            continue
        if surf <= area_epsilon:
            bad_area += 1
        if uv is None:
            continue
        coords = [tuple(uv.data[i].uv) for i in tri.loops]
        if not all(math.isfinite(v) for p in coords for v in p):
            bad_uv += 1
            continue
        ua = uv_area(coords)
        if ua <= uv_epsilon:
            uv_degenerate += 1
            if surf > area_epsilon:
                singular_uv += 1
        if surf > area_epsilon and ua > uv_epsilon:
            # Ratio only allows local comparison; mixed atlas texel density is legal.
            skew.append(ua/surf)
    ed = defaultdict(list)
    for p in m.polygons:
        vs = list(p.vertices); ls = list(p.loop_indices)
        for i, (a,b) in enumerate(zip(vs, vs[1:]+vs[:1])):
            j = (i+1)%len(vs)
            ed[tuple(sorted((a,b)))].append((a,b,p.index,ls[i],ls[j]))
    same_winding = 0
    nonmanifold = 0
    boundary = 0
    uv_seams = 0
    face_angle = []
    normal_jumps = []
    for key, edges in ed.items():
        if len(edges) == 1:
            boundary += 1
        elif len(edges) > 2:
            nonmanifold += 1
        elif len(edges) == 2:
            a,b = edges
            if a[:2] == b[:2]:
                same_winding += 1
            da = angle(tuple(nmat @ m.polygons[a[2]].normal),
                       tuple(nmat @ m.polygons[b[2]].normal))
            if da is not None:
                face_angle.append(da)
            amap = dict(zip(a[:2], a[3:]))
            bmap = dict(zip(b[:2], b[3:]))
            uv_seam = False
            for v in key:
                x,y = amap[v],bmap[v]
                if uv is not None:
                    uu,vv = tuple(uv.data[x].uv),tuple(uv.data[y].uv)
                    if norm(sub(uu,vv)) > uv_epsilon:
                        uv_seam = True
                if x < len(normals) and y < len(normals):
                    dn = angle(tuple(nmat @ normals[x].vector), tuple(nmat @ normals[y].vector))
                    if dn is not None:
                        normal_jumps.append(dn)
            uv_seams += uv_seam
    out = {
        'vertices': len(xyz), 'triangles': len(m.loop_triangles),
        'nonfinite_world_vertices': sum(not finite_point(tuple(p)) for p in xyz),
        'nonfinite_corner_normals': finite_normals, 'degenerate_world_triangles': bad_area,
        'nonfinite_world_triangle_area': nonfinite_area,
        'same_winding_shared_edges': same_winding, 'nonmanifold_gt2_face_edges': nonmanifold,
        'open_boundary_edges': boundary, 'active_uv': uv.name if uv else None,
        'nonfinite_uv_triangles': bad_uv if uv else None, 'degenerate_uv_triangles': uv_degenerate if uv else None,
        'nondegenerate_world_but_singular_uv_triangles': singular_uv if uv else None,
        'raw_uv_seam_shared_edges': uv_seams if uv else None,
        'uv_area_div_world_triangle_area': quantiles(skew),
        'dihedral_deg': quantiles(face_angle),
        'corner_normal_jump_deg': quantiles(normal_jumps),
    }
    if self_contacts:
        tris = [tuple(t.vertices) for t in m.loop_triangles]
        if tris and out['nonfinite_world_vertices'] == 0:
            tree = BVHTree.FromPolygons(xyz, tris, all_triangles=True)
            hits = tree.overlap(tree)
            pairs = {(i,j) for i,j in hits if i<j and not set(tris[i]).intersection(tris[j])}
            out['nonadjacent_bvh_overlap_candidates'] = len(pairs)
        else:
            out['nonadjacent_bvh_overlap_candidates'] = None
    return out


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--blend', required=True)
    args.add_argument('--hair', nargs='+', required=True, help='Explicit case-sensitive mesh globs')
    root_args = args.add_mutually_exclusive_group()
    root_args.add_argument('--roots', help='JSON list of explicit world-coordinate guide anchors and optional next point')
    root_args.add_argument('--root-group', help='Explicit vertex group name; source group centroid is measured with equal weights')
    args.add_argument('--ref-span', type=float, help='Caller-measured head width in the same coordinate units, required with roots/group')
    args.add_argument('--axes', type=int, nargs=2, default=(0,1))
    args.add_argument('--area-epsilon', type=float, default=1e-12)
    args.add_argument('--uv-epsilon', type=float, default=1e-8)
    args.add_argument('--self-contacts', action='store_true')
    args.add_argument('--output', required=True)
    a = args.parse_args(sys.argv[sys.argv.index('--')+1:])
    if a.roots or a.root_group:
        if a.ref_span is None:
            args.error('--ref-span required with --roots/--root-group')
    if not all(math.isfinite(x) and x >= 0 for x in (a.area_epsilon,a.uv_epsilon)):
        args.error('epsilons must be nonnegative')
    out = Path(a.output)
    if out.exists():
        args.error('refusing to overwrite report')
    import bpy as b
    b.ops.wm.open_mainfile(filepath=str(Path(a.blend).resolve()))
    objects = [o for o in b.context.scene.objects if o.type == 'MESH'
               and any(fnmatchcase(o.name, pattern) for pattern in a.hair)]
    if not objects:
        args.error('no matching mesh; check --hair patterns')
    guides = []
    missing = []
    if a.roots:
        guides = json.loads(Path(a.roots).read_text())
        if not isinstance(guides, list):
            args.error('root manifest must be a list')
    elif a.root_group:
        for o in objects:
            g = o.vertex_groups.get(a.root_group)
            p = [tuple(o.matrix_world @ v.co) for v in o.data.vertices
                 if g is not None and any(q.group == g.index and q.weight > 0 for q in v.groups)]
            if p:
                guides.append({'name':o.name, 'root':center(p)})
            else:
                missing.append(o.name)
    report = {
        'mesh_selection': [o.name for o in objects],
        'root_metrics': root_flow_metrics(guides, a.ref_span, a.axes) if a.ref_span
            else {'count':0, 'note':'no explicit roots; distribution unmeasured'},
        'missing_root_groups': missing, 'guide_inputs': guides,
        'geometry': {o.name: mesh_metrics(o, a.area_epsilon, a.uv_epsilon, a.self_contacts) for o in objects},
        'limits': ['Source meshes, not evaluated poses.', 'Raw UV seams may be intentional wrap/repeat or hidden boundaries.',
                   'BVH candidates are not whole-hair or dynamic collision proof.',
                   'Root statistics are diagnostic clues; render review remains required.'],
    }
    out.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print('Report:', str(out), 'meshes:', len(objects))


if __name__ == '__main__':
    main()
