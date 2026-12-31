"""
linear_scan module
"""
import numpy as np
from TD.nearest_neighbor import NearestNeighborSearch


class LinearScan(NearestNeighborSearch):
    def query(self, x):
        # Ensures x is of correct shape
        super().query(x)
        # Store the index of nearest neighbor
        nearest_neighbor_index = -1
        current_min_dist = np.inf
        
        for i in range(self.X.shape[0]):
            d = self.metric(self.X[i], x)
            if d < current_min_dist:
                current_min_dist = d
                nearest_neighbor_index = i

        return current_min_dist, nearest_neighbor_index
