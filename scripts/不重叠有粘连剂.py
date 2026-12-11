import numpy as np
import matplotlib.pyplot as plt

from fiber_geometry import (
    binder_mesh,
    clip_line_to_box,
    export_tecplot,
    random_unit_vector,
    segment_closest_points,
)


np.random.seed(20260307)

box_size = np.array([300.0, 300.0, 155.0])
box_min = np.array([0.0, 0.0, 0.0])
box_max = box_size

num_fibers = 800
fiber_radius = 1.0
binder_radius = 2.4
initial_far_length = 600.0
max_attempts = 50000
contact_limit = 2.2 * fiber_radius + 5.0


def draw_cylinder(ax, p1, p2, radius, color="steelblue", alpha=0.7):
    from fiber_geometry import cylinder_mesh

    mesh = cylinder_mesh(p1, p2, radius, theta_div=12, axial_div=2)
    if mesh is not None:
        ax.plot_surface(*mesh, color=color, alpha=alpha, edgecolor="none")


def generate_non_overlapping_fibers():
    fibers = []
    attempts = 0

    while len(fibers) < num_fibers and attempts < max_attempts:
        attempts += 1
        center = np.random.uniform(box_min, box_max)
        direction = random_unit_vector()
        p1_long = center - direction * initial_far_length / 2
        p2_long = center + direction * initial_far_length / 2
        p1, p2 = clip_line_to_box(p1_long, p2_long, box_min, box_max)

        if p1 is None:
            continue
        if any(segment_closest_points(p1, p2, q1, q2)[0] < 1.2 * fiber_radius for q1, q2 in fibers):
            continue
        fibers.append((p1, p2))

    return fibers


def build_binders(fibers):
    binders = []
    for i in range(len(fibers)):
        for j in range(i + 1, len(fibers)):
            d, cp, cq = segment_closest_points(fibers[i][0], fibers[i][1], fibers[j][0], fibers[j][1])
            if d < contact_limit:
                center = (cp + cq) / 2
                binders.append((center, fibers[i], fibers[j], binder_radius))
    return binders


print("Generating non-overlapping fibers with fitted non-spherical binders...")
fibers = generate_non_overlapping_fibers()
binders = build_binders(fibers)

export_tecplot("不重叠有粘连剂.dat", fibers, fiber_radius, binders)
print(f"Exported {len(fibers)} fibers and {len(binders)} fitted binders.")

fig = plt.figure(figsize=(12, 10))
ax = fig.add_subplot(111, projection="3d")

for p1, p2 in fibers:
    draw_cylinder(ax, p1, p2, fiber_radius)

for center, fiber_a, fiber_b, radius in binders:
    ax.plot_surface(*binder_mesh(center, fiber_a, fiber_b, radius, res=16), color="red", alpha=0.95, linewidth=0)

corners = np.array([
    [0, 0, 0], [300, 0, 0], [300, 300, 0], [0, 300, 0],
    [0, 0, 155], [300, 0, 155], [300, 300, 155], [0, 300, 155],
])
edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
for start, end in edges:
    ax.plot(*zip(corners[start], corners[end]), color="black", linewidth=1.5)

ax.set_box_aspect(box_size)
ax.view_init(elev=25, azim=35)
plt.title("Non-overlapping Fiber Network with Fitted Binders", fontsize=14)

if "agg" in plt.get_backend().lower():
    plt.savefig("不重叠有粘连剂.png", dpi=150, bbox_inches="tight")
else:
    plt.show()
