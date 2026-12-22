"""Head and cap1 intersection test. Run inside Blender, with -- GAME."""
from pathlib import Path
import sys

from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'Daewonsu/coat'))
from rig import attribute


def surface(path):
    buf=path.read_bytes()
    return attribute(buf,b'p',3),attribute(buf,b'tri',3)


def tree(p,faces):
    return BVHTree.FromPolygons(p,faces,all_triangles=True)


def width(points,faces,level):
    """Horizontal span of the actual triangle intersections in head space."""
    a=points[faces].reshape(-1,3)
    b=points[faces[:,[1,2,0]]].reshape(-1,3)
    keep=(a[:,1]>=level)&(b[:,1]<level)
    d=b[keep]-a[keep]
    x=a[keep,0]+(level-a[keep,1])*d[:,0]/d[:,1]
    return round(float(np.ptp(x)),3)


args=sys.argv[sys.argv.index('--')+1:]
game=Path(args[0])
root=game/'gfx/models/portraits'
p,t=surface(root/'male_head/male_head.mesh')
hats=here.parents[3]/'gfx/models/portraits/attachments/male_headgear/korean_lia'
hair=root/'attachments/male_hair/european/male_hair_european_04/male_hair_european_04_cap1.mesh'
models={f'head {k}':tree(p*[k,1,k],t) for k in (1.,1.03,1.06)}
models['cap1']=tree(*surface(hair))
def delta(key):
    return surface(root/f'male_head/blendshapes/male_head_bs_{key}.mesh')[0]-p

asian=p+.95*delta('asian_east')
models['asian']=tree(asian,t)
for key,w in [('fat',.45),('gaunt',1.)]:
    models[key]=tree(asian+w*(delta(key+'_body')+delta(key+'_head')),t)

bad=0
if '--compare' in args:
    gat=root/'attachments/male_headgear/korean_agitator/male_headgear_korean_agitator_01/male_headgear_korean_agitator_01.mesh'
    print('Y=50 cm, vanilla agitator straps:',width(*surface(gat),50),'cm, cap1 hair:',width(*surface(hair),50),'cm')
for code in ['09','10','11']:
    points,faces=surface(hats/code/f'male_headgear_korean_eafp_{code}.mesh')
    if '--compare' in args:
        print(code,'width at Y=50 and 55 cm:',width(points,faces,50),width(points,faces,55),
              'max span:',round(float(np.ptp(points[:,0])),3))
    hat=tree(points,faces)
    for tag,model in models.items():
        hits=hat.overlap(model)
        dist=min(model.find_nearest(q)[-1] for q in points)
        print(code,tag,round(dist,3),'cm, triangle pairs',len(hits))
        if hits:
            ids=np.unique(faces[[i for i,j in hits]])
            q=points[ids]
            print(' local',q.min(0).round(2),q.max(0).round(2),ids[:10])
            bad+=1
if '--all' in args:
    # Check the moving head and cap1 hair, including every sampled robe
    # and the portion of the kerchief bound to the upper torso.
    sys.path.insert(0,str(here.parent))
    sys.path.insert(1,str(here.parents[1]/'Daewonsu'))
    from studio import fitting, PARTS, ROBES, CAPS
    from poses import _clip

    samples=[]
    for clip in sorted((root/'male_body').glob('male_body_idle[1-8]_*.anim')):
        pose=clip.stem.removeprefix('male_body_')
        end=len(_clip(clip)[1]['t'][2])-1
        samples.extend((pose,frame) for frame in (0,end//2,end))
    if not samples:
        raise FileNotFoundError('No male idle animations in '+str(root))
    fitting.PARTS={}
    tests=0
    for shape,w in [(None,1.),('gaunt',1.),('fat',.45)]:
        for name,frame in samples:
            body,head=fitting.transform(game,name,frame)
            parts=fitting.fitted(game,name,frame,shape,w,beard=False)
            targets={k:tree(parts[k].p,parts[k].tri) for k in ('head','hair')}
            for code in CAPS:
                hat=fitting.Surface(PARTS[code].with_suffix('.mesh'),head)
                mesh=tree(hat.p,hat.tri)
                compare=targets.copy()
                if code=='10':
                    for key in ROBES:
                        stem=PARTS[key]
                        morphs=[(stem.with_name(stem.name+'_bs_'+shape+'.mesh'),w)] if shape else []
                        robe=fitting.Surface(stem.with_suffix('.mesh'),body,morphs)
                        compare[key]=tree(robe.p,robe.tri)
                for key,target in compare.items():
                    tests+=1
                    hits=mesh.overlap(target)
                    if hits:
                        print(shape,code,key,name,frame,'triangle pairs',len(hits))
                        bad+=1
        print('Posed checks',shape,len(samples),'frames',flush=True)
    print('Posed checks:',tests,'pairs')
elif '--robes' in args:
    # Check the rear leaf of the bokgeon against posed collars and shoulders.
    sys.path.insert(0,str(here.parent))
    from studio import fitting, PARTS, ROBES

    samples=[('rest',0)]+[(f'idle{i}_1',frame) for i in range(1,9) for frame in (0,30,70)]
    for name,frame in samples:
        body,head=fitting.transform(game,name,frame)
        hat=fitting.Surface(PARTS['10'].with_suffix('.mesh'),head)
        cloth=tree(hat.p,hat.tri)
        for key in ROBES:
            coat=fitting.Surface(PARTS[key].with_suffix('.mesh'),body)
            hits=cloth.overlap(tree(coat.p,coat.tri))
            if hits:
                print('10',key,name,frame,'triangle pairs',len(hits))
                bad+=1
    print('Bokgeon against robes:',len(samples)*len(ROBES),'samples')
assert not bad
