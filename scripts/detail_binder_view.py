import numpy as np
import matplotlib.pyplot as plt

from fiber_geometry import binder_mesh, cylinder_mesh


fiber_radius = 1.0
adhesive_radius = fiber_radius * 2.2


def draw_fiber(ax, p1, p2, color="#1E90FF", alpha=0.38):
    mesh = cylinder_mesh(np.array(p1), np.array(p2), fiber_radius, theta_div=28, axial_div=12)
    if mesh is not None:
        ax.plot_surface(*mesh, color=color, alpha=alpha, linewidth=0, shade=True)


def main():
    # Local crossing detail using the same cylinder/binder geometry as the full model.
    fiber_a = (np.array([42.0, 17.0, 5.0]), np.array([70.0, 82.0, 106.0]))
    fiber_b = (np.array([20.0, 70.0, 38.0]), np.array([96.0, 40.0, 64.0]))
    fiber_c = (np.array([10.0, 22.0, 24.0]), np.array([104.0, 9.0, 45.0]))
    binder_center = np.array([58.0, 53.0, 59.0])

    fig = plt.figure(figsize=(7.6, 6.2), facecolor="white")
    ax = fig.add_subplot(111, projection="3d", facecolor="white")

    draw_fiber(ax, *fiber_a)
    draw_fiber(ax, *fiber_b)
    draw_fiber(ax, *fiber_c, alpha=0.30)

    ax.plot_surface(
        *binder_mesh(binder_center, fiber_a, fiber_b, adhesive_radius, res=36),
        color="#C00000",
        alpha=0.98,
        linewidth=0,
        shade=True,
    )

    ax.set_xlim(46, 70)
    ax.set_ylim(39, 67)
    ax.set_zlim(45, 75)
    ax.set_box_aspect((24, 28, 30))
    ax.view_init(elev=18, azim=-56)
    ax.set_axis_off()

    plt.subplots_adjust(left=0, right=1, bottom=0, top=1)
    plt.savefig("细节图_粘连剂局部.png", dpi=220, bbox_inches="tight", pad_inches=0)
    plt.close(fig)


if __name__ == "__main__":
    main()
