"""렌더링한 마스크에서 몸·머리카락의 관통, 옷의 구멍, 떠 있는 부품을 찾는다."""

import argparse
from pathlib import Path

import numpy as np

from common import (CROSS, GREEN, ORANGE, RED, InputError, Masks, components, crop, cv2, finish, mark,
                    output_folder, preview, run, write_image)

HIDDEN = ('arm', 'torso', 'legs')
KINDS = {
    'skin': '바로 뒤에 옷의 겉면이 있는 살. 옷을 뚫고 나왔다.',
    'hair': '바로 뒤에 모자의 겉면이 있는 머리나 머리카락. 모자를 뚫고 나왔다.',
    'hole': '손과 이어지지 않은 채 옷 사이로 보이는 살, 또는 옷에 둘러싸인 안쪽 면. 구멍이나 벌어진 틈이다.',
    'inside': '보는 쪽에 면이 없어 드러난 옷의 뒷면. 게임에서는 잘려 뒤가 비친다.\n       앞쪽 옷에 빙 둘러싸이면 hole로 올리고, 소매·깃·밑단의 가장자리면 경고로만 남긴다.',
    'loose': '나머지 형체와 떨어져 떠 있는 부분.',
}


def surrounded(front, depth, cloth, body, problem):
    """안쪽 면의 둘레 가운데 1cm 넘게 앞에 있는 옷 겉면의 비율. 구멍은 1에 가깝고 소매 입구는 작다.
    같은 구멍으로 함께 보이는 살(body)은 둘레에서 뺀다."""
    _, part, _, (x, y, w, h), _ = problem
    pad = 4
    whole = np.zeros((h+2*pad, w+2*pad), np.uint8)
    whole[pad:-pad, pad:-pad] = part
    ring = (cv2.dilate(whole, CROSS, iterations=3) > 0) & (cv2.dilate(whole, CROSS) == 0)
    top, left = max(0, y-pad), max(0, x-pad)
    view = np.s_[top:y+h+pad, left:x+w+pad]
    ring = ring[top-(y-pad):, left-(x-pad):][:depth[view].shape[0], :depth[view].shape[1]] & ~body[view]
    inner = np.median(depth[y:y+h, x:x+w][part])
    return float((cloth & front & (depth < inner-1))[view][ring].mean()) if ring.any() else 0.


