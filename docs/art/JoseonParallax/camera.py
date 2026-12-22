"""Joseon | Fourteen scenes | Painterly, two aspect ratios | 3D multiplane camera and film renderer.
Python 3.10+, moderngl, numpy, Pillow (PNG decoder) and imageio-ffmpeg.
Run from any directory. All source PNGs are read-only textures.
"""
from pathlib import Path
import subprocess, argparse, math, time, os, shutil
HOME=Path(__file__).resolve().parent
import moderngl as gl
import numpy as np
from PIL import Image
import imageio_ffmpeg
FF=os.environ.get("IMAGEIO_FFMPEG_EXE") or shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()
FPS=30
N=300
W,H=1920,1080
wide=True
FORMAT='16x9'
shots=["03","04","05","06","07","08","09","10","11","12","13","14","16","18"]
from staging import layout, near, titles
VS="""#version 330
in vec3 position;
in vec2 UV;
out vec2 uv;
uniform vec3 camera;
uniform vec2 aim;
uniform vec2 pivot;
uniform float lens;
uniform float sx;
uniform int layer;
uniform int scene;
uniform float sec;
void main(){
    vec3 p=position;
    if(layer==3){
        if(scene==14){
            // Flag is pinned to its pole, a low-amplitude wave travels out to its tip.
            float w=smoothstep(0.,.71,.818-UV.x);
            float phi=8.*UV.x+sec*2.8-UV.y*5.;
            p.z+=.060*w*sin(phi);
            p.y+=.022*w*sin(phi-.65);
            p.x+=.020*w*cos(phi*.79);
        }
        else if(scene==5) {
            float w=pow(1.-UV.y,2.);
            p.x+=.020*w*(sin(sec*2.3+UV.x*8.)+.3*cos(sec*4.+UV.x*23.));
            p.z+=.009*w*cos(sec*2.3+UV.x*8.);
        } else if(scene==7||scene==9||scene==10||scene==11||scene==12||scene==13) {
            p.y+=.006*UV.x*UV.x*sin(1.57*sec+UV.x*2.);
        }
    }
    if(layer==2&&(scene==5||scene==18)){
        // Rigid-body roll and heave about the vessel's center of mass.
        float w=scene==18?1.26:.85;
        float theta=(scene==18?.017:.0035)*sin(w*sec+.24);
        vec2 d=p.xy-pivot;
        p.xy=pivot+mat2(cos(theta),sin(theta),-sin(theta),cos(theta))*d;
        p.y+=(scene==18?.022:.0032)*cos(sec*w*1.39);
    }
    vec3 a=p-camera;
    // Perspective projection. Y points down, the framebuffer is read bottom-up.
    gl_Position=vec4(2.*(lens*a.xy*vec2(sx,1.33333333)+aim*a.z),.1*a.z-.2,a.z);
    uv=UV;
}
"""
FS="""#version 330
uniform int layer;
uniform int scene;
uniform sampler2D art;
uniform float sec;
uniform float foot;
uniform float exposure;
in vec2 uv;
out vec4 color;
void main(){
    vec2 q=uv;
    if(layer==1) {
        vec4 s=textureLod(art,q,5.25+(1.-q.y)*1.6);
        float opacity=(scene==6||scene==9||scene==11)?.37:.46;
        float a=clamp(s.a*opacity*(.53+.47*q.y),0.,.80);
        color=vec4(vec3(.100,.119,.153)*a,a);
        return;
    }
    if(layer==4) {
        float drift=sin(q.y*130.+q.x*11.+sec*1.4);
        q.y+=.014*drift+.018*sin(q.y*271.+sec*2.24);
        q.x+=.012*sin(q.y*227.+sec*1.7);
        vec4 s=textureLod(art,q,4.45);
        float k=(.05+.30*smoothstep(.23,.84,q.y))*(.88+.12*drift);
        color=vec4((s.rgb*vec3(.69,.729,.775)+s.a*vec3(.058,.081,.105))*k,s.a*k);return;
    }
    if(layer==5){
        float fall=length((q-.5)*2.);
        float a=.75*exp(-4.*fall*fall)*(1.-smoothstep(.76,1.,fall));
        color=vec4(vec3(.064,.07,.089)*a,a);return;
    }
    vec4 tex=texture(art,q,layer==3?1.46:(layer==2?.30:-.15));
    float a=tex.a;
    vec3 c=tex.rgb/max(.0001,a);
    float value=dot(c,vec3(.2126,.7152,.0722));
    float warm=smoothstep(.045,.285,c.r-c.b);
    float lift=smoothstep(.23,.78,value);
    vec3 balance=vec3(-.036,.005,.056)*warm*(.44+.56*lift);
    if(layer==0){
        // Relight by painted value groups, retaining the direction of existing light.
        vec3 mid=c*vec3(.933,.950,.979)+vec3(.005,.006,.010);
        c=mix(mid,c,lift)+balance*.37;
        c=mix(vec3(value),c,.951);
        if(scene==5||scene==10||scene==18||scene==4){
            float h=scene==5?.590:(scene==10?.245:(scene==18?.428:.45));
            float floorY=scene==5?.830+.20*q.x:(scene==10?.525:(scene==18?.715+.36*q.x:.725-.25*q.x));
            float x=scene==5?.31:(scene==10?.57:(scene==18?.53:.27));
            float lane=scene==5?.282:(scene==10?.30:(scene==18?.45:.20));
            float mask=smoothstep(h,h+.012,q.y)*(1.-smoothstep(floorY-.032,floorY,q.y))
                    *exp(-pow(abs((q.x-x)/lane),2.));
            float wave=sin(158.*q.y+1.58*sin(q.x*17.+sec*.71)+sec*1.22);
            float rip=.54*wave+.46*cos(q.y*284.+13.*q.x-sec*.875);
            c+=vec3(.019,.022,.026)*rip*mask*smoothstep(.16,.63,c.g);
        }
    }
    else {
        if(layer==2) {
            vec3 shade=c*vec3(.882,.899,.955)+vec3(.014,.016,.024);
            vec3 sun=c*vec3(1.035,1.030,1.011);
            c=mix(vec3(value),mix(shade,sun,lift)+balance*.49,.946);
            c=c*exposure+vec3(.010,.013,.018);
            if(scene==10) c=mix(c,vec3(.36,.485,.61),.20);
            if(scene==18) c=mix(c,vec3(.105,.145,.215),.15);
        } else {
            c=mix(vec3(value),c+balance,.90)*vec3(.799,.823,.858)+vec3(.010,.013,.021);
        }
        // Keep fine ropes and hat brims with premultiplied antialiasing.
        float support=textureLod(art,q,4.6).a;
        a*=smoothstep(.017,.133,a)*smoothstep(.004,.025,support);
        if((scene==5||scene==18)&&layer==2){
            float chop=scene==18?.019:.003;
            float wave=chop*(sin(q.x*31.+sec*1.51)+.43*sin(q.x*76.-sec*1.1));
            float crest=foot+wave-(scene==18?.051:.016);
            a*=1.-smoothstep(crest,crest+(scene==18?.042:.020),q.y);
        }
    }
    if(scene==6)c=clamp(c,0.,1.);
    color=vec4(c*a,a);
}
"""
POST_V="""#version 330
in vec2 point;
out vec2 uv;
void main(){gl_Position=vec4(point,0.,1.);uv=.5+.5*point;}
"""
POST_F="""#version 330
uniform sampler2D a;
in vec2 uv;
out vec4 color;
void main(){
    vec3 x=texture(a,uv).rgb;
    vec3 c=x;
    // Each sample resolves the four adjacent subpixels. No spotlight or vignette.
    color=vec4(clamp(c,0.,1.),1.);
}
"""


