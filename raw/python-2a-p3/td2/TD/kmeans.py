import numpy as np

class Point:
    """A point in a dataset.

    Attributes:
        d: int             -- dimension of the ambient space
        coords: np.ndarray -- coordinates of the point
        label: int = 0     -- label of the cluster the point is assigned to
    """
    def __init__(self, d: int):
        assert d > 0, "The dimension needs to be positive."
        self.coords = np.full(d, 0.0)
        self.label = 0

    def update_coords(self, new_coords: np.ndarray) -> None:
        """Copy the values of new_coords to coords."""
        self.coords = new_coords.copy()

    def squared_dist(self, other) -> float:
        """The square of the Euclidean distance to other."""
        ##
        return np.sum((self.coords - other.coords)**2)
    
class Cloud:
    """A cloud of points for the k-means algorithm.

    Data attributes:
    - d: int              -- dimension of the ambient space
    - points: list[Point] -- list of points
    - k: int              -- number of centers
    - centers: np.ndarray -- array of centers
    """

    def __init__(self, d: int, k: int):
        self.d = d
        self.k = k
        self.points = []
        self.centers = np.array([Point(d) for _ in range(self.k)])

    def add_point(self, p: Point, label: int) -> None:
        """Copy p to the cloud, in cluster label."""
        new_point = Point(self.d)
        new_point.update_coords(p.coords)
        self.points.append(new_point)
        self.points[-1].label = label

    def intracluster_variance(self) -> float:
        return 1.0 / len(self.points) * np.sum([point.squared_dist(self.centers[point.label]) for point in self.points])
    
    def set_voronoi_labels(self) -> int:
        nber = 0
        for point in self.points:
            center_idx = np.argmin([point.squared_dist(center) for center in self.centers])
            if center_idx != point.label:
                point.label = center_idx
                nber += 1

        return nber
    
    def set_centroid_centers(self) -> None:
        centers = [np.zeros(self.d) for _ in range(self.k)]
        sizes = np.zeros(self.k)
     
        for point in self.points:
            # print(point.coords, centers[point.label])
            # break
            centers[point.label] += point.coords
            sizes[point.label] += 1

        for i in range(self.k):
            if sizes[i] != 0:
                self.centers[i].coords = centers[i] / sizes[i]

    def init_random_partition(self) -> None:
        labels = np.random.choice(self.k, len(self.points))

        for point, label in zip(self.points, labels):
            point.label = label

        self.set_centroid_centers()

    def lloyd(self) -> None:
        """Lloyd’s algorithm.
        Assumes the clusters have already been initialized somehow.
        """
        
        while True:
            changed = self.set_voronoi_labels()
            self.set_centroid_centers()

            if changed == 0:
                break

    def init_forgy(self) -> None:
        """Forgy's initialization: distinct centers are sampled
        uniformly at random from the points of the cloud.
        """

        centers = np.random.choice(len(self.points), self.k, replace=False)

        # for center in self.centers:
        #     print(center.coords)

        # for point in self.points:
        #     print(point.coords)

        for k, (center, c) in enumerate(zip(self.centers, centers)):
            center.update_coords(self.points[c].coords)
            center.label = k

    def init_plusplus(self) -> None:
        n = len(self.points)
        r = np.random.choice(n)
        p = Point(self.d)
        p.label = 0
        p.update_coords(self.points[r].coords)
        C = [p]

        for i in range(1, self.k):
            probs = np.array([np.min([point.squared_dist(c) for c in C]) for point in self.points])
            probs = probs / np.sum(probs)
            r = np.random.choice(n, p=probs)
            p = Point(self.d)
            p.label = i
            p.update_coords(self.points[r].coords)
            C.append(p)

        self.centers = np.array(C)


