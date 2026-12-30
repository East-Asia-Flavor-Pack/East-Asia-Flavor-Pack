"""부착물 메시의 가중치·골격과 체형별 메시의 정점 순서·면·UV 일치를 검사한다."""

import argparse
from pathlib import Path
import sys

import numpy as np

from common import REPO, InputError, finish, output_folder, run

sys.path[:0] = [str(REPO/'docs/art/Daewonsu/coat'), str(REPO/'docs/art/Daewonsu')]
from poses import bone_names
from rig import SHAPES, attribute


def read(path, *keys):
    data = path.read_bytes()
    size = dict(p=3, n=3, tri=3, u0=2, ix=1, w=1)
    return [attribute(data, k.encode(), size[k]) for k in keys]


def check(path, skeletons):
    bad, warn = [], []
    p, n, tri, uv, ix, w = read(path, 'p', 'n', 'tri', 'u0', 'ix', 'w')
    ix, w = ix.reshape(len(p), -1), w.reshape(len(p), -1)
    if not all(np.isfinite(a).all() for a in (p, n, uv, w)):
        bad.append('숫자가 아닌 좌표·법선·UV·가중치가 있다')
    if tri.min() < 0 or tri.max() >= len(p):
        return ['없는 정점을 가리키는 면이 있다'], warn, {}
    if abs(w.sum(1)-1).max() > 1e-4 or (w < 0).any():
        bad.append('가중치 합이 1이 아닌 정점이 있다')
    names = bone_names(path)
    used = {names[i] for i in np.unique(ix[w > 0])}
    rig = next((k for k, bones in skeletons.items() if used <= bones), None)
    if rig is None:
        bad.append('몸통과 머리 어느 골격에도 없는 뼈를 쓴다: '+', '.join(sorted(used-skeletons['male_body'])[:4]))
    corner = p[tri].astype(float)
    area = np.linalg.norm(np.cross(corner[:, 1]-corner[:, 0], corner[:, 2]-corner[:, 0]), axis=1)/2
    if flat := int((area < 1e-8).sum()):
        warn.append(f'넓이가 없는 삼각형 {flat}개')
    shapes = []
    for shape in SHAPES:
        other = path.with_name(f'{path.stem}_bs_{shape}.mesh')
        if not other.is_file():
            continue
        shapes.append(shape)
        p2, tri2, uv2 = read(other, 'p', 'tri', 'u0')
        for label, a, b in (('정점 수', p[:, :1]*0, p2[:, :1]*0), ('면', tri, tri2), ('UV', uv, uv2)):
            if not np.array_equal(a, b):
                bad.append(f'{shape}: 기본 메시와 {label} 불일치')
    if rig == 'male_body' and (missing := set(SHAPES)-set(shapes)):
        bad.append('체형 메시가 없다: '+', '.join(sorted(missing)))
    return bad, warn, dict(vertices=len(p), triangles=len(tri), rig=rig, shapes=shapes,
                           min_cm=p.min(0).round(2).tolist(), max_cm=p.max(0).round(2).tolist())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+', help='기본 .mesh 파일이나 그 파일이 든 폴더')
    parser.add_argument('--game', type=Path, required=True, help='설치된 Victoria 3의 game 폴더')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    files = []
    for path in args.paths:
        inside = [f for f in sorted(path.glob('*.mesh')) if '_bs_' not in f.stem] if path.is_dir() else [path]
        if not inside or not inside[0].is_file():
            raise InputError(f'{path}: 기본 메시가 없습니다.')
        files += inside
    models = args.game/'gfx/models/portraits'
    skeletons = {k: set(bone_names(models/k/(k+'.mesh'))) for k in ('male_body', 'male_head')}
    failures, warnings, meshes = [], [], {}
    for path in files:
        bad, warn, meshes[str(path)] = check(path, skeletons)
        failures += [dict(file=path.name, problem=b) for b in bad]
        warnings += [dict(file=path.name, problem=w) for w in warn]
    for item in warnings:
        print('경고', item['file'], item['problem'])
    return finish(output_folder(args.out), 'check_meshes', failures, warnings=warnings, meshes=meshes)


if __name__ == '__main__':
    run(main)
