---
jupyter:
  jupytext:
    text_representation:
      extension: .md
      format_name: markdown
      format_version: '1.3'
      jupytext_version: 1.19.3
  kernelspec:
    display_name: optim-2a-p3
    language: python
    name: python3
---

***
***

# Projection sur le simplexe et optimisation de portefeuille
Ce sujet est proposé par Michael Goldman. Vous pouvez adresser vos questions ou remarques à michael.goldman@polytechnique.edu.

Dans ce notebook, j'ai systématiquement relié les calculs aux notions du cours d'**Optimisation et contrôle** : convexité stricte, inéquation d'Euler, projection orthogonale sur un convexe fermé, gradient projeté et pénalisation.

```python
import numpy as np
import matplotlib.pyplot as plt
import scipy.optimize
%matplotlib inline

plt.rcParams['figure.figsize'] = [9.0, 6.0]
np.set_printoptions(precision=6, suppress=True)


def verifier_gradient(f, g, x0):
    N = len(x0)
    gg = np.zeros(N)
    for i in range(N):
        eps = 1e-4
        e = np.zeros(N)
        e[i] = eps
        gg[i] = (f(x0 + e) - f(x0 - e)) / (2 * eps)
    print(
        'erreur numerique dans le calcul du gradient: %g (doit etre petit)'
        % np.linalg.norm(g(x0) - gg)
    )
```

## I. Projection sur le simplexe

On appelle simplexe l'ensemble 

$$
\Delta = \{ x\in \mathbb{R}_+^n \mid \sum_{1\leq i \leq n} x_i = 1\}.
$$

Cet ensemble intervient dans de nombreuses applications en probabilités, en géométrie ou en finance. Dans cette dernière application, la contrainte $x_i\ge 0$ indique qu'on investit des sommes positives et la contrainte $\sum_{i=1}^n x_i=1$ indique la somme totale à investir.

Dans un premier temps, on va chercher à calculer la projection d'un point 
$y\in\mathbb{R}^n$ sur $\Delta$. Pour cela, on admettra les deux résultats suivants:

- il existe $\kappa\in\mathbb{R}$ tel que $\sum_{1\leq i\leq n} \max(y_i - \kappa, 0) = 1$ ;
- la projection de $y$ sur $\Delta$ s'écrit alors $\mathrm{proj}_\Delta(y) = (\max(y_i - \kappa, 0))_{1\leq i\leq n}$.

Ainsi, pour trouver la projection d'un point $y\in\mathbb{R}^n$ sur le simplexe $\Delta$, il suffit de trouver $\kappa\in\mathbb{R}$ tel que $g(\kappa) = 0$ où l'on a posé
$$
 g(\kappa) = \left(\sum_{1\leq i\leq n} \max(y_i - \kappa, 0)\right) -1.
$$

**Q1)** Soit $y = (0.1,1.5,2.1) \in \mathbb{R}^3$. Écrire la fonction `g(kappa)` décrite ci-dessus.

```python
y = np.array([0.1, 1.5, 2.1])

_g = lambda y, kappa: np.sum(np.maximum(y - kappa, 0.0)) - 1.0

g = lambda kappa: _g(y, kappa)
```

**Q2)** On souhaite maintenant programmer un algorithme permettant de résoudre l'équation $g(\kappa) = 0$. Pourquoi ne peut on pas utiliser l'algorithme de Newton (voir la Section 3.3 du poly) ?


**Réponse.** Le cours rappelle que la méthode de Newton est une méthode d'ordre 2 fondée sur une linéarisation de la dérivée, et qu'elle demande une bonne régularité locale de la fonction considérée (en pratique une fonction $C^1$ pour la recherche de zéros, et souvent $C^2$ quand on l'applique à un problème d'optimisation).

Ici,
$$
g(\kappa) = \sum_{i=1}^n \max(y_i-\kappa,0)-1
$$
est **continue et affine par morceaux**, mais elle n'est pas dérivable aux points $\kappa = y_i$. Pour notre exemple, il y a des cassures en $0.1$, $1.5$ et $2.1$. La méthode de Newton n'est donc pas adaptée de façon robuste, tandis que la **méthode de la sécante** ne demande pas de dérivée explicite.


