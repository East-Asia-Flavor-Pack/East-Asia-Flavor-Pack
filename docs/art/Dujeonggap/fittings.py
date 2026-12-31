"""Rivets, collar rosettes, cast dragons and the knotted silk war sash."""
import numpy as np
from numpy import cos, sin, pi

from outfit_io import unit
from textile import map_uv


def arc(points):
    return np.r_[0., np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]


def sample(panel,r,c):
    """Barycentric attachment on the same triangle diagonal as Tailor.grid."""
    h,w = panel.p.shape[:2]
    i,j = min(int(r),h-2), min(int(c),w-2)
    a,b = r-i,c-j
    step = 1
    if a+b > 1:
        i,j,a,b,step = i+1,j+1,1-a,1-b,-1

    def interpolate(values):
        return (1-a-b)*values[i,j]+a*values[i+step,j]+b*values[i,j+step]

    return interpolate(panel.p), unit(interpolate(panel.n)), interpolate(panel.skin)


def along(panel,row,distance):
    i = min(int(row), len(panel.p)-2)
    path = panel.p[i] + (row-i)*(panel.p[i+1]-panel.p[i])
    s = arc(path)
    return sample(panel,row,np.interp(distance,s,np.arange(len(s))))


def stud(suit, anchor, radius=.43, tile='stud', lift=0.):
    """Turned head over a buried rim. Each fastening moves as one piece."""
    p,n,key = anchor
    up = np.array([0.,1.,0.]) if abs(n[1]) < .96 else np.array([0.,0.,1.])
    right = unit(np.cross(n,up))
    up = np.cross(right,n)
    petals = tile == 'flower'
    count = 30 if petals else (24 if tile=='lion' else 12 if radius>.7 else 6)
    a = np.arange(count)*2*pi/count
    ring = np.stack((cos(a),sin(a)),1)
    if petals:
        ring *= (1+.088*cos(5*a+.28)+.029*cos(10*a+.8))[:,None]
    floor = -.14 if radius < .7 else -.27
    rim, centre = (.18,.34) if radius < .7 else (.22,.36)
    if petals or tile=='lion':
        rim,centre = .285,.56
    # Viewed from outside, increasing polar angle runs towards -up.
    q = np.vstack((ring*.96,ring*.90,[0.,0.]))
    depth = np.r_[np.full(count,floor),np.full(count,rim),centre]
    points = p+(depth+lift)[:,None]*n+radius*(q[:,0:1]*right-q[:,1:2]*up)
    i = np.arange(count)
    j = (i+1)%count
    tri = np.vstack((np.stack((i,j,i+count),1),np.stack((j,j+count,i+count),1),
                     np.stack((i+count,j+count,i*0+count*2),1)))
    if tile == 'lion':
        # Close the inside of the medallion where it bridges a pleat.
        tri = np.vstack((tri, np.stack((i[1:-1],i[2:],i[1:-1]*0),1)[:,::-1]))
    suit.add(points,tri,map_uv(tile,.5+.47*q[:,0],.5+.47*q[:,1]),key)


def chest(suit,panel,front):
    # In the Moscow armour each line of small nails is followed by fewer,
    # wider roundels. Space measured along the cloth rather than in UV pixels.
    heights = panel.p[:,5,1]
    def row(y):
        return np.interp(-y,-heights,np.arange(len(heights)))
    for j,level in enumerate((142,136.75,131.5,126.25,121,115.75,100.5,94,87.5,81,74.5,68,61.5)):
        r = row(level)
        span = arc(panel.p[round(r)])[-1]
        start = 4.9 if front else (5.45 if level<86 else 1.04)
        if front and level > 129:
            start = 5.1
        end = min(span-4.95, 15.5 if level>136 and front else 21.6 if level>116 else 38)
        step = 2.06 if level>101 else 4.35
        for d in np.arange(start,end+.06,step):
            stud(suit,along(panel,r,d))
        if level < 118:
            continue
        r = row(level-2.65)
        length = arc(panel.p[round(r)])[-1]
        spacing = 8.2 if front else 8.65
        first = (7.1 if j%2==0 else 10.3) if front else (2.8 if j%2 else 6.9)
        for d in np.arange(first,min(end+1,length-5),spacing):
            stud(suit,along(panel,r,d),1.26,'gilt')
    # Lozenge groups flank each of the four lion roundels at the hem.
    # Leave the outermost nail clear of the side vent's 3.65 cm binding.
    for axis in (8.4,24.35):
        for k in range(-2,3):
            for m in range(-2+abs(k),3-abs(k),2):
                stud(suit,along(panel,row(53+2.04*k),axis+1.68*m),.43)
    stud(suit,along(panel,row(55.2),18.7),1.38,'gilt')
    stud(suit,along(panel,row(47.2),18.7),3.48,'lion',.17)
    # Divide the neck edging by arc length, including the turn over the shoulder.
    stop,count = (17,10) if front else (9,6)
    length = arc(panel.p[:stop,0])
    for s in (np.arange(count)+.5)*(length[-1]/count):
        r = np.interp(s,length,np.arange(stop))
        stud(suit,along(panel,r,3.28),1.17,'flower',.21)
    if front:
        stud(suit,sample(panel,16.5,.7),.9,'flower',.85)


