"""참고 사진·도안의 윤곽과 비례를 마스크 렌더와 견준다. 참고 이미지는 찌그러뜨리지 않고 높이만 맞춘다."""

import argparse
from pathlib import Path

import numpy as np

from common import (RED, WHITE, InputError, Masks, components, cv2, edge, fill, finish, outline, output_folder,
                    read_image, run, spans, tidy, write_image)


def silhouette(path, how, rect):
    """참고 이미지에서 대상만 1인 마스크를 뽑는다."""
    image = read_image(path)
    if image.dtype != np.uint8:
        image = (image/257).astype(np.uint8)
    if how == 'auto':
        how = 'alpha' if image.ndim == 3 and image.shape[2] == 4 and image[..., 3].min() < 250 else 'border'
    color = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR) if image.ndim == 2 else image[..., :3].copy()
    if how == 'alpha':
        if image.ndim != 3 or image.shape[2] != 4:
            raise InputError(f'{path}: 알파 채널이 없습니다.')
        mask = image[..., 3] > 127
    elif how == 'mask':
        mask = color.max(2) > 127
    elif how == 'rect':
        mask = np.zeros(color.shape[:2], np.uint8)
        cv2.setRNGSeed(0)
        cv2.grabCut(color, mask, rect, *np.zeros((2, 1, 65)), 5, cv2.GC_INIT_WITH_RECT)
        mask = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
    else:
        lab = cv2.cvtColor(cv2.GaussianBlur(color, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(np.float32)
        band = np.concatenate([b.reshape(-1, 3) for b in (lab[:8], lab[-8:], lab[:, :8], lab[:, -8:])])
        ground = np.median(band, axis=0)
        spread = float(np.percentile(np.linalg.norm(band-ground, axis=1), 90))
        if spread > 25:
            raise InputError(f'{path}: 배경이 한 색이 아닙니다(편차 {spread:.0f}). --segment rect나 mask를 쓰세요.')
        away = np.linalg.norm(lab-ground, axis=2).clip(0, 255).astype(np.uint8)
        level = cv2.threshold(away, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[0]
        mask = away > max(8, spread*1.5, level*.5)
    mask = tidy(mask, mask.size//2000)
    found = components(mask, mask.size//200)
    if not found:
        raise InputError(f'{path}: 대상의 윤곽을 찾지 못했습니다.')
    part, _, (x, y, w, h), _ = found[0]
    if h >= mask.shape[0]-2 or w >= mask.shape[1]-2:
        raise InputError(f'{path}: 대상이 이미지 끝에 닿아 전체 높이를 알 수 없습니다. 여백이 있는 이미지를 쓰세요.')
    return color, fill(part), (x, y, w, h), how


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('masks', type=Path, help='render_masks.py의 출력 폴더')
    parser.add_argument('out', type=Path)
    parser.add_argument('--pair', nargs='+', required=True, metavar='시점=이미지',
                        help='masks.json의 시점 이름과 그 각도에서 본 참고 이미지 (여러 개 가능)')
    parser.add_argument('--parts', nargs='+', help='견줄 부품만 고른다 (기본은 찍힌 전부)')
    parser.add_argument('--segment', choices=('auto', 'alpha', 'border', 'rect', 'mask'), default='auto',
                        help='윤곽을 얻는 방법. auto는 알파가 있으면 alpha, 없으면 단색 배경을 빼는 border')
    parser.add_argument('--rect', nargs=4, type=int, metavar=('X', 'Y', 'W', 'H'), help='rect에서 대상을 감싸는 상자')
    parser.add_argument('--max', type=float, default=3., help='최대 윤곽 거리, 대상 높이의 %% (기본 3)')
    parser.add_argument('--p95', type=float, default=1.5, help='95백분위 윤곽 거리, 대상 높이의 %% (기본 1.5)')
    parser.add_argument('--iou', type=float, default=.93, help='최소 IoU (기본 0.93)')
    parser.add_argument('--aspect', type=float, default=5., help='가로세로비의 최대 차이 %% (기본 5)')
    args = parser.parse_args()
    if (args.segment == 'rect') != bool(args.rect):
        parser.error('--segment rect와 --rect를 함께 씁니다.')
    masks = Masks(args.masks)
    known = {s['name']: s for s in masks.shots}
    pairs = [p.partition('=')[::2] for p in args.pair]
    for name, image in pairs:
        if name not in known or not image:
            parser.error(f'시점 {name}이 없습니다. 있는 시점: {", ".join(known)}')
    if args.parts and (unknown := set(args.parts)-set(masks.ids)):
        parser.error(f'없는 부품: {", ".join(sorted(unknown))}')
    out = output_folder(args.out)
    failures, shots = [], []
    for name, path in pairs:
        # 부품을 고르면 착용자에게 가리지 않은 의상 층에서 읽는다.
        layer = 'cloth' if args.parts and set(args.parts) <= set(masks.cloth) else 'all'
        ids = masks.layer(known[name], layer)[0]
        own = np.isin(ids, [masks.ids[p] for p in args.parts]) if args.parts else ids > 0
        # 팔과 옷 사이의 틈은 자세에 따라 달라지므로 바깥 윤곽만 견준다.
        own = fill(tidy(own, .1*masks.ppcm**2))
        if not own.any():
            raise InputError(f'{name}: 고른 부품이 보이지 않습니다.')
        x, y, w, h = cv2.boundingRect(own)
        own = own[y:y+h, x:x+w]
        color, reference, (rx, ry, rw, rh), how = silhouette(path, args.segment, args.rect)
        # 1000픽셀 높이에서 견준다. 두 쪽 모두 가로세로를 같은 배율로만 바꾼다.
        size, pad = 1000, 60
        half = round(max(w/h, rw/rh)*size/2)+pad
        def place(image, box, flags):
            bx, by, bw, bh = box
            k = size/bh
            matrix = np.float32([[k, 0, half-(bx+bw/2)*k], [0, k, pad-by*k]])
            return cv2.warpAffine(image, matrix, (2*half, size+2*pad), flags=flags), k, matrix
        own, model_scale, _ = place(own*255, (0, 0, w, h), cv2.INTER_LINEAR)
        ref, scale, matrix = place(reference*255, (0, 0, rw, rh), cv2.INTER_LINEAR)
        photo = place(color, (rx, ry, rw, rh), cv2.INTER_AREA)[0]
        own, ref = (own > 127).astype(np.uint8), (ref > 127).astype(np.uint8)
        result, _ = outline(ref, own)
        aspect = (w/h)/(rw/rh)*100-100
        profile = []
        for level in range(5, 100, 5):
            row = pad+round(size*(100-level)/100)
            a, b = (round(float(spans(m[row-2:row+3]).mean())/10, 2) for m in (ref, own))
            profile.append(dict(height_pct=level, reference=a, model=b, change=round(b-a, 2)))
        record = dict(shot=name, image=str(path), iou=result['iou'], max_pct=round(result['max_px']/10, 2),
                      p95_pct=round(result['p95_px']/10, 2), aspect_pct=round(aspect, 2), segment=how,
                      transform=dict(kind='이동·균일 배율', scale=round(scale, 5),
                                     move_px=[round(float(half-(rx+rw/2)*scale), 2), round(float(pad-ry*scale), 2)],
                                     model_scale=round(model_scale, 5), reference_box=[rx, ry, rw, rh]),
                      width_profile_pct=profile)
        over = [k for k in ('max', 'p95') if record[k+'_pct'] > getattr(args, k)]
        over += ['iou'] if record['iou'] < args.iou else []
        over += ['aspect'] if abs(aspect) > args.aspect else []
        shots.append(record)
        if over:
            failures.append(dict(shot=name, over=over, **{k: record[k] for k in ('iou', 'max_pct', 'p95_pct', 'aspect_pct')}))
        print(f"{name}  IoU {record['iou']:.4f}  윤곽 최대 {record['max_pct']}%  p95 {record['p95_pct']}%  가로세로비 {aspect:+.1f}%")
        flat = np.full((*own.shape, 3), 34, np.uint8)
        flat[(own & ref) > 0] = 120
        flat[(ref > 0) & (own == 0)] = (235, 160, 60)
        flat[(own > 0) & (ref == 0)] = RED
        for image, line in ((photo, RED), (flat, WHITE)):
            image[cv2.dilate(edge(own).astype(np.uint8), np.ones((2, 2), np.uint8)) > 0] = line
        photo[edge(ref)] = (235, 160, 60)
        write_image(out/(name+'_reference.png'), np.hstack((photo, flat)))
    settings = {k: v for k, v in vars(args).items() if not isinstance(v, Path)}
    return finish(out, 'compare_reference', failures, shots=shots, settings=settings, masks=str(args.masks))


if __name__ == '__main__':
    run(main)
