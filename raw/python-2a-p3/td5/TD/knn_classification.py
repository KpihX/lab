from sklearn.neighbors import KDTree
import numpy as np

from TD.classification import Classification
from TD.dataset import Dataset


class KnnClassification(Classification):
    """A k-NN classifier.

    Attributes:
        k: int          -- the number of nearest neighbors to use for classification
        kd_tree: KDTree -- the kd-tree used for computing shortest distances quickly
    """

    def __init__(self, k: int, dataset: Dataset, col_class: int):
        super().__init__(dataset, col_class)
        self.k = k
        x = np.delete(dataset.instances, col_class, axis=1)
        self.kd_tree = KDTree(x)

    def estimate(self, x: np.ndarray, threshold: float = 0.5, weighted=True) -> int:
        """Classify data point x for the given threshold."""
        x2d = x.reshape(1, -1)
        dists, inds = self.kd_tree.query(x2d, self.k)
        
        y_train = self.dataset.instances[:, self.col_class]
        neigh_labels = y_train[inds[0]]

        if weighted:
            w = 1.0 + dists[0]
            prob = np.average(neigh_labels, weights=1/w)
        else:
            prob = np.mean(neigh_labels)

        return int(prob >= threshold)
