#!/usr/bin/env python3
"""
4D Visualization of the Riemann Zeta Function ζ(s)
Complex input s = x + iy → Complex output ζ(s) = u + iv
Visualized via domain coloring + 3D surfaces
"""

import matplotlib

matplotlib.use("Agg")  # Non-interactive backend for headless rendering

import os

import matplotlib.pyplot as plt
import mpmath as mp
import numpy as np

# Set mpmath precision
mp.mp.dps = 25


def zeta_complex(s):
    """Compute zeta using mpmath for accuracy near critical line."""
    return mp.zeta(s)


def domain_coloring(x_range=(-10, 10), y_range=(-10, 10), resolution=800):
    """
    Domain coloring: hue = arg(ζ(s)), brightness = log|ζ(s)|
    This encodes 4D (x,y,u,v) into a 2D RGB image.
    """
    x = np.linspace(x_range[0], x_range[1], resolution)
    y = np.linspace(y_range[0], y_range[1], resolution)
    X, Y = np.meshgrid(x, y)

    # Compute zeta on grid (vectorized via mpmath)
    Z = np.zeros((resolution, resolution), dtype=complex)
    for i in range(resolution):
        for j in range(resolution):
            s = complex(X[i, j], Y[i, j])
            try:
                val = zeta_complex(s)
                Z[i, j] = complex(val.real, val.imag)
            except Exception:
                Z[i, j] = complex(np.nan, np.nan)

    # Domain coloring
    magnitude = np.abs(Z)
    phase = np.angle(Z)  # [-π, π]

    # Hue from phase: map [-π, π] → [0, 1]
    hue = (phase + np.pi) / (2 * np.pi)

    # Brightness from log magnitude
    # Avoid log(0), use log1p for smoothness
    brightness = np.log1p(magnitude)
    brightness = brightness / (brightness.max() + 1e-10)
    brightness = np.clip(brightness, 0.1, 1.0)  # avoid pure black

    # Saturation constant
    saturation = np.ones_like(hue) * 0.85

    # HSV to RGB
    hsv = np.stack([hue, saturation, brightness], axis=-1)
    rgb = plt.cm.colors.hsv_to_rgb(hsv)

    # Mask poles/NaN (pole at s=1)
    mask = np.isnan(magnitude)
    rgb[mask] = [1, 1, 1]  # white for poles

    return X, Y, Z, rgb, magnitude, phase


def plot_domain_coloring():
    """Generate domain coloring plot centered on critical strip."""
    print("Generating domain coloring (critical strip: -2 ≤ Re(s) ≤ 4, -30 ≤ Im(s) ≤ 30)...")

    X, Y, Z, rgb, mag, phase = domain_coloring(x_range=(-2, 4), y_range=(-30, 30), resolution=600)

    fig, ax = plt.subplots(figsize=(14, 10))
    ax.imshow(rgb, extent=[-2, 4, -30, 30], origin="lower", aspect="auto")

    # Critical line Re(s) = 1/2
    ax.axvline(
        x=0.5,
        color="white",
        linestyle="--",
        linewidth=1.5,
        alpha=0.8,
        label="Critical line Re(s)=1/2",
    )
    # Trivial zeros at negative even integers
    for n in range(-10, 0, 2):
        ax.plot(n, 0, "wo", markersize=8, markeredgecolor="black", markeredgewidth=1.5)
    ax.plot(
        -2,
        0,
        "wo",
        markersize=8,
        markeredgecolor="black",
        markeredgewidth=1.5,
        label="Trivial zeros",
    )
    # Pole at s=1
    ax.plot(
        1, 0, "w*", markersize=15, markeredgecolor="red", markeredgewidth=2, label="Pole at s=1"
    )

    # First few non-trivial zeros (approximate)
    zeros_imag = [14.135, 21.022, 25.011, 30.425, 32.935, 37.586]
    for z in zeros_imag:
        if z <= 30:
            ax.plot(0.5, z, "wx", markersize=10, markeredgecolor="cyan", markeredgewidth=2)
            ax.plot(0.5, -z, "wx", markersize=10, markeredgecolor="cyan", markeredgewidth=2)
    ax.plot(
        0.5,
        zeros_imag[0],
        "wx",
        markersize=10,
        markeredgecolor="cyan",
        markeredgewidth=2,
        label="Non-trivial zeros (RH)",
    )

    ax.set_xlabel("Re(s)", fontsize=14)
    ax.set_ylabel("Im(s)", fontsize=14)
    ax.set_title(
        r"Domain Coloring of $\zeta(s)$: Hue = arg($\zeta$), Brightness = log|$\zeta$|", fontsize=16
    )
    ax.legend(loc="upper right", fontsize=11)

    # Colorbar legend for phase
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list(
        "phase", ["red", "yellow", "green", "cyan", "blue", "magenta", "red"], N=256
    )
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(-np.pi, np.pi))
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax, orientation="horizontal", pad=0.05, aspect=40)
    cbar.set_label("arg(ζ(s))", fontsize=12)
    cbar.set_ticks([-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi])
    cbar.set_ticklabels(["-π", "-π/2", "0", "π/2", "π"])

    plt.tight_layout()
    output_path = "/home/kpihx/Labs/Explore/lab/scripts/riemann_domain_coloring.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Saved: {output_path}")
    plt.close()
    return output_path


