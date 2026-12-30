"""부품별 ID·앞뒷면·깊이 마스크를 고정된 여러 시점에서 렌더링한다. Blender 전용.

blender -b --factory-startup --python-exit-code 2 -P render_masks.py -- OUT --game GAME --wear coat=메시 helmet=메시
blender -b --factory-startup --python-exit-code 2 -P render_masks.py -- OUT --model 모델.glb
--wear는 바닐라 남성에게 게임용 메시를 입히고 전체(_all), 의상만(_cloth),
게임처럼 의상의 뒷면을 잘라낸 전체(_seen)를 따로 찍는다.
16비트 PNG의 R은 부품 ID, G는 앞면 여부, B는 깊이다.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO/'docs/art/Daewonsu'))
import fitting

SHRINK = ('chest', 'arms', 'legs', 'belly')
STEP = 256                # ID 사이의 16비트 간격
NEAR, FAR = 1., 5.        # 카메라에서 깊이를 기록하는 범위(m)
BODY = dict(center=[0., -.023, .95], size=[1.75, 2.1], ppcm=8.) # 발바닥이 z=0인 남성 전신(m)


def arguments():
    parser = argparse.ArgumentParser(prog='render_masks.py', description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out', type=Path, help='저장소와 게임 밖의 새 출력 폴더')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--wear', nargs='+', metavar='이름=메시', help='helmet은 머리에, 나머지 이름은 몸통에 붙는다')
    source.add_argument('--model', type=Path, help='GLB 하나를 오브젝트별 ID로 찍는다')
    parser.add_argument('--game', type=Path, help='설치된 Victoria 3의 game 폴더. --wear에 필요하며 읽기만 한다')
    parser.add_argument('--scale', type=float, default=1., help='--model을 m 단위로 바꿀 배율 (기본 1)')
    parser.add_argument('--views', nargs='+', default=['0', '45', '90', '135', '180', '225', '270', '315', '0:90'],
                        metavar='방위[:고도]', help='0은 정면, 90은 착용자의 왼쪽, 0:90은 상면. 고도의 기본은 3도')
    parser.add_argument('--camera', type=Path, help='시점·중심·배율을 그대로 쓸 이전 출력 폴더')
    parser.add_argument('--samples', nargs='+', default=['idle1_1:0'], metavar='동작:프레임',
                        help='rest 또는 idle4_1:150 형식 (기본 idle1_1:0)')
    parser.add_argument('--shape', choices=('fat', 'gaunt', 'old', 'thick', 'thin', 'infant'))
    parser.add_argument('--weight', type=float, default=1., help='체형 변형의 세기')
    parser.add_argument('--shrink', nargs='*', choices=SHRINK, default=list(SHRINK),
                        help='액세서리 set_tags의 shrink_* 가운데 적용할 것 (기본 네 가지 모두)')
    parser.add_argument('--hair', default='european_04_cap1', help='머리 모양, none이면 뺀다')
    parser.add_argument('--alpha', action='store_true',
                        help='<메시>_diffuse.dds의 알파 0.5 미만을 뚫린 곳으로 본다')
    parser.add_argument('--ppcm', type=float, help='1cm당 픽셀 수 (옷 8, --model은 한 변이 1024픽셀이 되는 값)')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    args.out = args.out.resolve()
    if any(args.out.is_relative_to(p.resolve()) for p in (REPO, args.game) if p):
        parser.error('바닐라 메시가 찍히므로 출력 폴더는 저장소와 게임 밖에 둡니다.')
    if (args.out/'masks.json').exists():
        parser.error(f'{args.out}에 이전 결과가 있습니다. 새 폴더를 지정하세요.')
    try:
        args.views = [(float(a), float(e or 3)) for a, _, e in (v.partition(':') for v in args.views)]
        args.samples = [(p, int(f or 0)) for p, _, f in (s.partition(':') for s in args.samples)]
    except ValueError:
        parser.error('--views는 45 또는 45:20, --samples는 idle4_1:150 형식입니다.')
    args.frame = None
    if args.camera:
        previous = json.loads((args.camera/'masks.json').read_text(encoding='utf-8'))
        args.frame = previous['camera']
        args.views = list(dict.fromkeys((s['azimuth'], s['elevation']) for s in previous['shots']))
    if args.model:
        if not args.model.is_file():
            parser.error(f'{args.model} 파일이 없습니다.')
        return args
    if not args.game or not (args.game/'gfx/models/portraits/male_body/male_body.mesh').is_file():
        parser.error('--game에서 gfx/models/portraits/male_body/male_body.mesh를 찾지 못했습니다.')
    worn = {}
    for item in args.wear:
        name, _, path = item.partition('=')
        path = Path(path).with_suffix('') if path.endswith('.mesh') else Path(path)
        path = path if path.is_absolute() else Path.cwd()/path
        if not name or name in worn or name in RESERVED:
            parser.error(f'--wear {item}: 이름이 없거나 겹칩니다.')
        if not path.with_name(path.name+'.mesh').is_file():
            parser.error(f'{path}.mesh 파일이 없습니다.')
        worn[name] = path
    args.wear = worn
    return args


# 몸통은 정지 자세 좌표로 나눈다. 손목 식은 docs/art/Seonbi/robes/check_fit.py와 같다.
ZONES = {'hand': 1, 'arm': 2, 'torso': 3, 'legs': 4}
RESERVED = {**ZONES, 'head': 5, 'eyes': 6, 'teeth': 7, 'hair': 8}
FIRST_CLOTH = 16


def body_zones(part):
    x, y, z = part.rest.T
    forearm = (abs(x)-49.62)*.591 - (y-98.95)*.687 - (z+5.8)*.273
    covered = (abs(x) < 40) | ((abs(x) < 48) & (forearm < -2.5))
    tri = part.tri
    middle = part.rest[tri].mean(1)
    zone = np.where(abs(middle[:, 0]) > 20, ZONES['arm'],
                    np.where(middle[:, 1] < 85, ZONES['legs'], ZONES['torso']))
    zone[~covered[tri].all(1)] = ZONES['hand']
    return zone


def flat(name, code, texture=None, cloth=False):
    """광원과 무관하게 ID, 앞면, 깊이를 그대로 내보내는 재질. cloth는 cull()로 뒷면을 지울 수 있다."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    link = tree.links.new
    def node(kind):
        return tree.nodes.new('ShaderNode'+kind)
    depth, geo, rgb = node('CameraData'), node('NewGeometry'), node('CombineColor')
    scale = node('MapRange')
    scale.inputs['From Min'].default_value, scale.inputs['From Max'].default_value = NEAR, FAR
    link(depth.outputs['View Z Depth'], scale.inputs['Value'])
    rgb.inputs[0].default_value = code*STEP/65535
    front = node('Math')
    front.operation = 'SUBTRACT'
    front.inputs[0].default_value = 1.
    link(geo.outputs['Backfacing'], front.inputs[1])
    link(front.outputs[0], rgb.inputs[1])
    link(scale.outputs[0], rgb.inputs[2])
    light, out = node('Emission'), node('OutputMaterial')
    link(rgb.outputs[0], light.inputs['Color'])
    surface = light.outputs[0]
    if texture:
        image, cut, clear, mix = node('TexImage'), node('Math'), node('BsdfTransparent'), node('MixShader')
        image.image = bpy.data.images.load(str(texture), check_existing=True)
        image.image.alpha_mode = 'CHANNEL_PACKED'
        cut.operation = 'GREATER_THAN'
        cut.inputs[1].default_value = .5
        link(image.outputs['Alpha'], cut.inputs[0])
        link(cut.outputs[0], mix.inputs[0])
        link(clear.outputs[0], mix.inputs[1])
        link(surface, mix.inputs[2])
        surface = mix.outputs[0]
    if cloth:
        back, clear, mix = node('Math'), node('BsdfTransparent'), node('MixShader')
        back.name, back.operation = 'Cull', 'MULTIPLY'
        back.inputs[1].default_value = 0.
        link(geo.outputs['Backfacing'], back.inputs[0])
        link(back.outputs[0], mix.inputs[0])
        link(surface, mix.inputs[1])
        link(clear.outputs[0], mix.inputs[2])
        surface = mix.outputs[0]
    link(surface, out.inputs['Surface'])
    return mat