On va donc utiliser la méthode de la sécante pour résoudre l'équation $g(\kappa)=0$. Etant donné $\kappa_0$ et $\kappa_1$ deux valeurs supposées de la solution on itère jusqu'à ce que $|g(\kappa_n)|\le tol$ où `tol` est un seuil de tolérance donné,
$$
 \kappa_{n+1} = \kappa_n - g(\kappa_n)  \frac{\kappa_n - \kappa_{n-1}}{g(\kappa_n) - g(\kappa_{n-1})}.
$$
**Q3)** Implémenter la méthode de la sécante (pour une fonction $g$ arbitraire).

```python
def secant(g, x0, x1, tol=1e-10, max_iter=100):
    """Secant method for solving g(x) = 0."""
    x_prev = float(x0)
    x_curr = float(x1)
    g_prev = g(x_prev)
    g_curr = g(x_curr)
    history = [x_prev, x_curr]

    for k in range(1, max_iter + 1):
        if abs(g_curr) <= tol:
            return x_curr, k, np.array(history)

        denom = g_curr - g_prev
        if abs(denom) <= np.finfo(float).eps:
            raise ValueError(
                'Secant breakdown: g(x_n) = g(x_{n-1}). Choose different initial guesses.'
            )

        x_next = x_curr - g_curr * (x_curr - x_prev) / denom
        x_prev, x_curr = x_curr, x_next
        g_prev, g_curr = g_curr, g(x_curr)
        history.append(x_curr)

    raise RuntimeError('Maximum number of iterations reached in secant method.')


sol, n_iter, hist = secant(lambda x: x, -1.0, 1.0)
print(f'solution = {sol:.3e}, iterations = {n_iter}, iterates = {hist}')
```

**Q4)** Pour l'exemple de la Q1, trouver $\kappa$ tel que $g(\kappa)=0$. Pourquoi est-ce une bonne idée d'initialiser avec $\kappa_0=\max_i y_i$ et $\kappa_1=(\max_i y_i)-1$ ? Quel problème a-t-on si $\min(\kappa_0,\kappa_1)\ge \max_i y_i$ ?

```python
kappa, n_iter, hist = secant(g, np.max(y), np.max(y) - 1.0)
p_example = np.maximum(y - kappa, 0.0)

print(f'kappa = {kappa:.6f}')
print(f"nombre d'iterations = {n_iter}")
print('projection correspondante =', p_example)
print('verification : g(kappa) =', g(kappa))
```

**Réponse.** Ici on obtient
$$
\kappa = 1.3, \qquad \mathrm{proj}_\Delta(y) = (0,0.2,0.8).
$$

Le choix
$$
\kappa_0 = \max_i y_i, \qquad \kappa_1 = \max_i y_i - 1
$$
est naturel pour deux raisons :

1. $g(\kappa_0) = -1 < 0$, car tous les termes $\max(y_i-\kappa_0,0)$ sont nuls.
2. Sur l'intervalle $[\max_i y_i - 1,\max_i y_i]$, on sait qu'il existe une racine : en effet la fonction $g$ est continue et décroissante, et pour $\kappa = \max_i y_i - 1$ on a déjà au moins un terme égal à $1$ dans la somme.

En revanche, si $\min(\kappa_0,\kappa_1) \ge \max_i y_i$, alors
$$
g(\kappa_0) = g(\kappa_1) = -1,
$$
la fonction est plate sur cette zone, et le dénominateur
$$
g(\kappa_n)-g(\kappa_{n-1})
$$
peut s'annuler : la méthode de la sécante casse immédiatement.


**Q5)** En s'inspirant du code de la fonction précédente, écrire une fonction `proj_simplexe` calculant la projection d'un point $y\in\mathbb{R}^n$ sur $\Delta$. Pour vérifier le bon fonctionnement de cette fonction, calculer $p=$`proj_simplexe(y)` pour $y=$`np.random.randn(n)` puis vérifier que 

$$
 \forall i\in\{1,\dots,n\}, \langle p-y, e_i-p \rangle \geq 0,
$$

où $e_i$ est le $i$ème vecteur de la base canonique.

