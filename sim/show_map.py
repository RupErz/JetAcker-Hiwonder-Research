"""Display the apartment in map-frame metres for picking door endpoints."""

import argparse

import numpy as np

from .mapio import load_map


def draw_map(ax, world):
    from matplotlib.transforms import Affine2D

    width, height = np.array(world.occ.shape[::-1]) * world.resolution
    transform = Affine2D().rotate(world.origin[2]).translate(*world.origin[:2])
    image = np.where(world.occ, 0, np.where(world.true_free, 254, 205))
    ax.imshow(image, cmap="gray", vmin=0, vmax=255, origin="lower",
              extent=(0, width, 0, height), transform=transform + ax.transData,
              interpolation="nearest")
    corners = transform.transform([(0, 0), (0, height), (width, 0), (width, height)])
    ax.set(xlim=(corners[:, 0].min(), corners[:, 0].max()),
           ylim=(corners[:, 1].min(), corners[:, 1].max()),
           xlabel="Map x (m)", ylabel="Map y (m)", aspect="equal")


def main():
    from matplotlib import pyplot as plt
    from matplotlib.ticker import MultipleLocator

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", help="Save a labeled map to this path")
    args = parser.parse_args()
    fig, ax = plt.subplots(figsize=(18, 9), layout="constrained")
    draw_map(ax, load_map())
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.yaxis.set_major_locator(MultipleLocator(0.5))
    ax.tick_params(axis="x", labelrotation=90)
    ax.grid(alpha=0.55)
    if args.save:
        fig.savefig(args.save, dpi=140)
    else:
        plt.show()


if __name__ == "__main__":
    main()
