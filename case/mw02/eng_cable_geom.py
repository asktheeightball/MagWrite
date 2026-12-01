"""Pure geometry for the hinge cable path (finding B03). No CAD here: numbers only, so it can be checked alone.

All points are (y, z) relative to the hinge axis, in the BASE frame. Angles are measured from +Y (rear)
toward +Z (up). The lid opens by theta; a direction fixed in the lid at angle a (lid closed) is seen from
the base at a - theta.

Idea: the base-side guide ends on the hinge axis, so its exit POINT never moves; only the direction of the
lid-side clamp, seen from the base, swings. The clamp sits at a fixed radius, so the free span keeps its
length. The guide's exit direction is set to the middle of the swing, so the cable bends equally each way.
"""
import math

from registry import V

TH = V["open_angle"]
PHI_L = V["ffc_clamp_angle"]            # direction from the axis to the lid clamp, lid closed
RHO = V["ffc_free"]                     # axis to lid clamp
PHI_B = PHI_L - TH / 2                  # exit direction of the base guide (up and forward)
ALPHA = math.radians(TH / 2)            # end rotation at either extreme
CABLE = RHO * (1 + ALPHA ** 2 / 15)     # free cable length that fits the extremes (clamped-rotated beam)
R_MIN_EST = RHO / (4 * ALPHA)           # same beam model: tightest radius, at the guide's lips


def u(deg):
    a = math.radians(deg)
    return (math.cos(a), math.sin(a))


def guide_centreline(step=0.5):
    """Base guide, from 2 mm past the axis (the lips) down through base_rail. Returned top to bottom.

    Below the axis the path first runs back along the exit direction, then a static bend of radius
    ffc_guide_r turns it to ffc_guide_down (just forward of straight down), so it leaves base_rail's
    underside in front of the bank bay's rear wall and not in the shutter groove.
    """
    pts = []
    h = PHI_B + 180.0                              # heading going down from the axis
    y, z = u(PHI_B)[0] * 2.0, u(PHI_B)[1] * 2.0
    n = int(round(3.0 / step))
    for _ in range(n):                             # 2 mm above the axis to 1 mm below it, straight
        pts.append((y, z))
        y, z = y + u(h)[0] * step, z + u(h)[1] * step
    r, target = V["ffc_guide_r"], V["ffc_guide_down"]
    dh = math.degrees(step / r)
    while h - dh > target:                         # the static bend
        pts.append((y, z))
        h -= dh
        y, z = y + u(h)[0] * step, z + u(h)[1] * step
    h = target
    while z > V["ffc_guide_z_end"]:                # straight down through base_rail
        pts.append((y, z))
        y, z = y + u(h)[0] * step, z + u(h)[1] * step
    pts.append((y, z))
    return pts


def offset_polygon(pts, half):
    """Closed polygon round a polyline, `half` to each side."""
    left, right = [], []
    for i, (y, z) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        ty, tz = b[0] - a[0], b[1] - a[1]
        m = math.hypot(ty, tz)
        ny, nz = -tz / m, ty / m
        left.append((y + ny * half, z + nz * half))
        right.append((y - ny * half, z - nz * half))
    return left + right[::-1]


def ring_sector(r0, r1, a0, a1, step=10.0):
    """Polygon of an annular sector from angle a0 to a1 (a1 > a0, degrees)."""
    n = max(2, int(math.ceil((a1 - a0) / step)) + 1)
    ang = [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]
    return [(r1 * u(a)[0], r1 * u(a)[1]) for a in ang] + [(r0 * u(a)[0], r0 * u(a)[1]) for a in ang[::-1]]


def pie(r, a0, a1, step=12.0):
    n = max(2, int(math.ceil((a1 - a0) / step)) + 1)
    ang = [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]
    return [(0.0, 0.0)] + [(r * u(a)[0], r * u(a)[1]) for a in ang]


def _shoot(k0, fx, fy, phi0, n=160):
    """Integrate a planar elastica (EI = 1) of length CABLE from the origin: phi' = k, k' = fx sin(phi) - fy cos(phi)."""
    h = CABLE / n
    y = z = 0.0
    phi, k = phi0, k0
    pts = [(0.0, 0.0)]

    def f(st):
        ph, kk = st[2], st[3]
        return (math.cos(ph), math.sin(ph), kk, fx * math.sin(ph) - fy * math.cos(ph))
    st = (y, z, phi, k)
    for _ in range(n):
        a = f(st)
        b = f(tuple(st[i] + h / 2 * a[i] for i in range(4)))
        c = f(tuple(st[i] + h / 2 * b[i] for i in range(4)))
        d = f(tuple(st[i] + h * c[i] for i in range(4)))
        st = tuple(st[i] + h / 6 * (a[i] + 2 * b[i] + 2 * c[i] + d[i]) for i in range(4))
        pts.append((st[0], st[1]))
    return pts, st


