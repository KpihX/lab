---
jupyter:
  jupytext:
    text_representation:
      extension: .md
      format_name: markdown
      format_version: '1.3'
      jupytext_version: 1.19.3
  kernelspec:
    display_name: python_notebook
    language: python
    name: python3
---

# La procrastination est-elle optimale ?

Ce sujet est proposé par Pierre Matalon. Vous pouvez adresser vos questions ou remarques à pierre.matalon@polytechnique.edu.

> "Several studies have linked procrastination to individual performance, with the procrastinator performing more poorly overall, and to individual well-being, with the procrastinator being more miserable in the long term. For example, a survey indicated that procrastinating on taxes costs people on average $400 because of rushing and consequent errors, resulting in over $473 million in overpayments in 2002."

*The Nature of Procrastination: A Meta-Analytic and Theoretical Review of Quintessential Self-Regulatory Failure*, P. Steel, Psychological Bulletin, 2007.

L'idée de ce projet est de considérer les stratégies de répartition de la quantitié de travail dans le temps comme un problème de décision dynamique. 
A chaque instant, on choisit quelle quantité de travail fournir en essayant d'optimiser la conjonction d'effets opposés : la charge de travail restante diminue avec l'effort, mais la fatigue (et autres désagréments...) augmente.
On parle de procrastination lorsque l'essentiel du travail à faire est repoussé à la fin de l'horizon temporel admissible. 
L'objectif est de faire apparaître la procrastination comme stratégie *optimale* dans un tel problème, et ainsi montrer qu'il s'agit en fait d'un comportement rationnel qui émerge spontanément de l'optimisation d'une fonction de coût.

## Modélisation

Un devoir, correspondant à une charge de travail fixée $x_0>0$, doit être rendu à la date $T>0$. (Notez que ce n'est pas un devoir de mathématiques, sinon nous ne saurions envisager la procrastination.)
A chaque instant, l'étudiant choisit quelle quantité d'effort $u(t)$ fournir en fonction de la charge de travail restante $x(t)$ et de son état de fatigue $y(t)$.
Par simplicité, la variable $y(t)$ modélise sous une variable unique tous les effets négatifs liés à l'effort de travail (fatigue cognitive, aversion, etc.).

Nous avons donc deux variables d'état ($x$ et $y$) et une variable de contrôle ($u$).
Le travail $x$ est une fonction décroissante du temps: $x\in L^1([0,T])$ avec pour tout $t$, $x(t) \leq x_0$.
La fatigue $y\in L^1([0,T])$ démarre avec une fatigue initiale $y_0\geq 0$. 
En considérant que les capacités cérébrales sont bornées, l'effort $u\in L^\infty([0,T])$ prend ses valeurs dans l'intervalle admissible $[0,M]$, avec $M>0$.

Nous considérons que le système dynamique est gouverné par les équations différentielles suivantes :

$$
\begin{cases}
\dot{x}(t) = -u(t),                                      \\
\dot{y}(t) = \beta u(t) - \delta (1-\frac{u(t)}{M}) y(t),
\end{cases}
$$
avec les conditions initiales
$$
x(0) = x_0, \qquad y(0) = y_0.
$$

La première équation indique que le travail restant diminue proportionnellement à l'effort.
On notera donc que la tâche n'est faisable dans le temps imparti que si $x_0 \leq MT$.
Dans la seconde équation, le terme $\beta u(t)$ indique que fournir un effort augmente la fatigue, dont la quantité est convertie via un facteur constant $\beta \geq 0$.
Le second terme modélise un phénomène de récupération naturelle.
Plus l'effort est faible, plus on récupère, jusqu'à un maximum de $\delta y(t)$ en l'absence d'effort. $\delta \geq 0$ est le coefficient d'efficacité de la récupération. Notons que plus la fatigue est élevée, plus la récupération naturelle est efficace, et que la récupération est nulle lorsque l'effort est maximal.

La fonction de coût à minimiser est la suivante :

$$
J(u) = \int_0^T e^{-\rho t}\big(D(u(t)) + E(y(t))\big)\,dt + \Phi(x(T)),
$$
où
- $D(u(t))$ mesure le désagrément immédiat de l'effort.
- $E(y(t))$ mesure le coût de la fatigue.
- Le terme d'actualisation $e^{-\rho t}$, avec $\rho\geq 0$, reflète la préférence pour le présent, en faisant en sorte que les coûts immédiats comptent plus que les coûts futurs.
- $\Phi(x(T))$ pénalise le travail non terminé à la date limite.

$D$, $E$ et $\Phi$ sont des fonctions positives et croissantes.



## Travail à réaliser

### Question 1 : analyse
En introduisant les états adjoints $p_x$ et $p_y$, appliquez le principe du minimum de Pontryagin (PMP) à ce problème (cf Théorème 7.2.4) : exhibez l'EDO rétrograde vérifiée par $(p_x, p_y)$ et le Hamiltonien $H$ à minimiser.

Montrez que le contrôle optimal ne dépend ni de $E$, ni de $\Phi$, et qu'il est unique si $D$ est strictement convexe.


### Question 2 : résolution numérique

Implémentez la résolution numérique du problème étape par étape en remplissant les cellules de ce notebook.
Seules les librairies `numpy` et `scipy` sont autorisées pour les calculs.

```python
import numpy as np
from scipy.optimize import root
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
```

On pose 
$$
D(u) = \frac{\kappa}{2} u^2, \qquad E(y) = \frac{\gamma}{2} y^2, \qquad \Phi(x) = \frac{\mu}{2} x^2.
$$
où $\kappa$, $\gamma$, $\mu$ sont des paramètres constants et positifs.

Le problème est défini par les valeurs $T=3, x_0=100, y_0=0, M=70$, 
les équations d'évolution par $\beta = 0.8, \delta = 0.2$, et la fonction de coût par $\rho = 1, \kappa=1, \gamma=1, \mu=50$.

```python
T     = 3   # final time
x0    = 100 # total workload
y0    = 0   # initial fatigue
M     = 70  # maximum effort

beta  = 0.8 # fatigue factor (how much fatigue increases with effort)
delta = 0.2 # recovery factor (how much fatigue diminishes with time in the absence of effort)

rho   =  1  # actualization factor (preference for the present over the future)
kappa =  1  # weight of the control cost
gamma =  1  # weight of the fatigue cost
mu    = 50  # weight of the final workload cost
```

1) Implémentez $D$, $E$, $\Phi$, ainsi que leurs dérivées (seulement celles qui sont utiles, c'est-à-dire celles qui apparaissent dans le PMP).

```python
# --- D ---
def D(u):
    raise RuntimeError("Unimplemented")

# --- E and E' ---
def E(y):
    raise RuntimeError("Unimplemented")

def diffE(y):
    raise RuntimeError("Unimplemented")

# --- Phi and Phi' ---
def Phi(x):
    raise RuntimeError("Unimplemented")

def diffPhi(x):
    raise RuntimeError("Unimplemented")
```

2) Implémentez la fonction minimisant le Hamiltonien et renvoyant le contrôle optimal à un instant $t$. On implémentera la formule analytique étant donné le choix quadratique de $D$, en faisant attention aux bornes de $u$.

