import numpy as np
from qpsolvers import solve_qp
from TD.confusion_matrix import ConfusionMatrix
from TD.dataset import Dataset
from TD.kernel import Kernel

class SVM:
    """Support Vector Machine classifier using quadratic programming."""

    def __init__(self, dataset: Dataset, col_class: int, kernel: Kernel) -> None:
        """Initialize the SVM with dataset, target column, and kernel."""

        self.dataset: Dataset = dataset
        self.col_class: int = col_class
        self.kernel: Kernel = kernel
        self.alphas: np.ndarray | None = None
        self.beta_0: float = 0.0
        self.train_labels: np.ndarray = self.__get_labels()
        self.train_features: np.ndarray = self.__get_features()
        self.computed_kernel: np.ndarray = self.__compute_kernel_matrix()
        
    def __get_labels(self) -> np.ndarray:
        """Extract and transform labels into -1/+1."""
        
        y = self.dataset.get_column(self.col_class).copy()
        mask = y != 1
        y[mask] = -1

        return y

    def __get_features(self) -> np.ndarray:
        """Extract features, removing the label column."""
        
        X = np.asarray([list(inst) for inst in self.dataset.get_instances()], dtype=float)
        return np.delete(X, self.col_class, axis=1)
        

    def __compute_kernel_matrix(self) -> np.ndarray:
        """Compute the full kernel matrix for the training data."""
        
        matrix = np.array([[self.kernel.k(x1, x2) for x2 in self.train_features] for x1 in self.train_features])
        return matrix

    def train(self, C: float) -> None:
        """Train the SVM by solving the dual optimization problem."""
        
        y = self.train_labels
        n = len(y)
        K = self.computed_kernel
        I = np.eye(n)

        P = np.outer(y, y) * K
        P = 0.5 * (P + P.T) + 1e-8 * I
        q = - np.ones((n, 1))
        A = y.T
        b = np.array([0.0])
        G = np.vstack((-I, I))
        h = np.vstack((np.zeros((n, 1)), np.full((n, 1), C)))

        self.alphas = solve_qp(P, q, G, h, A, b, solver="cvxopt")

        self.__compute_beta_0()
   
    def __compute_beta_0(self) -> None:
        """Compute the bias term (beta_0) from support vectors."""
        S = np.where(self.alphas > 1e-5)[0]
        
        if len(S) == 0:
            self.beta_0 = 0.0
            return

        somme_n_j = np.dot(self.computed_kernel[S, :], self.alphas * self.train_labels)
        self.beta_0 = np.mean(self.train_labels[S] - somme_n_j)

    def predict(self, x: np.ndarray) -> int:
        """Predict the class (+1 or -1) for a given input vector."""
        
        x_ = self.train_features
        y = self.train_labels
        n = len(y)
        a = self.alphas
        k = self.kernel.k

        f_x = np.sum([a[i] * y[i] * k(x_[i], x)for i in range(n)]) + self.beta_0

        return 1 if f_x >= 0 else -1

    def test(self, test_dataset: Dataset) -> ConfusionMatrix:
        """Evaluate the SVM on a test set and produce a confusion matrix."""
        
        X_test = np.asarray([list(inst) for inst in test_dataset.get_instances()], dtype=float)
        x_test = np.delete(X_test, self.col_class, axis=1)
        y_test = X_test[:, self.col_class]

        mask = y_test != 1
        y_test[mask] = -1

        conf_matrix = ConfusionMatrix()

        for x, y in zip(x_test, y_test):
            y_ = self.predict(x)
            y_pred = 1 if y_ == 1 else 0
            y_true = 1 if y == 1.0 else 0
            
            conf_matrix.add_prediction(y_true, y_pred)
        return conf_matrix


    @property
    def alphas_(self) -> np.ndarray:
        return self.alphas

    @property
    def beta_0_(self) -> float:
        return self.beta_0

    @property
    def kernel_type(self):
        return self.kernel.kernel_type