def arm(suit,panel):
    # Leave the part hidden under the arm plain.
    for r in (6.6,9.6,12.55):
        path = arc(panel.p[round(r)])
        for d in np.arange(0,path[20],2.18):
            stud(suit,along(panel,r,d),.43)
        for d in np.arange(path[35],path[33],-2.18):
            stud(suit,along(panel,r,d),.43)


def tube(suit,pts,size,skin,tile='gilt',sides=8,depth=1.):
    """Transport a frame along a chased metal casting or a thick folded tie."""
    pts = np.asarray(pts)
    tangent = unit(np.gradient(pts,axis=0))
    axis = np.array([0.,0.,1.])
    frames = []
    for d in tangent:
        if abs(d@axis)>.985:
            axis = np.eye(3)[np.argmin(abs(d))]
        axis = unit(axis-d*(axis@d))
        frames.append([axis,np.cross(d,axis)])
    n,b = np.array(frames).transpose(1,0,2)
    a = np.linspace(0,pi*2,sides+1)[None,:,None]
    radius = np.broadcast_to(size,(len(pts),))[:,None,None]
    p = pts[:,None]+radius*(depth*cos(a)*n[:,None]+sin(a)*b[:,None])
    suit.grid(p,tile,np.asarray(skin)[:,None])


def dragon(suit,side,front,sleeve):
    # The crest follows the shoulder and turns towards the outside of the arm.
    # Sample the ridge at each mounting foot, then use it as a local coordinate frame.
    support = np.vstack((front.p[0],sleeve.p[:,9]))
    bindings = np.vstack((front.skin[0],sleeve.skin[:,9]))
    use = np.r_[np.arange(20),np.arange(21+7,len(support))]
    span = side*support[use,0]
    def place(coords):
        x,h,z = np.array(coords).T
        q = np.interp(x,span,np.arange(len(span)))
        i = np.minimum(q.astype(int),len(span)-2)
        def interp(arr):
            return arr[use[i]] + (q-i)[:,None]*(arr[use[i+1]]-arr[use[i]])
        p = interp(support)
        p[:,1] += h
        p[:,2] += z
        return p,interp(bindings)

    def cast(nodes,radii,material='gilt',sides=8,depth=1.):
        p,key = place(nodes)
        tube(suit,p,radii,key,material,sides,depth)

    # Sinuous body, a raised dorsal ridge and three pairs of short legs.
    x = np.linspace(10.75,25.7,27)
    h = .74+.54*sin((x-10.7)*.87)+.17*cos(x*1.5)
    z = -.27+.23*cos(x*.97)
    size = np.interp(x,[10.75,12,15,21,25.7],[.07,.29,.54,.68,.79])
    cast(np.stack((x,h,z),1),size,'gilt',10)
    cast(np.stack((x,h+size*.87,z),1),size*.22,'bronze',6)
    for sign in (-1,1):
        for a in [14.6,20.9,24.4]:
            y = np.interp(a,x,h)
            cast([(a,y,-.22),(a-.46,y*.78,.48*sign-.2),(a-.76,.14,.83*sign-.2),
                  (a-.22,-.18,1.18*sign-.2)],[.35,.32,.21,.09])
        # Swept horns and flame tufts behind the brow.
        for j in (0,1):
            cast([(25.9,2.37-j*.4,.3*sign),(24.94,3.18-j*.6,.71*sign),
                  (24.26,3.2-j*.53,.78*sign),(23.22+j*.32,3.82-j*.63,.67*sign)],
                 [.36,.34,.19,.025])
    # Neck, snout, open lower jaw and brows.
    cast([(24.5,.23,0),(25.1,1.31,0),(25.45,2.15,0),(26.17,2.57,0),
          (26.82,2.44,0),(27.42,2.36,0),(28.,2.56,0),(28.39,2.94,0)],
         [.69,.83,1.,1.04,.69,.45,.49,.08],'gilt',12,1.02)
    cast([(25.87,1.45,0),(26.53,1.33,0),(27.54,1.12,0),(28.14,1.4,0)],
         [.59,.36,.25,.035],'gilt',9,1.43)
    for sign in (-1,1):
        cast([(25.73,2.88,.76*sign),(26.16,2.97,.93*sign),(26.81,2.84,.74*sign)],
             [.1,.22,.035])
        cast([(26.22,2.56,.82*sign),(26.38,2.61,.97*sign),(26.56,2.59,.84*sign)],
             [.075,.167,.065],'black')
        cast([(27.68,2.19,.26*sign),(27.58,1.67,.26*sign)],[.15,.021])
        cast([(27.54,2.44,.48*sign),(27.,2.13,.9*sign),(26.1,1.88,1.28*sign),
              (25.4,2.11,1.32*sign)],[.075,.086,.058,.014],'bronze',5)