```python
def minimize_H(t, x, y, px, py):
    """ Minimization of the Hamiltonian with respect to u at time t, given (x, y, px, py). """
    raise RuntimeError("Unimplemented")
```

3) Rappelez l'EDO à 4 inconnues (en $x, y, p_x, p_y$) issue du (PMP) que l'on souhaite résoudre, avec ses conditions initiales/finales. Implémentez la partie dynamique de cette EDO (en utilisant le contrôle optimal) dans la fonction suivante :

```python
def EDO(t, z):
    x  = z[0]
    y  = z[1]
    px = z[2]
    py = z[3]

    # Implement the EDO using the optimal control
    raise RuntimeError("Unimplemented")
    dxdt = ...
    dydt = ...
    dpxdt = ...
    dpydt = ...
    return np.array([dxdt, dydt, dpxdt, dpydt])
```

4) Méthode de tir :

Les états adjoints se résolvent en condition finale. Malheureusement, on sait seulement résoudre une EDO à partir de conditions initiales (système de Cauchy).
On se ramène à ce cas-là en utilisant une "méthode de tir" pour déterminer $(p_x(0), p_y(0))$.

Voici la méthode en considérant l'équation générale 
$$
\begin{equation}
\dot{z}(t) = f(t,z)
\end{equation}
$$ 
avec condition finale 
$$
z(T) = \alpha,
$$
où $\alpha$ est donné.

