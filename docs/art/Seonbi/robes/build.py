"""Three late Joseon scholar garments in Victoria 3 portrait coordinates (cm).

Run with python -B docs/art/Seonbi/robes/build.py [style ...] [--mesh-only].
The body and all stitched accessories use a single material per garment.
"""
import sys
from pathlib import Path
import argparse
import numpy as np
from numpy import cos, sin, exp, pi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'Daewonsu'/'coat'))
from rig import rig, OUTFITS
from outfit_io import save_dds, save_mesh, unit
import fabric

OUT = OUTFITS/'seonbi'
TAU = 2*pi
# Pattern blocks defined by height, half-width, front, back and roundness.
BLOCK = np.array([
    (10,30,-15,22,2.16), (35,28.5,-14.5,20,2.2), (65,25,-13.2,17.5,2.3),
    (82,22.2,-12.6,14.8,2.32), (93,19.5,-13.6,12.6,2.3),
    (100,18.4,-15.3,11.1,2.3), (107,17.7,-16.05,9.9,2.25),
    (112,17.6,-16.73,9.2,2.24), (118,19,-17.5,9.36,2.26),
    (126,21.4,-17.24,9.48,2.42), (133,23,-15.6,9.33,2.58),
    (139,23.4,-13.4,8.83,2.57), (142,22.5,-11.9,8.12,2.46),
    (144,21.6,-10.74,7.13,2.39), (145,20,-10.21,6.66,2.32),
    (146,17.3,-9.96,6.2,2.28), (147,13.1,-9.6,5.65,2.1),
    (148,8.2,-9.4,4.85,2.)
])


def ramp(x):
    return np.clip(x,0.,1.)


def soft(x, width):
    return exp(-(x/width)**2)


def tuck(x, width):
    return .58*soft(x-width,width)-soft(x,width*.86)


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)