class Render:
    def __init__(self):
        self.gl=ctx=gl.create_standalone_context(require=330)
        print("GPU",ctx.info['GL_RENDERER'],flush=True)
        self.paint=ctx.program(vertex_shader=VS,fragment_shader=FS)
        self.post=ctx.program(vertex_shader=POST_V,fragment_shader=POST_F)
        self.post['a']=0
        quad=ctx.buffer(np.array([[-1,-1],[1,-1],[-1,1],[1,1]],'f4'))
        self.rect=ctx.simple_vertex_array(self.post,quad,'point')
        # Render at 2x per dimension. Gather the four subpixels when returning to HD.
        self.fbs=[ctx.framebuffer([ctx.texture((W*s,H*s),4,dtype='f2' if s==2 else 'f1')]) for s in (2,1)]
        for fb in self.fbs:
            fb.color_attachments[0].filter=(gl.LINEAR,gl.LINEAR)
            fb.color_attachments[0].repeat_x=fb.color_attachments[0].repeat_y=False
        ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        self.places={}
    def prepare(self,key):
        if key not in self.places:
            for prior in self.places.values():
                for t in prior.textures.values(): t.release()
                for _,_,vao in prior.objects: vao.release()
            self.places={key:Stage(self,key)}
    def finish(self,mix):
        self.gl.disable(gl.BLEND)
        self.fbs[1].use()
        self.fbs[0].color_attachments[0].use(0)
        self.rect.render(gl.TRIANGLE_STRIP)
        return self.fbs[1].read(components=3,alignment=1)
    def play(self,track,n):
        self.prepare(track)
        sec=n/FPS
        if track in shots:
            self.places[track].draw(0,ease(n/(N-1)),sec)
            return self.finish(0)
