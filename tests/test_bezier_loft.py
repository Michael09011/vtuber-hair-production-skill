"""Pure Python geometry regressions; no Blender or licensed assets."""
import copy, json, math
from collections import Counter
from pathlib import Path
import runpy
import unittest
ns=runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/bezier_loft.py'))
loft=ns['loft_mesh'];validate=ns['validate_guide'];read=ns['read_guides']
dot=ns['dot'];cross=ns['cross'];sub=ns['sub'];length=ns['length'];angle=ns['angle']
gs=read(Path(__file__).with_name('bezier-guide-fixture.json'))

def area_uv(coords):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(coords,coords[1:]+coords[:1])))*.5

class TestLoft(unittest.TestCase):
    def test_exact_author_points_no_duplicate_knots(self):
        d=loft(gs[0]);s=d['samples']
        self.assertEqual(len(s),43)
        for i,j in [(0,0),(1,18),(2,42)]:
            k=gs[0]['knots'][i];q=s[j]
            self.assertEqual(tuple(k['co']),q['center'])
            self.assertAlmostEqual(q['half_width'],k['half_width'])
            self.assertAlmostEqual(q['half_thickness'],k['half_thickness'])
            self.assertAlmostEqual(q['twist_deg'],k['twist_deg'])
        self.assertAlmostEqual(d['summary']['join_angles_deg'][0],0,places=6)
        self.assertTrue(all(a['arc_length']<b['arc_length'] for a,b in zip(s,s[1:])))
    def test_frame_orthonormal_non_flipping(self):
        for g in gs:
            a=loft(g)
            for s in a['samples']:
                t,x,y=s['tangent'],s['side'],s['normal']
                self.assertAlmostEqual(length(t),1)
                self.assertAlmostEqual(length(x),1)
                self.assertAlmostEqual(length(y),1)
                self.assertAlmostEqual(dot(t,x),0)
                self.assertAlmostEqual(dot(t,y),0)
                self.assertAlmostEqual(dot(x,y),0)
                self.assertAlmostEqual(dot(cross(x,y),t),1)
            for p,q in zip(a['samples'],a['samples'][1:]):
                # Smooth authored fixtures should not introduce sudden twist in transport frame.
                self.assertLess(angle(p['transport_side'],q['transport_side']),30)
    def test_tapered_nonuniform_ellipse_and_twist(self):
        # Straight guide isolates twist and elliptical profile from curvature.
        g=copy.deepcopy(gs[1]);g['layer']='primary';g['section_exponent']=1;g['up']=[1,0,0];g['profile_sections']=12
        g['knots']=[
          dict(co=[0,0,0],handle_left=[0,0,-1],handle_right=[0,0,1],half_width=.2,half_thickness=.1,twist_deg=0),
          dict(co=[0,0,3],handle_left=[0,0,2],handle_right=[0,0,4],half_width=.04,half_thickness=.01,twist_deg=90),
        ]
        d=loft(g);rings=len(d['samples']);N=12
        self.assertAlmostEqual(d['summary']['centerline_length'],3)
        self.assertAlmostEqual(d['vertices'][0][0],.2)
        self.assertAlmostEqual(d['vertices'][3][1],.1)
        self.assertAlmostEqual(d['vertices'][(rings-1)*N][1],.04)
        self.assertAlmostEqual(d['vertices'][(rings-1)*N+3][0],-.01)
        self.assertAlmostEqual(d['samples'][rings//2]['twist_deg'],45)
        self.assertAlmostEqual(d['samples'][rings//2]['half_width'],.12)
    def test_asymmetric_lenticular_profile_uses_independent_upper_lower(self):
        g=copy.deepcopy(gs[1]);g['section_exponent']=1;g['profile_sections']=12
        g['normal_profile']={'positive_scale':1.2,'negative_scale':.5,'positive_exponent':1.25,'positive_lateral_bias':.12}
        m=loft(g);s=m['samples'][0];p=s['center'];n=s['normal']
        self.assertAlmostEqual(dot(sub(m['vertices'][3],p),n),1.2*s['half_thickness'])
        self.assertAlmostEqual(dot(sub(m['vertices'][9],p),n),-.5*s['half_thickness'])
        g['normal_profile']['positive_lateral_bias']=2
        with self.assertRaisesRegex(ValueError,'lateral_bias'):loft(g)
    def test_closed_winding_and_uv_disks(self):
        for g in gs:
            d=loft(g);f=d['faces'];loop=d['loop_uvs'];N=g['profile_sections']
            self.assertEqual(len(f),d['side_face_count']+2)
            self.assertEqual(len(f),len(loop))
            counts=Counter();dirs=Counter()
            for poly in f:
                for a,b in zip(poly,poly[1:]+poly[:1]):
                    counts[tuple(sorted((a,b)))]+=1;dirs[(a,b)]+=1
            self.assertTrue(all(v==2 for v in counts.values()))
            self.assertTrue(all(dirs[(a,b)]==1 and dirs[(b,a)]==1 for a,b in counts))
            self.assertTrue(all(area_uv(u)>0 for u in loop))
            self.assertAlmostEqual(loop[N-1][1][0],1.)
            self.assertAlmostEqual(loop[0][0][1],.1)
            self.assertAlmostEqual(loop[d['side_face_count']-1][-1][1],.9)
            self.assertTrue(all(u[1]<.1 for u in loop[-2]))
            self.assertTrue(all(u[1]>.9 for u in loop[-1]))
    def test_reject_wrong_structure_and_zero_width(self):
        for key,value in [('layer','unsupported'),('steps_per_segment',0),('profile_sections',2),('up',[0,0,0])]:
            g=copy.deepcopy(gs[0]);g[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):validate(g)
        g=copy.deepcopy(gs[0]);g['knots'][0]['half_width']=0
        with self.assertRaisesRegex(ValueError,'half_width'):loft(g)
    def test_reject_zero_handle_nonfinite_and_kink(self):
        g=copy.deepcopy(gs[0]);g['knots'][0]['handle_right']=g['knots'][0]['co']
        with self.assertRaisesRegex(ValueError,'zero length'):loft(g)
        g=copy.deepcopy(gs[0]);g['knots'][1]['co']=[0,0,float('nan')]
        with self.assertRaises(ValueError):loft(g)
        g=copy.deepcopy(gs[0]);g['knots'][1]['handle_right']=[0.10,0.00,0.04]
        with self.assertRaisesRegex(ValueError,'tangent kink'):loft(g)
    def test_deterministic_and_does_not_mutate_guide(self):
        g=copy.deepcopy(gs[2]);orig=copy.deepcopy(g)
        self.assertEqual(loft(g),loft(g))
        self.assertEqual(g,orig)

if __name__=='__main__':unittest.main()