def cull(on):
    for mat in bpy.data.materials:
        if mat.use_nodes and 'Cull' in mat.node_tree.nodes:
            mat.node_tree.nodes['Cull'].inputs[1].default_value = float(on)


def add(name, part, mats, slots=None, lift=0.):
    # 같은 자리에 겹친 안팎 면은 법선 쪽으로 띄워야 보는 쪽 면이 앞에 온다.
    p = part.p + part.n*lift
    data = bpy.data.meshes.new(name)
    data.from_pydata((p[:, [0, 2, 1]]*.01).tolist(), [], part.tri[:, ::-1].tolist())
    uv = part.uv[part.tri[:, ::-1].ravel()].copy()
    uv[:, 1] = 1-uv[:, 1]
    data.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    for mat in mats:
        data.materials.append(mat)
    if slots is not None:
        data.polygons.foreach_set('material_index', slots.astype(np.int32))
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def stage(camera):
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('Black')
    scene.world.color = (0, 0, 0)
    scene.render.engine = 'CYCLES'
    cycles = scene.cycles
    cycles.device, cycles.samples, cycles.use_denoising, cycles.use_adaptive_sampling = 'CPU', 1, False, False
    cycles.pixel_filter_type, cycles.max_bounces, cycles.transparent_max_bounces = 'BOX', 0, 32
    scene.view_settings.view_transform = 'Raw'
    scene.render.dither_intensity = 0
    scene.render.resolution_x, scene.render.resolution_y = (round(s*100*camera['ppcm']) for s in camera['size'])
    scene.render.use_persistent_data = True
    image = scene.render.image_settings
    image.file_format, image.color_mode, image.color_depth, image.compression = 'PNG', 'RGB', '16', 30
    eye = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    scene.collection.objects.link(eye)
    scene.camera = eye
    eye.data.type, eye.data.ortho_scale = 'ORTHO', max(camera['size'])
    return scene