def ease(t):
    return t*.12+.88*(.5-.5*math.cos(math.pi*t))

def grid(nx,ny):
    yy,xx=np.mgrid[0:ny+1,0:nx+1].astype('f4')
    quads=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1)[:-1,:-1].reshape(-1)
    idx=quads[:,None]+np.array([0,nx+1,1,1,nx+1,nx+2])[None,:]
    return xx/nx,yy/ny,idx.astype('u4')
def project(x,y,z):
    return ((x-.5)*z,(y-.5)*.75*z,z)
class Stage:
    def __init__(self,run,name):
        self.r=run
        ctx=run.gl
        self.name=name
        self.scene=int(name)
        self.objects=[]
        self.textures={}
        anchor,ground,rangeZ,self.travel,self.exposure,tweak=layout[name]
        center,land,size=anchor
        horizon,far=ground
        d=rangeZ
        self.shift=0 if wide else tweak
        self.lens=1.102
        def depth(x,y):
            # Receding terrain. Retain the painted horizon's entire silhouette.
            slope=(1./d-1./far)/(land-horizon)
            inv=1./far+slope*np.maximum(0,np.minimum(y,land)-horizon)
            inv+=np.maximum(0,y-land)*min(.205,slope*.8)
            if name not in ('06','09','11'):
                inv-=.009*np.clip((horizon-y)*2.6,0.,1.)
            return 1./np.minimum(inv,.232)
        dim={}
        for asset in ['plate','actors','near']:
            with Image.open(HOME/'textures'/name/(asset+'.png')) as im:
                raw=im.convert('RGBA')
                if asset=='plate':
                    assert min(raw.getchannel('A').getextrema())>248
                else:
                    alpha=np.asarray(raw.getchannel('A'))
                    assert alpha.mean()<246 and alpha.min()<5, (asset,name)
                    ys,xs=np.where(alpha[::4,::4]>82)
                    dim[asset]=((xs.min()*4+.5)/im.width,(xs.max()*4+.5)/im.width,(ys.min()*4+.5)/im.height,(ys.max()*4+.5)/im.height,im.width/im.height)
                tex=ctx.texture(im.size,4,raw.convert('RGBa').tobytes())
                tex.repeat_x=tex.repeat_y=False
                tex.build_mipmaps()
                tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
                self.textures[asset]=tex
        u0,u1,v0,foot,aspect=dim['actors']
        # Positive dimensions specify height, negative ones width, in wide view.
        h=size/(foot-v0) if size>0 else (-size)*16/9/(u1-u0)/aspect
        if not wide: h=min(h,.72/(u1-u0)/aspect/.75)
        w=h*aspect*.75
        if name=='18':foot=.734
        self.foot=foot
        self.focus=.5+(center-.5)*4/3+self.shift
        x=self.focus-w*(u0+u1)/2
        y=land-h*foot
        self.pivot=project(self.focus,land,d)[:2]
        def mesh(key,layer,coord,nx,ny):
            u,v,idx=grid(nx,ny)
            cx,cy,cz=coord(u,v)
            xyz=project(cx,cy,cz+0*u)
            coords=np.stack([*xyz,u,v],axis=-1).astype('f4')
            vbo=ctx.buffer(coords.tobytes())
            ibo=ctx.buffer(idx.tobytes())
            vao=ctx.vertex_array(run.paint,[(vbo,'3f 2f','position','UV')],ibo)
            self.objects.append((layer,self.textures[key],vao))
        def back(u,v):
            px=(u-.5)*1.333333+.5+self.shift
            return px,v,depth(px,v)
        mesh("plate",0,back,154,146)
        def baseline(u):
            if name=='03':return land-h*.072*np.clip((.48-u)*2.7,0.,1.)
            if name=='04':return land-h*.025*np.clip((u-.55)*3.5,0.,1.)
            return land+u*0.
        def shadow(u,v):
            hh=h*(foot-v)
            sx=x+w*u+hh*dict(zip(('03','04','06','09','11'),(.35,.55,.13,.18,.16))).get(name,.46)
            sy=baseline(u)+hh*(.091 if name in ('06','09','11') else .173)
            return sx,sy,depth(sx,sy)
        def reflection(u,v):
            sx=x+w*u
            sy=land+h*(foot-v)*.74
            return sx,sy,depth(sx,sy)
        if name in ('05','18'):mesh('actors',4,reflection,32,65)
        elif name!='10':mesh('actors',1,shadow,54,38)
        # Concentrate occlusion under the bottoms of the silhouettes.
        if name not in ('05','10','18'):
            mask=np.asarray(Image.open(HOME/'art'/name/'actors.png').getchannel('A'))
            rows,cols=mask.shape
            n=max(4,min(16,int(6*aspect)))
            for i in range(n):
                left=int(cols*i/n);right=int(cols*(i+1)/n)
                sy,sx=np.where(mask[:,left:right]>100)
                if not len(sy):continue
                fy=sy.max()/rows
                if fy<foot-.145:continue
                cx=(sx[sy>sy.max()-rows*.035].mean()+left)/cols
                def contact(u,v):
                    sx=x+w*(cx+2.75*(u-.5)/n)
                    sy=y+h*(fy+.105*(v-.48))
                    return sx,sy,depth(sx,sy)
                mesh('actors',5,contact,6,6)
        def actor(u,v):
            ax=x+w*u
            ay=y+h*v
            return ax,ay,depth(ax,baseline(u))
        mesh('actors',2,actor,80,5)
        side,fh,margin,vertical,fz=near[name]
        a,b,t,bottom,ratio=dim['near']
        fh=fh/(bottom-t)
        fw=fh*ratio*.75
        if not wide and side!='door':
            fw*=.875
            fh*=.875
        bound=.5*(W/1440.)
        if side=='door':
            fx=.5-bound+margin-b*fw
            fy=.50-fh*(bottom+t)*.5
        else:
            fx=.5-bound-margin-fw*a if 'l' in side else .5+bound+margin-fw*b
            fy=-vertical-fh*t if 't' in side else 1.+vertical-fh*bottom
        def foreground(u,v):
            q=1.-u if name in ('09','12') else u
            return fx+fw*q,fy+fh*v,fz
        mesh('near',3,foreground,54,32)
    def draw(self,i,u,sec):
        r=self.r
        r.fbs[i].use()
        r.fbs[i].clear(.9,.01,.76,1.)
        r.gl.enable(gl.BLEND)
        sx,sy,sz=self.travel
        cam=(sx*(u-.5),sy*(u-.5)+.012*math.sin(math.pi*u),sz*u)
        aim=(.006*(u-.5),-.022*u)
        if self.scene in (10,18):aim=(.002*(u-.5),.015*u)
        for prog in (r.paint,):
            prog['sx']=1440./W
            prog['scene']=self.scene
            prog['camera']=cam
            prog['aim']=aim
            prog['lens']=self.lens
            prog['sec']=sec
            prog['foot']=self.foot
            prog['exposure']=self.exposure
            prog['pivot']=self.pivot
        for layer,tex,vao in self.objects:
            r.paint['layer']=layer
            tex.use(0)
            vao.render()


