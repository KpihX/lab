import matplotlib.pyplot as plt
import numpy as np

plt.style.use("dark_background")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
plt.subplots_adjust(wspace=0.25)

np.random.seed(42)
T = 1000
# Simulation d'un vrai AR(2) : X_t = 0.6 X_{t-1} - 0.25 X_{t-2} + eps_t
# Vrai ordre : p = 2
eps = np.random.normal(0, 1, T + 100)
X = np.zeros(T + 100)
for t in range(2, T + 100):
    X[t] = 0.6 * X[t - 1] - 0.25 * X[t - 2] + eps[t]
X = X[100:]  # jette le burn-in
X = X - np.mean(X)

max_lags = 15
lags = np.arange(max_lags + 1)

# 1. Calcul empirique de l'ACF
gamma0 = np.mean(X**2)
acf = np.zeros(max_lags + 1)
for h in range(max_lags + 1):
    if h == 0:
        acf[h] = 1.0
    else:
        acf[h] = np.mean(X[h:] * X[:-h]) / gamma0

# 2. Calcul empirique de la PACF via algorithme de Durbin-Levinson
pacf = np.zeros(max_lags + 1)
pacf[0] = 1.0
phi = np.zeros((max_lags + 1, max_lags + 1))
v = np.zeros(max_lags + 1)

v[0] = gamma0
pacf[1] = acf[1]
phi[1, 1] = acf[1]
v[1] = v[0] * (1.0 - phi[1, 1] ** 2)

for k in range(2, max_lags + 1):
    phi_kk = (acf[k] - np.sum(phi[k - 1, 1:k] * acf[k - 1 : 0 : -1])) / (v[k - 1] / gamma0)
    phi[k, k] = phi_kk
    pacf[k] = phi_kk
    for j in range(1, k):
        phi[k, j] = phi[k - 1, j] - phi_kk * phi[k - 1, k - j]
    v[k] = v[k - 1] * (1.0 - phi_kk**2)

# Seuil de significativité 95% = +- 1.96 / sqrt(T)
ci = 1.96 / np.sqrt(T)

# --- Graphique 1 : ACF ---
ax1.stem(lags, acf, linefmt="#00e5ff", markerfmt="o", basefmt="gray")
ax1.axhline(0, color="gray", linestyle="-", lw=0.8)
ax1.axhline(
    ci,
    color="#ff1744",
    linestyle="--",
    lw=1.2,
    label=r"Bande de confiance 95% ($\pm 1.96/\sqrt{T}$)",
)
ax1.axhline(-ci, color="#ff1744", linestyle="--", lw=1.2)
ax1.fill_between(lags, -ci, ci, alpha=0.15, color="#ff1744")
ax1.set_title(
    r"ACF : Décroissance progressive (Queue sinusoïdale amortie)",
    fontsize=11.5,
    fontweight="bold",
    pad=10,
)
ax1.set_xlabel("Décalage (Lag $h$)", fontsize=11)
ax1.set_ylabel(r"$\hat{\rho}(h)$", fontsize=11)
ax1.set_ylim(-0.4, 1.1)
ax1.grid(True, alpha=0.2, linestyle=":")
ax1.legend(loc="upper right", framealpha=0.85)

# --- Graphique 2 : PACF avec la cassure nette (CUTOFF) ---
markerline, stemlines, baseline = ax2.stem(
    lags[1:], pacf[1:], linefmt="#76ff03", markerfmt="o", basefmt="gray"
)
ax2.axhline(0, color="gray", linestyle="-", lw=0.8)
ax2.axhline(
    ci,
    color="#ff1744",
    linestyle="--",
    lw=1.2,
    label=r"Zone neutre non significative ($\pm 1.96/\sqrt{T}$)",
)
ax2.axhline(-ci, color="#ff1744", linestyle="--", lw=1.2)
ax2.fill_between(lags[1:], -ci, ci, alpha=0.15, color="#ff1744")
ax2.set_title(
    r"PACF : Cassure nette (Sharp Cutoff) après $p = 2$", fontsize=11.5, fontweight="bold", pad=10
)
ax2.set_xlabel("Décalage (Lag $h$)", fontsize=11)
ax2.set_ylabel(r"$\hat{\alpha}(h)$", fontsize=11)
ax2.set_ylim(-0.4, 0.8)
ax2.grid(True, alpha=0.2, linestyle=":")
ax2.legend(loc="upper right", framealpha=0.85)

# Annotations explicatives directes
ax2.annotate(
    r"$\mathbf{h=1}$ et $\mathbf{h=2}$ significatifs" + "\n" + r"(sortent de la bande bleue/rouge)",
    xy=(2, pacf[2]),
    xytext=(3.5, 0.45),
    arrowprops=dict(facecolor="#ffffff", shrink=0.08, width=1, headwidth=6),
    bbox=dict(boxstyle="round,pad=0.5", facecolor="#212121", edgecolor="#76ff03", alpha=0.9),
    fontsize=9.5,
)

ax2.annotate(
    r"$\mathbf{Cutoff}$ : pour $h \geq 3$,"
    "\n"
    r"tous les batons tombent dans la zone neutre"
    "\n"
    r"$\to \mathbf{p=2}$ choisi !",
    xy=(3, pacf[3]),
    xytext=(5.5, -0.28),
    arrowprops=dict(facecolor="#ffffff", shrink=0.08, width=1, headwidth=6),
    bbox=dict(boxstyle="round,pad=0.5", facecolor="#212121", edgecolor="#ff1744", alpha=0.9),
    fontsize=9.5,
)

out_path = (
    "/home/kpihx/.gemini/antigravity/brain/d1f99007-5f09-4772-8581-0dea85e13e7f/pacf_cutoff.png"
)
plt.savefig(out_path, dpi=200, bbox_inches="tight")
print("Saved to", out_path)
