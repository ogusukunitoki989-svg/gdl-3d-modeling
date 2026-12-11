import numpy as np
import matplotlib.pyplot as plt

from fiber_geometry import clip_line_to_box, export_tecplot, random_unit_vector, segment_closest_points


np.random.seed(20260307)

box_size = np.array([300.0, 300.0, 155.0])
box_min = np.array([0.0, 0.0, 0.0])
box_max = box_size

num_fibers = 800
radius = 1.0
initial_far_length = 600.0
max_attempts = 50000


def plot_cylinder(ax, p1, p2, radius, color):
    from fiber_geometry import cylinder_mesh

    mesh = cylinder_mesh(p1, p2, radius, theta_div=12, axial_div=2)
    if mesh is not None:
        ax.plot_surface(*mesh, color=color, antialiased=True, shade=True, alpha=0.95)


def generate_fibers():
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
        if any(segment_closest_points(p1, p2, q1, q2)[0] < 2.1 * radius for q1, q2 in fibers):
            continue
        fibers.append((p1, p2))

    return fibers


print("Generating non-overlapping fibers...")
fibers = generate_fibers()
export_tecplot("不重叠无粘连剂.dat", fibers, radius)
print(f"Exported {len(fibers)} fibers.")

fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection="3d")
blue_colors = plt.cm.Blues(np.linspace(0.5, 0.9, len(fibers)))

for i, (p1, p2) in enumerate(fibers):
    plot_cylinder(ax, p1, p2, radius, blue_colors[i])

for i in [0, box_max[0]]:
    for j in [0, box_max[1]]:
        ax.plot([i, i], [j, j], [0, box_max[2]], color="black", alpha=0.3)
for i in [0, box_max[0]]:
    for k in [0, box_max[2]]:
        ax.plot([i, i], [0, box_max[1]], [k, k], color="black", alpha=0.3)
for j in [0, box_max[1]]:
    for k in [0, box_max[2]]:
        ax.plot([0, box_max[0]], [j, j], [k, k], color="black", alpha=0.3)

ax.set_box_aspect(box_size)
ax.view_init(elev=20, azim=-60)

if "agg" in plt.get_backend().lower():
    plt.savefig("不重叠无粘连剂.png", dpi=150, bbox_inches="tight")
else:
    plt.show()