class Robe:
    def __init__(self, style):
        self.style = style
        self.sim = style == 'simui'
        self.blue = style == 'jungchimak'
        self.hem = {'dopo':13.,'simui':19.,'jungchimak':23.}[style]
        self.girth = {'dopo':1.,'simui':1.035,'jungchimak':.946}[style]
        self.pts, self.uv, self.faces, self.skin = [], [], [], []
        self.count = 0

    def grid(self, coords, tile, flip=False, tex=None, skin='robe', sample=None):
        p = np.asarray(coords, float)
        h,w = p.shape[:2]
        i = np.arange(w*(h-1)).reshape(-1,w)[:,:-1].ravel()[:,None]
        tri = (i+[0,1,w,1,w+1,w]).reshape(-1,3)
        if tex is None:
            tex = np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
        self.faces.append(self.count+(tri[:,::-1] if flip else tri))
        self.pts.append(p.reshape(-1,3))
        self.uv.append(fabric.uv(tile,*tex).reshape(-1,2))
        self.count += w*h
        self.skin.append((skin,(p if sample is None else sample).reshape(-1,3)))

    def tube(self, path, size, tile, sides=8, axis=(0.,0.,-1.)):
        path = np.asarray(path,float)
        d = unit(np.gradient(path,axis=0))
        n = np.array(axis)
        frames = []
        for t in d:
            if abs(t@n)>.989:
                n = np.eye(3)[np.argmin(abs(t))]
            n = unit(n-(n@t)*t)
            frames.append([n,np.cross(t,n)])
        a = np.linspace(0,TAU,sides+1)[None,:,None]
        n, b = np.array(frames).transpose(1,0,2)
        r = np.broadcast_to(size,(len(path),))[:,None,None]
        self.grid(path[:,None,:]+r*(cos(a)*n[:,None,:]+sin(a)*b[:,None,:]),tile)

    def bead(self, center, size, tile):
        a,t = np.meshgrid(np.linspace(-pi,pi,15),np.linspace(.04,pi-.04,9))
        self.grid(center + size*xyz(sin(a)*sin(t),cos(t),-cos(a)*sin(t)),tile)

    def dimensions(self, y):
        rx, f, b, n = [np.interp(y,BLOCK[:,0],col) for col in BLOCK.T[1:]]
        rx *= 1+(self.girth-1)*ramp((142-y)/52)
        return rx,f,b,n

    def drape(self, a, y):
        # Cloth draws into the belt and the underarm. Deepening vertical
        # folds at the hem have a different phase on each overlapping panel.
        fall = ramp((110-y)/72)
        phase = a*12 + .6*sin(3*a+.04*y)+.32*cos(7*a-.02*y)
        f = (.4+.93*fall)*ramp((109-y)/14)*(sin(phase)+.32*sin(2*phase+.48))
        f += fall*.36*cos(8*a+y*.041)
        arm = soft(abs(a)-1.45,.57)
        f += arm*(.73*tuck(y-124+4*cos(a)+1.05*sin(a),1.45)
                  +.55*tuck(y-129+6*cos(a),1.4)+.47*tuck(y-119+6*cos(a),1.5))
        f += .62*soft(y-113.5,6)*sin(a*17+.23*y)*ramp(abs(a)*1.6)
        f += .49*soft(abs(a)-.98,.53)*tuck(y-118-8*(abs(a)-1.1),1.4)
        f += .55*soft(abs(a)-2.5,.48)*tuck(y-121+9*cos(a*2.6),1.7)
        # Bias folds pull from the collar and converge above the waist.
        bias = abs(a)-.69+.012*(y-121)+.045*sin(a*5)
        f += .48*soft(y-127,10)*tuck(bias,.096)
        f += .36*soft(y-121,6)*tuck(bias+.23,.082)
        f += .47*soft(abs(a)-.81,.5)*tuck(y-116-4.3*sin(a*2.7),1.29)
        return f

    def section(self,a,y,extra=0):
        rx,f,b,n=self.dimensions(y)
        s,c=sin(a),cos(a)
        r=(abs(s)**n+abs(c)**n)**(-1/n)
        d=self.drape(a,y)+extra
        return xyz(s*(r*rx+d),y,(b+f)/2-c*(r*(b-f)/2+d))

    def front(self,x,y,out=0):
        rx,f,b,n=self.dimensions(y)
        u=np.clip(x/rx,-.9999,.9999)
        a=np.arctan2(u,(1-abs(u)**n)**(1/n))
        # A second evaluation corrects for lateral displacement by the folds.
        a=np.arctan2(u-self.drape(a,y)*sin(a)/rx, (1-abs(u)**n)**(1/n))
        z=self.section(a,y)[...,2]
        return xyz(x,y,z-out)

    def torso(self):
        a = np.linspace(-pi,pi,97)
        heights = np.r_[148.,147.3,146.6,146,145,144,142,np.arange(140,95,-1.5),
                        np.linspace(94, self.hem+6,25),self.hem+5,self.hem+3,self.hem+.8,self.hem]
        y = heights[:,None]
        drop = ramp((100-y)/70)
        h = y+drop**2*(.66*sin(7*a)+.29*sin(15*a)+.85*cos(a))
        p=self.section(a,h)
        # Turn the fabric down into the inner shirt below the back collar.
        r=np.hypot(p[:,:,0]/8.65,(p[:,:,2]+2.)/8.52)
        p[:,:,1] -= ramp((1.58-r)/.54)*np.maximum(0,h-145.12-1.58*(p[:,:,2]+2)/8.52)
        # A hanbok shoulder slopes gently from the neck into the sleeve.
        # Pull the body panel inside the shoulder seam, away from the arm.
        slope = ramp((abs(p[:,:,0])-8.2)/14.)*ramp((h-129.)/12.)
        p[:,:,1] -= 2.36*slope
        p[:,:,0] *= 1-.049*slope
        p[:,-1]=p[:,0]
        uv = np.broadcast_arrays(a/TAU+.5,(148-y)/135)
        if self.blue:
            # The two side openings diverge below the waist. Each edge
            # has its own return and a recessed inner robe behind it.
            for i,j,sign in [(0,24,-1),(24,72,0),(72,96,1)]:
                q=p[:,i:j+1].copy()
                for col,side in [(0,-1),(-1,1)]:
                    if (col==0 and i==0) or (col==-1 and j==96):
                        continue
                    s=np.sign(q[:,col,0])
                    spread=ramp((94-y[:,0])/63)**1.3
                    q[:,col,2] -= side*s*spread*.78
                    lip=q[:,col].copy()
                    lip[:,0]-=.66*s
                    self.grid(np.stack([q[:,col],lip],1),'lining',col==0)
                self.grid(q,'robe',tex=[x[:,i:j+1] for x in uv])
            for side in [-1,1]:
                ang=np.linspace(-.42,.42,13)+side*pi/2
                self.grid(self.section(ang,np.linspace(102,self.hem+.5,29)[:,None],-.94),'lining')
        else:
            self.grid(p,'robe',tex=uv)
        # Opaque turnbacks at both ends. The lining at the neck continues
        # until the shirt overlaps the portrait's head attachment.
        foot = p[-1]
        self.grid([foot,foot*[.97,1,.97],foot*[.96,1,.96]+[0,5.,0]],'lining')
        self.grid([p[0],p[0]*[.68,1,.67]-[0,1.6,0],p[0]*[.36,1,.45]-[0,4.3,0]],'snow',True)
        if self.sim:
            self.grid(p[-4:]+.23*xyz(sin(a),0,-cos(a)), 'ink')
        if self.style=='dopo':
            # Jeonsam, a second panel resting above the split at the back.
            t=np.linspace(0,1,45)[:,None]
            u=np.linspace(-1,1,33)
            theta=pi+u*(.87+.11*t)
            h=(1-t)*123+t*(self.hem+1.3+.49*cos(u*6))
            extra=.52+.24*t+.13*sin(u*13+t)
            extra-=.19*soft(h-90.,8)*soft(u,.39)
            flap=self.section(theta,h,extra)
            self.grid(flap,'tie')
            for j in (0,-1):
                self.tube(flap[:,j],.13,'collar',6)
            self.grid([flap[-1],flap[-1]*[.962,1,.95]],'lining')
        # Sewn overlap runs down the wearer's right side.
        t=np.linspace(0,1,55)[:,None]
        ang=-.72+.21*t+.028*sin(t*5.2)+np.linspace(-.042,.042,5)
        h=(1-t)*116+t*(self.hem+(5.9 if self.sim else 1.5))
        lap=self.section(ang,h,.22+.07*cos(np.linspace(-pi,pi,5)))
        self.grid(lap,'tie')
        self.tube(lap[:,-1],.077,'lining',5)

    def collar(self):
        # A second, lower neckline on the white inner jeogori. Let both
        # edges run underneath the outer lapels past the crossing.
        if not self.sim:
            shirt_x,shirt_y=np.meshgrid(np.linspace(-4.81,4.81,17),np.linspace(144.,131.8,17))
            self.grid(self.front(shirt_x,shirt_y,.114),'snow')
            for side in [-1,1]:
                t=np.linspace(0,1.42 if side>0 else .86,19)[:,None]
                u=np.linspace(0,1,9)
                x=side*(4.22-5.02*t+1.35*u)
                y=145.2-5.78*t-.74*u
                p=self.front(x,y,.296+.098*side+.051*sin(pi*u))
                self.grid(p,'snow',side<0)
                self.tube(p[:,-1],.065,'snow',5)
        # Lay the wearer's right panel first, then the longer left lapel over it.
        # The two edge curves follow the nape over the shoulder and cross the chest.
        for side in (-1,1):
            rows=[]
            cross=np.array([0,.055,.21,.255,.31,.43,.65,.88,.965,1.])
            arch=.13*sin(cross*pi)
            for a in np.linspace(0,pi/2,15):
                inner = np.array([side*6.82*sin(a),150.2-.34*sin(a),-2.05+6.92*cos(a)])
                outer = np.array([side*11.46*sin(a),145.82+1.15*sin(a),-2+9.25*cos(a)])
                rows.append(inner+cross[:,None]*(outer-inner)+[0,.25,0]+xyz(0,arch,0))
            # Extend the folded standing collar into the two strips of dongjeong.
            for i,j in [((6.46,149.3,-6.3),(11.73,146.13,-7.98)),
                        ((5.72,147.25,-9.75),(11.8,143.35,-11.55))]:
                p=np.array(i)+cross[:,None]*(np.subtract(j,i))
                p[:,0]*=side
                rows.append(p+xyz(0,arch,-arch))
            shift = .85 if side==1 else .33
            # Control points are the two sides of the cloth in front elevation.
            if self.sim:
                path=[(5.3,145.2,11.4,140.5),(3.3,142,10.3,137.8),
                      (0,139.5,7.5,134.7),(-3.8,136.6,3.5,131.44),
                      (-8,133.4,-.8,128.14),(-11.8,130.2,-5.1,125.4),
                      (-15.5,127,-10.4,121.9),(-17.9,124.6,-15.15,119.1)]
            else:
                dip=2.4 if self.blue else 0
                path=[(5.14,145.2,11.35,141),(3.36,141.8,9.62,138),
                      (0,137.1-dip,6.94,133-dip),(-3.6,132.6-dip,3.5,128-dip),
                      (-7.6,127.8-dip,-.55,123.5-dip),(-11.25,123.6-dip,-4.65,119.4-dip),
                      (-13.2,120.8-dip,-8.85,116-dip),(-12.36,119.4-dip,-11.55,114-dip)]
            # The underlap finishes beneath the crossing. Keep the back half symmetric.
            if side<0:
                path = path[:4]
            for k in np.linspace(0,len(path)-1,(len(path)-1)*4+1):
                x1,y1,x2,y2 = [np.interp(k,np.arange(len(path)),column) for column in zip(*path)]
                x = side*(x1+(x2-x1)*cross)
                y = y1+(y2-y1)*cross
                amount = shift+arch+.09*soft(cross-.16,.085)
                if side<0:
                    amount -= ramp(k-2.)*(.28+.55*(1-cross))
                rows.append(self.front(x,y,amount))
            strips = np.stack(rows)
            # Turn the exposed edges inwards so they remain solid in profile.
            for j,delta in ((0,-1),(-1,1)):
                rim=strips[:,j].copy()
                inside=rim.copy()
                inside[:17,1]-=1.29
                inside[:17,0]-=side*.32
                inside[17:,2]+=shift+.2
                self.grid(np.stack([rim,inside],axis=1),'lining' if j==-1 else 'snow',
                          (side*delta)<0)
            self.grid(strips[:,:4], 'snow',side<0)
            self.grid(strips[:,3:], 'collar',side<0)
            self.tube(strips[:,3],.076,'ink' if self.sim else 'snow',6)
            self.tube(strips[:,-1],.094,'ink' if self.sim else 'facing',6)
        # Two pale cloth toggles on the square-edged scholar's coat.
        if self.sim:
            for x,y in [(-11.6,125.),(-14.46,122.7)]:
                self.bead(self.front(x,y,1.62),[.56,.54,.42],'snow')
        else:
            self.goreum()

    def ribbon(self, edge, width, tile, distance):
        # A soft folded ribbon, with an irregular roll at the cut end.
        x,y=np.array(edge).T
        t=np.linspace(0,1,len(x))
        d=unit(np.column_stack((-np.gradient(y),np.gradient(x))),fallback=(0,1))
        u=np.linspace(-1,1,9)
        k=u[None,:]*np.broadcast_to(width,t.shape)[:,None]/2
        dx=x[:,None]+d[:,0:1]*k
        dy=y[:,None]+d[:,1:2]*k
        lift=np.broadcast_to(distance,t.shape)[:,None]+.11*cos(4*u+.79*sin(t[:,None]*8))
        p=self.front(dx,dy,lift)
        self.grid(p,tile)
        self.grid([p[-1],p[-1]+[0,.06,.175]],'lining')
        return p

    def goreum(self):
        # Tied fabric fastening above the cord. Short loop, longer falling tails.
        x,y = (-11.95,117.25) if self.blue else (-12.32,119.45)
        for side in (1,-1):
            t=np.linspace(0,1,18)
            line=xyz(x+side*(.31+1.46*sin(pi*t*.76))-.85*t,y-t*(13+side*2.4),0)
            self.ribbon(line[:,:2],2.15+.39*t,'tie',.57+.82*soft(t,.25))
        t=np.linspace(0,pi,18)
        p=self.front(x+5.76*sin(t),y+.81*cos(t)-.54*sin(t),1.85+.46*sin(t))
        self.tube(p,.56,'facing',9)
        self.bead(self.front(x,y,1.79),[1.59,1.16,.84],'tie')

    def band(self):
        a=np.linspace(-pi,pi,97)
        h=109.4 if self.sim else (111.5 if self.blue else 112.4)
        y=h-.65*cos(a)+.24*sin(2*a)
        if self.sim:
            def strip(u,v,tile,lift):
                k=np.linspace(u,v,5)[:,None]
                self.grid(self.section(a,y-k,lift+.12*cos(k*.97)),tile)
            strip(-2.84,2.84,'snow',.55)
            for side in [-1,1]:
                mid=2.41*side
                strip(mid-.48,mid+.48,'ink',.72)
            # Daedae with two separate, black-edged pendant ends.
            for side in [-1,1]:
                t=np.linspace(0,1,36)
                path=np.column_stack([side*(1.45+2.3*t+.29*sin(t*7)),h-.8-(32.+side*2.3)*t])
                ends=self.ribbon(path,4.94-.57*t,'snow',1.38+.14*side)
                for j in [0,7]:
                    self.grid(ends[:,j:j+2]-[0,0,.041],'ink')
                self.grid(ends[-2:]-[0,0,.08],'ink')
            self.bead(self.front(0.,h-.72,1.47),[2.46,1.97,1.02],'snow')
            for i in range(3):
                self.tube(self.front(np.linspace(-1.7,1.7,12),h-1.3+i*.56,2.45),.15,'ink',6)
        else:
            # Two strands of a braided sejodae meet below the fastening.
            for d in [-.52,.52]:
                self.tube(self.section(a,y+d,.87+.45*soft(a+.67,.42)),.455,'cord',9)
            x0 = -6.05 if not self.blue else -5.33
            for side in [-1,1]:
                t=np.linspace(0,1,27)
                x=x0+side*(.64+1.48*sin(t*1.98))+.62*sin(5*t)
                yy=h-1.48-t*(20.+side*1.58)
                path=self.front(x,yy,1.53+.26*cos(4*t))
                self.tube(path,.29,'cord',7)
                a=np.linspace(0,TAU,28)
                loop=self.front(x0+side*(1.71+1.68*sin(a)),h-1.55+.99*cos(a),1.72)
                self.tube(loop,.32,'cord',8)
                tip=path[-1]
                self.bead(tip,[.89,1.03,.88],'jade' if not self.blue else 'silver')
                self.tube([tip+[0,-v,0] for v in (.75,1,1.5,1.72)],[.62,.83,.84,.63],'brass')
                self.tube([tip+[0,-v,.024*v] for v in (1.5,2.,3.5,8,11.7,11.8)],
                          [.59,.96,1.06,1.16,1.38,.06],'fringe',24)
                for k in range(9):
                    phi=TAU*k/9
                    pts=[tip+[r*cos(phi),-v,r*sin(phi)+.024*v] for v,r in [(2,.94),(4,1.03),(8,1.16),(11.59,1.36)]]
                    self.tube(pts,.049,'cord',4)
            self.bead(self.front(x0,h-1.36,2),[1.46,1.31,.76],'cord')
            self.bead(self.front(x0,h-1.36,2.69),[.63,.67,.33],'jade')

    def sleeve(self, side):
        # Use the same arm centreline for the sleeve, lining and under-shirt.
        # The underside is cut on a curve, with more room behind the forearm.
        s=np.r_[np.linspace(-6,-1,6),np.linspace(0,50,32),51.,51.9,52.65]
        k=[-6,-2,0,6,12,19,24,30,36,45,52.65]
        def profile(a):
            return np.interp(s,k,a)
        center=xyz(profile([14,16,17.7,20.9,25,30,33.8,37.4,40.6,45.5,49.07]),
                   profile([138,137,135.6,131.6,126.5,121,117.3,113,109,102.6,99.28]),
                   profile([-1.6,-1.4,-1.13,-.8,0,.43,.83,-.67,-2.1,-4.57,-6.14]))
        # Ease around the joint, then follow the forearm down to the wrist.
        r=profile([4.55,8.45,8.55,7.92,7.24,6.75,6.36,6.31,6.12,5.68,5.57])
        axis=unit(np.array([.64,-.76,.06])+ramp((s-17)/15)[:,None]*[-.052,.072,-.34])
        right=unit(np.cross([0,0,1],axis))
        back=unit(np.cross(axis,right))
        a=np.linspace(-pi,pi,41)[None,:]
        # Keep the drape at the opening. The elbow needs much less fullness
        # at the back, especially when both hands meet in front of the waist.
        extent = 3.6 if self.sim else (2.75 if self.blue else 4.45)
        width=profile([0,0,.05,.12,.24,.32,.46,.58,.8,.94,1])[:,None]
        if self.sim:
            width *= 1.-.38*ramp((s[:,None]-44)/8)
        th=s[:,None]
        wave=.28*sin(6*a+.09*th)+.18*sin(10*a-.06*th)
        bend=.62*tuck(th-24-4.25*sin(a),1.53)+.45*tuck(th-20+3*cos(a),1.46)
        crease = tuck(th-28+3.7*cos(a*2-.2),1.72)+.75*tuck(th-34-4*sin(a+.7),1.7)
        fold=width*wave+1.08*bend+.48*tuck(th-13-3*sin(2*a),1.46)+.41*crease
        loose=width*extent*(.5+.5*sin(a))**2
        # Round off the sleeve head and taper the outer forearm.
        taper = .55*soft(th-4,6)+.64*soft(th-31,14)
        dr=(r[:,None]+fold)*cos(a)-.26*loose-taper*ramp(cos(a))**2
        db=(r[:,None]+fold)*sin(a)+loose
        # Hold the outer cuff away from its pale facing as the wrist rolls.
        pad = ramp((th-45)/5)*np.maximum(0,5.98-np.hypot(dr,db))
        dr += pad*cos(a)
        db += pad*sin(a)
        free=dr[...,None]*right[:,None,:]+db[...,None]*back[:,None,:]
        p=center[:,None,:]+free+axis[:,None,:]*(loose*width*.22)[...,None]
        p[:,:,1]+=(2.54*soft(th+4.9,4.)-2.72*soft(th-1,4.6))*ramp(cos(a)+.19)
        # Continue the shoulder slope past the collarbone into the sleeve.
        p[:,:,1]-=2.16*ramp((p[:,:,0]-17.8)/4.65)*ramp((p[:,:,1]-133.)/7.6)
        # Clamp transfer samples to the inside layer of the sleeve.
        spiral=cos(a)[...,None]*right[:,None,:]+sin(a)[...,None]*back[:,None,:]
        base=center[:,None,:]+(r[:,None,None]-.83)*spiral
        p*= [side,1,1]
        base*= [side,1,1]
        u,v=np.meshgrid(np.linspace(0,1,41),(s+6)/58.65)
        cutoff=-7 if self.sim else -3
        def panel(q,sample,tile,flip=False,tex=None):
            self.grid(q,tile,(side<0)^flip,tex,'arm',np.asarray(sample))
        panel(p[:cutoff+1],base[:cutoff+1],'sleeve',tex=(u[:cutoff+1],v[:cutoff+1]))
        panel(p[cutoff:],base[cutoff:],'ink' if self.sim else 'facing')
        # Fold the outside fabric over at the mouth. The open fold reveals
        # the white cuff while the inside facing seals against the wrist.
        mouth=p[-1]
        wrist=center[-1]*[side,1,1]
        vec=axis[-1]*[side,1,1]
        inner=wrist+spiral[-1]*[side,1,1]*4.94
        return_edge=wrist+.95*(mouth-wrist)-vec*.24
        lining=wrist+.91*(mouth-wrist)-vec*2.6
        panel([mouth,return_edge,lining,inner-vec*2.6],
              [base[-1],base[-1],base[-3],base[-3]],'lining')
        panel([inner-vec*2.6,inner,inner+vec*.57,wrist+.88*(inner-wrist)+vec*.5],
              [base[-3],base[-1],base[-1],base[-1]],'snow')
        panel([wrist+.88*(inner-wrist)+vec*.5,wrist+.58*(inner-wrist)-vec*2.1,
               wrist+.24*(inner-wrist)-vec*3.8],[base[-1],base[-3],base[-4]],'lining')

    def shoes(self,side):
        # Beoseon and ankle wraps disappear under the moving lower panels.
        a,y=np.meshgrid(np.linspace(-pi,pi,29),[48,38,32,26,22,19,17,16,15,14,12,10,9,7,5.3])
        r=5.97+.39*cos(y*.22)+.29*sin(6*a+.21*y)
        r+=.92*soft(y-17,1.4)-.41*soft(y-13,1)
        sock=xyz(side*(12.29+.28*ramp((30-y)/20)+sin(a)*r),y,4.18-cos(a)*(r+1))
        self.grid(sock,'snow',side<0,skin='leg')
        # Turned-up shoes with a bound edge and a pale tongue at the toe.
        z,rx,h=np.array([(-21.25,.72,4.16),(-20.,2.77,4.2),(-18,4.66,4.69),(-15.,5.28,4.95),
                        (-12.,5.58,5.55),(-9.,5.97,6.28),(-6.,6.23,7.66),(-3.,6.23,8.87),
                        (0.,5.85,10.96),(3.,5.27,11.21),(6.,5.1,10.53),(9.9,4.97,9.48),
                        (11.56,3.53,7.57),(12.35,1.16,5.18)]).T
        cx=12.48-.108*(z-5)
        a=np.linspace(0,pi,21)[None,:]
        x=side*(cx[:,None]+rx[:,None]*cos(a))
        toe=1.02*soft(z+21.25,2.06)
        upper=xyz(x,1.04+toe[:,None]+(h-1.04)[:,None]*sin(a)**.73,z[:,None])
        self.grid(upper,'shoe',side<0,skin='leg')
        for j in (0,-1):
            lip=upper[j]
            end=lip.mean(0)+[0,0,.32 if j else -.33]
            end[1]=1.18+toe[j]
            self.grid([lip,end+.008*(lip-end)],'shoe',(side<0)^(j==0),skin='leg')
        ring=np.r_[np.column_stack([cx+rx,z]),np.column_stack([cx-rx,z])[::-1],[[cx[0]+rx[0],z[0]]]]
        axis=12.48-.108*(ring[:,1]-5)
        stack=[]
        for w,h in [(.92,1.48),(1.017,1.23),(1.035,.94),(1.03,.68),(.99,-.31),(.91,-.6),(.095,-.55)]:
            stack.append(xyz(side*(axis+w*(ring[:,0]-axis)),h+1.02*soft(ring[:,1]+21.25,2.06),ring[:,1]))
        self.grid(stack[:3],'binding',side<0,skin='leg')
        self.grid(stack[2:],'sole',side<0,skin='leg')
        self.grid([stack[-1],stack[-1].mean(0)+.005*(stack[-1]-stack[-1].mean(0))],
                  'sole',side<0,skin='leg')

    def fit_panels(self, cloth):
        # Apply one continuous fit to the folded lapels, panels and all
        # fastenings. The shoulder needs room over the game clavicle. Use
        # the narrower common_01 waist and let the long skirt fall straight.
        x,y,z=cloth.T
        levels=[12,35,60,80,95,102,110,115,120,128,135,140,144,148,151]
        width=np.interp(y,levels,[.788,.799,.827,.85,.88,.88,.84,.823,.842,.865,.89,.91,.923,.826,.832])
        depth=np.interp(y,levels,[.776,.806,.83,.854,.889,.915,.911,.899,.91,.916,.928,.941,.94,.87,.85])
        cx=-2.15
        shoulder = ramp((abs(x)-9)/7)*ramp((y-131)/8)
        depth += .078*shoulder
        width += .062*shoulder
        z[:]=cx+depth*(z-cx)
        x*=width
        # Allow for the clasped hands at the back and the bent arms
        # in idle8. Move both fronts, including the attached trims.
        inset = 1.37-.41*soft(abs(x)-6.4,3.)
        if self.style=='dopo':
            inset += .64*soft(x,3.9)
        z -= inset*soft(y-90.,10.8)*ramp((z-1)/7)
        z += (1.66+1.19*soft(abs(x)-9.6,6))*soft(y-124.8,10.5)*ramp((-z-3)/8.8)
        y -= ramp((abs(x)-8)/12)*ramp((y-131)/12)*.37
        y -= .81*soft(y-144.6,1.72)*ramp((abs(x)-6)/7)
        y -= .76*ramp((abs(x)-18)/3)*ramp((y-134)/6)
        # Preserve clearance over the forward point of each clavicle.
        z -= .66*soft(abs(x)-17.9,3.2)*soft(y-140.3,3.4)*ramp((-z-1)/4)
        return cloth

    def build(self):
        self.torso()
        self.collar()
        self.band()
        for side in [-1,1]:
            self.sleeve(side)
            self.shoes(side)
        p,t,tex = np.vstack(self.pts),np.vstack(self.faces),np.vstack(self.uv)
        q = np.vstack([points for _,points in self.skin])
        tags = np.concatenate([np.full(len(points),tag) for tag,points in self.skin])
        robe = tags=='robe'
        p[robe] = self.fit_panels(p[robe])
        q[robe] = p[robe]
        ix,w,delta = rig(q)
        # Skin long hems to a smooth blend of the two leg chains. In
        # particular the centre-front folds must not switch legs abruptly.
        x,y,z=p.T
        skirt=(tags=='robe')&(y<93.)
        left=ramp(.5+x[skirt]/34)
        upper=ramp((y[skirt]-37)/21)
        hip=ramp((y[skirt]-71)/22)
        ix[skirt] = np.column_stack([left*0+51,left*0+56,
                                     np.where(hip>0,0,52),np.where(hip>0,0,57)])
        w[skirt]=np.column_stack([left*upper*(1-hip),(1-left)*upper*(1-hip),
                                  np.where(hip>0,hip,left*(1-upper)),(1-left)*(1-upper)])
        for d in delta.values():
            d[skirt]*=ramp((y[skirt]-60)/33)[:,None]
        # Give the heavy morph more room over the front of the thighs
        # without flaring the side panels into the resting fingertips.
        hip = soft(y[skirt]-77,9)*ramp((abs(x[skirt])-8)/5)
        front = ramp((-z[skirt]-4)/3)
        extra = 3.5 if self.blue else (1.45 if self.sim else 2.35)
        delta['fat'][skirt,0] += np.sign(x[skirt])*hip*(extra*front-.92*(1-front))
        delta['fat'][skirt,2] -= hip*front*3.64
        # Clear the hanging ring finger and the back of the clasped wrist.
        if not self.blue:
            outer = ramp((abs(x)-14)/3.6)*soft(z+7.8,3.5)*soft(y-74.5,5.6)
            delta['fat'][robe,0] -= (np.sign(x)*2.6*outer)[robe]
        if self.style=='dopo':
            rear = soft(abs(x)-9.5,3.8)*soft(y-94.4,4.4)*ramp(z/6.)
            delta['fat'][robe,2] -= .96*rear[robe]
        for arm,side in [(6,1),(29,-1)]:
            along = (q*[side,1,1]-[49.42,99.18,-5.74])@unit(np.array([.591,-.687,-.273]))
            active=(tags=='arm')&(x*side>0)&(along>-3.65)
            amount=np.interp(along[active],[-3.65,-2,-.7,.9],[.08,.17,.46,.75])
            ix[active] = [arm,arm+1,-1,-1]
            w[active] = np.column_stack([1-amount,amount,0*amount,0*amount])
        # Keep the heel and the ankle wraps aligned on the shortest morph.
        foot = (tags=='leg')
        child = delta['infant']
        gain=ramp((z[foot]+15)/12)
        child[foot,0] = np.sign(x[foot])*gain*(-1.11+.48*(abs(x[foot])-12.7))
        child[foot,1] = (y[foot]-1.1)*.24*gain-.38
        child[foot,2] = 1.58*ramp((z[foot]-1)/10)
        ix[w==0]=-1
        assert np.allclose(w.sum(1),1)
        return p,t,tex,ix,w,delta


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('styles',nargs='*')
    parser.add_argument('--mesh-only',action='store_true')
    args=parser.parse_args()
    for style in args.styles or fabric.STYLE:
        stem='male_outfit_korean_'+style
        p,t,uv,ix,w,deltas=Robe(style).build()
        print(stem,len(p),'vertices,',len(t),'triangles',flush=True)
        save_mesh(OUT,stem,p,t,uv,ix,w,deltas)
        if not args.mesh_only:
            for suffix,image in zip(['diffuse','normal','properties'],fabric.atlas(style)):
                save_dds(OUT/(stem+'_'+suffix+'.dds'),image)