def shoot(args, camera, name, layers):
    """layers는 (이름, 숨길 오브젝트) 목록이다. 카메라는 시점마다 다시 맞추고 대상에 따라 움직이지 않는다."""
    scene = bpy.context.scene
    for azimuth, elevation in args.views:
        a, e = np.radians((azimuth, elevation))
        away = Vector((np.sin(a)*np.cos(e), -np.cos(a)*np.cos(e), np.sin(e)))
        scene.camera.location = Vector(camera['center']) + 3*away
        scene.camera.rotation_euler = (np.pi/2-e, 0, a)
        shot = dict(name=f'{name}_a{azimuth:03.0f}_e{elevation:02.0f}', azimuth=azimuth, elevation=elevation)
        for layer, hidden in layers:
            for obj in scene.objects:
                obj.hide_render = obj in hidden
            cull(layer == 'seen')
            shot[layer] = f"{shot['name']}_{layer}.png"
            scene.render.filepath = str(args.out/shot[layer])
            bpy.ops.render.render(write_still=True)
        yield shot


def dress(args, pose, frame):
    fitting.PARTS = args.wear
    parts = fitting.fitted(args.game, pose, frame, args.shape, args.weight, beard=False,
                           hair=None if args.hair == 'none' else args.hair)
    if set(args.shrink) != set(SHRINK):
        folder = args.game/'gfx/models/portraits/male_body'
        keys = [('shrink_'+k, 1.) for k in args.shrink] + ([(args.shape, args.weight)] if args.shape else [])
        parts['body'] = fitting.Surface(
            folder/'male_body.mesh', fitting.transform(args.game, pose, frame)[0],
            [(folder/'blendshapes'/f'male_body_bs_{k}.mesh', w) for k, w in keys])
    return parts


