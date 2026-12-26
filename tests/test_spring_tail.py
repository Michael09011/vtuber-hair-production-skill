import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from spring_tail import trim_unweighted_suffix
class SpringTests(unittest.TestCase):
 def test_preserves_last_tail_and_input(self):
  x=[{'node':i,'hitRadius':.01} for i in range(4)]
  self.assertEqual([a['node'] for a in trim_unweighted_suffix(x,{0,1})],[0,1,2]);self.assertEqual(len(x),4)
 def test_protected_and_unknown(self):
  x=[{'node':i} for i in range(4)]
  self.assertEqual(trim_unweighted_suffix(x,{},()),x);self.assertEqual(trim_unweighted_suffix(x,{0,1},{3}),x)
if __name__=='__main__':unittest.main()
