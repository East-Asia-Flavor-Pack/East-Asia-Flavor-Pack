"""Generate the three Chamjang attachments and optionally pack their reference GLB."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / 'Daewonsu')]
from assemble import chamjang_parts, pack
from outfit_io import save_mesh, save_dds
from Seonbi.headgear.build import save_hat
from decorations.build import Brocade
from uniform import coat, boards
from fabric import BoardAtlas, hat_maps, coat_maps
from kepi import kepi


def build(source, geometry):
    parts = chamjang_parts(source)
    cloth = parts['coat']
    save_mesh(cloth.parent, cloth.name, *coat())
    trim = parts['epaulettes']
    palette = Brocade()
    palette.paint()
    # Reuse only the constituent metal and thread tiles, not the orders.
    board = BoardAtlas(palette)
    save_mesh(trim.parent, trim.name, *boards(board))
    hat = parts['helmet']
    maps = hat_maps(palette)
    save_hat(hat.parent, 12, *kepi(palette), maps=None if geometry else maps)
    if geometry:
        return
    for stem, layers in [(cloth, coat_maps()), (trim, board.layers)]:
        for key, layer in zip(('diffuse', 'normal', 'properties'), layers):
            save_dds(stem.with_name(stem.name + '_' + key + '.dds'), layer)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, help='Stage chamjang/ and 12/ here instead of the mod')
    parser.add_argument('--glb', type=Path, help='Assemble this GLB after generation')
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        '--geometry', action='store_true', help='Stage geometry outside the mod without DDS'
    )
    action.add_argument('--pack-only', action='store_true', help='Only assemble the GLB from disk')
    args = parser.parse_args()
    if args.pack_only and not args.glb:
        parser.error('--pack-only needs a destination --glb')
    if args.geometry and (args.glb or not args.out):
        parser.error('--geometry requires --out and produces no GLB')
    if not args.pack_only:
        build(args.out, args.geometry)
    if args.glb:
        pack(args.glb, parts=chamjang_parts(args.out))
