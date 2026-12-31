"""Refit the skinned Joseon military outfit and build matching cloth maps.

python fit_io.py SOURCE_DIRECTORY OUTPUT_DIRECTORY
SOURCE_DIRECTORY contains the seven unmodified Gugunbok meshes from 888d95d8.
Only the mod's own mesh files are read here. No game installation is required.
"""
from pathlib import Path
import argparse
import sys
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Daewonsu/coat'))
import cloth
import panels
from shoulders import join_sleeves
from sleeves import sleeves
from outfit_io import _field, basis
from rig import attribute, SHAPES

STEM = 'male_outfit_korean_gugunbok'


def ramp(t, lo, hi):
    u = np.clip((t-lo)/(hi-lo), 0., 1.)
    return u*u*(3.-2.*u)


def tailor(p):
    # Work in the game's centimetres, +Y up, front toward -Z. Keep the
    # layered vest, lining, sash and purse on the same deformation field.
    x, y, z = p.T
    side, a = np.sign(x), abs(x)
    def curve(knots, values):
        return np.interp(y, knots, values)

    width = curve([24,48,76,93,105,112,118,128,135,142,148,154],
                  [.735,.735,.733,.733,.736,.751,.805,.872,.908,.969,.975,1.])
    front = curve([26,65,89,98,108,118,127,135,142,148,154],
                  [.64,.58,.501,.51,.556,.694,.80,.891,.951,.983,1.])
    back = curve([26,58,82,95,105,114,123,132,140,149,154],
                 [.78,.744,.74,.71,.685,.752,.78,.81,.88,.967,1.])
    depth = front+(back-front)*ramp(z,-4.,4.)
    shoulder = ramp(y,119.,136.)*ramp(a,8.,17.)
    width += (1.-width)*shoulder
    depth += (1.-depth)*shoulder
    q = np.stack((a*width, y, z*depth), axis=1)
    # Ease the underarm curve as the upper arm rotates toward the chest.
    q[:,0] += 2.14*ramp(a,9.,17.)*ramp(y,111.,120.)*(1.-ramp(y,123.,134.))
    q[:,2] += .36 * np.exp(-((a-17.)/4.)**2-((y-132.)/4.)**2)*ramp(z,1.,6.)
    q[:,2] -= .92 * np.exp(-((a-19.)/4.5)**2-((y-122.)/4.7)**2)*ramp(-z,1.,6.)
    # Ease the seam below the sleeve to keep the hand clear in idle1.
    q[:,0] -= 1.0*ramp(a,17.,25.)*ramp(y,55.,75.)*(1.-ramp(y,94.,107.))
    q[:,0] -= .88*ramp(a,17.,25.)*np.exp(-((y-74.)/12.)**2)
    q[:,0] -= .68*ramp(a,17.,22.)*np.exp(-((y-141.)/4.8)**2)
    # Trim just the outer cap, leaving clearance over the deltoid.
    # The two Korean portrait cuts are 42.2-42.5 cm across at Y=141.
    cap = ramp(a,16.5,25.5)*ramp(y,132.,141.)
    q[:,0] -= 1.94*cap
    q[:,1] -= .72*cap
    # Keep the front of the deltoid covered as the arm rolls in idle7.
    q[:,1] += .54*np.exp(-((a-17.8)/4.2)**2-((y-142.)/5.)**2-((z+4.8)/5.)**2)
    q[:,0] *= side
    # Tuck the middle of the back below the belt for a hand held behind.
    q[:,2] -= 2.01*ramp(z,5.,14.)*np.exp(-((y-94.)/10.)**2-(a/9.)**2)
    # The waist is already close to common_01. Release the skirt below
    # the hands instead. Carry the vents and both layers over the same folds.
    q[:,0] *= 1.+curve([32,52,63,75,93,111,119],[.107,.148,.096,.044,.032,.011,0.])
    fall = 1.-ramp(y,52.,92.)
    q[:,2] *= 1.+.125*fall
    angle = np.arctan2(q[:,0], -1.35*(q[:,2]+2.5))
    phase = 13.*angle+.57*np.sin(5.*angle+.04*y)+.017*y
    folds = (.42*np.sin(phase)+.19*np.cos(19.*angle-.034*y))*(1.-ramp(y,36.,111.))
    folds *= ramp(a,4.,15.)
    q[:,0] += folds*np.sin(angle)
    q[:,2] -= folds*np.cos(angle)
    # Preserve the lower-leg reference used for the gaiter morphs.
    ids = np.arange(len(p))
    leg = (ids>=15249)&(ids<15699)
    sash = (ids>=8373)&(ids<9322)
    q[sash,2] -= .97*ramp(118.-y[sash],0.,18.)
    # A soft bend to the two loose ends below the belt.
    q[sash,0] -= 1.65*np.sin((115.-y[sash])*.056)*ramp(115.-y[sash],0.,18.)
    q[sash,2] -= (.59+.27*np.cos(x[sash]*1.8+y[sash]*.075))*ramp(118.-y[sash],0.,7.)
    # The suspended bag and ribbon knots follow the front of the vest.
    bag = (ids>=6455)&(ids<7452)
    q[bag,2] -= .83*ramp(118.-y[bag],0.,18.)
    # The wrap consists of 96 rings of eight vertices. Broaden each ring
    # about its own centre so the whole sash keeps its original slope.
    belt = q[15930:].reshape(96,8,3)
    centre = belt.mean(1,keepdims=True)
    belt[:,:,1] += 1.93*(belt[:,:,1]-centre[:,:,1])-.65+.32*np.sin(angle[15930::8,None]*2)
    belt[:,:,0] *= 1.018
    belt[:,:,2] += .2*np.sign(belt[:,:,2]+2.5)*ramp(abs(belt[:,:,2]+2.5),0.,7.)
    q[bag | sash,2] -= .49*ramp(y[bag | sash],111.,116.)
    # Maintain clearance between the blue under-robe and the black vest
    # even where their bone weights diverge at the hip and rear vent.
    inner = (ids<3104)*(1.-ramp(y,103.,116.))
    q[:,0] *= 1.-.042*inner
    q[:,2] -= inner*(.60*ramp(z,3.,11.)-.66*ramp(-z,5.,16.))
    # Keep the back of the blue hem outside the calves in a wide stance.
    hem = inner*ramp(a,9.,18.)*ramp(z,0.,7.)*(1.-ramp(y,30.,49.))
    q[:,2] += 1.78*hem
    q[:,0] *= 1.+.061*hem
    # Slight overlap at the rear opening, even from an oblique angle.
    for ply in (0,1552):
        edge = ply+np.array([841,861,888,889,890,893,894,895,896])
        q[edge,0] += .96*(1.-ramp(y[edge],29.,45.))
    # Set the outer shoulder edge closer to the sleeve.
    cap_back = (ids>=9322)&(ids<15046)
    tuck = cap_back*ramp(a,12.,16.)*ramp(y,131.,138.)*ramp(z,-1.,5.)
    q[:,1] -= .45*tuck
    q[:,2] -= .65*tuck
    q[:,1] -= .73*cap_back*ramp(-x,12.,17.)*ramp(y,141.,145.)*np.exp(-((z+5.)/4.5)**2)
    q[:,1] += .38*(ids<3104)*np.exp(-((x+17.)/3.)**2-((y-144.)/3.)**2-(z/3.)**2)
    q[:,1] += .59*(ids<3104)*np.exp(-((a-17.)/3.)**2-((y-143.)/4.)**2)*ramp(z,-1.,2.)
    shoulder_back = (ids<3104)*np.exp(-((a-20.)/3.8)**2-((y-135.)/3.8)**2)*ramp(z,4.,9.)
    q[:,2] -= .81*shoulder_back
    q[leg] = p[leg]
    # Overlap the centre of the inner collar under the chin in raised poses.
    q[:,1] += .55*np.exp(-(x/5.)**2-((y-144.5)/4.)**2-((z+12.)/4.)**2)
    return q