def plot_3d_surface():
    """Generate 3D surface plot of |ζ(s)|."""
    print("Generating 3D surface plot of |ζ(s)|...")

    # Grid around critical strip
    x = np.linspace(-2, 4, 120)
    y = np.linspace(-30, 30, 180)
    X, Y = np.meshgrid(x, y)

    Z_mag = np.zeros_like(X, dtype=float)
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            s = complex(X[i, j], Y[i, j])
            try:
                val = zeta_complex(s)
                Z_mag[i, j] = abs(val)
            except Exception:
                Z_mag[i, j] = np.nan

    # Clip extreme values for visualization (pole at s=1 blows up)
    Z_mag = np.clip(Z_mag, 0, 10)

    fig = plt.figure(figsize=(16, 12))
    ax = fig.add_subplot(111, projection="3d")

    # Plot surface with colormap
    surf = ax.plot_surface(
        X, Y, Z_mag, cmap="viridis", alpha=0.9, linewidth=0, antialiased=True, rstride=1, cstride=1
    )

    # Critical line
    y_line = np.linspace(-30, 30, 200)
    z_line = np.array([abs(zeta_complex(complex(0.5, yi))) for yi in y_line])
    z_line = np.clip(z_line, 0, 10)
    ax.plot(
        0.5 * np.ones_like(y_line),
        y_line,
        z_line,
        "r-",
        linewidth=2.5,
        label="Critical line Re(s)=1/2",
    )

    # Trivial zeros
    for n in range(-10, 0, 2):
        ax.plot([n], [0], [0], "ko", markersize=6)

    ax.set_xlabel("Re(s)", fontsize=12, labelpad=10)
    ax.set_ylabel("Im(s)", fontsize=12, labelpad=10)
    ax.set_zlabel("|ζ(s)|", fontsize=12, labelpad=10)
    ax.set_title(r"3D Surface: $|\zeta(s)|$ (clipped at 10 for visibility)", fontsize=14)
    ax.legend(fontsize=11)

    # Colorbar
    fig.colorbar(surf, ax=ax, shrink=0.5, aspect=20, label="|ζ(s)|")

    ax.view_init(elev=30, azim=45)
    plt.tight_layout()
    output_path = "/home/kpihx/Labs/Explore/lab/scripts/riemann_3d_surface.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Saved: {output_path}")
    plt.close()
    return output_path


def plot_argument_surface():
    """Generate 3D surface of arg(ζ(s))."""
    print("Generating 3D surface plot of arg(ζ(s))...")

    x = np.linspace(-2, 4, 100)
    y = np.linspace(-30, 30, 150)
    X, Y = np.meshgrid(x, y)

    Z_arg = np.zeros_like(X, dtype=float)
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            s = complex(X[i, j], Y[i, j])
            try:
                val = zeta_complex(s)
                Z_arg[i, j] = np.angle(val)
            except Exception:
                Z_arg[i, j] = np.nan

    fig = plt.figure(figsize=(16, 12))
    ax = fig.add_subplot(111, projection="3d")

    surf = ax.plot_surface(
        X, Y, Z_arg, cmap="twilight", alpha=0.9, linewidth=0, antialiased=True, rstride=1, cstride=1
    )

    ax.set_xlabel("Re(s)", fontsize=12, labelpad=10)
    ax.set_ylabel("Im(s)", fontsize=12, labelpad=10)
    ax.set_zlabel("arg(ζ(s))", fontsize=12, labelpad=10)
    ax.set_title(r"3D Surface: arg($\zeta(s)$) ∈ [-π, π]", fontsize=14)

    fig.colorbar(surf, ax=ax, shrink=0.5, aspect=20, label="arg(ζ(s))")
    ax.view_init(elev=30, azim=45)
    plt.tight_layout()
    output_path = "/home/kpihx/Labs/Explore/lab/scripts/riemann_3d_argument.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Saved: {output_path}")
    plt.close()
    return output_path