*(Question subsidiaire : pourquoi cette inégalité doit-elle être vraie pour $p = \mathrm{proj}_\Delta(y)$ ? Caractérise-t-elle la projection sur $\Delta$ ?)*

```python
def proj_simplexe(y, tol=1e-10):
    y = np.asarray(y, dtype=float)
    if y.ndim != 1:
        raise ValueError('proj_simplexe expects a one-dimensional vector.')

    if np.all(y >= 0.0) and abs(np.sum(y) - 1.0) <= tol:
        return y.copy()

    kappa_max = np.max(y)
    kappa_min = kappa_max - 1.0

    def g_scalar(kappa):
        return np.sum(np.maximum(y - kappa, 0.0)) - 1.0

    kappa, _, _ = secant(g_scalar, kappa_max, kappa_min, tol=tol)
    p = np.maximum(y - kappa, 0.0)
    return p


n = 8
y_test = np.random.randn(n)
p = proj_simplexe(y_test)
e = np.eye(n)
scalar_products = np.array([np.dot(p - y_test, e[i] - p) for i in range(n)])

print('y =', y_test)
print('p =', p)
print('sum(p) =', np.sum(p))
print('min(p) =', np.min(p))
print('minimum des produits scalaires =', scalar_products.min())
```

La condition
$$
\langle p-y, z-p\rangle \ge 0 \qquad \forall z\in\Delta
$$
caractérise la projection orthogonale de $y$ sur un convexe fermé $\Delta$ (rappel du cours sur la projection). En particulier, les vecteurs de base $e_i$ appartiennent au simplexe : les tester fournit donc un contrôle numérique simple et pertinent.


## II. Optimisation de portefeuille

Dans cette partie, il s'agit de résoudre un problème d'optimisation sous contraintes de la forme suivante :

$$
 \min_{x\in\Delta} f(x) \quad \text{où} \quad f(x) = \frac{1}{2}\langle x,Qx\rangle + \frac{1}{2\eta}(\langle r,x\rangle-r_0)^2,
$$

où $Q \in \mathcal{M}_{n,n}(\mathbb{R})$ est une matrice symétrique définie positive, $r\in\mathbb{R}^n$ est un vecteur et $r_0\in\mathbb{R}$ sont donnés. Dans la suite, on fixe $\eta = 10^{-2}$.

**Motivation.** Ce problème modélise un compromis risque/rendement :

- $x_i\ge 0$ signifie qu'on investit une fraction positive dans l'actif $i$ ;
- $\sum_i x_i = 1$ signifie que tout le capital est investi ;
- le terme quadratique en $Q$ mesure le risque (covariance) ;
- le terme en $(\langle r,x\rangle-r_0)^2$ pénalise l'écart à une cible de rendement.

En pratique, on considère les données suivantes.

```python
# Le code suivant permet de construire la matrice Q à partir de données réelles.
# Ne pas hésiter à la décommenter et à tester avec d'autres choix d'actifs.
# !pip install yfinance
if False:
    import yfinance as yf

    stocks = ['NFLX', 'MSFT', 'BA', 'AIR']
    closes = np.array(
        [np.array(yf.download(s, '2019-01-01', '2020-01-01').Close) for s in stocks]
    ).T
    r = (closes[-1, :] - closes[1, :]) / closes[1, :]
    Q = np.cov(closes - np.mean(closes, 0), rowvar=False)

asset_names = ['NFLX', 'MSFT', 'BA', 'AIR']
Q = np.array([
    [1199.6242199, -225.74269344, 270.42617708, -112.31853678],
    [-225.74269344, 224.42514399, -157.75776414, 46.31290714],
    [270.42617708, -157.75776414, 600.37115079, -28.1665365],
    [-112.31853678, 46.31290714, -28.1665365, 21.77422792],
])
r = np.array([0.20888442, 0.55953316, 0.00602209, 0.2042723])
r0 = 0.7 * np.max(r)
eta = 1e-2
```

**Q1)** Montrer que la fonction $f$ est strictement convexe et que
$$
\nabla f(x) = Qx + \frac{1}{\eta} (\langle r,x\rangle-r_0) r.
$$


**Réponse.** On écrit
$$
f(x)=\frac12 x^\top Qx + \frac{1}{2\eta}(r^\top x-r_0)^2.
$$

