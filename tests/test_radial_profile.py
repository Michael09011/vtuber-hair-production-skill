import unittest,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from radial_profile import frames,loft
class Tests(unittest.TestCase):
 def test_orthogonal_surface_frame(self):
  t=np.linspace(0,.6,10);p=np.c_[np.sin(t),np.zeros_like(t),np.cos(t)]
  tangent,w,r=frames(p,[0,0,0]);self.assertTrue(np.allclose(np.sum(w*r,axis=1),0));self.assertTrue(np.allclose(np.sum(tangent*r,axis=1),0));self.assertTrue(np.allclose(np.linalg.norm(w,axis=1),1))
  x,f=loft(p,[0,0,0],np.linspace(.04,.005,10),np.linspace(.01,.001,10),[(-1,0),(0,1),(1,0),(0,-.5)])
  self.assertEqual(x.shape,(40,3));self.assertEqual(len(f),36);self.assertTrue(np.isfinite(x).all())
 def test_zero_width_rejected(self):
  with self.assertRaises(ValueError):loft([[0,1,0],[1,1,0],[2,1,0]],[0,0,0],[1,0,1],[1,1,1],[(0,0),(1,0),(0,1)])
if __name__=='__main__':unittest.main()
