"""Evaluate Victoria 3 character and garment meshes locally for static fitting tests.

No source character assets are distributed here. Pass the installed game directory.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np

from assemble import PARTS
from rig import attribute
from poses import bind_matrices, bone_names, skin_matrices


@lru_cache(maxsize=100)
def raw(path):
    return path.read_bytes()


def skeleton(path):
    return {name:i for i,name in enumerate(bone_names(path))}


def transform(game, pose, frame):
    """Reparent the head via the three joint pairs from portraitsettings.txt."""
    root = game / "gfx/models/portraits"
    body = root / "male_body/male_body.mesh"
    head = root / "male_head/male_head.mesh"
    names = skeleton(body)
    skull = skeleton(head)
    idx = names['bn_sp_thoracic']
    offset = bind_matrices(body)[idx]
    if pose == "rest":
        trunk = np.tile(np.eye(4), (len(names), 1, 1))
        face = np.tile(offset, (len(skull), 1, 1))
    else:
        trunk = skin_matrices(pose, frame, game=game)
        face = skin_matrices(pose, frame, game=game, part='male_head')
        face = trunk[idx] @ offset @ np.linalg.inv(face[skull['head_root']]) @ face
        for side in ('l', 'r'):
            face[skull['bn_h_'+side+'_clavicle']] = trunk[names['bn_'+side+'_clavicle']] @ offset
    return (names, trunk), (skull, face)


class Surface:
    def __init__(self, path, transforms, deltas=()):
        self.path = path
        buf = raw(path)
        self.uv = attribute(buf, b'u0', 2)
        self.tri = attribute(buf, b'tri', 3)
        p = attribute(buf, b'p', 3)
        n = attribute(buf, b'n', 3)
        xyz = p.astype(float)
        normals = n.astype(float)
        for file, weight in deltas:
            if weight:
                delta = raw(file)
                xyz += weight * (attribute(delta, b'p', 3) - p)
                normals += weight * (attribute(delta, b'n', 3) - n)
        self.rest = xyz
        names, matrices = transforms
        local = skeleton(path)
        mapping = np.array([names.get(k,-1) for k in sorted(local, key=local.get)])
        bones = attribute(buf, b'ix', 1).reshape(len(p), -1)
        wt = attribute(buf, b'w', 1).reshape(bones.shape)
        remap = mapping[np.maximum(0,bones)]
        assert np.all(remap[wt > 0] >= 0) and np.allclose(wt.sum(axis=1), 1, atol=1e-4), path
        skin = np.einsum('ij,ijkl->ikl', wt, matrices[remap, :3])
        self.p = np.einsum('ijk,ik->ij', skin[:,:,:3], xyz) + skin[:,:,3]
        self.n = np.einsum('ijk,ik->ij', skin[:,:,:3], normals)
        self.n /= np.maximum(np.linalg.norm(self.n, axis=1, keepdims=True), 1e-8)


def fitted(game, pose='rest', frame=0, shape=None, weight=1., beard=True, hair='european_04_cap1'):
    game = Path(game)
    base = game/'gfx/models/portraits'
    body, head = transform(game, pose, frame)
    result = {}
    for tag, stem in PARTS.items():
        helmet = tag == 'helmet'
        changes = [(stem.with_name(stem.name+'_bs_'+shape+'.mesh'), weight)] if not helmet and shape else []
        result[tag] = Surface(stem.with_suffix('.mesh'), head if helmet else body, changes)
    body_bs = base/'male_body/blendshapes'
    changes = [(body_bs/('male_body_bs_shrink_'+zone+'.mesh'), 1.)
               for zone in ('chest','arms','legs','belly')]
    if shape:
        changes.append((body_bs/('male_body_bs_'+shape+'.mesh'),weight))
    result['body'] = Surface(base/'male_body/male_body.mesh', body, changes)
    head_bs = base/'male_head/blendshapes'
    features = [('asian_east',.95)]
    if shape in ('fat', 'gaunt', 'infant'):
        features.extend([(shape+'_body',weight), (shape+'_head',weight)])
    if shape == 'old':
        features.append(('old_1',weight))
    changes = [(head_bs/('male_head_bs_'+name+'.mesh'),w) for name,w in features]
    result['head'] = Surface(base/'male_head/male_head.mesh',head,changes)
    for part in ('eyes','teeth'):
        mesh='male_'+part
        result[part] = Surface(base/'male_head'/mesh/(mesh+'.mesh'),head)
    if hair:
        stem = 'male_hair_'+hair
        folder = stem.removesuffix('_cap1')
        result['hair'] = Surface(base/'attachments/male_hair'/hair.split('_')[0]/folder/(stem+'.mesh'), head)
    if beard:
        for tag, style in (('mustache','01'),('beard','02')):
            stem = 'male_'+tag+'_asian_'+style
            path = base/'attachments'/('male_'+tag+'s')/'asian'/stem
            morph = path/(stem+'_bs_fat.mesh')
            changes = [(morph,weight)] if shape=='fat' and morph.is_file() else []
            result[tag] = Surface(path/(stem+'.mesh'),head,changes)
    return result
