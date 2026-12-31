import numpy as np
from typing import Optional, Tuple
from TD.regression import Regression
from TD.dataset import Dataset


class LinearRegression(Regression):
    """
    Linear Regression class using the least squares method.
    """

    def __init__(self, dataset: Dataset, col_regr: int, fit_intercept: bool = True) -> None:
        """
        Initialize the LinearRegression instance.

        Parameters:
            dataset (Dataset): The dataset containing the samples.
            col_regr (int): The index of the target (regression) column.
            fit_intercept (bool): Whether to include an intercept term.
        """
        super().__init__(dataset, col_regr)
        self.m_beta: Optional[np.ndarray] = None  # Regression coefficients
        self.fit_intercept: bool = fit_intercept  # Flag for intercept term
        # Compute the coefficients using the implemented methods.
        self.set_coefficients()

    def construct_matrix(self) -> np.ndarray:
        """
        Construct the design matrix (feature matrix) from the dataset.

        Returns:
            np.ndarray: The design matrix X.
        """
        d = self.m_dataset.get_dim()
        n = self.m_dataset.get_nbr_samples()
        assert d >= 2
        
        x = np.delete(self.m_dataset.data, self.m_col_regr, axis=1)
        if self.fit_intercept:
            return np.hstack((np.ones((n, 1)), x))

        return x

    def construct_y(self) -> np.ndarray:
        """
        Construct the target vector from the dataset.

        Returns:
            np.ndarray: The target vector y.
        """
        assert self.m_dataset.get_dim() >= 2

        return self.m_dataset.data[:, self.m_col_regr]

    def set_coefficients(self) -> None:
        """
        Compute and set the regression coefficients using the least squares solution.
        """

        X = self.construct_matrix()
        y = self.construct_y()
        beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        self.m_beta = beta

    def get_coefficients(self) -> Optional[np.ndarray]:
        """
        Get a copy of the computed regression coefficients.

        Returns:
            Optional[np.ndarray]: The regression coefficients if computed, else None.
        """
        return self.m_beta.copy() if self.m_beta is not None else None

    def show_coefficients(self) -> None:
        """
        Print the regression coefficients.
        """
        if self.m_beta is None:
            print("Coefficients not computed.")
            return

        expected_size = (self.m_dataset.get_dim() if self.fit_intercept
                         else self.m_dataset.get_dim() - 1)
        if self.m_beta.size != expected_size:
            print(f"Warning: Coefficients size mismatch. "
                  f"Expected {expected_size}, got {self.m_beta.size}")

        print("beta = (" + " ".join(map(str, self.m_beta)) + ")")

    def print_raw_coefficients(self) -> None:
        """
        Print the regression coefficients in raw format.
        """
        if self.m_beta is None:
            print("{}")
            return
        print("{ " + ", ".join(map(str, self.m_beta)) + " }")

    def sum_of_squares(self, dataset: Dataset) -> Tuple[float, float, float]:
        """
        Compute the Total Sum of Squares (TSS), Explained Sum of Squares (ESS),
        and Residual Sum of Squares (RSS) for the given dataset.

        Parameters:
            dataset (Dataset): The dataset to compute the sums of squares.

        Returns:
            Tuple[float, float, float]: A tuple containing (TSS, ESS, RSS).
        """
        # Ensure the dataset has the same dimensions as the training dataset.
        assert dataset.get_dim() == self.m_dataset.get_dim(), "Datasets must have the same dimensions."
        n: int = dataset.get_nbr_samples()
        d: int = dataset.get_dim()
        
        X = np.delete(dataset.data, self.m_col_regr, axis=1)
        y = dataset.data[:, self.m_col_regr]
        y_ = np.mean(y)
        y_pred = np.array([self.estimate(x) for x in X])
        tss = np.sum((y - y_)**2)
        ess = np.sum((y_pred - y_)**2)
        rss = np.sum((y - y_pred)**2)

        return tss, ess, rss

    def estimate(self, x: np.ndarray) -> float:
        """
        Estimate the target value for a given input feature vector.

        Parameters:
            x (np.ndarray): Feature vector (excluding the target column).

        Returns:
            float: The predicted target value.
        """

        assert len(x) == self.m_dataset.get_dim() - 1

        if self.fit_intercept:
            return self.m_beta[0] + np.dot(x, self.m_beta[1:])

        return np.dot(x, self.m_beta)
