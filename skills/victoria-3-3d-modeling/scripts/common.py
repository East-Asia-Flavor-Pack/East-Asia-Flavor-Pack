"""검사 스크립트가 함께 쓰는 입출력. 단독으로 실행하지 않는다.

종료 코드는 0 통과, 1 실패(기준을 넘은 결과가 있음), 2 실행 오류(인수·파일·형식)로 통일한다.
"""
import json
from pathlib import Path
import sys

import cv2
import numpy as np

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[3]
RED, ORANGE, GREEN, WHITE = (60, 60, 255), (0, 165, 255), (90, 210, 90), (255, 255, 255)
CROSS = np.ones((3, 3), np.uint8)


class InputError(Exception):
    pass


def read_image(path, flags=cv2.IMREAD_UNCHANGED):
    """cv2.imread는 Windows의 한글 경로에서 실패하므로 바이트로 읽어 푼다."""
    data = np.fromfile(path, np.uint8)
    image = cv2.imdecode(data, flags) if data.size else None
    if image is None:
        raise InputError(f'{path}: 이미지로 읽을 수 없습니다.')
    return image


def write_image(path, image):
    ok, data = cv2.imencode('.png', image)
    if not ok:
        raise InputError(f'{path}: PNG로 저장할 수 없습니다.')
    data.tofile(path)


def output_folder(path):
    path = Path(path).resolve()
    if path.is_relative_to(REPO):
        raise InputError('표시 이미지에 바닐라 모델이 남으므로 출력 폴더는 저장소 밖에 둡니다.')
    path.mkdir(parents=True, exist_ok=True)
    return path


class Masks:
    """render_masks.py가 만든 폴더 하나."""
    def __init__(self, folder):
        self.folder = Path(folder)
        try:
            self.info = json.loads((self.folder/'masks.json').read_text(encoding='utf-8'))
            self.ids, self.cloth = self.info['ids'], self.info['cloth']
            self.camera, self.shots = self.info['camera'], self.info['shots']
            self.ppcm = self.camera['ppcm']
        except (KeyError, json.JSONDecodeError) as error:
            raise InputError(f'{folder}: masks.json 형식이 다릅니다. ({error})')

    def layer(self, shot, name):
        """부품 ID, 앞면 여부, 카메라에서 잰 깊이(cm)."""
        image = read_image(self.folder/shot[name])
        if image.dtype != np.uint16 or image.ndim != 3:
            raise InputError(f'{shot[name]}: 16비트 RGB 마스크가 아닙니다.')
        near, far = self.info['depth_cm']
        depth, front, code = cv2.split(image)
        ids = np.rint(code/self.info['id_step']).astype(np.uint8)
        return ids, front > 32767, near + depth.astype(np.float32)*((far-near)/65535)

    def height(self, shot, y, depth):
        """그림의 행과 깊이(cm)로 바닥에서 잰 높이(cm)를 구한다. 상면과 사선에도 쓴다."""
        e = np.radians(shot['elevation'])
        up = self.camera['size'][1]*50 - y/self.ppcm
        return self.camera['center'][2]*100 + up*np.cos(e) + (300-depth)*np.sin(e)


def preview(ids, depth):
    """부품별 색에 깊이의 기울기로 음영을 넣어 사람이 알아볼 수 있게 한다."""
    hue = (np.arange(256)*47) % 180
    palette = cv2.cvtColor(np.stack((hue, np.full(256, 70), np.full(256, 225)), -1)[None].astype(np.uint8),
                           cv2.COLOR_HSV2BGR)[0]
    palette[0] = 34
    smooth = cv2.GaussianBlur(depth, (3, 3), 0)
    dx, dy = (cv2.Sobel(smooth, cv2.CV_32F, *axis, scale=1/8) for axis in ((1, 0), (0, 1)))
    shade = np.clip(.95 - 2.2*dx - 1.6*dy, .35, 1.15)
    shade[ids == 0] = 1
    return np.clip(palette[ids]*shade[..., None], 0, 255).astype(np.uint8)


