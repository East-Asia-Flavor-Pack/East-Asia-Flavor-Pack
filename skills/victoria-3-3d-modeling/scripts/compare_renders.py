"""같은 카메라로 찍은 수정 전후 마스크에서 윤곽·높이별 폭·면의 위치가 달라진 곳을 찾는다."""

import argparse
from pathlib import Path

import numpy as np

from common import (CROSS, GREEN, RED, WHITE, InputError, Masks, components, crop, cv2, edge, finish,
                    mark, outline, output_folder, preview, run, spans, tidy, write_image)


def widths(masks, shot, pair, heights, band):
    """높이 구간마다 전후의 가장 넓은 폭(cm)."""
    if shot['elevation'] > 45:
        return []
    rows = []
    both = [spans(m)/masks.ppcm for m in pair]
    level = np.floor(heights/band).astype(int)
    for i in np.unique(level)[::-1]:
        old, new = (float(w[level == i].max()) for w in both)
        if old or new:
            rows.append(dict(height_cm=round(float(i*band), 1), before=round(old, 2), after=round(new, 2),
                             change=round(new-old, 2)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path, help='수정 전 render_masks.py 출력')
    parser.add_argument('after', type=Path, help='--camera로 같은 카메라를 쓴 수정 후 출력')
    parser.add_argument('out', type=Path)
    parser.add_argument('--max', type=float, default=.2, help='허용할 최대 윤곽 거리 cm (기본 0.2)')
    parser.add_argument('--p95', type=float, default=.1, help='허용할 95백분위 윤곽 거리 cm (기본 0.1)')
    parser.add_argument('--iou', type=float, default=.995, help='최소 IoU (기본 0.995)')
    parser.add_argument('--depth', type=float, default=.2, help='면이 움직인 것으로 볼 깊이 차이 cm (기본 0.2)')
    parser.add_argument('--area', type=float, default=.5, help='달라진 덩어리의 최소 넓이 cm² (기본 0.5)')
    parser.add_argument('--band', type=float, default=5., help='폭을 재는 높이 간격 cm (기본 5)')
    parser.add_argument('--allow-part', nargs='+', default=[], help='바꾸려고 한 부품')
    parser.add_argument('--allow-height', nargs=2, type=float, action='append', default=[],
                        metavar=('아래', '위'), help='바꾸려고 한 높이 범위 cm (반복 가능)')
    args = parser.parse_args()
    old, new = Masks(args.before), Masks(args.after)
    if old.camera != new.camera or [s['name'] for s in old.shots] != [s['name'] for s in new.shots]:
        raise InputError('전후의 카메라나 시점이 다릅니다. 수정 후 렌더에 --camera <수정 전 폴더>를 쓰세요.')
    names = [n for n in dict.fromkeys((*old.ids, *new.ids)) if n in old.cloth+new.cloth or not old.cloth]
    if unknown := set(args.allow_part)-set(names):
        raise InputError(f'없는 부품: {", ".join(sorted(unknown))}. 있는 부품: {", ".join(names)}')
    out = output_folder(args.out)
    # 픽셀 하나의 반올림을 변화로 세지 않는다.
    limit = {k: max(getattr(args, k)*old.ppcm, 1.5) for k in ('max', 'p95')}
    least = args.area*old.ppcm**2
    failures, shots = [], []
    for shot in old.shots:
        layer = 'cloth' if 'cloth' in shot else 'all'
        ids, _, depth = old.layer(shot, layer)
        ids2, _, depth2 = new.layer(shot, layer)
        rows = np.arange(len(ids))[:, None]
        allowed = np.zeros(ids.shape, bool)
        for low, high in args.allow_height:
            for own, z in ((ids, depth), (ids2, depth2)):
                h = old.height(shot, rows, z)
                allowed |= (own > 0) & (low <= h) & (h <= high)
        allowed = cv2.dilate(allowed.astype(np.uint8), CROSS) > 0
        image = preview(ids2, depth2)
        record = dict(shot=shot['name'], outlines={})
        for name in ('whole', *names):
            pair = [tidy(i > 0 if name == 'whole' else i == m.ids.get(name, -1), .1*old.ppcm**2)
                    for i, m in ((ids, old), (ids2, new))]
            if not any(m.any() for m in pair):
                continue
            result, away = outline(*pair, allowed)
            whole_max = outline(*pair)[0]['max_px'] if args.allow_height else result['max_px']
            result = dict(iou=result['iou'], total_max_cm=round(whole_max/old.ppcm, 3), max_cm=round(result['max_px']/old.ppcm, 3),
                          p95_cm=round(result['p95_px']/old.ppcm, 3), max_px=result['max_px'])
            record['outlines'][name] = result
            if name == 'whole':
                record['widths'] = widths(old, shot, pair, old.height(shot, rows[:, 0], 300.), args.band)
                image[edge(pair[0])] = WHITE
            if name in args.allow_part or (name == 'whole' and args.allow_part):
                continue
            if away is None:
                failures.append(dict(shot=shot['name'], kind='missing', part=name))
                continue
            over = [k for k in ('max', 'p95') if result[k+'_cm']*old.ppcm > limit[k]]
            if result['iou'] < args.iou and not args.allow_height:
                over.append('iou')
            if over:
                failures.append(dict(shot=shot['name'], kind='outline', part=name, over=over, **result))
                y, x = np.unravel_index(int(away.argmax()), away.shape)
                cv2.circle(image, (int(x), int(y)), 14, RED, 2)
                mark(image, (int(x)-14, int(y)-14, 28, 28), f"{result['max_cm']:.2f}cm")
        # 윤곽이 같아도 면이 앞뒤로 움직이거나 부품의 경계가 달라졌는지 본다.
        moved = (ids != ids2) | ((ids > 0) & (abs(depth-depth2) > args.depth))
        intended = allowed | np.isin(ids, [old.ids.get(p, -1) for p in args.allow_part]) \
            | np.isin(ids2, [new.ids.get(p, -1) for p in args.allow_part])
        image[moved & intended] = image[moved & intended]//2 + np.array(GREEN, np.uint8)//2
        solid = cv2.morphologyEx((moved & ~intended).astype(np.uint8), cv2.MORPH_OPEN, CROSS)
        record.update(changed_cm2=round(np.count_nonzero(moved)/old.ppcm**2, 2), unintended_cm2=0.)
        for part, area, (x, y, w, h), _ in components(solid, least):
            image[y:y+h, x:x+w][part] = RED
            record['unintended_cm2'] = round(record['unintended_cm2']+area/old.ppcm**2, 2)
            failures.append(dict(shot=shot['name'], kind='surface', area_cm2=round(area/old.ppcm**2, 2), box=[x, y, w, h]))
        shots.append(record)
        whole = record['outlines'].get('whole', {})
        worst = max(record['widths'], key=lambda r: abs(r['change']), default=None) if record.get('widths') else None
        print(f"{shot['name']}  IoU {whole.get('iou', 0):.5f}  윤곽 최대 {whole.get('total_max_cm', 0):.2f}cm "
              f"(허용 범위 밖 {whole.get('max_cm', 0):.2f}cm)  바뀐 넓이 {record['changed_cm2']}cm²"
              + (f"  폭 {worst['change']:+.2f}cm @ {worst['height_cm']:.0f}cm" if worst and worst['change'] else ''))
        write_image(out/(shot['name']+'_diff.png'), crop(image, (ids > 0) | (ids2 > 0)))
    settings = {k: v for k, v in vars(args).items() if not isinstance(v, Path)}
    return finish(out, 'compare_renders', failures, shots=shots, settings=settings,
                  before=str(args.before), after=str(args.after))


if __name__ == '__main__':
    run(main)
