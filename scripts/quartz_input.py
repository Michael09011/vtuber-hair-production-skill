"""Window-bounded Quartz input test for VRoid Studio. No permission changes."""
import argparse,ctypes as C,plistlib,time,subprocess,math,json
cg=C.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics')
cf=C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
class Point(C.Structure): _fields_=[('x',C.c_double),('y',C.c_double)]
def bind(lib,n,args,ret): f=getattr(lib,n); f.argtypes=args;f.restype=ret;return f
pre=bind(cg,'CGPreflightPostEventAccess',[],C.c_bool)
windows=bind(cg,'CGWindowListCopyWindowInfo',[C.c_uint32,C.c_uint32],C.c_void_p)
data=bind(cf,'CFPropertyListCreateData',[C.c_void_p,C.c_void_p,C.c_long,C.c_ulong,C.c_void_p],C.c_void_p)
size=bind(cf,'CFDataGetLength',[C.c_void_p],C.c_long)
ptr=bind(cf,'CFDataGetBytePtr',[C.c_void_p],C.c_void_p)
release=bind(cf,'CFRelease',[C.c_void_p],None)
create=bind(cg,'CGEventCreateMouseEvent',[C.c_void_p,C.c_uint32,Point,C.c_uint32],C.c_void_p)
post=bind(cg,'CGEventPost',[C.c_uint32,C.c_void_p],None)
source=bind(cg,'CGEventSourceCreate',[C.c_int32],C.c_void_p)
def normal():
    w=windows(17,0)
    try:
        d=data(None,w,100,0,None)
        try:a=plistlib.loads(C.string_at(ptr(d),size(d)))
        finally:release(d)
    finally:release(w)
    return [x for x in a if x.get('kCGWindowLayer')==0 and x.get('kCGWindowBounds',{}).get('Width',0)>100 and x.get('kCGWindowBounds',{}).get('Height',0)>100]
def get_window(title):
    a=normal()
    if not a or a[0].get('kCGWindowOwnerName')!='VRoid Studio':raise RuntimeError('VRoid is not the foremost normal window')
    w=a[0]
    if title not in w.get('kCGWindowName',''):raise RuntimeError('Unexpected VRoid document; abort')
    return w
def main():
    p=argparse.ArgumentParser();p.add_argument('--title',required=True);p.add_argument('--size',nargs=2,type=float,required=True);p.add_argument('--points',required=True,help='JSON list of screenshot-local xy points');p.add_argument('--duration',type=float,default=1.4);p.add_argument('--activate',action='store_true');p.add_argument('--click',action='store_true');a=p.parse_args()
    if not pre(): raise RuntimeError('Quartz input permission unavailable, no changes made')
    if a.activate:
        subprocess.run(['open','-a','/Applications/VRoidStudio.app'],check=True);time.sleep(.65)
    w=get_window(a.title);bounds=w['kCGWindowBounds'];sx=a.size[0]/bounds['Width'];sy=a.size[1]/bounds['Height']
    if abs(sx-sy)>.03 or min(sx,sy)<.5 or max(sx,sy)>4:raise RuntimeError('Unexpected screenshot ratio')
    pts=json.loads(a.points)
    if not pts or not all(0<x<a.size[0] and 0<y<a.size[1] for x,y in pts):raise RuntimeError('point outside verified window')
    p2=[Point(bounds['X']+x/sx,bounds['Y']+y/sy) for x,y in pts]
    src=source(1); count=0; down=False; cur=p2[0]
    def emit(typ,p):
        nonlocal count
        e=create(src,typ,p,0)
        if not e:raise RuntimeError('CGEvent allocation failed')
        try:post(0,e);count+=1
        finally:release(e)
    try:
        emit(5,cur);time.sleep(.12);emit(1,cur);down=True;time.sleep(.14)
        if not a.click:
            if len(p2)<2:raise RuntimeError('drag requires 2+ points')
            lens=[math.hypot(y.x-x.x,y.y-x.y) for x,y in zip(p2,p2[1:])]
            total=sum(lens);steps=max(12,round(a.duration*60))
            for i in range(1,steps+1):
                if i%12==0:
                    chk=get_window(a.title)
                    if chk['kCGWindowBounds']!=bounds:raise RuntimeError('window moved')
                q=total*i/steps;acc=0
                for j,length in enumerate(lens):
                    if q<=acc+length or j==len(lens)-1:
                        f=min(1,(q-acc)/max(length,1e-9));x,y=p2[j],p2[j+1];cur=Point(x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f);break
                    acc+=length
                emit(6,cur);time.sleep(a.duration/steps)
        time.sleep(.10)
    finally:
        if down:emit(2,cur)
        if src:release(src)
    print(json.dumps({'window':w.get('kCGWindowName'),'bounds':bounds,'scale':[sx,sy],'events':count,'duration':a.duration,'path':pts,'start_logical':[p2[0].x,p2[0].y],'end_logical':[cur.x,cur.y]}))
if __name__=='__main__':main()