def inspect(masks, shot, args):
    ids, front, depth = masks.layer(shot, 'all')
    under, outside, back = masks.layer(shot, 'cloth')
    seen, _, beyond = masks.layer(shot, 'seen')
    code = masks.ids
    gap = back-depth
    cloth = np.isin(ids, [code[k] for k in masks.cloth])
    behind = np.isin(under, [code[k] for k in masks.cloth]) & outside
    body = np.isin(ids, [code[k] for k in HIDDEN])

    skin = body & behind & (gap <= args.gap)
    # 소매 속 팔은 화면에서 손까지 이어진다. 구멍으로 보이는 팔은 옷에 둘러싸인다.
    limb = ((ids == code['hand']) | (ids == code['arm'])).astype(np.uint8)
    label = cv2.connectedComponents(limb, connectivity=8)[1]
    through_cuff = np.isin(label, np.unique(label[ids == code['hand']])) & (ids == code['arm'])
    # 뒷면이 잘려도 5cm 안에 다른 옷이 받치면(견장 밑면 등) 화면에는 옷이 보인다.
    inside = cloth & ~front
    backed = inside & np.isin(seen, [code[k] for k in masks.cloth]) & (beyond-depth <= 5)
    bare = inside & np.isin(seen, [code['torso'], code['legs']])
    found = dict(skin=skin, hole=(body & ~skin & ~through_cuff) | bare, inside=inside & ~backed & ~bare)
    if 'helmet' in masks.cloth:
        head = np.isin(ids, [code['head'], code['hair']])
        found['hair'] = head & (under == code['helmet']) & outside & (gap <= args.gap)

    least = args.area*masks.ppcm**2
    problems = []
    for kind, mask in found.items():
        # 면과 면 사이로 새는 한두 픽셀 너비의 줄은 지운다.
        solid = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, CROSS)
        for item in components(solid, least):
            problem = (kind, *item)
            if kind == 'inside' and surrounded(front, depth, cloth, body & ~through_cuff, problem) >= args.ring:
                problem = ('hole', *item)
            problems.append(problem)
    reach = round(args.apart*masks.ppcm/2)
    problems += [('loose', *item) for item in components(ids > 0, least, reach)[1:]]
    return ids, depth, problems, int((through_cuff & ~skin).sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog='\n'.join(f'{k:7}{v}' for k, v in KINDS.items()))
    parser.add_argument('masks', type=Path, help='render_masks.py의 출력 폴더')
    parser.add_argument('out', type=Path, help='표시 이미지와 check_masks.json을 둘 폴더')
    parser.add_argument('--area', type=float, default=.5, help='문제로 볼 한 덩어리의 최소 넓이 cm² (기본 0.5)')
    parser.add_argument('--gap', type=float, default=2., help='관통으로 볼 살과 겉면 사이의 최대 깊이 cm (기본 2)')
    parser.add_argument('--apart', type=float, default=.5, help='떨어진 것으로 볼 최소 간격 cm (기본 0.5)')
    parser.add_argument('--ring', type=float, default=.9, help='안쪽 면을 구멍으로 볼 둘레 비율 (기본 0.9)')
    parser.add_argument('--strict', action='store_true', help='inside 경고도 실패로 센다')
    parser.add_argument('--ignore', nargs='+', choices=KINDS, default=[], help='눈으로 확인해 허용한 종류')
    args = parser.parse_args()
    masks = Masks(args.masks)
    if not masks.shots:
        raise InputError('masks.json에 렌더한 시점이 없습니다.')
    if not masks.cloth:
        raise InputError('--model로 찍은 마스크에는 착용자가 없습니다. --wear로 렌더링하세요.')
    out = output_folder(args.out)
    failures, warnings, allowed, cuffs = [], [], [], {}
    names = {v: k for k, v in masks.ids.items()}
    for shot in masks.shots:
        ids, depth, problems, cuff = inspect(masks, shot, args)
        name = shot['name']
        image = preview(ids, depth)
        cuffs[name] = round(cuff/masks.ppcm**2, 2)
        for kind, part, area, (x, y, w, h), center in problems:
            around = ids[y:y+h, x:x+w][part]
            group, color = (allowed, GREEN) if kind in args.ignore else (
                (warnings, ORANGE) if kind == 'inside' and not args.strict else (failures, RED))
            group.append(dict(
                shot=name, kind=kind, part=names[int(np.bincount(around).argmax())],
                area_cm2=round(area/masks.ppcm**2, 2), height_cm=round(float(masks.height(shot, center[1], np.median(depth[y:y+h, x:x+w][part]))), 1), box=[x, y, w, h]))
            image[y:y+h, x:x+w][part] = color
            mark(image, (x, y, w, h), f'{kind} {area/masks.ppcm**2:.1f}cm2', color)
        write_image(out/(name+'_check.png'), crop(image, ids > 0))
    if warnings:
        worst = max(warnings, key=lambda w: w['area_cm2'])
        print(f"경고 {len(warnings)}건: 안쪽 면이 비는 곳. 가장 넓은 곳 {worst['shot']} {worst['part']} {worst['area_cm2']}cm²")
    return finish(out, 'check_masks', failures, warnings=warnings, allowed=allowed, shots=len(masks.shots),
                  settings=dict(area=args.area, gap=args.gap, apart=args.apart, ring=args.ring, strict=args.strict, ignore=args.ignore),
                  open_cuff_cm2=cuffs, meshes=masks.info['meshes'])


if __name__ == '__main__':
    run(main)
