import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from alpha_safe_tint import tint_rgba
class TintTests(unittest.TestCase):
    def test_alpha_and_shape(self):
        x=np.arange(64,dtype=np.uint8).reshape(4,4,4)
        y=tint_rgba(x);self.assertEqual(x.shape,y.shape)
        np.testing.assert_array_equal(x[:,:,3],y[:,:,3])
        self.assertFalse(np.array_equal(x[:,:,:3],y[:,:,:3]))
        self.assertEqual(x[0,0,0],0)
    def test_tonal_variation(self):
        x=np.array([[[30,30,30,255],[60,60,60,255],[160,160,160,255],[245,245,245,255]]],dtype=np.uint8)
        y=tint_rgba(x);self.assertTrue(np.all(np.diff(y[0,:,2].astype(int))>0))
        self.assertLess(y[0,-1,1],x[0,-1,1])
    def test_invalid(self):
        with self.assertRaises(ValueError):tint_rgba(np.zeros((3,3,3),dtype=np.uint8))
        with self.assertRaises(ValueError):tint_rgba(np.zeros((3,3,4),dtype=np.uint8),base=.5,compress=.8)
if __name__=='__main__':unittest.main()
