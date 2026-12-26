import tempfile,struct,json,copy,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from spring_only_audit import audit
def write(path,j,bin=b'0000'):
    d=json.dumps(j).encode();d+=b' '*((-len(d))%4)
    path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(d)+len(bin))+struct.pack('<I4s',len(d),b'JSON')+d+struct.pack('<I4s',len(bin),b'BIN\0')+bin)
class A(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.a=Path(self.tmp.name)/'a.vrm';self.b=Path(self.tmp.name)/'b.vrm'
        self.j={'extensions':{'VRMC_vrm':{'meta':{'name':'fixture'}},'VRMC_springBone':{'colliders':[], 'colliderGroups':[], 'springs':[{'name':'hair','joints':[{'node':1,'stiffness':1,'dragForce':.5}]},{'name':'cloth','joints':[{'node':2,'stiffness':1,'dragForce':.5}]}]}}};write(self.a,self.j)
    def tearDown(self):self.tmp.cleanup()
    def test_good(self):
        x=copy.deepcopy(self.j);x['extensions']['VRMC_springBone']['springs'][0]['joints'][0]['stiffness']=1.5;write(self.b,x);self.assertEqual(audit(self.a,self.b,{'hair'})['changed_joint_settings'],1)
    def test_other_chain(self):
        x=copy.deepcopy(self.j);x['extensions']['VRMC_springBone']['springs'][1]['joints'][0]['stiffness']=1.5;write(self.b,x)
        with self.assertRaises(ValueError):audit(self.a,self.b,{'hair'})
    def test_geometry(self):
        write(self.b,self.j,b'1111')
        with self.assertRaises(ValueError):audit(self.a,self.b,{'hair'})
    def test_collider(self):
        x=copy.deepcopy(self.j);x['extensions']['VRMC_springBone']['colliders'].append({'node':1});write(self.b,x)
        with self.assertRaises(ValueError):audit(self.a,self.b,{'hair'})
if __name__=='__main__':unittest.main()