def _solve3(a, b):
    """Solve a 3 x 3 linear system by Cramer's rule."""
    def det(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    d = det(a)
    out = []
    for c in range(3):
        m = [row[:] for row in a]
        for r in range(3):
            m[r][c] = b[r]
        out.append(det(m) / d)
    return out


def _elastica(theta, guess):
    """Shape of minimum bending energy with both ends clamped (Newton on initial curvature and the end force)."""
    phi0 = math.radians(PHI_B)
    a1 = math.radians(PHI_L - theta)
    target = (RHO * math.cos(a1), RHO * math.sin(a1), a1)
    x = list(guess)
    for _ in range(60):
        pts, st = _shoot(x[0], x[1], x[2], phi0)
        res = [st[0] - target[0], st[1] - target[1], st[2] - target[2]]
        if max(abs(r) for r in res) < 1e-9:
            return pts, x
        jac = [[0.0] * 3 for _ in range(3)]
        for c in range(3):
            xx = x[:]
            e = 1e-6
            xx[c] += e
            _, s2 = _shoot(xx[0], xx[1], xx[2], phi0)
            for r in range(3):
                jac[r][c] = ((s2[0], s2[1], s2[2])[r] - (st[0], st[1], st[2])[r]) / e
        dx = _solve3(jac, [-r for r in res])
        norm0 = sum(r * r for r in res)
        lam = 1.0
        while lam > 1e-4:                                              # step-halving line search
            xn = [x[i] + lam * dx[i] for i in range(3)]
            _, s3 = _shoot(xn[0], xn[1], xn[2], phi0)
            if (s3[0] - target[0]) ** 2 + (s3[1] - target[1]) ** 2 + (s3[2] - target[2]) ** 2 < norm0:
                break
            lam /= 2
        x = [x[i] + lam * dx[i] for i in range(3)]
    raise RuntimeError(f"elastica did not converge at theta {theta}")


_FWD, _BWD = {}, {}


def _continue(store, t0, step, x):
    t = t0
    while -1e-9 <= t <= TH + 1e-9:
        try:
            pts, x = _elastica(t, x)
        except RuntimeError:
            return                      # a fold: beyond it the cable snaps to the other branch
        store[round(t, 3)] = pts
        t += step


def _solve_all():
    fm = 6 * ALPHA / RHO ** 2 / 0.8                                    # beam-theory start: end force square to the chord
    c0, c1 = math.radians(PHI_L), math.radians(PHI_L - TH)
    _continue(_FWD, 0.0, 2.5, [4 * ALPHA / RHO, -fm * math.sin(c0), fm * math.cos(c0)])
    _continue(_BWD, TH, -2.5, [-4 * ALPHA / RHO, fm * math.sin(c1), -fm * math.cos(c1)])
    assert _FWD and _BWD and max(_FWD) >= min(_BWD), "the two branches must overlap"


def free_span(theta, both=False):
    """Free cable shape at lid angle theta (base frame).

    Two branches are followed by continuation: one from the closed position, one from the open stop.
    They overlap in the middle of the travel, where the cable has slack and can bow either way; `both`
    returns every shape that exists at theta (for envelopes).
    """
    if not _FWD:
        _solve_all()
    out = []
    for store in (_FWD, _BWD):
        key = min(store, key=lambda k: abs(k - theta))
        if abs(key - theta) < 1.3:
            out.append(store[key])
    assert out, theta
    return out if both else out[0]


def branch_limits():
    if not _FWD:
        _solve_all()
    return max(_FWD), min(_BWD)


def sweep_stats():
    """Smallest radius over the whole travel, and the box the free span needs in the lid's own frame."""
    if not _FWD:
        _solve_all()
    rmin, ys, zs = 1e9, [], []
    for store in (_FWD, _BWD):
        for th, pts in store.items():
            rmin = min(rmin, min_radius(pts))
            lf = lid_frame(pts, th)
            ys += [q[0] for q in lf]
            zs += [q[1] for q in lf]
    return dict(r_min=rmin, lid_y=(min(ys), max(ys)), lid_z=(min(zs), max(zs)))


def min_radius(pts):
    best = 1e9
    for a, b, c in zip(pts, pts[2:], pts[4:]):
        ab, bc, ca = math.dist(a, b), math.dist(b, c), math.dist(c, a)
        area2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))
        if area2 > 1e-9:
            best = min(best, ab * bc * ca / (2 * area2))
    return best


def lid_frame(pts, theta):
    """Base-frame points seen from the lid (lid closed position), for checking the lid's chamber."""
    t = math.radians(theta)
    return [(y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)) for y, z in pts]


if __name__ == "__main__":
    print(f"PHI_B {PHI_B:.1f}  PHI_L {PHI_L:.1f}  free {RHO}  cable {CABLE:.2f}  R_min (beam) {R_MIN_EST:.2f}")
    g = guide_centreline()
    print("guide: lips", tuple(round(x, 2) for x in g[0]), " end", tuple(round(x, 2) for x in g[-1]))
    print("branches: from closed up to", branch_limits()[0], "deg; from open down to", branch_limits()[1], "deg")
    for th in (0, 30, 57.5, 90, TH):
        for sh in free_span(th, both=True):
            lf = lid_frame(sh, th)
            print(f"theta {th:5.1f}: R_min {min_radius(sh):5.2f}  lid-frame z {min(q[1] for q in lf):6.2f} .. {max(q[1] for q in lf):6.2f}")
    st = sweep_stats()
    print("whole travel: R_min %.2f, lid-frame y %.2f .. %.2f, z %.2f .. %.2f" % (st["r_min"], *st["lid_y"], *st["lid_z"]))
