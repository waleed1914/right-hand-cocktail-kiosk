"""2D outline of the big zig-zag lightning bolt (reference: Memphis TV picture).

Built from a centre line with mitred corners, so the peaks come out sharp and
the two ends are pointed. Units: mm, u to the right, v up.
"""
import math

# centre line: start tip -> peak 1 -> valley -> peak 2 -> valley 2 -> tail tip
CENTRE = [(0, 0), (52, 44), (44, 8), (98, 40), (90, 6), (132, 16)]
HALF_W = 6.5       # half the band width
TIP_LEN = 14.0     # how far the pointed ends stick out
MITER_MAX = 6.0    # clamp sharp corners to this many half-widths


def _unit(dx, dy):
    l = math.hypot(dx, dy)
    return dx / l, dy / l


def _offset_side(pts, side):
    out = []
    n = len(pts)
    for i in range(n):
        if i == 0:
            d = _unit(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
            nrm = (-d[1] * side, d[0] * side)
            out.append((pts[0][0] + nrm[0] * HALF_W, pts[0][1] + nrm[1] * HALF_W))
            continue
        if i == n - 1:
            d = _unit(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
            nrm = (-d[1] * side, d[0] * side)
            out.append((pts[-1][0] + nrm[0] * HALF_W, pts[-1][1] + nrm[1] * HALF_W))
            continue
        d0 = _unit(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        d1 = _unit(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        n0 = (-d0[1] * side, d0[0] * side)
        n1 = (-d1[1] * side, d1[0] * side)
        bis = _unit(n0[0] + n1[0], n0[1] + n1[1])
        cos_half = bis[0] * n0[0] + bis[1] * n0[1]
        m = min(HALF_W / max(cos_half, 1e-6), HALF_W * MITER_MAX)
        out.append((pts[i][0] + bis[0] * m, pts[i][1] + bis[1] * m))
    return out


def bolt_outline():
    pts = CENTRE
    left = _offset_side(pts, +1)
    right = _offset_side(pts, -1)
    d0 = _unit(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
    d1 = _unit(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
    tip0 = (pts[0][0] - d0[0] * TIP_LEN, pts[0][1] - d0[1] * TIP_LEN)
    tip1 = (pts[-1][0] + d1[0] * TIP_LEN, pts[-1][1] + d1[1] * TIP_LEN)
    return [tip0] + left + [tip1] + right[::-1]
