import numpy as np


def random_unit_vector():
    phi = np.random.uniform(0, 2 * np.pi)
    costheta = np.random.uniform(-1, 1)
    return np.array([
        np.sqrt(1 - costheta ** 2) * np.cos(phi),
        np.sqrt(1 - costheta ** 2) * np.sin(phi),
        costheta,
    ])


def clip_line_to_box(p1, p2, box_min, box_max):
    d = p2 - p1
    t0, t1 = 0.0, 1.0
    for i in range(3):
        if abs(d[i]) < 1e-12:
            if p1[i] < box_min[i] or p1[i] > box_max[i]:
                return None, None
            continue

        t_near = (box_min[i] - p1[i]) / d[i]
        t_far = (box_max[i] - p1[i]) / d[i]
        if t_near > t_far:
            t_near, t_far = t_far, t_near
        t0 = max(t0, t_near)
        t1 = min(t1, t_far)
        if t0 > t1:
            return None, None

    return p1 + t0 * d, p1 + t1 * d


def segment_closest_points(p1, p2, q1, q2):
    u, v, w = p2 - p1, q2 - q1, p1 - q1
    a, b, c = np.dot(u, u), np.dot(u, v), np.dot(v, v)
    d, e = np.dot(u, w), np.dot(v, w)
    denom = a * c - b * b

    if denom > 1e-10:
        sc = np.clip((b * e - c * d) / denom, 0, 1)
        tc = np.clip((a * e - b * d) / denom, 0, 1)
    else:
        sc = 0.0
        tc = np.clip(e / c, 0, 1) if c > 1e-10 else 0.0

    cp = p1 + sc * u
    cq = q1 + tc * v
    return np.linalg.norm(cp - cq), cp, cq


def make_basis(direction):
    axis = direction / np.linalg.norm(direction)
    other = np.array([1.0, 0.0, 0.0]) if abs(axis[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(axis, other)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    return axis, e1, e2


def cylinder_mesh(p1, p2, radius, theta_div=12, axial_div=5):
    v = p2 - p1
    mag = np.linalg.norm(v)
    if mag < 1e-8:
        return None

    axis, e1, e2 = make_basis(v)
    theta = np.linspace(0, 2 * np.pi, theta_div, endpoint=False)
    t = np.linspace(0, mag, axial_div)
    theta, t = np.meshgrid(theta, t, indexing="ij")

    x = p1[0] + axis[0] * t + radius * np.cos(theta) * e1[0] + radius * np.sin(theta) * e2[0]
    y = p1[1] + axis[1] * t + radius * np.cos(theta) * e1[1] + radius * np.sin(theta) * e2[1]
    z = p1[2] + axis[2] * t + radius * np.cos(theta) * e1[2] + radius * np.sin(theta) * e2[2]
    return x, y, z


def binder_mesh(center, fiber_a, fiber_b, base_radius, res=16):
    d1 = fiber_a[1] - fiber_a[0]
    d2 = fiber_b[1] - fiber_b[0]
    d1 /= np.linalg.norm(d1)
    d2 /= np.linalg.norm(d2)

    normal = np.cross(d1, d2)
    normal_norm = np.linalg.norm(normal)
    if normal_norm < 1e-8:
        long_axis, side_axis, flat_axis = make_basis(d1)
    else:
        flat_axis = normal / normal_norm
        long_axis = d1 + d2
        if np.linalg.norm(long_axis) < 1e-8:
            long_axis = d1 - d2
        long_axis /= np.linalg.norm(long_axis)
        side_axis = np.cross(flat_axis, long_axis)
        side_axis /= np.linalg.norm(side_axis)

    angle_factor = np.linalg.norm(np.cross(d1, d2))
    long_r = base_radius * (1.8 + 0.8 * angle_factor)
    side_r = base_radius * 1.15
    flat_r = base_radius * 0.55

    u = np.linspace(0, 2 * np.pi, res, endpoint=False)
    v = np.linspace(0, np.pi, res)
    u, v = np.meshgrid(u, v, indexing="ij")

    x = (
        center[0]
        + long_r * np.cos(u) * np.sin(v) * long_axis[0]
        + side_r * np.sin(u) * np.sin(v) * side_axis[0]
        + flat_r * np.cos(v) * flat_axis[0]
    )
    y = (
        center[1]
        + long_r * np.cos(u) * np.sin(v) * long_axis[1]
        + side_r * np.sin(u) * np.sin(v) * side_axis[1]
        + flat_r * np.cos(v) * flat_axis[1]
    )
    z = (
        center[2]
        + long_r * np.cos(u) * np.sin(v) * long_axis[2]
        + side_r * np.sin(u) * np.sin(v) * side_axis[2]
        + flat_r * np.cos(v) * flat_axis[2]
    )
    return x, y, z


def export_tecplot(filename, fibers, fiber_radius, binders=None, overlap_segments=None, theta_div=12, axial_div=5):
    binders = binders or []
    overlap_segments = overlap_segments or []
    with open(filename, "w", encoding="utf-8") as f:
        f.write('TITLE="Fiber Network"\n')
        f.write('VARIABLES="X","Y","Z"\n')

        for i, (p1, p2) in enumerate(fibers):
            mesh = cylinder_mesh(p1, p2, fiber_radius, theta_div, axial_div)
            if mesh is None:
                continue
            f.write(f'ZONE T="Fiber{i}", I={theta_div}, J={axial_div}, K=1, DATAPACKING=BLOCK\n')
            _write_block(f, mesh)

        for i, binder in enumerate(binders):
            center, fiber_a, fiber_b, binder_radius = binder
            mesh = binder_mesh(center, fiber_a, fiber_b, binder_radius, res=16)
            f.write('ZONE T="Binder{}", I=16, J=16, K=1, DATAPACKING=BLOCK\n'.format(i))
            _write_block(f, mesh)

        for i, (p1, p2) in enumerate(overlap_segments):
            mesh = (
                np.array([p1[0], p2[0]]),
                np.array([p1[1], p2[1]]),
                np.array([p1[2], p2[2]]),
            )
            f.write(f'ZONE T="Overlap{i}", I=2, J=1, K=1, DATAPACKING=BLOCK\n')
            _write_block(f, mesh)


def _write_block(file_obj, mesh):
    for data in mesh:
        flat = data.ravel("F")
        for i in range(0, len(flat), 10):
            file_obj.write(" ".join(f"{value:.6f}" for value in flat[i:i + 10]) + "\n")
