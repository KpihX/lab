import matplotlib.pyplot as plt
import numpy as np

# Configuration de style
plt.style.use("dark_background")
fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
plt.subplots_adjust(hspace=0.35)

n = 400
t = np.arange(n)
np.random.seed(42)

# 1. Non-respect de l'Espérance constante: Tendance linéaire + bruit stationnaire
# E[X_t] = 0.05 * t (dépend de t)
e1 = np.random.normal(0, 1, n)
x1 = 0.05 * t + e1
axes[0].plot(t, x1, color="#00e5ff", lw=1.5, label=r"$X_t = 0.05 \cdot t + \epsilon_t$")
axes[0].plot(
    t,
    0.05 * t,
    color="#ff1744",
    linestyle="--",
    lw=2,
    label=r"$\mathbb{E}[X_t] = 0.05 \cdot t$ (Non constante !)",
)
axes[0].set_title(
    r"Cas 1 : Espérance non constante $\mathbb{E}[X_t] \neq cste$ (Variance finie, structure covariance instable)",
    fontsize=13,
    fontweight="bold",
    pad=10,
)
axes[0].grid(True, alpha=0.2, linestyle=":")
axes[0].legend(loc="upper left", framealpha=0.8)
axes[0].set_ylabel(r"$X_t$", fontsize=11)

# 2. Non-respect de la Variance finie: Bruit lourd (Cauchy / t-Student df=1 ou variance qui explose)
# Pour une illustration claire de variance non bornée / infinie: distribution de Cauchy
x2 = np.random.standard_cauchy(n)
# clipping pour visualisation lisible si pic extrême
x2_clipped = np.clip(x2, -25, 25)
axes[1].plot(
    t,
    x2_clipped,
    color="#ff9100",
    lw=1.2,
    label=r"$X_t \sim \mathrm{Cauchy}(0, 1)$ (Moments indefinis, $\mathbb{E}[X_t^2] = \infty$)",
)
axes[1].axhline(0, color="gray", linestyle=":", alpha=0.6)
axes[1].set_title(
    r"Cas 2 : Variance infinie $\mathbb{E}[X_t^2] = \infty$ (Distribution a queues lourdes / Cauchy)",
    fontsize=13,
    fontweight="bold",
    pad=10,
)
axes[1].grid(True, alpha=0.2, linestyle=":")
axes[1].legend(loc="upper left", framealpha=0.8)
axes[1].set_ylabel(r"$X_t$", fontsize=11)

# 3. Respect de E[X_t] = 0 et Var(X_t) = 1, MAIS non-respect de l'autocovariance stationnaire:
# Exemple canonique :
# Pour t pair : bruit blanc indépendant e_t ~ N(0, 1)  (corrélation avec t+1 nulle)
# Pour t impair : X_t = X_{t-1} (corrélation avec t-1 = 1)
# Vérifions : E[X_t] = 0 pour tout t.
# Var(X_t) = Var(e_{t}) = 1 pour tout t (car pour t impair, Var(X_t) = Var(X_{t-1}) = 1).
# Cov(X_0, X_1) = Cov(e_0, e_0) = 1 (décalage h=1, instant s=0)
# Cov(X_1, X_2) = Cov(e_0, e_2) = 0 (décalage h=1, instant s=1)
# Donc gamma(0, 1) = 1 != gamma(1, 2) = 0 -> Dépend du temps s, pas seulement de h !
x3 = np.zeros(n)
eps = np.random.normal(0, 1, n)
for i in range(n):
    if i % 2 == 0:
        x3[i] = eps[i]
    else:
        x3[i] = x3[i - 1]  # répète la valeur précédente

axes[2].plot(
    t[:100],
    x3[:100],
    color="#76ff03",
    lw=1.5,
    marker="o",
    markersize=4,
    label=r"$X_{2k} = \epsilon_{2k}, \, X_{2k+1} = X_{2k}$",
)
axes[2].set_title(
    r"Cas 3 : $\mathbb{E}[X_t]=0$ et $\mathrm{Var}(X_t)=1$ partout, mais $\mathrm{Cov}(X_s, X_{s+h})$ dépend de $s$",
    fontsize=13,
    fontweight="bold",
    pad=10,
)
axes[2].grid(True, alpha=0.2, linestyle=":")
axes[2].legend(loc="upper left", framealpha=0.8)
axes[2].set_xlabel("Temps $t$", fontsize=11)
axes[2].set_ylabel(r"$X_t$", fontsize=11)

# Annotation explicative sur le subplot 3
axes[2].annotate(
    r"Décalage $h=1$ :"
    "\n"
    r"$\mathrm{Cov}(X_{2k}, X_{2k+1}) = 1$"
    "\n"
    r"$\mathrm{Cov}(X_{2k+1}, X_{2k+2}) = 0$",
    xy=(15, x3[15]),
    xytext=(25, 2.2),
    arrowprops=dict(facecolor="#ffffff", shrink=0.08, width=1, headwidth=6),
    bbox=dict(boxstyle="round,pad=0.5", facecolor="#212121", edgecolor="#76ff03", alpha=0.9),
    fontsize=10,
)

out_path = "/home/kpihx/.gemini/antigravity/brain/d1f99007-5f09-4772-8581-0dea85e13e7f/stationarity_violations.png"
plt.savefig(out_path, dpi=200, bbox_inches="tight")
print("Saved to", out_path)