def components(mask, least, dilate=0):
    """least 픽셀 이상인 덩어리의 (칠한 마스크, 넓이, 상자, 중심)을 넓은 순서로 돌려준다."""
    mask = mask.astype(np.uint8)
    joined = cv2.dilate(mask, CROSS, iterations=dilate) if dilate else mask
    count, label, stat, center = cv2.connectedComponentsWithStats(joined, connectivity=8)
    found = []
    for i in range(1, count):
        x, y, w, h = (int(v) for v in stat[i, :4])
        part = (label[y:y+h, x:x+w] == i) & (mask[y:y+h, x:x+w] > 0)
        area = int(part.sum())
        if area >= least:
            found.append((part, area, (x, y, w, h), tuple(float(v) for v in center[i])))
    return sorted(found, key=lambda f: -f[1])


def tidy(mask, least):
    """least 픽셀보다 작은 얼룩과 구멍을 지운다. 최대 거리가 렌더 틈 하나에 끌려가지 않게 한다."""
    mask = mask.astype(np.uint8)
    for value in (1, 0):
        count, label, stat, _ = cv2.connectedComponentsWithStats((mask == value).astype(np.uint8), connectivity=8)
        small = np.flatnonzero(stat[:, cv2.CC_STAT_AREA] < least)
        mask[np.isin(label, small[small > 0])] = 1-value
    return mask


def fill(mask):
    """바깥 윤곽만 남기고 안쪽 틈을 메운다."""
    shapes = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    return cv2.drawContours(np.zeros(mask.shape, np.uint8), shapes, -1, 1, cv2.FILLED)


def edge(mask):
    framed = cv2.copyMakeBorder(mask, 1, 1, 1, 1, cv2.BORDER_CONSTANT)
    return ((framed > 0) & (cv2.erode(framed, CROSS) == 0))[1:-1, 1:-1]


def outline(before, after, skip=None):
    """두 윤곽의 IoU와 서로 가장 가까운 윤곽까지의 거리(픽셀). skip에 든 윤곽은 거리에서 뺀다."""
    union = np.count_nonzero(before | after)
    result = dict(iou=round(np.count_nonzero(before & after)/union, 5) if union else 1., max_px=0., p95_px=0.)
    if not before.any() or not after.any():
        return result, None
    edges = edge(before), edge(after)
    away = np.zeros(before.shape, np.float32)
    for own, other in (edges, edges[::-1]):
        distance = cv2.distanceTransform((~other).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
        away[own] = np.maximum(away[own], distance[own])
    used = edges[0] | edges[1]
    if skip is not None:
        used &= ~skip
    if used.any():
        result.update(max_px=round(float(away[used].max()), 2), p95_px=round(float(np.percentile(away[used], 95)), 2))
    return result, np.where(used, away, 0)


def spans(mask):
    """행마다 가장 왼쪽과 오른쪽 픽셀 사이의 폭. 빈 행은 0이다."""
    filled = mask > 0
    left, right = filled.argmax(1), mask.shape[1]-filled[:, ::-1].argmax(1)
    return np.where(filled.any(1), right-left, 0)


def mark(image, box, text, color=RED):
    x, y, w, h = box
    cv2.rectangle(image, (x-6, y-6), (x+w+6, y+h+6), color, 2)
    size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, .6, 2)[0]
    x = max(0, min(x-6, image.shape[1]-size[0]))
    y = y-12 if y > 40 else y+h+26
    cv2.putText(image, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 0), 5)
    cv2.putText(image, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .6, color, 2)


def crop(image, mask, margin=60):
    x, y, w, h = cv2.boundingRect(mask.astype(np.uint8))
    return image[max(0, y-margin):y+h+margin, max(0, x-margin):x+w+margin] if w else image


def finish(out, tool, failures, **data):
    """결과를 <도구>.json에 남기고 통과 0, 실패 1을 돌려준다."""
    report = dict(tool=tool, passed=not failures, failures=failures, **data)
    path = out/(tool+'.json')
    path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    for item in failures[:12]:
        print('실패', ' '.join(f'{k}={v}' for k, v in item.items()))
    if len(failures) > 12:
        print(f'… 외 {len(failures)-12}건')
    print('통과' if not failures else f'실패 {len(failures)}건', path)
    return 1 if failures else 0


def run(main):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    try:
        code = main()
    except (InputError, OSError, ValueError, KeyError, cv2.error) as error:
        print('실행 오류:', error, file=sys.stderr)
        code = 2
    except Exception:
        # 처리하지 못한 예외의 기본 종료 코드 1은 '실패'와 구분되지 않는다.
        import traceback
        traceback.print_exc()
        code = 2
    sys.exit(code)
