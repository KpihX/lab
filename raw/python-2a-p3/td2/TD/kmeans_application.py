import numpy as np


def my_parametrization(d: int, nb_samples: int) -> (int, np.ndarray, np.ndarray):
    """Set empirically determined initial parameters for $k$-means."""
    nb_clusters = 4
    my_labels = np.zeros(nb_samples, dtype=int)
    my_center_coords = [np.zeros(d) for _ in range(nb_clusters)]

    my_center_coords = np.random.randn(nb_clusters, d)

    return (nb_clusters, my_labels, my_center_coords)