def wear(args, camera):
    ids = {**RESERVED, **{k: FIRST_CLOTH+i for i, k in enumerate(args.wear)}}
    shots = []
    for pose, frame in args.samples:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        stage(camera)
        wearer = []
        for name, part in dress(args, pose, frame).items():
            if name == 'body':
                zones = body_zones(part)
                wearer.append(add(name, part, [flat(k, v) for k, v in ZONES.items()], zones-1))
            elif name in args.wear:
                stem = args.wear[name]
                texture = stem.with_name(stem.name+'_diffuse.dds').resolve(strict=True) if args.alpha else None
                add(name, part, [flat(name, ids[name], texture, cloth=True)], lift=.005)
            else:
                wearer.append(add(name, part, [flat(name, ids[name])]))
        shots += shoot(args, camera, f'{pose}_{frame:03d}', [('all', ()), ('cloth', wearer), ('seen', ())])
    return ids, list(args.wear), shots, {k: str(v)+'.mesh' for k, v in args.wear.items()}


def model(args, camera):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.model.resolve()))
    objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if not objects:
        raise ValueError(f'{args.model}에 메시가 없습니다.')
    ids = {o.name: FIRST_CLOTH+i for i, o in enumerate(objects)}
    if max(ids.values()) > 255:
        raise ValueError('오브젝트가 239개를 넘습니다. 부품을 묶어 주세요.')
    # 부모 변환까지 메시에 굽고 원점에서 배율을 곱한다.
    for obj in objects:
        matrix = Matrix.Scale(args.scale, 4) @ obj.matrix_world
        obj.data = obj.data.copy()
        obj.parent = None
        obj.modifiers.clear()
        obj.data.transform(matrix)
        obj.matrix_world = Matrix.Identity(4)
        obj.data.materials.clear()
        obj.data.materials.append(flat(obj.name, ids[obj.name]))
        obj.data.polygons.foreach_set('material_index', np.zeros(len(obj.data.polygons), np.int32))
    corners = []
    for obj in objects:
        points = np.empty(3*len(obj.data.vertices), np.float32)
        obj.data.vertices.foreach_get('co', points)
        corners += [points.reshape(-1, 3).min(0), points.reshape(-1, 3).max(0)]
    corners = np.array(corners, float)
    if not camera:
        side = 1.05*float(np.linalg.norm(np.ptp(corners, axis=0)))
        if not .01 < side < 3:
            raise ValueError(f'모델 대각선이 {side:.3g}m입니다. --scale로 m 단위에 맞추세요.')
        camera.update(center=((corners.min(0)+corners.max(0))/2).tolist(),
                      size=[side, side], ppcm=args.ppcm or 1024/(side*100))
    stage(camera)
    return ids, [], list(shoot(args, camera, 'model', [('all', ())])), {'model': str(args.model)}


def main():
    args = arguments()
    args.out.mkdir(parents=True, exist_ok=True)
    camera = args.frame or ({} if args.model else {**BODY, 'ppcm': args.ppcm or BODY['ppcm']})
    ids, cloth, shots, meshes = (model if args.model else wear)(args, camera)
    manifest = dict(tool='render_masks', ids=ids, cloth=cloth, id_step=STEP, camera=camera,
                    depth_cm=[NEAR*100, FAR*100], shape=args.shape, weight=args.weight,
                    shrink=args.shrink, alpha=args.alpha, meshes=meshes, shots=shots)
    (args.out/'masks.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    print('마스크', len(shots), '시점:', args.out)


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(2)