- Comme $Q$ est symétrique définie positive, la forme quadratique $x \mapsto \frac12 x^\top Qx$ est strictement convexe.
- Le second terme est convexe comme composée d'une application affine avec la fonction $t \mapsto t^2/(2\eta)$.

La Hessienne vaut
$$
\nabla^2 f(x)=Q+\frac{1}{\eta}rr^\top,
$$
somme d'une matrice définie positive et d'une matrice semi-définie positive. Elle est donc définie positive, ce qui prouve que $f$ est **strictement convexe**.

Enfin, en dérivant terme à terme,
$$
\nabla f(x)=Qx + \frac{1}{\eta}(r^\top x-r_0)r.
$$


## II.1. Méthode de gradient projeté

Le cours montre que, pour un convexe fermé $K$, un minimiseur sous contrainte peut être cherché comme point fixe de
$$
x \longmapsto P_K\bigl(x-\tau\nabla f(x)\bigr).
$$
Ici $K=\Delta$, donc l'étape clé est exactement la projection sur le simplexe codée à la partie I.

**Q2)** Écrire une fonction `f` et `gradf`, et utiliser la fonction `verifier_gradient` pour valider l'implémentation.

```python
def f_portfolio(x, target=r0):
    x = np.asarray(x, dtype=float)
    return 0.5 * x @ Q @ x + 0.5 / eta * (r @ x - target) ** 2



def grad_portfolio(x, target=r0):
    x = np.asarray(x, dtype=float)
    return Q @ x + ((r @ x - target) / eta) * r


f = f_portfolio
gradf = grad_portfolio

verifier_gradient(f, gradf, np.random.rand(len(r)))
```

**Q3)** Implémenter l'algorithme du gradient projeté pour résoudre le problème avec les données ci-dessus, c'est-à-dire

$$
\begin{cases}
x^{(0)} = 0_{\mathbb{R}^n},\\
x^{(k+1)} = \mathrm{proj\_simplexe}(x^{(k)} - \tau \nabla f(x^{(k)})).
\end{cases}
$$

Tracer sur deux figures distinctes :
- la suite des valeurs $f(x^{(k)})$ pour $1\leq k<100$ ;
- la suite $\|x^{(k)} - x^{(k-1)}\|$ pour $1\leq k<100$.

Pourquoi la convergence de cette suite vers zéro est-elle une indication du bon fonctionnement de l'algorithme ?

```python
def projected_gradient(gradf, projector, x0, tau, max_iter=500, tol=1e-12):
    x = projector(x0)  # more faithful to the course: start in the feasible set
    x_hist = [x.copy()]
    f_hist = [f(x)]
    step_hist = []

    for _ in range(max_iter):
        x_new = projector(x - tau * gradf(x))
        step = np.linalg.norm(x_new - x)
        step_hist.append(step)
        x = x_new
        x_hist.append(x.copy())
        f_hist.append(f(x))
        if step <= tol:
            break

    return x, np.array(x_hist), np.array(f_hist), np.array(step_hist)


H = Q + np.outer(r, r) / eta
L = np.linalg.eigvalsh(H).max()
tau = 7e-4  # close to 1/L, and empirically monotone here

x_pg, x_hist, f_hist, step_hist = projected_gradient(
    gradf, proj_simplexe, np.zeros_like(r), tau=tau
)

print('tau =', tau)
print('solution gradient projete =', x_pg)
print('somme des poids =', x_pg.sum())
print('poids minimal =', x_pg.min())
print('rendement obtenu =', r @ x_pg)
print('risque =', x_pg @ Q @ x_pg)
print('cout =', f(x_pg))

res = scipy.optimize.minimize(
    f,
    np.ones(len(r)) / len(r),
    jac=gradf,
    bounds=[(0.0, None)] * len(r),
    constraints=[{
        'type': 'eq',
        'fun': lambda x: np.sum(x) - 1.0,
        'jac': lambda x: np.ones_like(x),
    }],
    method='SLSQP',
)
print('\nverification SLSQP =', res.x)
print('ecart entre les deux solutions =', np.linalg.norm(x_pg - res.x))

plt.figure()
plt.plot(f_hist[:100], linewidth=2)
plt.xlabel('iteration k')
plt.ylabel(r'$f(x^{(k)})$')
plt.title('Gradient projete : decroissance du cout')
plt.grid(True)

plt.figure()
plt.semilogy(step_hist[:100], linewidth=2)
plt.xlabel('iteration k')
plt.ylabel(r'$\|x^{(k+1)}-x^{(k)}\|$')
plt.title('Gradient projete : taille des increments')
plt.grid(True)
```

