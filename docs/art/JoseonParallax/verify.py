from pathlib import Path
import numpy as np
import cv2, sys
from staging import titles
shots=[x for x in titles if len(sys.argv)<3 or x in sys.argv[2:]]
cv2.setNumThreads(2)
def check(group,expected_width):
 folder=Path(__file__).resolve().parent/group/'video'
 for key in shots:
    path=folder.parent
    a=cv2.imread(str(path/'double'/(key+'.png')))
    b=cv2.imread(str(path/'stills'/(key+'.png')))
    assert a.shape == (2160,2*expected_width,3)
    assert b.shape == (1080,expected_width,3)
    # Compare the saved full and half-resolution frames to within export rounding.
    avg=cv2.resize(a,(expected_width,1080),interpolation=cv2.INTER_AREA)
    err=cv2.absdiff(b,avg)
    assert err.mean()<0.6 and err.max()<=2
    print(group,key,'verified 2:1 resolve, mean rounding error',round(err.mean(),3),flush=True)
 for key in shots:
    file=folder/(key+'-10s.mp4')
    c=cv2.VideoCapture(str(file))
    assert c.isOpened(),file
    width,height,fps,frames=map(c.get,[3,4,5,7])
    assert (width,height,fps,frames)==(expected_width,1080,30,300)
    count=0
    edgeArtifacts=0
    motion=[]
    mean=[]
    prior=None
    while True:
        ok,pix=c.read()
        if not ok:break
        edges=np.concatenate((pix[:4].reshape(-1,3),pix[-4:].reshape(-1,3),pix[:,:4].reshape(-1,3),pix[:,-4:].reshape(-1,3)))
        magenta=np.sum((edges[:,0]>104)&(edges[:,1]<35)&(edges[:,2]>156))
        edgeArtifacts=max(magenta,edgeArtifacts)
        lum=cv2.cvtColor(cv2.resize(pix,(480,360),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
        mean.append(lum.mean())
        if prior is not None:
            motion.append(cv2.absdiff(lum,prior).mean())
        count+=1
        prior=lum
    c.release()
    diffs=np.array(motion)
    assert count==300 and min(mean)>20 and max(mean)<239
    assert edgeArtifacts==0,(file,edgeArtifacts)
    assert not (diffs==0).any(),(file,'duplicate frames')
    assert diffs[110:190].mean()>max(diffs[:18].mean(),diffs[-18:].mean()),(file,'camera velocity')
    print(group,file.name, 'frames decoded',count,'seconds',count/fps,'peak missing-edge pixels',edgeArtifacts,'duplicates',sum(diffs==0),'brightness range',round(min(mean)),round(max(mean)), 'motion',*[round(np.mean(diffs[i:i+15]),2) for i in (0,28,104,180,256,284)],flush=True)

for group,width in [('16x9',1920),('4x3',1440)]:
    if not sys.argv[1:] or group in sys.argv[1:]:check(group,width)
