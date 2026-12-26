"""Pure-Python fixture for explicit root metrics and spring evidence categories."""
import math
import runpy
import unittest
from pathlib import Path

ns=runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/crown_diagnostics.py'))
root_flow_metrics=ns['root_flow_metrics']
spring_distances=ns['spring_distances']
join_metrics=ns['join_metrics']
segment_distance=ns['segment_distance']
collider_coverage=ns['collider_coverage']
class RootAndSpring(unittest.TestCase):
    def test_radial_cluster_vs_distributed_tangents(self):
        radial=[{'root':[x*.01,y*.01,0], 'next':[x*.1,y*.1,0]} for x,y in ((1,0),(0,1),(-1,0),(0,-1))]
        spread=[{'root':[x,y,0], 'next':[-y+x,x+y,0]} for x,y in ((1,0),(0,1),(-1,0),(0,-1))]
        r=root_flow_metrics(radial,2)
        s=root_flow_metrics(spread,2)
        self.assertAlmostEqual(r['absolute_radial_alignment']['median'],1)
        self.assertAlmostEqual(s['absolute_radial_alignment']['median'],0)
        self.assertAlmostEqual(r['projected_box_area_over_ref_span_squared'],.0001)
        self.assertAlmostEqual(s['projected_box_area_over_ref_span_squared'],1)
    def test_coincident_roots_and_unmeasured_direction(self):
        r=root_flow_metrics([{'root':[0,0,0]},{'root':[0,0,0],'next':[1,0,0]}],1)
        self.assertEqual(r['projected_nearest_root_distance_over_ref_span']['min'],0)
        self.assertEqual(r['radial_tangents_count'],0)
        self.assertIsNone(r['absolute_radial_alignment'])
    def test_invalid_scale_or_coordinates(self):
        with self.assertRaises(ValueError):root_flow_metrics([{'root':[0,0,0]}],0)
        with self.assertRaises(ValueError):root_flow_metrics([{'root':[0,float('nan'),0]}],1)
        with self.assertRaises(ValueError):root_flow_metrics([{'root':[0,0,0]}],1,(1,1))
        self.assertEqual(root_flow_metrics([],1)['count'],0)
    def test_spring_checks_group_not_mesh_contacts(self):
        rows=[dict(joint='tip',collider='head',frame=i,radius=1,distance=d) for i,d in enumerate([1.1,.95,.9,1.0])]
        rows += [dict(joint='tip',collider='neck',frame=1,radius=1,distance=2)]
        r=spring_distances(rows)
        self.assertEqual(r['checks'],5)
        self.assertEqual(r['inside_count'],2)
        self.assertEqual(r['groups'][0]['affected_frames'],[1,2])
        self.assertAlmostEqual(r['max_depth'],.1)
        self.assertEqual(r['groups'][1]['inside_count'],0)
        self.assertIn('not triangle',r['note'])
    def test_join_matching_distinguishes_gap_from_turn(self):
        continuous=join_metrics([dict(a=[0,0,0],b=[0,0,0],a_tangent=[1,0,0],b_tangent=[1,0,0])],2)
        reversed=join_metrics([dict(a=[0,0,0],b=[0,0,0],a_tangent=[1,0,0],b_tangent=[-1,0,0])],2)
        open_seam=join_metrics([dict(a=[0,0,0],b=[0,.2,0],a_tangent=[1,0,0],b_tangent=[1,0,0])],2)
        self.assertEqual(continuous['directed_turn_deg']['max'],0)
        self.assertEqual(reversed['directed_turn_deg']['max'],180)
        self.assertEqual(open_seam['gap_over_ref_span']['max'],.1)
        self.assertEqual(open_seam['directed_turn_deg']['max'],0)
    def test_capsule_coverage_respects_finite_segment_and_union(self):
        self.assertAlmostEqual(segment_distance([2,1,0],[0,0,0],[1,0,0]),math.sqrt(2))
        self.assertAlmostEqual(segment_distance([.5,.1,0],[0,0,0],[1,0,0]),.1)
        self.assertAlmostEqual(segment_distance([.5,.1,0],[0,0,0],[0,0,0]),math.sqrt(.26))
        points=[[0,.1,0],[.5,.15,0],[1,.15,0]]
        cap=dict(name='neck',a=[0,0,0],b=[1,0,0],radius=.15)
        small=dict(cap,radius=.1)
        self.assertEqual(collider_coverage(points,[cap])['outside_union_count'],0)
        self.assertEqual(collider_coverage(points,[small])['outside_union_count'],2)
        self.assertAlmostEqual(collider_coverage(points,[small])['max_outside_distance'],.05)
        sphere=dict(name='end',a=[1,0,0],radius=.2)
        self.assertEqual(collider_coverage(points,[small,sphere])['outside_union_count'],1)
        with self.assertRaises(ValueError): collider_coverage(points,[])
    def test_bad_distance(self):
        with self.assertRaises(ValueError):spring_distances([dict(joint='a',collider='b',frame=0,radius=1,distance=-1)])

if __name__=='__main__': unittest.main()