La quantité $\|x^{(k+1)}-x^{(k)}\|$ mesure l'écart entre deux itérations successives. Si elle tend vers $0$, cela indique que la suite devient presque stationnaire, donc qu'on s'approche d'un **point fixe** de l'application
$$
x \mapsto \mathrm{proj}_\Delta(x-\tau\nabla f(x)).
$$
Or le cours relie précisément ces points fixes aux solutions du problème contraint via l'inéquation d'Euler et la caractérisation de la projection orthogonale.


## II.2. Méthode de pénalisation

**Q1** Montrer que le simplexe $\Delta = \{ x\in\mathbb{R}_+^n\mid \sum_i x_i = 1\}$ peut être mis sous la forme

$$
 \Delta = \{ x\in\mathbb{R}^n \mid \forall 1\leq i\leq \ell, c_i(x) \leq 0 \}
$$

avec $\ell = n+2$ et 

$$
 c_i(x) = \begin{cases} -x_i & \text{si } 1\leq i\leq n, \\
 x_1+\dots+x_n - 1 & \text{si } i=n+1,\\
 -(x_1+\dots+x_n - 1) & \text{si } i=n+2.
 \end{cases}
$$

Dans la méthode de pénalisation, le problème d'optimisation sous contraintes 

$$
 P =  \min_{x\in\Delta} f(x)
$$

est approché par le problème d'optimisation sans contraintes suivant :

$$
 P_\varepsilon = \min_{x\in\mathbb{R}^n} f_\varepsilon(x)
 \quad \text{où} \quad
 f_\varepsilon(x) = f(x) + \frac{1}{\varepsilon}\sum_{1\leq i\leq \ell} \max(c_i(x),0)^2.
$$

**Q2** Montrer que 

$$
 f_\varepsilon(x) = f(x) + \frac{1}{\varepsilon}\left(\sum_{1\leq i\leq n} \max(-x_i,0)^2\right) + \frac{1}{\varepsilon}(x_1+\dots+x_n - 1)^2
$$

et

$$
(\nabla f_\varepsilon(x))_i = (\nabla f(x))_i - \frac{2}{\varepsilon} \max(-x_i,0) + \frac{2}{\varepsilon} (x_1+\dots+x_n - 1).
$$


**Réponse.** On note
$$
s(x)=x_1+\dots+x_n-1.
$$
Comme
$$
c_i(x)=-x_i \quad (1\le i\le n), \qquad c_{n+1}(x)=s(x), \qquad c_{n+2}(x)=-s(x),
$$
on obtient
$$
f_\varepsilon(x)=f(x)+\frac{1}{\varepsilon}\sum_{i=1}^n \max(-x_i,0)^2+\frac{1}{\varepsilon}\max(s(x),0)^2+\frac{1}{\varepsilon}\max(-s(x),0)^2.
$$
Or, pour tout réel $t$,
$$
\max(t,0)^2+\max(-t,0)^2=t^2.
$$
En appliquant cette identité à $t=s(x)$, on en déduit
$$
f_\varepsilon(x)=f(x)+\frac{1}{\varepsilon}\left(\sum_{1\le i\le n}\max(-x_i,0)^2\right)+\frac{1}{\varepsilon}(x_1+\dots+x_n-1)^2.
$$

Pour le gradient, on dérive terme à terme. Pour $1\le i\le n$ on a
$$
\frac{\partial}{\partial x_i}\max(-x_i,0)^2 = -2\max(-x_i,0),
$$
et
$$
\frac{\partial}{\partial x_i}(x_1+\dots+x_n-1)^2 = 2(x_1+\dots+x_n-1).
$$
Ainsi, pour toute composante $i$,
$$
(\nabla f_\varepsilon(x))_i = (\nabla f(x))_i - \frac{2}{\varepsilon}\max(-x_i,0) + \frac{2}{\varepsilon}(x_1+\dots+x_n-1).
$$
C’est bien la formule demandée.

