#! /usr/bin/env python3
import sys
import unittest
import numpy as np
from TD.dataset import Dataset
from TD.kernel import Kernel, KernelType
from TD.confusion_matrix import ConfusionMatrix
from TD.svm import SVM
from TD.mail_selector import MailSelector
from TD.grid_search import GridSearchCV

"""
Annotations used for the autograder.

[START-AUTOGRADER-ANNOTATION]
{
  "total" : 7,
  "names" : [
      "kernel.py::test_kernels",
      "svm.py::test_svm_constructor",
      "svm.py::test_svm_train",
      "svm.py::test_svm_predict",
      "svm.py::test_svm_test",
      "mail_selector.py::test_mail_selector",
      "grid_search.py::test_grid_search"
      ],
  "points" : [20, 20, 60, 0, 0, 0, 0]
}
[END-AUTOGRADER-ANNOTATION]
"""


def print_help():
    print(
        "./grader script. Usage: ./grader.py test_number, e.g., ./grader.py 1 for the 1st exercise."
    )
    print("N.B.: ./grader.py 0 runs all tests.")
    print(f"You provided {sys.argv}.")
    exit(1)


# Tolerance for numerical comparisons
deps = 1e-3


class Grader(unittest.TestCase):
    """
    Notes for graders / students reading this file:

    Scalar comparisons use `assertAlmostEqual(actual, expected, delta=...)` so
    that on failure Python prints the *actual* value next to the *expected*
    value (rather than a generic "False is not True"). Array comparisons use
    `np.testing.assert_allclose`, which prints a per-element diff.
    """

    # ------------------------------------------------------------------
    # Exercise 1
    # ------------------------------------------------------------------
    def test_kernels(self):
        """Exercise 1: Test the five kernel functions."""
        x1 = np.array([1.0, 0.0])
        x2 = np.array([2.0, 1.0])

        # Linear: x1 . x2 = 2.0
        k_lin = Kernel(KernelType.LINEAR)
        self.assertAlmostEqual(k_lin.k(x1, x2), 2.0, delta=deps,
                               msg="Linear kernel mismatch")

        # Polynomial (degree=2, gamma=1, coef0=0): (1*2 + 0)^2 = 4
        k_poly = Kernel(KernelType.POLY, degree=2, gamma=1.0, coef0=0.0)
        self.assertAlmostEqual(k_poly.k(x1, x2), 4.0, delta=deps,
                               msg="Polynomial kernel mismatch")

        # Polynomial with non-zero coef0
        k_poly2 = Kernel(KernelType.POLY, degree=3, gamma=0.5, coef0=1.0)
        expected_poly2 = (0.5 * 2.0 + 1.0) ** 3  # = 8
        self.assertAlmostEqual(k_poly2.k(x1, x2), expected_poly2, delta=deps,
                               msg="Polynomial kernel (degree=3, coef0=1) mismatch")

        # RBF (gamma=1.0): exp(-||x1-x2||^2) = exp(-2)
        k_rbf = Kernel(KernelType.RBF, gamma=1.0)
        expected_rbf = float(np.exp(-2.0))
        self.assertAlmostEqual(k_rbf.k(x1, x2), expected_rbf, delta=deps,
                               msg="RBF kernel mismatch")

        # Sigmoid (gamma=1.0, coef0=0): tanh(2)
        k_sig = Kernel(KernelType.SIGMOID, gamma=1.0, coef0=0.0)
        self.assertAlmostEqual(k_sig.k(x1, x2), float(np.tanh(2.0)), delta=deps,
                               msg="Sigmoid kernel mismatch")

        # Rational quadratic (default coef0=0 -> falls back to c=1):
        # K = 1 / (||x1-x2||^2 + 1) = 1/3
        k_rq = Kernel(KernelType.RATQUAD)
        self.assertAlmostEqual(k_rq.k(x1, x2), 1.0 / 3.0, delta=deps,
                               msg="Rational-quadratic kernel mismatch (default coef0)")

        # Rational quadratic with explicit coef0=2: K = 2 / (||x1-x2||^2 + 2) = 0.5
        k_rq2 = Kernel(KernelType.RATQUAD, coef0=2.0)
        self.assertAlmostEqual(k_rq2.k(x1, x2), 0.5, delta=deps,
                               msg="Rational-quadratic kernel mismatch (coef0=2)")

    # ------------------------------------------------------------------
    # Exercise 2
    # ------------------------------------------------------------------
    def test_svm_constructor(self):
        """Exercise 2: Constructor builds correct labels, features, kernel matrix."""
        train_dataset = Dataset("csv/tests1.csv")
        kernel = Kernel(KernelType.LINEAR)
        svm = SVM(train_dataset, col_class=0, kernel=kernel)

        expected_labels = np.array([1, 1, -1, -1])
        expected_features = np.array([[0.5], [1.0], [-1.0], [-0.5]])
        expected_kernel = np.array([
            [ 0.25,  0.50, -0.50, -0.25],
            [ 0.50,  1.00, -1.00, -0.50],
            [-0.50, -1.00,  1.00,  0.50],
            [-0.25, -0.50,  0.50,  0.25],
        ])

        np.testing.assert_allclose(
            svm.train_labels, expected_labels, atol=deps,
            err_msg="train_labels: dataset uses class column {0,1}, must be mapped to {-1,+1}.",
        )
        np.testing.assert_allclose(
            svm.train_features, expected_features, atol=deps,
            err_msg="train_features: should be the dataset with the class column removed.",
        )
        np.testing.assert_allclose(
            svm.computed_kernel, expected_kernel, atol=deps,
            err_msg="computed_kernel: precomputed Gram matrix mismatch.",
        )

    # ------------------------------------------------------------------
    # Exercise 3
    # ------------------------------------------------------------------
    def test_svm_train(self):
        """Exercise 3: Training produces correct alphas and beta_0."""
        train_dataset = Dataset("csv/tests1.csv")
        kernel = Kernel(KernelType.LINEAR)
        svm = SVM(train_dataset, col_class=0, kernel=kernel)
        svm.train(C=1.0)

        # On this 4-point linearly-separable dataset, the QP solution
        # has alpha_0 = 1.0 (a support vector at the margin).
        self.assertIsNotNone(svm.alphas, "alphas was not set by train()")
        self.assertAlmostEqual(svm.alphas[0], 1.0, delta=1e-3,
                               msg="alpha[0] should be ~1.0 (support vector at margin)")
        # All alphas must be in [0, C].
        self.assertTrue(np.all(svm.alphas >= -1e-6),
                        f"alphas must be >= 0, got {svm.alphas}")
        self.assertTrue(np.all(svm.alphas <= 1.0 + 1e-6),
                        f"alphas must be <= C=1.0, got {svm.alphas}")
        # The equality constraint: sum_i alpha_i * y_i = 0.
        constraint = float(np.dot(svm.alphas, svm.train_labels))
        self.assertAlmostEqual(constraint, 0.0, delta=1e-4,
                               msg="dual equality constraint sum(alpha_i * y_i) should be 0")

    # ------------------------------------------------------------------
    # Exercise 4
    # ------------------------------------------------------------------
    def test_svm_predict(self):
        """Exercise 4: predict() correctly classifies positive and negative samples."""
        train_dataset = Dataset("csv/tests1.csv")
        kernel = Kernel(KernelType.LINEAR)
        svm = SVM(train_dataset, col_class=0, kernel=kernel)
        svm.train(C=1.0)

        # On tests1.csv (linearly separable on the 1-D feature axis at 0):
        # Positive samples have feature > 0, negative samples have feature < 0.
        self.assertEqual(svm.predict(np.array([2.0])), 1,
                         msg="predict([2.0]) should be +1 (clearly positive side)")
        self.assertEqual(svm.predict(np.array([0.75])), 1,
                         msg="predict([0.75]) should be +1 (positive side)")
        self.assertEqual(svm.predict(np.array([-2.0])), -1,
                         msg="predict([-2.0]) should be -1 (clearly negative side)")
        self.assertEqual(svm.predict(np.array([-0.75])), -1,
                         msg="predict([-0.75]) should be -1 (negative side)")

    # ------------------------------------------------------------------
    # Exercise 5
    # ------------------------------------------------------------------
    def test_svm_test(self):
        """Exercise 5: test() returns a confusion matrix with the expected counts."""
        train_dataset = Dataset("csv/tests1.csv")
        test_dataset = Dataset("csv/tests2.csv")
        kernel = Kernel(KernelType.LINEAR)
        svm = SVM(train_dataset, col_class=0, kernel=kernel)
        svm.train(C=1.0)
        cm = svm.test(test_dataset)

        # tests2.csv has 6 samples: 4 are correctly classified by a linear SVM
        # trained on tests1.csv (the boundary at x=0); 2 are on the wrong side
        # of the boundary (label=0 with feature=0.25 -> FP; label=1 with
        # feature=-0.25 -> FN).
        self.assertEqual(cm.get_tp(), 2, msg="TP mismatch")
        self.assertEqual(cm.get_tn(), 2, msg="TN mismatch")
        self.assertEqual(cm.get_fp(), 1, msg="FP mismatch")
        self.assertEqual(cm.get_fn(), 1, msg="FN mismatch")

    # ------------------------------------------------------------------
    # Exercise 6
    # ------------------------------------------------------------------
    def test_mail_selector(self):
        """Exercise 6: MailSelector returns the expected metrics on the small mail split."""
        # @OFF
        selector = MailSelector(
            train_file="csv/mail_train_small.csv",
            test_file="csv/mail_test_small.csv",
            kernel_type=KernelType.RBF,
            gamma=0.5,
            C=1.0,
            tol=1e-5,
        )
        detection_rate, false_alarm_rate, precision, f_score = selector.run()

        # `mail_{train,test}_small.csv` are 200/100-row balanced subsamples of the
        # full mail dataset, restricted to 49 features.  With RBF gamma=0.5,
        # C=1.0 the model produces non-degenerate predictions and the metrics
        # are stable across runs.
        # delta=0.02 leaves room for solver-precision noise without hiding bugs.
        self.assertAlmostEqual(detection_rate, 0.54, delta=0.02,
                               msg="Detection rate mismatch")
        self.assertAlmostEqual(false_alarm_rate, 0.48, delta=0.02,
                               msg="False-alarm rate mismatch")
        self.assertAlmostEqual(precision, 0.5294, delta=0.02,
                               msg="Precision mismatch")
        self.assertAlmostEqual(f_score, 0.5347, delta=0.02,
                               msg="F-score mismatch")
        # @ON

    # ------------------------------------------------------------------
    # Exercise 7 (ULTIMATE VERY HARD)
    # ------------------------------------------------------------------
    def test_grid_search(self):
        """Exercise 7 (ULTIMATE VERY HARD): Grid-search CV on ramen dataset."""
        # @OFF
        # Load a manageable subsample of the ramen training data so the test
        # runs in a few seconds rather than a few minutes.
        full = Dataset("csv/ramen-train.csv")
        rng = np.random.default_rng(0)
        sub_rows = rng.choice(full.get_nbr_samples(), size=200, replace=False)
        sub = Dataset.__new__(Dataset)
        sub.data = full.data[sub_rows].copy()
        sub.n_samples, sub.n_features = sub.data.shape

        gs = GridSearchCV(
            sub,
            col_class=0,
            Cs=[0.1, 1.0, 10.0],
            gammas=[0.1, 1.0, 10.0],
            n_folds=3,
            seed=0,
        )
        best_C, best_gamma, best_score = gs.search()

        # Sanity checks on the returned tuple.
        self.assertIn(best_C, [0.1, 1.0, 10.0], msg="best_C not on the searched grid")
        self.assertIn(best_gamma, [0.1, 1.0, 10.0], msg="best_gamma not on the searched grid")

        # scores_ must be a (3, 3) array of mean CV accuracies in [0, 1].
        self.assertIsNotNone(gs.scores_, msg="scores_ attribute was not populated")
        self.assertEqual(gs.scores_.shape, (3, 3),
                         msg="scores_ should be shape (|Cs|, |gammas|)")
        self.assertTrue(np.all(gs.scores_ >= 0.0) and np.all(gs.scores_ <= 1.0),
                        msg="mean CV accuracies must lie in [0, 1]")

        # best_score must be the maximum of scores_.
        self.assertAlmostEqual(best_score, float(gs.scores_.max()), places=6,
                               msg="best_score must equal max of scores_")

        # best_(C, gamma) must be an arg-max.
        i_best, j_best = np.unravel_index(int(np.argmax(gs.scores_)), gs.scores_.shape)
        self.assertEqual(best_C, [0.1, 1.0, 10.0][i_best])
        self.assertEqual(best_gamma, [0.1, 1.0, 10.0][j_best])

        # Performance threshold: at least one cell on this grid must
        # achieve mean CV accuracy >= 0.80 on the ramen subsample.
        self.assertGreaterEqual(best_score, 0.80,
                                msg=f"best mean CV accuracy {best_score:.4f} below threshold 0.80")
        # @ON


def suite(test_nb):
    suite = unittest.TestSuite()
    test_name = [
        "test_kernels",
        "test_svm_constructor",
        "test_svm_train",
        "test_svm_predict",
        "test_svm_test",
        "test_mail_selector",
        "test_grid_search",
    ]
    if test_nb > 0:
        suite.addTest(Grader(test_name[test_nb - 1]))
    else:
        for name in test_name:
            suite.addTest(Grader(name))

    return suite


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_help()
    try:
        test_nb = int(sys.argv[1])
    except ValueError as e:
        print(
            f"You probably didn't pass an int to ./grader.py: passed {sys.argv[1]}; error: {e}"
        )
        exit(1)
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite(test_nb))
