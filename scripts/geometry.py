"""Bake world-space parts to an interleaved WebGL buffer, in metres."""
import math
import re
import struct


def point(v):
    if not isinstance(v, (tuple, list)) or len(v) != 3 or not all(
            type(x) in (float, int) and math.isfinite(x) and abs(x) < 1e5 for x in v):
        raise ValueError("Expected a finite xyz triple")
    return tuple(v)


def cross(u, v):
    a, b, c = u
    x, y, z = v
    return b*z-c*y, c*x-a*z, a*y-b*x


def surface(shape):
    """Yield triangle vertices. Sections are corresponding ordered cross-sections."""
    kind = shape["kind"]
    if kind == "mesh":
        points = [point(v) for v in shape["vertices"]]
        for face in shape["faces"]:
            if len(face) != 3 or any(type(i) != int or not 0 <= i < len(points) for i in face):
                raise ValueError("Expected a triangle with three valid indices")
            yield tuple(points[i] for i in face)
        return
    closed = caps = True
    if kind == "box":
        x, y, z = point(shape["center"])
        a, b, c = point(shape["size"])
        if min(a, b, c) <= 0:
            raise ValueError("Invalid box")
        rings = [[(x+i*a/2, y+j*b/2, z+k*c/2)
                  for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for k in (-1, 1)]
    elif kind == "cylinder":
        start, end = point(shape["start"]), point(shape["end"])
        axis = [a-b for a, b in zip(end, start)]
        length = math.hypot(*axis)
        r, n = shape["radius"], shape.get("segments", 32)
        if not length or not 0 < r < 1e5 or type(n) != int or not 3 <= n <= 512:
            raise ValueError("Invalid cylinder")
        axis = [x/length for x in axis]
        side = cross(axis, (0, 0, 1) if abs(axis[2]) < .9 else (1, 0, 0))
        u = [x/math.hypot(*side) for x in side]
        v = cross(axis, u)
        rings = [[tuple(x+r*(i*math.cos(t)+j*math.sin(t)) for x, i, j in zip(p, u, v))
                  for t in (math.tau*k/n for k in range(n))] for p in (start, end)]
    elif kind == "loft":
        rings = [[point(p) for p in ring] for ring in shape["sections"]]
        closed = shape.get("closed", False)
        caps = shape.get("caps", False)
        if caps and not closed:
            raise ValueError("Caps need closed rings")
    else:
        raise ValueError(f"Unsupported shape {kind}")
    if len(rings) < 2 or len(rings[0]) < (3 if closed else 2) or any(
            len(ring) != len(rings[0]) for ring in rings):
        raise ValueError("Expected corresponding sections")
    n = len(rings[0])
    for left, right in zip(rings, rings[1:]):
        for i in range(n if closed else n-1):
            j = (i+1) % n
            yield left[i], left[j], right[j]
            yield left[i], right[j], right[i]
    if caps:
        for i in range(1, n-1):
            yield rings[0][0], rings[0][i+1], rings[0][i]
            yield rings[-1][0], rings[-1][i], rings[-1][i+1]


def bake(units):
    stream = bytearray()
    record = struct.Struct("<3f3bx3Bx")
    meshes = {}
    for key, shapes in units.items():
        first = len(stream)//record.size
        low, high = [math.inf]*3, [-math.inf]*3
        for shape in shapes:
            if not re.fullmatch("#[0-9a-fA-F]{6}", shape["color"]):
                raise ValueError(f"Invalid color for {key}")
            color = bytes.fromhex(shape["color"][1:])
            for a, b, c in surface(shape):
                normal = cross([x-y for x, y in zip(b, a)], [x-y for x, y in zip(c, a)])
                length = math.hypot(*normal)
                if not length:
                    continue
                direction = [round(x*127/length) for x in normal]
                for vertex in (a, b, c):
                    low = list(map(min, low, vertex))
                    high = list(map(max, high, vertex))
                    stream.extend(record.pack(*vertex, *direction, *color))
        count = len(stream)//record.size-first
        if not count:
            raise ValueError(f"No valid triangles for {key}")
        meshes[key] = dict(first=first, count=count, low=low, high=high)
    return meshes, stream