Pour tout $\theta$, on note $z_\theta$ la solution du problème de Cauchy composé de l'équation $(1)$ et de la condition initiale $z(0) = \theta$.
Soit la fonction $R$ définie par $R(\theta) = z_\theta(T)-\alpha$ (c'est-à-dire le résidu sur la condition finale). On cherche donc $\theta^*$ telle que $R(\theta^*) = 0$. 
Un algorithme "de type" Newton pour la recherche de racine va être utilisé pour résoudre cette équation.
L'appellation "méthode de tir" vient du caractère itératif de ces algorithmes : 
à partir d'une première valeur arbitraire $\theta_0$ de la condition initiale, le résidu $z_{\theta_0}(T)-\alpha$ sur la condition finale est calculé, puis le "tir" est réajusté avec une nouvelle valeur $\theta_1$, et ce jusqu'à convergence de la condition finale.


La résolution de l'EDO avec conditions initiales pour les états adjoints est implémentée ci-dessous grâce à la fonction `solve_ivp` de `scipy`.

```python
n_time_steps = 100
def integrate_ODE(px0, py0):
    """ Integrate the ODE system forward in time. """
    sol = solve_ivp(EDO, [0, T], [x0, y0, px0, py0], t_eval=np.linspace(0, T, n_time_steps), rtol=1e-9, atol=1e-10)
    return sol.t, sol.y[0], sol.y[1], sol.y[2], sol.y[3]
```

Utilisez cette fonction pour implémenter le résidu de la méthode de tir (c'est-à-dire la fonction $R$) dans la fonction suivante :

```python
def shooting_residual(p0):
    """ Compute the residual for the shooting method. """
    [t, x, y, px, py] = integrate_ODE(p0[0], p0[1])

    raise RuntimeError("Unimplemented")
    res_px = ... # implement the residual for px
    res_py = ... # implement the residual for py

    return np.array([res_px, res_py])
```

Les conditions initiales $(p_x(0), p_y(0))$ sont calculées numériquement en trouvant le zéro de la fonction résidu grâce à la fonction `root` de `scipy` :

```python
theta0 = np.array([0, 0])
result = root(shooting_residual, theta0, method='broyden1', options={'disp': True, 'maxiter':1000})

px0, py0 = result.x[0], result.x[1]

if not result.success:
    raise RuntimeError("The shooting method failed: " + result.message)

print("Final residual norm: ", np.linalg.norm(shooting_residual([px0, py0])))
print("Optimal initial adjoints: px0 = ", px0, ", py0 = ", py0)
```

5) Intégration du système :

Une fois les conditions initiales des états adjoints déterminées, réintégrez le système, recalculez le contrôle optimal à chaque instant, puis calculez le coût instantané de la solution.


```python
raise RuntimeError("Unimplemented")
# Integrate the ODE to get the optimal trajectory
t, x, y, px, py = ... 

# Compute the optimal control u over time
u = ...

# Compute instantaneous cost function over time
effort_cost = ...
fatigue_cost = ...
unfinished_workload_cost = ...
total_cost = ...
```

On affiche les graphes des variables d'état, de contrôle, et des états adjoints en fonction du temps, pour la solution optimale :

```python
# Plot the results
plt.figure(figsize=(18, 6))
plt.subplot(1, 3, 1)
plt.plot(t, x, label='$x(t)$', linewidth=2)
plt.plot(t, y, label='$y(t)$', linewidth=2)
plt.plot(t, u, label='$u(t)$', linewidth=2)
plt.xlabel('t')
plt.title('Variables d\'état et contrôle')
plt.grid()
plt.legend()

plt.subplot(1, 3, 2)
plt.plot(t, px, label='$p_x(t)$', linewidth=2)
plt.plot(t, py, label='$p_y(t)$', linewidth=2)
plt.xlabel('t')
plt.title('Etats adjoints')
plt.grid()
plt.legend()

plt.subplot(1, 3, 3)
plt.plot(t, effort_cost, label='coût d\'effort', linewidth=2, color='red')
plt.plot(t, fatigue_cost, label='coût de fatigue', linewidth=2, color='orange')
plt.plot(t, total_cost, label='coût total', linewidth=2, color='blue')
plt.xlabel('t')
plt.title('Coût instantané')
plt.grid()
plt.legend()

plt.tight_layout()
plt.show()
```


Vérifiez que la procrastination apparaît comme stratégie optimale : le résultat attendu pour le contrôle optimal est une fonction strictement croissante jusqu'à atteindre sa borne $M$, conservée jusqu'à la fin.


### Question 3
Que mesurent les états adjoints dans ce problème ? Interprétez leurs courbes d'évolution dans la solution optimale.


### Question 4
Le paramètre $\rho$ simule l'aspect psychologique lié à la préférence naturelle pour le présent. 
Passez-le à 0, et constatez que la stratégie optimale est toujours de travailler au maximum à la fin, même si dans une moindre mesure. 
En déduire que $\rho$ n'est pas le seul facteur poussant à la procrastination.
Quels sont alors les paramètres sur lesquels vous pouvez jouer pour obtenir une répartition plus équilibrée de l'effort ?


### Question 5
Reprenez le paramétrage initial de la question 2 et remplacez $D$ par la fonction $D(u) = \kappa u$. N'oubliez pas de modifier également la fonction `minimize_H`. Que pouvez-vous dire sur le contrôle optimal ? Que constatez-vous concernant l'efficacité de la méthode de tir ? Expliquez.
