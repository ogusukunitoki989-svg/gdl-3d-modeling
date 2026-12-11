import numpy as np
import matplotlib.pyplot as plt

from fiber_geometry import binder_mesh, export_tecplot, random_unit_vector, segment_closest_points


np.random.seed(20260308)

box_size = np.array([300.0, 300.0, 155.0])
num_fibers = 400
radius = 1.0
n_segments = 240
cylinder_res = 18

alpha_normal = 0.4
alpha_contact = 0.75
overlap_visible_threshold = 1.35 * radius
adhesive_detect_threshold = 2.4 * radius
overlap_outline_color = "#1A1A1A"
overlap_color = "#FF00FF"
overlap_outline_width = 2.6
overlap_width = 1.6
overlap_alpha = 1.0

adhesive_radius = radius * 2.2
adhesive_alpha = 0.95
min_adhesive_dist = radius * 1.6
target_adhesive_num = 350

box_color = "#FF4500"
box_alpha = 0.9
box_lw = 2.2


def segment_distance(a0, a1, b0, b1):
    return segment_closest_points(a0, a1, b0, b1)[0]


def get_segment_mesh(p1, p2, r, res=18):
    from fiber_geometry import cylinder_mesh

    return cylinder_mesh(p1, p2, r, theta_div=res, axial_div=2)


def contact_info_for_midpoints(midpoints, fiber_array, skip_index):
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

    nearest = np.argmin(distances, axis=1)
    nearest_distance = distances[np.arange(len(midpoints)), nearest]
    visible_mask = nearest_distance <= overlap_visible_threshold
    adhesive_mask = nearest_distance <= adhesive_detect_threshold
    return visible_mask, adhesive_mask, nearest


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


print("Generating overlapping fibers with fitted non-spherical binders...")
raw_fibers = generate_overlapping_fibers()
fiber_array = np.array(raw_fibers)

fig = plt.figure(figsize=(14, 11))
ax = fig.add_subplot(111, projection="3d")

adhesive_candidates = []
visible_contact_segments = 0
overlap_segments = []

for p1, p2 in raw_fibers:
    mesh = get_segment_mesh(p1, p2, radius, res=cylinder_res)
    if mesh is not None:
        ax.plot_surface(*mesh, color="#1E90FF", alpha=alpha_normal, linewidth=0)

for i in range(num_fibers):
    p1_f, p2_f = fiber_array[i]
    path = np.linspace(p1_f, p2_f, n_segments + 1)
    mids = (path[:-1] + path[1:]) / 2.0
    visible_mask, adhesive_mask, nearest_indices = contact_info_for_midpoints(mids, fiber_array, i)

    for j in range(n_segments):
        s0 = path[j]
        s1 = path[j + 1]
        is_visible_contact = bool(visible_mask[j])

        if adhesive_mask[j]:
            center = mids[j]
            nearest_index = int(nearest_indices[j])
            if all(np.linalg.norm(center - item[0]) > min_adhesive_dist for item in adhesive_candidates):
                adhesive_candidates.append((center, raw_fibers[i], raw_fibers[nearest_index], adhesive_radius))

        if is_visible_contact:
            visible_contact_segments += 1
            overlap_segments.append((s0, s1))

        if is_visible_contact:
            ax.plot(
                [s0[0], s1[0]],
                [s0[1], s1[1]],
                [s0[2], s1[2]],
                color=overlap_outline_color,
                alpha=0.85,
                linewidth=overlap_outline_width,
            )
            ax.plot(
                [s0[0], s1[0]],
                [s0[1], s1[1]],
                [s0[2], s1[2]],
                color=overlap_color,
                alpha=overlap_alpha,
                linewidth=overlap_width,
            )

if len(adhesive_candidates) > target_adhesive_num:
    idx = np.random.choice(len(adhesive_candidates), target_adhesive_num, replace=False)
    adhesive_binders = [adhesive_candidates[i] for i in idx]
else:
    adhesive_binders = adhesive_candidates

for center, fiber_a, fiber_b, binder_radius in adhesive_binders:
    ax.plot_surface(
        *binder_mesh(center, fiber_a, fiber_b, binder_radius, res=16),
        color="#FF0000",
        alpha=adhesive_alpha,
        linewidth=0,
    )

export_tecplot("重叠加粘连剂.dat", raw_fibers, radius, adhesive_binders, overlap_segments=overlap_segments)
print(f"Exported {len(raw_fibers)} fibers, {len(adhesive_binders)} fitted binders, and {len(overlap_segments)} overlap segments.")
print(f"Visible highlighted contact segments: {visible_contact_segments}")

x, y, z = box_size
frame_style = {"color": box_color, "linewidth": box_lw, "alpha": box_alpha}
ax.plot([0, x, x, 0, 0], [0, 0, y, y, 0], [0, 0, 0, 0, 0], **frame_style)
ax.plot([0, x, x, 0, 0], [0, 0, y, y, 0], [z, z, z, z, z], **frame_style)
for ix, iy in [(0, 0), (x, 0), (x, y), (0, y)]:
    ax.plot([ix, ix], [iy, iy], [0, z], **frame_style)

ax.set_box_aspect(box_size)
ax.set_axis_off()
ax.view_init(elev=25, azim=45)

if "agg" in plt.get_backend().lower():
    plt.savefig("重叠加粘连剂.png", dpi=150, bbox_inches="tight")
else:
    plt.show()
