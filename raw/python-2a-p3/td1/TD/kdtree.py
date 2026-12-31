"""
kdtree module
"""

from dataclasses import dataclass
from typing import Self

import numpy as np
from TD.nearest_neighbor import NearestNeighborSearch


def median(X: np.ndarray, start: int, stop: int, c: int) -> float:
    """
    Returns median of array X between indices start and stop for coordinate c
    """
    assert stop - start >= 0, "Requested stop > start"
    assert X.ndim == 2, "2D required"
    med = np.inf
    
    _X = np.sort(X[start:stop, c])
    med = _X[(stop - start) // 2]

    return med

def swap(X: np.ndarray, idx1, idx2) -> None:
    """Swaps two rows of a 2D numpy array"""
    X[[idx1, idx2]] = X[[idx2, idx1]]


def _partition1(X: np.ndarray, start:int, end:int, c:int) -> int:
    i_med = start

    med = median(X, start, end, c)
    pivot = start
    for i in range(start, end):
        if X[i, c] == med:
            pivot = i
            break

    swap(X, start, pivot)
    for i in range(start+1, end):
        if X[i, c] < med:
            i_med += 1
            swap(X, i_med, i)

    swap(X, pivot, i_med)

    

def _partition0(X: np.ndarray, start: int, stop: int, c: int) -> int:
    # print(X)
    T = np.empty_like(X[start:stop])
    i, j = 0, stop-start-1
    # print(start, stop, X.shape)
    m = median(X, start, stop, c)
    # print(m)
    x_med = None
    for x in X[start:stop]:
        #print(x)
        if x[c] < m:
            T[i] = x 
            i += 1
        elif x[c] > m:
            T[j] = x 
            j -= 1
        else:
            if x_med is None:
                x_med = x.copy()
            else:
                T[j] = x
                j -= 1
    if x_med is None:
        x_med = T[i-1].copy()
        i -= 1

    T[i] = x_med
    X[start:stop] = T
    return i+start

def partition(X: np.ndarray, start: int, end: int, c:int) -> int:
    """
    Partitions the array X between start and stop wrt to its median along a coordinate c
    """
    # Ex4
    # You may or may not use the median function above, up to you
    # med = median(X, start, stop, c)
    return _partition0(X, start, end, c)

@dataclass
class Node:
    idx: int
    med: float = np.inf
    c: int = 0
    left: Self = (
        None  # Self denotes that left (and right) is of same type as self == Node
    )
    right: Self = None


class KDTree(NearestNeighborSearch):
    def __init__(self, X):
        """
        Contrary to LinearScan, KDTree's constructor must build the tree
        To that end, we will loop through the coordinates of X,
        hence the need for the `dim` attribute below.
        """
        super().__init__(X)
        self.dim = X.shape[1]
        self.build()

    def _build(self, start: int, stop: int, c: int) -> Node | None:
        """
        Builds a node with a correct index by partitioning X along c between start and stop,
        including left and right children nodes
        """
        # print(start, stop)
        assert stop >= start, "Indices issue"
        if stop == start:
            return
        if stop == start + 1:
            return Node(start)
        next_c = (c + 1) % self.dim
        # Ex5: iteratively partition, retrieve median and recurse (while creating correct Nodes)
        idx = partition(self.X, start, stop, c)
        med = self.X[idx, c]
        # print(start, idx, stop)
        left = self._build(start, idx, next_c)
        right = self._build(idx+1, stop, next_c)
        
        return Node(idx, med, c, left, right)

    def reset(self):
        """
        Resets current estimation of distance to and index of nearest neighbor
        """
        self._current_dist = np.inf
        self._current_idx = -1

    def build(self):
        """
        Builds the kdtree
        """
        self.reset()
        self.root = self._build(0, len(self.X), 0)

    def _defeatist(self, node: Node | None, x: np.ndarray):
        """
        Defeatist search of nearest neighbor of x in node
        """
        if node is None:
            return
        # Ex6
        p_med = self.X[node.idx]
        d = self.metric(p_med, x)
    
        if d < self._current_dist:
            self._current_dist = d
            self._current_idx = node.idx
        
        if node.med >= x[node.c]:
            self._defeatist(node.left, x)
        else:
            self._defeatist(node.right, x)
        

    def _backtracking(self, node: Node | None, x: np.ndarray):
        """
        Backtracking search of nearest neighbor of x in node
        """
        if node is None:
            return
        # Ex7
        d = self.metric(x, self.X[node.idx])

        if d < self._current_dist:
            self._current_dist = d
            self._current_idx = node.idx

        if x[node.c] <= node.med:
            self._backtracking(node.left, x)
            if self._current_dist > np.abs(x[node.c] - node.med):
                self._backtracking(node.right, x)
        else:
            self._backtracking(node.right, x)
            if self._current_dist > np.abs(x[node.c] - node.med):
                self._backtracking(node.left, x)

    def query(self, x, mode: str = "backtracking"):
        """
        Queries given mode 'backtracking' or 'defeatist'
        """
        super().query(x)
        self.reset()
        if mode == "defeatist":
            self._defeatist(self.root, x)
        elif mode == "backtracking":
            self._backtracking(self.root, x)
        else:
            raise ValueError("Incorrect mode!")
        return self._current_dist, self._current_idx

    def set_xaggle_config(self):
        self.mode = None  # Choose search strategy for xaggle
        pass
