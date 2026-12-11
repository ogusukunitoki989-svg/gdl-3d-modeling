import numpy as np
import matplotlib.pyplot as plt

from fiber_geometry import export_tecplot, random_unit_vector, segment_closest_points


np.random.seed(20260308)

box_size = np.array([300.0, 300.0, 155.0])
num_fibers = 400
radius = 1.0
n_segments = 240
cylinder_res = 12
alpha_val = 0.8
overlap_visible_threshold = 1.35 * radius
overlap_outline_color = "#1A1A1A"
overlap_color = "#FF00FF"
overlap_outline_width = 2.6
overlap_width = 1.6
overlap_alpha = 1.0

box_color = "#FF4500"
box_alpha = 0.8
box_lw = 2.0


def get_segment_mesh(p1, p2, r, res=12):
    from fiber_geometry import cylinder_mesh

    return cylinder_mesh(p1, p2, r, theta_div=res, axial_div=2)


def dist_pt_to_seg(p, s1, s2):
    v, w = s2 - s1, p - s1
    l2 = np.dot(v, v)
    if l2 == 0:
        return np.linalg.norm(w)
    t = np.clip(np.dot(w, v) / l2, 0, 1)
    return np.linalg.norm(p - (s1 + t * v))


def contact_mask_for_midpoints(midpoints, fiber_array, skip_index, threshold):
    starts = fiber_array[:, 0]
    ends = fiber_array[:, 1]
    segs = ends - starts
    lengths2 = np.einsum("ij,ij->i", segs, segs)

    diff = midpoints[:, None, :] - starts[None, :, :]
    t = np.einsum("nkj,kj->nk", diff, segs) / np.maximum(lengths2, 1e-12)
    t = np.clip(t, 0, 1)
    closest = starts[None, :, :] + t[:, :, None] * segs[None, :, :]
    distances = np.linalg.norm(midpoints[:, None, :] - closest, axis=2)
    distances[:, skip_index] = np.inf
    return np.any(distances <= threshold, axis=1)


def generate_overlapping_fibers():
    fibers = []
    while len(fibers) < num_fibers:
        center = np.random.uniform([0, 0, 0], box_size)
        direction = random_unit_vector() * 200
        p1 = np.clip(center - direction, [0, 0, 0], box_size)
        p2 = np.clip(center + direction, [0, 0, 0], box_size)
        if np.linalg.norm(p1 - p2) > 15:
            fibers.append((p1, p2))
    return fibers


print("Generating overlapping fibers without binders...")
raw_fibers = generate_overlapping_fibers()
fiber_array = np.array(raw_fibers)

fig = plt.figure(figsize=(14, 11))
ax = fig.add_subplot(111, projection="3d")

overlap_count = 0
overlap_segments = []

for p1, p2 in raw_fibers:
    mesh = get_segment_mesh(p1, p2, radius, res=cylinder_res)
    if mesh is not None:
        ax.plot_surface(*mesh, color="#1E90FF", alpha=alpha_val, shade=True, linewidth=0)

for i in range(num_fibers):
    p1_f, p2_f = fiber_array[i]
    path = np.linspace(p1_f, p2_f, n_segments + 1)
    mids = (path[:-1] + path[1:]) / 2.0
    contact_mask = contact_mask_for_midpoints(mids, fiber_array, i, overlap_visible_threshold)

    for j in range(n_segments):
        s_s, s_e = path[j], path[j + 1]
        is_contact = bool(contact_mask[j])
        if is_contact:
            overlap_count += 1
            overlap_segments.append((s_s, s_e))

        if is_contact:
            ax.plot(
                [s_s[0], s_e[0]],
                [s_s[1], s_e[1]],
                [s_s[2], s_e[2]],
                color=overlap_outline_color,
                alpha=0.85,
                linewidth=overlap_outline_width,
            )
            ax.plot(
                [s_s[0], s_e[0]],
                [s_s[1], s_e[1]],
                [s_s[2], s_e[2]],
                color=overlap_color,
                alpha=overlap_alpha,
                linewidth=overlap_width,
            )

x, y, z = box_size
frame_style = {"color": box_color, "linewidth": box_lw, "alpha": box_alpha}
ax.plot([0, x, x, 0, 0], [0, 0, y, y, 0], [0, 0, 0, 0, 0], **frame_style)
ax.plot([0, x, x, 0, 0], [0, 0, y, y, 0], [z, z, z, z, z], **frame_style)
for ix, iy in [(0, 0), (x, 0), (x, y), (0, y)]:
    ax.plot([ix, ix], [iy, iy], [0, z], **frame_style)

ax.set_box_aspect(box_size)
ax.set_axis_off()
ax.view_init(elev=25, azim=45)
print(f"Marked {overlap_count} contact segments.")
export_tecplot("重叠无粘连剂.dat", raw_fibers, radius, overlap_segments=overlap_segments)
print(f"Exported {len(raw_fibers)} fibers and {len(overlap_segments)} overlap segments.")

if "agg" in plt.get_backend().lower():
    plt.savefig("重叠无粘连剂.png", dpi=150, bbox_inches="tight")
else:
    plt.show()