```python
eps = 1e-2


def feps(x, eps=eps):
    term1 = np.sum(np.maximum(-x, 0.0) ** 2)
    term2 = (np.sum(x) - 1.0) ** 2
    return f(x) + (term1 + term2) / eps

def gradfeps(x, eps=eps):
    return gradf(x) + (2.0 / eps) * ( - np.maximum(-x, 0.0) + (np.sum(x) - 1.0))


verifier_gradient(feps, gradfeps, 10 * (np.random.rand(len(r)) - 0.5))
```

**Q3** En utilisant la fonction `gradient_armijo` ci-dessous, vérifier le fonctionnement de cette approche pour des valeurs de `eps` modérées ($\varepsilon = 10^{-2}$ ou $10^{-3}$). Commenter les résultats (respect des contraintes, vitesse de convergence).

```python
def gradient_armijo(f, gradf, x0, err=1e-5, maxiter=20000):
    x = x0.copy().astype(float)
    fiter = []
    giter = []
    k = 0
    while True:
        k = k + 1
        if k > maxiter:
            raise RuntimeError('maximum number of iterations reached in gradient_armijo')

        d = -gradf(x)
        fiter.append(f(x))
        giter.append(np.linalg.norm(d))
        if np.linalg.norm(d) <= err:
            break

        t = 1.0
        m = -np.dot(d, d)
        while f(x + t * d) > f(x) + 0.3 * t * m:
            t = 0.5 * t

        x = x + t * d
    return x, np.array(fiter), np.array(giter)


penalty_results = {}
for eps_val in [1e-2, 1e-3]:
    x_eps, fiter_eps, giter_eps = gradient_armijo(
        lambda x: feps(x, eps=eps_val),
        lambda x: gradfeps(x, eps=eps_val),
        np.zeros_like(r),
    )
    penalty_results[eps_val] = (x_eps, fiter_eps, giter_eps)
    x_sum = x_eps.sum()

    print(f'eps = {eps_val:.0e}')
    print('  solution =', x_eps)
    print('  somme des poids =', x_sum)
    print('  violation de la contrainte de masse =', abs(x_sum - 1.0))
    print('  min(x) =', x_eps.min())
    print('  violation de la positivité (max(-x,0)) =', np.max(np.maximum(-x_eps, 0.0)))
    print('  cout penalise =', feps(x_eps, eps=eps_val))
    print('  cout original =', f(x_eps))
    print('  iterations =', len(fiter_eps))
    print()

# Figure 1 : f_eps et f_eps - f_eps[-1] en log
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

for eps_val, (_, fiter_eps, _) in penalty_results.items():
    axes[0].plot(fiter_eps, label=f'eps={eps_val:.0e}', linewidth=2)

    diff = fiter_eps - fiter_eps[-1]
    axes[1].plot(np.log10(diff), label=f'eps={eps_val:.0e}', linewidth=2)

axes[0].set_xlabel('iteration k')
axes[0].set_ylabel(r'$f_\varepsilon(x^k)$')
axes[0].set_title('Penalisation : evolution du cout penalise')
axes[0].legend()
axes[0].grid(True)

axes[1].set_xlabel('iteration k')
axes[1].set_ylabel(r'$\log_{10}(f_\varepsilon(x^k)-f_\varepsilon^\star)$')
axes[1].set_title('Penalisation : ecart au cout final en log')
axes[1].legend()
axes[1].grid(True)

plt.tight_layout()


# Figure 2 : norme du gradient et log de la norme du gradient
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

for eps_val, (_, _, giter_eps) in penalty_results.items():
    axes[0].plot(giter_eps, label=f'eps={eps_val:.0e}', linewidth=2)

    axes[1].plot(np.log10(giter_eps), label=f'eps={eps_val:.0e}', linewidth=2)

axes[0].set_xlabel('iteration k')
axes[0].set_ylabel('gradient norm')
axes[0].set_title('Penalisation : convergence du gradient')
axes[0].legend()
axes[0].grid(True)

axes[1].set_xlabel('iteration k')
axes[1].set_ylabel(r'$\log_{10}(\|\nabla f_\varepsilon(x^k)\|)$')
axes[1].set_title('Penalisation : gradient en log')
axes[1].legend()
axes[1].grid(True)

plt.tight_layout()
```