def unit(v):
    return v / np.maximum(1.e-12, np.linalg.norm(v,axis=1,keepdims=True))


def convert(source, target):
    paths = [source/(STEM+s+'.mesh') for s in ['', *('_bs_'+s for s in SHAPES)]]
    base = paths[0].read_bytes()
    p = attribute(base,b'p',3).astype(float)
    if len(p)!=16698 or not 70.<np.ptp(p[p[:,1]<40,0])<72.:
        raise ValueError('Expected the unmodified EAFP mesh. Do not apply twice.')
    target.mkdir(exist_ok=True, parents=True)
    # Evaluate the field once on the base. A moving weight boundary on e.g.
    # the fat morph would otherwise pull sleeve vertices into the skirt.
    q = tailor(p)
    eps = .025
    jac = np.stack([(tailor(p+d)-tailor(p-d))/(2*eps) for d in np.eye(3)*eps], axis=2)
    if np.any(np.linalg.det(jac)<=0.):
        raise ValueError('Non-invertible cloth transformation')
    inverse = np.linalg.inv(jac)
    for source_path in paths:
        data = bytearray(source_path.read_bytes())
        xyz = attribute(data,b'p',3)
        normal = attribute(data,b'n',3)
        delta = xyz-p
        # Preserve the shape keys, compressing the belly bulge in the space
        # swept by the hands and reducing the excess width of the cuffs.
        influence = ramp(-p[:,2],4.,16.)*ramp(p[:,1],60.,88.)*(1.-ramp(p[:,1],103.,125.))
        delta[:,2] *= 1.-.60*influence
        delta[:,0] *= 1.-.21*ramp(p[:,1],44.,75.)*(1.-ramp(p[:,1],113.,134.))
        # Leave extra room below the deltoid on the broadest torso.
        if source_path.stem.endswith('_fat'):
            x,y,z = p.T
            fold = np.exp(-((abs(x)-19.)/4.5)**2 - ((y-121.)/5.)**2 - ((z+4.)/7.)**2)
            delta[:,0] += 2.35*np.sign(x)*fold
            delta[:,0] *= 1.-.40*ramp(abs(x),15.,24.)*np.exp(-((y-77.)/12.)**2)
            # Leave the fingertips clear of the outer vest in idle1/idle3.
            delta[:,0] -= 1.94*np.sign(x)*ramp(abs(x),13.,23.)*np.exp(-((y-73.)/10.)**2)
        xyz[:] = q+delta
        join_sleeves(xyz, p, attribute(base, b"tri", 3))
        normal[:] = unit(np.einsum('ni,nij->nj',normal,inverse))
        keep,tri,fields = sleeves(p, xyz, delta, attribute(base,b'tri',3))
        # Replace the panels in every shape in the same order. Keep the
        # original joint palette, material, metadata and locator unchanged.
        fields = {k:np.vstack((attribute(data,k,v.shape[1])[keep],v))
                  for k,v in fields.items() if k not in (b'ix',b'w') or source_path==paths[0]}
        # Ease the two remaining long edges at the hips, on both plies.
        for index,shift in ((7701,-.78),(9650,-.48)):
            fields[b'p'][[index,index+2862],2] += shift
        # Lay out the panels only once, on the neutral garment. Split UVs
        # inherit the exact skinning and shape motion of their source.
        if source_path == paths[0]:
            uv, copies, faces = cloth.layout(fields[b'p'], fields[b'u0'], tri)
        fields = {k:np.vstack((v,v[copies])) for k,v in fields.items() if k not in (b'u0',b'ta')}
        fields[b'u0'] = uv
        if source_path == paths[0]:
            neutral = fields
        fields, finished = panels.finish(fields, faces, neutral)
        xyz = fields[b'p']
        fields[b'n'],fields[b'ta'] = basis(xyz,finished,fields[b'u0'],fields[b'n'])
        lo,hi = xyz.min(0),xyz.max(0)
        center = (lo+hi)*.5
        attribute(data,b'min',3)[:] = lo
        attribute(data,b'max',3)[:] = hi
        attribute(data,b'boundingsphere',4)[:] = np.r_[center,np.linalg.norm(xyz-center,axis=1).max()]
        assert all(np.isfinite(values).all() for values in fields.values())
        data = bytearray(data)
        fields[b'tri'] = finished
        for key,values in fields.items():
            start = data.index(b'!'+bytes([len(key)])+key)
            end = start+len(key)+7+4*attribute(data,key,1).size
            kind = 'i' if key in (b'tri',b'ix') else 'f'
            data[start:end] = _field(key.decode('ascii'),values,kind)
        (target/source_path.name).write_bytes(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('target',type=Path)
    parser.add_argument('--meshes-only',action='store_true',help='skip DDS generation when checking fit')
    args = parser.parse_args()
    if args.source.resolve()==args.target.resolve():
        parser.error('Use separate source and output folders.')
    convert(args.source,args.target)
    if not args.meshes_only:
        cloth.textures(args.target, STEM)