def ties(suit,belt,front):
    root,normal,key = sample(belt,6,36.75)
    root = root+normal*1.15
    # The knot catches two unequal ends of the sash, just off the centre seam.
    for sign in (-1,1):
        v = np.linspace(0,1,23)[:,None]
        u = np.linspace(-1,1,7)
        y = root[1]-(39.3+sign*6.85)*v+.52*u
        x = root[0]+(sign*3.68-1.1)*(1-np.exp(-v*8))+1.64*sin(v*6.3)+u*(1.65+.83*v)
        # Use the same row of the skirt for the ends and for the studs below them.
        pts,keys = [],[]
        for h,col in zip(y[:,3],x):
            r = np.interp(-h,-front.p[:,6,1],np.arange(len(front.p)))
            lo = int(r)
            row = front.p[lo]*(lo+1-r)+front.p[lo+1]*(r-lo)
            piece = [sample(front,r,np.interp(max(0,k),row[:,0],np.arange(len(row)))) for k in col]
            pts.append([p[0] for p in piece])
            keys.append([p[2] for p in piece])
        points = np.array(pts)
        points[:,:,0],points[:,:,1] = x,y
        points[:,:,2] -= 1.88-.27*sign+.19*cos(u*pi)+.31*cos(3*v)+.38*np.exp(-v*12)
        keys = np.array(keys)
        suit.grid(points,'knot',keys)
        suit.grid(points+[0,0,.145],'satin',keys,True)
        for j in (0,-1):
            tube(suit,points[:,j]+[0,0,.065],.105,keys[:,j],'braid',5)
        tube(suit,points[-1]+[0,0,.065],.12,keys[-1],'braid',5)
        t = np.linspace(0,pi,17)
        path = root+np.stack((sign*(5.84+.68*sign)*sin(t),1.52*sin(2*t)-(.5-.75*sign)*sin(t),-.74*sin(t)),1)
        tube(suit,path,.93+.42*sin(t),np.tile(key,(len(t),1)),'satin',10,.51)
    p = root+np.array([[-1.05,-2.7,.1],[-.86,-2.2,-.48],[0,0,-1.11],
                        [.69,2.,-.57],[.82,2.6,.18]])
    tube(suit,p,[.43,1.54,1.88,1.57,.49],np.tile(key,(len(p),1)),'satin',14,.81)


def decorate(suit,panels,sleeves,belt):
    for side in (-1,1):
        for front in (True,False):
            chest(suit,panels[side,front],front)
        arm(suit,sleeves[side])
        dragon(suit,side,panels[side,True],sleeves[side])
    ties(suit,belt,panels[1,True])