**Commentaire.** On observe bien le comportement attendu :

- lorsque $\varepsilon$ diminue, la méthode converge ici en moins d’itérations vers la tolérance fixée ;
- cela se voit nettement sur les tracés en échelle logarithmique, où la norme du gradient décroît plus vite pour $\varepsilon=10^{-3}$ que pour $\varepsilon=10^{-2}$ ;
- en revanche, le problème pénalisé reste plus raide et donc plus sensible numériquement, de sorte que la vitesse de convergence doit être interprétée avec prudence.

Autrement dit, une pénalisation plus forte améliore ici la vitesse de convergence en nombre d’itérations, mais au prix d’un problème plus délicat numériquement quand $\varepsilon$ est trop petit.


**Q4.** En utilisant la méthode de votre choix, étudier comment le choix de $r_0$ influence la stratégie d'investissement. On pourra en particulier s'intéresser au rendement $\langle r,x\rangle$ et au risque $\langle x,Qx\rangle$.

```python
def solve_portfolio_projected(target, tau=7e-4, max_iter=2000, tol=1e-12):
    local_f = lambda x: f_portfolio(x, target=target)
    local_grad = lambda x: grad_portfolio(x, target=target)

    x = proj_simplexe(np.zeros_like(r))
    for _ in range(max_iter):
        x_new = proj_simplexe(x - tau * local_grad(x))
        if np.linalg.norm(x_new - x) <= tol:
            x = x_new
            break
        x = x_new
    return x, local_f(x)


r0_values = np.linspace(0.0, np.max(r), 10)
weights = []
achieved_returns = []
risks = []
objectives = []

for target in r0_values:
    x_star, f_star = solve_portfolio_projected(target)
    weights.append(x_star)
    achieved_returns.append(r @ x_star)
    risks.append(x_star @ Q @ x_star)
    objectives.append(f_star)

weights = np.array(weights)
achieved_returns = np.array(achieved_returns)
risks = np.array(risks)
objectives = np.array(objectives)

plt.figure()
for j, name in enumerate(asset_names):
    plt.plot(r0_values, weights[:, j], marker='o', label=name)
plt.xlabel(r'cible $r_0$')
plt.ylabel('poids optimal')
plt.title('Evolution des poids du portefeuille optimal')
plt.legend()
plt.grid(True)

plt.figure()
plt.plot(r0_values, achieved_returns, marker='o', label='rendement obtenu', linewidth=2)
plt.plot(r0_values, r0_values, '--', label='cible $r_0$', linewidth=2)
plt.xlabel(r'cible $r_0$')
plt.ylabel('rendement')
plt.title('Rendement cible vs rendement realise')
plt.legend()
plt.grid(True)

plt.figure()
plt.plot(r0_values, risks, marker='o', linewidth=2)
plt.xlabel(r'cible $r_0$')
plt.ylabel('risque x^T Q x')
plt.title('Evolution du risque avec la cible de rendement')
plt.grid(True)

for target, x_star, ret, risk in zip(r0_values, weights, achieved_returns, risks):
    print(
        f"r0 = {target:.3f} | x* = {np.round(x_star, 4)} | "
        f"rendement = {ret:.4f} | risque = {risk:.4f}"
    )
```

**Analyse.** Dans ces données, le portefeuille optimal reste dominé par le quatrième actif, avec une petite exposition au premier et au troisième. Quand on augmente $r_0$,

- le rendement réalisé augmente, mais beaucoup moins vite que la cible demandée sur une large plage ;
- le risque augmente progressivement ;
- pour des cibles très ambitieuses, le portefeuille se déforme davantage pour aller chercher les actifs à plus fort rendement, notamment le deuxième.

On retrouve donc le compromis classique du cours : **plus on vise un rendement élevé, plus on paie en risque et en concentration du portefeuille**.
