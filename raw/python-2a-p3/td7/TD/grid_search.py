"""
Exercise 7 - Grid-search cross-validation for SVM hyperparameters.

Given a training dataset, an RBF kernel, and a grid of candidate values for
(C, gamma), find the hyperparameter pair that maximizes the mean k-fold
cross-validation accuracy.  Return the best pair together with the
corresponding mean accuracy.

You may NOT use scikit-learn.  You must implement:
  * stratified-like k-fold splitting from scratch,
  * the outer grid search over (C, gamma),
  * the inner CV loop that fits your SVM on the k-1 training folds and
    scores it on the held-out fold,
  * mean-of-folds aggregation and arg-max selection.

The reference solution on ramen-train.csv with k=3 folds,
Cs=[0.1, 1.0, 10.0], gammas=[0.1, 1.0, 10.0] achieves mean CV accuracy
>= 0.60 on at least one grid cell.  The grader tests that your
implementation reaches this threshold and that the selected pair is
actually the arg-max of the grid you searched.
"""

from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple

import numpy as np

from TD.dataset import Dataset
from TD.kernel import Kernel, KernelType
from TD.svm import SVM


class GridSearchCV:
    """Grid-search cross-validation for (C, gamma) on an RBF-kernel SVM."""

    def __init__(
        self,
        dataset: Dataset,
        col_class: int,
        Cs: Sequence[float],
        gammas: Sequence[float],
        n_folds: int = 3,
        seed: int = 0,
    ) -> None:
        """
        Parameters
        ----------
        dataset    : the full training Dataset.
        col_class  : index of the class column in the dataset.
        Cs         : grid of C values to search over.
        gammas     : grid of gamma values to search over (RBF kernel).
        n_folds    : number of CV folds (default 3).
        seed       : RNG seed for the shuffle before folding.
        """
        self.dataset = dataset
        self.col_class = col_class
        self.Cs = list(Cs)
        self.gammas = list(gammas)
        self.n_folds = int(n_folds)
        self.seed = int(seed)

        # Filled in by .search()
        self.best_C: float | None = None
        self.best_gamma: float | None = None
        self.best_score: float | None = None
        # Full grid of mean CV accuracies, shape (len(Cs), len(gammas)).
        self.scores_: np.ndarray | None = None

    # -----------------------------------------------------------------
    # Helpers: you are free to add more if needed.
    # -----------------------------------------------------------------
    def _make_folds(self, n_samples: int) -> List[np.ndarray]:
        """
        Return a list of `n_folds` numpy arrays of row indices that
        partition range(n_samples) (approximately equally).  The partition
        is obtained by shuffling the indices with `self.seed` and then
        splitting with np.array_split.
        """
        
        rng = np.random.default_rng(self.seed)
        indices = np.arange(n_samples)
        rng.shuffle(indices)

        return np.array_split(indices, self.n_folds)

    def _subset_dataset(self, rows: np.ndarray) -> Dataset:
        """
        Build a *new* Dataset restricted to the given row indices.

        Since Dataset is loaded from a file, we create a temporary
        in-memory Dataset by copying and overwriting `data`, `n_samples`,
        and `n_features`.  This avoids touching the file system.
        """
        
        new_ds = Dataset.__new__(Dataset)
        new_ds.data = self.dataset.data[rows]
        new_ds.n_samples, new_ds.n_features = new_ds.data.shape
        return new_ds

    def _score_on_fold(self, train_rows: np.ndarray, test_rows: np.ndarray,
                       C: float, gamma: float) -> float:
        """
        Train an SVM with RBF kernel on `train_rows`, score it on
        `test_rows`, and return the accuracy (#correct / #total).
        """
        
        train_data = self._subset_dataset(train_rows)
        test_data = self._subset_dataset(test_rows)

        kernel = Kernel(KernelType.RBF, gamma=gamma)
        svm = SVM(train_data, self.col_class, kernel)
        svm.train(C)
        cm = svm.test(test_data)

        tp = cm.get_tp()
        tn = cm.get_tn()
        fp = cm.get_fp()
        fn = cm.get_fn()
        
        return (tp + tn) / (tp + tn + fp + fn)
    # -----------------------------------------------------------------
    # Main entry point.
    # -----------------------------------------------------------------
    def search(self) -> Tuple[float, float, float]:
        """
        Run the full grid search with k-fold CV and return
        (best_C, best_gamma, best_mean_cv_accuracy).

        Also populates:
          self.best_C, self.best_gamma, self.best_score
          self.scores_  (a (len(Cs), len(gammas)) array of mean CV accuracies)
        """
        
        n_samples = self.dataset.get_nbr_samples()
        folds = self._make_folds(n_samples)

        self.scores_ = np.zeros((len(self.Cs), len(self.gammas)))

        for i, C in enumerate(self.Cs):
            for j, gamma in enumerate(self.gammas):
                accs = []

                for k in range(self.n_folds):
                    test_rows = folds[k]
                    train_folds = [folds[f] for f in range(self.n_folds) if f != k]
                    train_rows = np.concatenate(train_folds)

                    acc = self._score_on_fold(train_rows, test_rows, C, gamma)
                    accs.append(acc)

                self.scores_[i, j] = np.mean(accs) 

        i_max, j_max = np.unravel_index(np.argmax(self.scores_), self.scores_.shape)
        
        best_C = self.Cs[i_max]
        best_gamma = self.gammas[j_max]
        best_score = self.scores_[i_max, j_max]

        return best_C, best_gamma, best_score
