"""Trajectory estimation and smoothing."""

from typing import List, Tuple
import logging

import numpy as np


class TrajectoryEstimator:
    """Accumulate motion vectors into trajectory path."""

    def __init__(self):
        """Initialize trajectory estimator."""
        self.trajectory: List[Tuple[float, float]] = [(0.0, 0.0)]
        self.logger = logging.getLogger(self.__class__.__name__)

    def add_motion(self, dx: float, dy: float) -> None:
        """Add motion vector to trajectory.

        Args:
            dx: X displacement in pixels.
            dy: Y displacement in pixels.
        """
        last_x, last_y = self.trajectory[-1]
        new_x = last_x + dx
        new_y = last_y + dy
        self.trajectory.append((new_x, new_y))

    def get_trajectory(self) -> np.ndarray:
        """Get accumulated trajectory.

        Returns:
            Numpy array of shape (N, 2) with (x, y) coordinates.
        """
        return np.array(self.trajectory)


class TrajectorySmoother:
    """Smooth trajectory using Gaussian filter."""

    def __init__(self, window_size: int):
        """Initialize trajectory smoother.

        Args:
            window_size: Size of smoothing window.
        """
        self.window_size = window_size
        self.logger = logging.getLogger(self.__class__.__name__)

    def _gaussian_kernel(self, window_size: int) -> np.ndarray:
        """Generate Gaussian kernel.

        Args:
            window_size: Size of kernel.

        Returns:
            Normalized Gaussian kernel.
        """
        sigma = window_size / 3.0
        x = np.arange(-window_size // 2 + 1, window_size // 2 + 1)
        kernel = np.exp(-x**2 / (2 * sigma**2))
        return kernel / kernel.sum()

    def smooth(self, trajectory: np.ndarray) -> np.ndarray:
        """Smooth trajectory using Gaussian filter.

        Args:
            trajectory: Raw trajectory array of shape (N, 2).

        Returns:
            Smoothed trajectory array of shape (N, 2).
        """
        if len(trajectory) < self.window_size:
            self.logger.warning(f"Trajectory length ({len(trajectory)}) < window size ({self.window_size}), skipping smoothing")
            return trajectory

        kernel = self._gaussian_kernel(self.window_size)

        x_smooth = np.convolve(trajectory[:, 0], kernel, mode='same')
        y_smooth = np.convolve(trajectory[:, 1], kernel, mode='same')

        return np.column_stack([x_smooth, y_smooth])
