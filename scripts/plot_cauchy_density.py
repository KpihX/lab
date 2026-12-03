import matplotlib.pyplot as plt
import numpy as np

plt.style.use("dark_background")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
plt.subplots_adjust(wspace=0.25)

x = np.linspace(-10, 10, 1000)

# Densité Cauchy standard: f(x) = 1 / (pi * (1 + x^2))
cauchy_std = 1.0 / (np.pi * (1.0 + x**2))
# Densité Normale standard: f(x) = 1 / sqrt(2*pi) * exp(-x^2 / 2)
gaussian_std = (1.0 / np.sqrt(2.0 * np.pi)) * np.exp(-0.5 * x**2)

# Densités avec différents gamma
cauchy_gamma_05 = (0.5 / np.pi) / (x**2 + 0.5**2)
cauchy_gamma_2 = (2.0 / np.pi) / (x**2 + 2.0**2)

# --- Graphique 1 : Cauchy vs Gaussienne (Le piège des queues lourdes) ---
ax1.plot(
    x,
    gaussian_std,
    color="#00e5ff",
    lw=2.2,
    label=r"Gaussienne $\mathcal{N}(0, 1)$ (Queue expo $\sim e^{-x^2/2}$)",
)
ax1.plot(
    x,
    cauchy_std,
    color="#ff1744",
    lw=2.5,
    linestyle="-",
    label=r"Cauchy $\mathcal{C}(0, 1)$ (Queue polynomiale $\sim 1/x^2$)",
)
ax1.fill_between(x, cauchy_std, alpha=0.15, color="#ff1744")
ax1.set_title(
    r"Densité : Cauchy $\mathcal{C}(0,1)$ vs Normale $\mathcal{N}(0,1)$",
    fontsize=12,
    fontweight="bold",
    pad=10,
)
ax1.set_xlabel(r"$x$", fontsize=11)
ax1.set_ylabel(r"$f(x)$", fontsize=11)
ax1.set_ylim(0, 0.45)
ax1.set_xlim(-8, 8)
ax1.grid(True, alpha=0.2, linestyle=":")
ax1.legend(loc="upper right", framealpha=0.85)

# Annotation pour marquer la décroissance lente
ax1.annotate(
    r"Queues lourdes : decroissance en $\frac{1}{\pi x^2}$"
    "\n"
    r"$\to \int x^2 f(x) dx = \infty$",
    xy=(4.5, cauchy_std[np.abs(x - 4.5).argmin()]),
    xytext=(3.5, 0.22),
    arrowprops=dict(facecolor="#ffffff", shrink=0.08, width=1, headwidth=6),
    bbox=dict(boxstyle="round,pad=0.5", facecolor="#212121", edgecolor="#ff1744", alpha=0.9),
    fontsize=9.5,
)

# --- Graphique 2 : Influence du paramètre d'échelle gamma ---
ax2.plot(
    x, cauchy_gamma_05, color="#76ff03", lw=2, label=r"$\gamma = 0.5$ (Pic aigu, $\max = 0.64$)"
)
ax2.plot(x, cauchy_std, color="#ff9100", lw=2.2, label=r"$\gamma = 1.0$ (Standard, $\max = 0.32$)")
ax2.plot(x, cauchy_gamma_2, color="#e040fb", lw=2, label=r"$\gamma = 2.0$ (Étalée, $\max = 0.16$)")
ax2.set_title(
    r"Effet du paramètre d'échelle $\gamma$ sur $\mathcal{C}(0, \gamma)$",
    fontsize=12,
    fontweight="bold",
    pad=10,
)
ax2.set_xlabel(r"$x$", fontsize=11)
ax2.set_ylabel(r"$f(x)$", fontsize=11)
ax2.set_ylim(0, 0.7)
ax2.set_xlim(-8, 8)
ax2.grid(True, alpha=0.2, linestyle=":")
ax2.legend(loc="upper right", framealpha=0.85)

out_path = (
    "/home/kpihx/.gemini/antigravity/brain/d1f99007-5f09-4772-8581-0dea85e13e7f/cauchy_density.png"
)
plt.savefig(out_path, dpi=200, bbox_inches="tight")
print("Saved to", out_path)