def plates(r):
    out=HOME/FORMAT/'stills'
    out.mkdir(exist_ok=True,parents=True)
    for key in selected:
        pixels=r.play(key,149)
        # Unencoded 2x check frame taken before the four-sample resolution pass.
        high=HOME/FORMAT/'double'
        high.mkdir(parents=True,exist_ok=True)
        subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-video_size',f'{2*W}x{2*H}',
                        '-pixel_format','rgb24','-i','pipe:0','-frames:v','1','-update','1',str(high/(key+'.png'))],
                       input=r.fbs[0].read(components=3,alignment=1),check=True)
        subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-video_size',f'{W}x{H}',
                        '-pixel_format','rgb24','-i','pipe:0','-frames:v','1','-update','1',str(out/(key+'.png'))],
                       input=pixels,check=True)
def stream(r,track,probe=False):
    D=HOME/FORMAT/'video'
    D.mkdir(parents=True,exist_ok=True)
    if probe:
        out=HOME/'proof'
        out.mkdir(exist_ok=True)
        frames=(0,149,299)
        codec=['-vf',f'scale=400:{226 if wide else 300}:flags=lanczos,tile=3x{len(selected)}','-frames:v','1','-update','1',str(out/('layout-'+FORMAT+'.jpg'))]
        keys=selected
    else:
        frames=range(N)
        keys=[track]
        codec=['-c:v','libx264','-threads','6','-preset','veryfast','-crf','14','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart','-an',str(D/(track+'-10s.mp4'))]
    cmd=[FF,'-loglevel','error','-hide_banner','-y','-f','rawvideo','-video_size',f'{W}x{H}','-pixel_format','rgb24','-framerate',str(FPS),'-i','pipe:0',*codec]
    start=time.time()
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for key in keys:
            for n in frames:
                pixels=r.play(key,n)
                p.stdin.write(pixels)
                if n%75==0:
                    print(key,n,'%.2fs'%(time.time()-start),flush=True)
    finally:
        p.stdin.close()
        if p.wait()!=0: raise RuntimeError("Video encoding failed")
    print(track,'complete','%.2fs'%(time.time()-start),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tracks',nargs='*',default=shots)
    parser.add_argument('--classic',action='store_true',help='Render matching 4:3 compositions')
    parser.add_argument('--only',nargs='+',choices=shots)
    args=parser.parse_args()
    selected=args.only or shots
    if args.classic:
        W,H=1440,1080
        wide=False
        FORMAT='4x3'
    render=Render()
    for key in args.tracks:
        if key=='stills':
            plates(render)
        elif key=='proof' or key in selected:
            stream(render,key,key=='proof')
