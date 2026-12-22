"""Write an EAFP single-material skinned portrait attachment with blend targets."""
import os
from pathlib import Path
from shutil import which
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from rig import REFERENCE, SHAPES


def save_dds(path, pixels):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    exe = os.getenv("NVCOMPRESS") or which("nvcompress") or (
        "C:/Program Files/Adobe/Adobe Photoshop 2025/Plug-ins/NVTT/nvcompress.exe")
    with TemporaryDirectory() as tmp:
        png = Path(tmp) / "source.png"
        Image.fromarray(np.asarray(pixels, np.uint8)).save(png)
        options = ["-alpha"] if "diffuse" in path.stem else ["-no-mip-gamma-correct"]
        run([exe, "-silent", "-nocuda", "-bc3", *options, str(png), str(path)], check=True)


def unit(a, fallback=(0, 1, 0)):
    n = np.linalg.norm(a, axis=-1, keepdims=True)
    return np.where(n > 1e-9, a/np.maximum(n, 1e-9), fallback)


def basis(p, t, uv, normals=None):
    a, b, c = t.T
    d, e = p[b]-p[a], p[c]-p[a]
    du, dv = (uv[b]-uv[a]).T
    eu, ev = (uv[c]-uv[a]).T
    orient = np.where(du*ev-dv*eu >= 0, 1., -1.)[:, None]

    def vertex(v):
        buf = np.zeros_like(p)
        for i in (a,b,c):
            np.add.at(buf, i, v)
        return buf

    n = unit(vertex(np.cross(d, e)) if normals is None else np.asarray(normals, float))
    s = vertex(orient * (ev[:, None]*d - dv[:, None]*e))
    r = vertex(orient * (du[:, None]*e - eu[:, None]*d))
    fallback = np.where(abs(n[:,0:1]) < .8, [1,0,0], [0,0,1])
    tangent = unit(s - (s*n).sum(1,keepdims=True)*n, unit(np.cross(n, fallback)))
    hand = np.where(np.sum(np.cross(n, tangent)*r, axis=1) < 0, -1., 1.)
    return n, np.column_stack((tangent, hand))


def _field(key, values, fmt="f"):
    key = key.encode("ascii")
    prefix = b"!" + bytes([len(key)]) + key + fmt.encode("ascii")
    if fmt == "s":
        value = values.encode("ascii") + b"\0"
        return prefix + pack("<II",1,len(value)) + value
    a = np.asarray(values, dtype="<" + fmt)
    return prefix + pack("<I", a.size) + a.tobytes()


def save_mesh(output_folder, name, points, triangles, uv, ix, wt, deltas,
              normals=None, shader="portrait_attachment", atlas=None):
    """Triangle winding follows the cross product. UV origin is top left."""
    out = Path(output_folder)
    out.mkdir(parents=True, exist_ok=True)
    p = np.asarray(points, float).reshape(-1, 3)
    t = np.asarray(triangles, np.int32).reshape(-1, 3)
    uv = np.asarray(uv, float).reshape(len(p), 2)
    ix, wt = (np.asarray(a).reshape(len(p), 4) for a in (ix, wt))
    assert t.min() >= 0 and t.max() < len(p) and np.isfinite(uv).all()
    assert np.allclose(wt.sum(axis=1), 1, atol=1e-4) and (wt >= 0).all()
    data = REFERENCE.read_bytes()
    rig = data[data.index(b"[[[skeleton\0"):]
    assert ix.max() < rig.count(b"[[[[male_body_rig_01:") and ix[wt>0].min() >= 0
    prefix = b"@@b@" + _field("pdxasset", [1,0], "i") + b"[object\0[["
    material = b"[[[[material\0" + _field("shader", shader, "s")
    asset = ["pdxmesh = {", f'\tname = "{name}_mesh"', f'\tfile = "{name}.mesh"']
    entity = ["entity = {", f'\tname = "{name}_entity"', f'\tpdxmesh = "{name}_mesh"']
    block = ["\tmeshsettings = {", f'\t\tname = "{name}Shape"', "\t\tindex = 0"]
    for key, channel, source in [("diff","diffuse","diffuse"), ("n","normal","normal"),
                                 ("spec","specular","properties")]:
        filename = f"{atlas or name}_{source}.dds"
        material += _field(key, filename, "s")
        block.append(f'\t\ttexture_{channel} = "{filename}"')
    block.extend([f'\t\tshader = "{shader}"', '\t\tshader_file = "gfx/FX/jomini/portrait.shader"',
                  "\t}", "}"])
    for shape in (None, *SHAPES):
        if shape:
            stem = name + "_bs_" + shape
            q = p + deltas[shape]
            asset.append(f'\tblend_shape = {{ id = "{stem}" type = "{stem}.mesh" }}')
            entity.append(f'\tattribute = {{ name = "body_bs_{shape}" blend_shape = "{stem}" }}')
        else:
            stem, q = name, p
        assert np.isfinite(q).all()
        n, ta = basis(q, t, uv, normals if not shape else None)
        minimum, maximum = q.min(0), q.max(0)
        center = (minimum + maximum)/2
        sphere = np.r_[center, np.linalg.norm(q-center,axis=1).max()]
        with (out/(stem+".mesh")).open("wb") as f:
            f.write(prefix + stem.encode("ascii") + b"Shape\0[[[mesh\0")
            for key, arr in [("p",q),("n",n),("ta",ta),("u0",uv)]:
                f.write(_field(key, arr))
            f.write(_field("tri", t, "i") + _field("boundingsphere", sphere))
            f.write(b"[[[[aabb\0" + _field("min", minimum) + _field("max", maximum) + material)
            if not shape:
                f.write(b"[[[[skin\0" + _field("bones", [4], "i"))
                f.write(_field("ix", ix, "i") + _field("w", wt) + rig)
            else:
                f.write(b"[locator\0")
    text = "\r\n".join(asset + block + [""] + entity + ["}", ""])
    (out/(name+".asset")).write_bytes(text.encode("utf-8-sig"))


def save_parts(output_folder, atlas, sections, points, triangles, uv, ix, wt, deltas):
    """Export disjoint accessories in source order. Keep a shared DDS atlas."""
    faces = np.asarray(triangles, dtype=np.int32)
    uv = np.asarray(uv)
    cursor = 0
    for key, section in sections.items():
        start, stop, step = section.indices(len(points))
        if step != 1 or cursor != start or stop <= start:
            raise ValueError(f"Invalid vertex range for {key}: {section}")
        inside = (faces >= start) & (faces < stop)
        if np.any(inside.any(axis=1) != inside.all(axis=1)):
            raise ValueError(f"Triangle crosses the boundary of {key}")
        local = faces[inside[:, 0]] - start
        name = "male_accessory_korean_" + key
        save_mesh(output_folder, name, points[section], local, uv[section],
                  ix[section], wt[section], {k: v[section] for k,v in deltas.items()},
                  atlas=atlas)
        print(name, stop - start, "vertices,", len(local), "triangles")
        cursor = stop
    if cursor != len(points):
        raise ValueError("Unassigned vertices at end of accessory group")