def plot_combined_panel():
    """Create a combined panel: domain coloring + |ζ| cross-section on critical line."""
    print("Generating combined panel...")

    # Domain coloring (smaller)
    X, Y, Z, rgb, mag, phase = domain_coloring(x_range=(-2, 4), y_range=(-30, 30), resolution=400)

    # Cross-section on critical line
    y_crit = np.linspace(-30, 30, 600)
    zeta_crit = [zeta_complex(complex(0.5, yi)) for yi in y_crit]
    mag_crit = np.array([abs(z) for z in zeta_crit])
    phase_crit = np.array([np.angle(complex(z.real, z.imag)) for z in zeta_crit])

    fig = plt.figure(figsize=(18, 10))

    # Left: Domain coloring
    ax1 = fig.add_subplot(121)
    ax1.imshow(rgb, extent=[-2, 4, -30, 30], origin="lower", aspect="auto")
    ax1.axvline(x=0.5, color="white", linestyle="--", linewidth=2, alpha=0.9)
    for n in range(-10, 0, 2):
        ax1.plot(n, 0, "wo", markersize=6, markeredgecolor="black")
    ax1.plot(1, 0, "w*", markersize=12, markeredgecolor="red", markeredgewidth=2)
    zeros_imag = [14.135, 21.022, 25.011]
    for z in zeros_imag:
        ax1.plot(0.5, z, "wx", markersize=8, markeredgecolor="cyan", markeredgewidth=2)
        ax1.plot(0.5, -z, "wx", markersize=8, markeredgecolor="cyan", markeredgewidth=2)
    ax1.set_xlabel("Re(s)", fontsize=13)
    ax1.set_ylabel("Im(s)", fontsize=13)
    ax1.set_title(r"(a) Domain Coloring: $\zeta(s)$", fontsize=14)

    # Right: |ζ(1/2 + it)| and arg
    ax2 = fig.add_subplot(122)
    ax2.plot(y_crit, mag_crit, "b-", linewidth=1.5, label=r"$|\zeta(1/2+it)|$")
    ax2.set_xlabel("t = Im(s)", fontsize=13)
    ax2.set_ylabel(r"$|\zeta(1/2+it)|$", color="blue", fontsize=13)
    ax2.tick_params(axis="y", labelcolor="blue")
    ax2.set_ylim(0, 5)
    ax2.grid(True, alpha=0.3)

    ax3 = ax2.twinx()
    ax3.plot(y_crit, phase_crit, "r-", linewidth=1, alpha=0.7, label=r"arg($\zeta(1/2+it)$)")
    ax3.set_ylabel(r"arg($\zeta(1/2+it)$)", color="red", fontsize=13)
    ax3.tick_params(axis="y", labelcolor="red")
    ax3.set_ylim(-np.pi, np.pi)
    ax3.set_yticks([-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi])
    ax3.set_yticklabels(["-π", "-π/2", "0", "π/2", "π"])

    # Mark zeros
    for z in zeros_imag:
        ax2.axvline(x=z, color="green", linestyle=":", alpha=0.5)
        ax2.axvline(x=-z, color="green", linestyle=":", alpha=0.5)

    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax3.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=11)

    ax2.set_title(r"(b) Critical Line Cross-Section: $\zeta(1/2+it)$", fontsize=14)

    plt.tight_layout()
    output_path = "/home/kpihx/Labs/Explore/lab/scripts/riemann_combined_panel.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"Saved: {output_path}")
    plt.close()
    return output_path


if __name__ == "__main__":
    os.makedirs("/home/kpihx/Labs/Explore/lab/scripts", exist_ok=True)

    print("=" * 60)
    print("Riemann Zeta Function ζ(s) — 4D Visualization")
    print("=" * 60)

    # Generate all plots
    paths = []
    paths.append(plot_domain_coloring())
    paths.append(plot_3d_surface())
    paths.append(plot_argument_surface())
    paths.append(plot_combined_panel())

    print("\n" + "=" * 60)
    print("All visualizations complete!")
    for p in paths:
        print(f"  → {p}")
    print("=" * 60)
