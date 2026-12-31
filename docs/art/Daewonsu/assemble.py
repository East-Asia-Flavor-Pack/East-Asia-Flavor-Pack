"""Reassemble the game attachments into an editable, unrigged reference GLB."""
import argparse
import io
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / 'coat'))
from rig import OUTFITS, attribute

DECORATIONS = ('epaulettes', 'aiguillette', 'sash', 'badge', 'star', 'jubilee_50', 'jubilee_40')
WAIST = ('belt', 'tassels', 'sword')
PARTS = {
    'coat': OUTFITS / "daewonsu/male_outfit_korean_daewonsu",
    **{tag: OUTFITS / "daewonsu_decorations" / ("male_accessory_korean_" + tag) for tag in DECORATIONS},
    **{tag: OUTFITS / "daewonsu_belt" / ("male_accessory_korean_" + tag) for tag in WAIST},
    'helmet': OUTFITS.parents[1] / "male_headgear/korean_lia/08/male_headgear_korean_eafp_08",
}
WONSU_PARTS = {
    'coat': OUTFITS / "wonsu/male_outfit_korean_wonsu",
    **{tag: PARTS[tag] for tag in ('epaulettes', 'aiguillette', 'star', *WAIST, 'helmet')},
}


def chamjang_parts(source=None):
    """The museum set has no sash, sword, medals or aiguillette."""
    coat = (source or OUTFITS) / 'chamjang'
    hat = (source or OUTFITS.parents[1] / 'male_headgear/korean_lia') / '12'
    return {
        'coat': coat / 'male_outfit_korean_chamjang',
        'epaulettes': coat / 'male_accessory_korean_chamjang_epaulettes',
        'helmet': hat / 'male_headgear_korean_eafp_12',
    }


def pack(output, shape=None, parts=PARTS):
    from PIL import Image
    binary = bytearray()
    doc = dict(asset={"version": "2.0", "generator": "East Asia Flavor Pack"},
               buffers=[{}], scene=0, scenes=[{"nodes": []}], nodes=[], meshes=[],
               bufferViews=[], accessors=[], images=[], textures=[], materials=[])

    def add(key, obj):
        doc[key].append(obj)
        return len(doc[key])-1

    def chunk(data):
        idx = add("bufferViews", dict(buffer=0, byteOffset=len(binary), byteLength=len(data)))
        binary.extend(data)
        binary.extend(b"\0"*(-len(binary) % 4))
        return idx

    def values(a, size):
        desc = dict(bufferView=chunk(a.astype('<f4' if size>1 else '<u4').tobytes()),
                    componentType=5126 if size>1 else 5125,
                    count=a.size//size, type='VEC'+str(size) if size>1 else 'SCALAR')
        if size>1:
            desc.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        return add("accessors",desc)

    def texture(pixels):
        buf = io.BytesIO()
        Image.fromarray(pixels).save(buf, "PNG", compress_level=4)
        source = add("images",dict(bufferView=chunk(buf.getvalue()),mimeType="image/png"))
        return dict(index=add("textures",dict(source=source)))

    materials = {}

    def material(part):
        # Follow the game asset's texture references so the ten separate
        # accessories only embed two sets of textures in the GLB.
        asset = part.with_suffix('.asset').read_text(encoding='utf-8-sig')
        paths = dict(re.findall(r'texture_(\w+)\s*=\s*"([^"]+)"', asset))
        key = tuple(part.parent / paths[k] for k in ('diffuse','specular','normal'))
        if key in materials:
            return materials[key]
        def dds(channel):
            return np.array(Image.open(part.parent / paths[channel]).convert("RGBA"))
        rgb = dds("diffuse")[:,:,:3]
        prop = dds("specular")
        orm = np.stack((np.full_like(prop[:,:,0],255),prop[:,:,3],prop[:,:,2]),-1)
        # Clausewitz UnpackRRxGNormal reads G and inverted A.
        nm = dds("normal")[:,:,[1,3,2]]
        nm[:,:,1] = 255 - nm[:,:,1]
        xy = nm[:,:,:2].astype(float)/127.5-1
        nm[:,:,2] = (1+np.sqrt(np.maximum(0,1-(xy**2).sum(-1))))*127.5
        materials[key] = add("materials",dict(name=key[0].stem.removesuffix('_diffuse'), normalTexture=texture(nm),
                    pbrMetallicRoughness=dict(baseColorTexture=texture(rgb),
                    metallicRoughnessTexture=texture(orm))))
        return materials[key]

    for tag, part in parts.items():
        stem = part.name
        file = part.with_name(stem+("_bs_"+shape if tag!='helmet' and shape else "")+".mesh")
        raw = file.read_bytes()
        p, n, uv, tri = (attribute(raw,k,w) for k,w in [(b'p',3),(b'n',3),(b'u0',2),(b'tri',3)])
        print(stem,len(p),len(tri))
        # Place head-root at the body neck pivot for the stand display.
        if tag == 'helmet':
            p = p + [0.,114.77,-5.89]
        pos = values(p*[.01,.01,-.01],3)
        normal = values(n*[1,1,-1],3)
        texcoords = values(uv,2)
        indices = values(tri[:,::-1],1)
        mat = material(part)
        mesh = add("meshes",dict(name=stem, primitives=[dict(
            attributes=dict(POSITION=pos,NORMAL=normal,TEXCOORD_0=texcoords),
            indices=indices, material=mat)]))
        doc["scenes"][0]["nodes"].append(add("nodes",dict(name=stem,mesh=mesh)))
    doc["buffers"][0]["byteLength"] = len(binary)
    data = json.dumps(doc,separators=(",",":")).encode()
    data += b' '*(-len(data)%4)
    hdr = struct.pack('<4s4I',b'glTF',2,28+len(data)+len(binary),len(data),0x4e4f534a)
    output.write_bytes(hdr+data+struct.pack('<II',len(binary),0x004e4942)+binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wonsu', type=Path, metavar='GLB', help="Export the crown prince's uniform here")
    args = parser.parse_args()
    if args.wonsu:
        pack(args.wonsu, parts=WONSU_PARTS)
    else:
        pack(BASE / 'Daewonsu.glb')
