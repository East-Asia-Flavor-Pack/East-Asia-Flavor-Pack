"""초상화 부착물 DDS의 크기·형식·밉맵·알파·노멀 채널을 검사한다. 게임 파일은 읽기만 한다."""

import argparse
import io
from pathlib import Path
import re
import struct

import numpy as np
from PIL import Image

from common import RED, InputError, cv2, finish, mark, output_folder, run, write_image

BLOCK = {'DXT1': 8, 'DXT3': 16, 'DXT5': 16, 'BC7': 16, 'BC5': 16}
DXGI = {71: 'DXT1', 74: 'DXT3', 77: 'DXT5', 83: 'BC5', 98: 'BC7', 99: 'BC7'}
KINDS = ('diffuse', 'normal', 'properties', 'masks')


class DDS:
    def __init__(self, path):
        self.data = path.read_bytes()
        if len(self.data) < 128 or self.data[:4] != b'DDS ':
            raise InputError(f'{path}: DDS 파일이 아닙니다.')
        self.height, self.width = struct.unpack_from('<II', self.data, 12)
        self.mips = max(1, struct.unpack_from('<I', self.data, 28)[0])
        flags, code, bits = struct.unpack_from('<I4sI', self.data, 80)
        self.start = 128
        if code == b'DX10':
            dxgi = struct.unpack_from('<I', self.data, 128)[0]
            self.format, self.start = DXGI.get(dxgi, f'DXGI {dxgi}'), 148
        else:
            self.format = code.decode('latin1') if flags & 4 else f'비압축 {bits}비트'
        self.block = BLOCK.get(self.format)
        self.bits = bits

    def length(self, w, h):
        return ((w+3)//4)*((h+3)//4)*self.block if self.block else w*h*self.bits//8

    def level(self, n):
        """n번째 밉을 RGBA로 푼다. cv2는 이 형식을 읽지 못하므로 크기만 고친 머리글을 붙여 Pillow에 넘긴다."""
        w, h, start = self.width, self.height, self.start
        for _ in range(n):
            start += self.length(w, h)
            w, h = max(1, w//2), max(1, h//2)
        body = self.data[start:start+self.length(w, h)]
        if len(body) < self.length(w, h):
            return None
        head = bytearray(self.data[:self.start])
        struct.pack_into('<II', head, 12, h, w)
        struct.pack_into('<I', head, 28, 1)
        return np.asarray(Image.open(io.BytesIO(bytes(head)+body)).convert('RGBA'))


def shaders(folder):
    """같은 폴더의 .asset에서 텍스처 파일마다 쓰는 셰이더를 찾는다."""
    found = {}
    for asset in folder.glob('*.asset'):
        text = re.sub(r'#.*', '', asset.read_text(encoding='utf-8-sig', errors='replace'))
        for block in re.findall(r'meshsettings\s*=\s*\{(.*?)\}', text, re.S):
            if shader := re.search(r'\bshader\s*=\s*"([^"]+)"', block):
                for name in re.findall(r'texture_\w+\s*=\s*"([^"]+)"', block):
                    found.setdefault(name.lower(), set()).add(shader[1])
    return found


def check(path, used, args):
    """(실패, 경고, 수치, 표시할 그림, 문제 픽셀)"""
    dds, bad, warn = DDS(path), [], []
    w, h = dds.width, dds.height
    kind = next((k for k in KINDS if path.stem.lower().endswith('_'+k)), 'other')
    facts = dict(kind=kind, size=[w, h], format=dds.format, mips=dds.mips, shader=sorted(used))
    if w & (w-1) or h & (h-1):
        bad.append(f'크기 {w}x{h}가 2의 거듭제곱이 아니다')
    if max(w, h) > args.max_size:
        bad.append(f'크기 {w}x{h}가 {args.max_size}를 넘는다')
    if not dds.block:
        bad.append(f'압축 형식이 아니다({dds.format})')
    elif dds.format not in args.formats:
        bad.append(f'형식 {dds.format}이 허용 목록 {" ".join(args.formats)}에 없다')
    full = max(w, h).bit_length()
    if dds.mips != full:
        bad.append(f'밉맵 {dds.mips}단계, 필요한 수는 {full}')
    need = sum(dds.length(max(1, w >> i), max(1, h >> i)) for i in range(dds.mips))
    if len(dds.data)-dds.start < need:
        bad.append(f'머리글보다 데이터가 {need-len(dds.data)+dds.start}바이트 모자란다')
    pixels = dds.level(0)
    if pixels is None:
        return bad, warn, facts, None, None
    view, wrong = cv2.cvtColor(pixels[..., :3], cv2.COLOR_RGB2BGR), np.zeros((h, w), bool)
    for n in range(1, min(dds.mips, 4)):
        small = dds.level(n)
        if small is None:
            break
        shrunk = cv2.resize(pixels, small.shape[1::-1], interpolation=cv2.INTER_AREA).astype(np.int16)
        difference = abs(small.astype(np.int16)-shrunk).mean((0, 1)).max()
        facts[f'mip{n}_difference'] = round(float(difference), 2)
        if difference > args.mip:
            bad.append(f'밉 {n}이 원본을 줄인 그림과 평균 {difference:.1f} 다르다')
    alpha = pixels[..., 3]
    if kind == 'normal':
        x, y = (pixels[..., c].astype(np.float32)/127.5-1 for c in (1, 3))
        wrong = x*x+y*y > 1.05**2
        middle = [float(np.median(pixels[..., c])) for c in (1, 3)]
        facts.update(median_ga=middle, over_unit=round(float(wrong.mean()), 5), std_ga=[round(float(v.std()), 4) for v in (x, y)])
        if max(abs(m-127.5) for m in middle) > args.center:
            bad.append(f'G·A 중앙값이 {middle[0]:.0f}·{middle[1]:.0f}로 128에서 벗어났다. '
                       'G에 X, A에 뒤집은 Y를 넣는 게임 배치인지 확인한다')
        if wrong.mean() > args.unit:
            bad.append(f'X²+Y²가 1을 넘는 픽셀이 {wrong.mean():.2%}다')
        if max(facts['std_ga']) < .004:
            warn.append('굴곡이 없는 평평한 노멀이다')
        view = np.stack([np.full_like(alpha, 128), 255-alpha, pixels[..., 1]], -1)
    elif kind == 'diffuse':
        cut = alpha < 128
        facts['transparent'] = round(float(cut.mean()), 4)
        coverage = [s for s in used if s.endswith('alpha_to_coverage') or 'hair' in s]
        if cut.all():
            wrong, _ = cut, bad.append('알파가 전부 0.5 미만이라 투명 셰이더에서 사라진다')
        elif used and not coverage and cut.mean() > args.ignored:
            wrong, _ = cut, bad.append(f'투명 픽셀이 {cut.mean():.1%}인데 셰이더가 알파를 쓰지 않는다')
        elif coverage and not cut.any():
            warn.append('투명 셰이더를 쓰지만 투명한 픽셀이 없다')
        view[(np.indices(cut.shape).sum(0)//16 % 2 == 0) & cut] //= 2
    elif kind == 'properties':
        facts['mean_rgba'] = [round(float(v), 1) for v in pixels.mean((0, 1))]
        if alpha.std() < 1:
            warn.append(f'거칠기(A)가 {alpha.mean():.0f} 한 값이다')
    return bad, warn, facts, view, wrong


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+', help='DDS 파일이나 DDS가 든 폴더')
    parser.add_argument('--out', type=Path, required=True, help='표시 이미지와 check_textures.json을 둘 폴더')
    parser.add_argument('--formats', nargs='+', default=['DXT1', 'DXT5'], help='허용 형식 (기본 DXT1 DXT5)')
    parser.add_argument('--max-size', type=int, default=2048, help='한 변의 최대 픽셀 (기본 2048)')
    parser.add_argument('--mip', type=float, default=16., help='밉과 축소본의 최대 평균 차이, 0~255 (기본 16)')
    parser.add_argument('--center', type=float, default=8., help='노멀 G·A 중앙값의 최대 치우침 (기본 8)')
    parser.add_argument('--unit', type=float, default=.01, help='길이가 1을 넘는 노멀의 최대 비율 (기본 0.01)')
    parser.add_argument('--ignored', type=float, default=.05, help='셰이더가 무시하는 투명 픽셀의 최대 비율 (기본 0.05)')
    args = parser.parse_args()
    files = []
    for path in args.paths:
        inside = sorted(path.glob('*.dds')) if path.is_dir() else [path]
        if not inside or not inside[0].is_file():
            raise InputError(f'{path}: DDS 파일이 없습니다.')
        files += inside
    out = output_folder(args.out)
    failures, warnings, textures, used = [], [], {}, {}
    for number, path in enumerate(files):
        known = used.setdefault(path.parent, shaders(path.parent))
        bad, warn, facts, view, wrong = check(path, known.get(path.name.lower(), set()), args)
        textures[str(path)] = facts
        failures += [dict(file=path.name, problem=b) for b in bad]
        warnings += [dict(file=path.name, problem=w) for w in warn]
        if view is None:
            continue
        view = view.copy()
        view[wrong] = RED
        scale = 768/max(view.shape[:2])
        view = cv2.resize(view, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_NEAREST)
        if bad:
            mark(view, (8, 8, view.shape[1]-17, view.shape[0]-17), f'FAIL {len(bad)}')
        write_image(out/f'{number:02d}_{path.stem}.png', view)
    # 한 메시가 쓰는 세 장이 모두 있는지, 크기가 다른지 본다.
    sets = {}
    for path in files:
        for kind in ('diffuse', 'normal', 'properties'):
            if path.stem.lower().endswith('_'+kind):
                sets.setdefault((path.parent, path.stem[:-len(kind)-1]), {})[kind] = tuple(textures[str(path)]['size'])
    for (_, name), found in sets.items():
        if len(found) > 1 and len(set(found.values())) > 1:
            warnings.append(dict(file=name, problem='세 장의 크기가 다르다 '+str(found)))
    for item in warnings:
        print('경고', item['file'], item['problem'])
    settings = {k: v for k, v in vars(args).items() if k not in ('paths', 'out')}
    return finish(out, 'check_textures', failures, warnings=warnings, textures=textures, settings=settings)


if __name__ == '__main__':
    run(main)
