import numpy as np
from typing import Self
from abc import ABC, abstractmethod

import math
from sklearn.neighbors import NearestNeighbors

class Kernel(ABC):
    """A class for kernel density estimation, which also stores the cloud of points.
    Attributes:
        d: int                 -- dimension of the ambient space
        data: list[np.ndarray] -- list of coordinates of the points (each of dimension self.d)
    """
    def __init__(self: Self, d: int, data: list[np.ndarray]):
        self.d = d
        self.data = data

    @abstractmethod
    def density(self: Self, x: np.ndarray) -> float:
        pass

    @classmethod
    def norm2(x, y):
        return np.sum((x - y) ** 2) 

class Radial(Kernel):
    def __init__(self, d, data, bandwidth):
        super().__init__(d, data)
        self.bandwidth = bandwidth

    @abstractmethod
    def volume(self: Self) -> float:
        pass

    @abstractmethod
    def profile(self: Self, t: float) -> float:
        pass

    def density(self, x):
        n = len(self.data)
        vol = self.volume()
        return np.sum(self.profile(np.sum((x - np.array(self.data))**2, axis=1) / self.bandwidth ** 2)) / (vol * n * self.bandwidth ** self.d)
    
class Flat(Radial):
    def volume(self: Self) -> float:
        d_2 = self.d / 2
        return np.pi ** d_2 / math.gamma(d_2 + 1)
    
    def profile(self: Self, t: float) -> float:
        return t <= 1
    
class Gaussian(Radial):
    def volume(self: Self) -> float:
        return (2 * np.pi) ** (self.d / 2)
    
    def profile(self: Self, t: float) -> float:
        return np.exp(-t/2) 
    
    def guess_bandwidth(self: Self)-> None:
        n = len(self.data)
        data = np.array(self.data)
        mean = np.sum(data, axis=0) / n
        sigma = np.sqrt(np.sum((data - mean)**2) / (n - 1))

        self.bandwidth = sigma * (n * (self.d + 2) / 4) ** (-1 / (self.d + 4))
    
class Knn(Kernel):
    """A class for kernel density estimation with k-Nearest Neighbors
       derived from Kernel.
    Attributes not already in Kernel:
        k: int      -- parameter for k-NN
        V: float    -- "volume" constant appearing in density
        neigh:    sklearn.neighbors.NearestNeighbors   -- data structure and methods for efficient k-NN computations
    """
    def __init__(self: Self, d: int, data: list[np.ndarray], k: int, V: float):
        super().__init__(d,data)
        self.k, self.V = k, V
        self.neigh = NearestNeighbors(n_neighbors=self.k)
        self.fit_knn()

    def fit_knn(self):
        """Computes the inner data structure according to the data points."""
        self.neigh.fit(np.array(self.data))

    def knn(self, x: np.ndarray, vk:int):
        """The vk nearest-neighbors (vk can be different from self.k)."""
        return [
            np.array(self.data[i])
            for i in self.neigh.kneighbors([x], n_neighbors=vk)[1][0]
        ]

    def k_dist_knn(self, x: np.ndarray, vk: int) -> float:
        """The distance to vk-th nearest-neighbor."""
        return self.neigh.kneighbors([x], n_neighbors=vk)[0][0][vk-1]
    
    def density(self: Self, x: np.ndarray) -> float:
        n = len(self.data)
        if n == 0:
            return 0
        return self.k / (2 * n * self.V * self.k_dist_knn(x, self.k))

    def meanshift(self: Self, k: int) -> None:
        for i, point in enumerate(self.data):
            self.data[i] = np.mean(self.knn(point, k), axis=0)
