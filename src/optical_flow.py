"""Optical flow estimation classes."""

from abc import ABC, abstractmethod
from typing import Tuple
import logging

import cv2
import numpy as np


class OpticalFlowEstimator(ABC):
    """Abstract base class for optical flow estimation."""

    @abstractmethod
    def estimate_flow(self, prev_frame: np.ndarray, curr_frame: np.ndarray) -> Tuple[float, float]:
        """Estimate optical flow between two frames.

        Args:
            prev_frame: Previous grayscale frame.
            curr_frame: Current grayscale frame.

        Returns:
            Tuple of (dx, dy) representing camera motion in pixels.
        """
        pass


class FarnebackFlowEstimator(OpticalFlowEstimator):
    """Dense optical flow using Farneback algorithm."""

    def __init__(self):
        """Initialize Farneback optical flow estimator."""
        self.pyr_scale = 0.5
        self.levels = 3
        self.winsize = 15
        self.iterations = 3
        self.poly_n = 5
        self.poly_sigma = 1.2
        self.logger = logging.getLogger(self.__class__.__name__)

    def estimate_flow(self, prev_frame: np.ndarray, curr_frame: np.ndarray) -> Tuple[float, float]:
        """Estimate optical flow between two frames using Farneback method.

        Args:
            prev_frame: Previous grayscale frame.
            curr_frame: Current grayscale frame.

        Returns:
            Tuple of (dx, dy) representing camera motion in pixels.

        Raises:
            ValueError: If frames have different shapes.
        """
        if prev_frame.shape != curr_frame.shape:
            raise ValueError(f"Frame shape mismatch: {prev_frame.shape} vs {curr_frame.shape}")

        # Calculate dense optical flow
        flow = cv2.calcOpticalFlowFarneback(
            prev_frame,
            curr_frame,
            None,
            pyr_scale=self.pyr_scale,
            levels=self.levels,
            winsize=self.winsize,
            iterations=self.iterations,
            poly_n=self.poly_n,
            poly_sigma=self.poly_sigma,
            flags=0
        )

        # Extract median flow (robust to outliers)
        flow_x_median = np.median(flow[:, :, 0])
        flow_y_median = np.median(flow[:, :, 1])

        # Camera motion = opposite of scene motion
        # Coordinate system: X right (standard), Y up (mathematical, not image coords)
        # flow_y is positive when scene moves down, so camera moved up
        camera_motion = (-flow_x_median, flow_y_median)

        return camera_motion


class LucasKanadeFlowEstimator(OpticalFlowEstimator):
    """Sparse optical flow using Lucas-Kanade algorithm."""

    def __init__(self):
        """Initialize Lucas-Kanade optical flow estimator."""
        self.max_corners = 200
        self.quality_level = 0.01
        self.min_distance = 10
        self.logger = logging.getLogger(self.__class__.__name__)

    def estimate_flow(self, prev_frame: np.ndarray, curr_frame: np.ndarray) -> Tuple[float, float]:
        """Estimate optical flow between two frames using Lucas-Kanade method.

        Args:
            prev_frame: Previous grayscale frame.
            curr_frame: Current grayscale frame.

        Returns:
            Tuple of (dx, dy) representing camera motion in pixels.

        Raises:
            ValueError: If frames have different shapes or no features detected.
        """
        if prev_frame.shape != curr_frame.shape:
            raise ValueError(f"Frame shape mismatch: {prev_frame.shape} vs {curr_frame.shape}")

        # Detect corners to track
        corners = cv2.goodFeaturesToTrack(
            prev_frame,
            maxCorners=self.max_corners,
            qualityLevel=self.quality_level,
            minDistance=self.min_distance
        )

        if corners is None or len(corners) == 0:
            self.logger.warning("No features detected, returning zero motion")
            return (0.0, 0.0)

        # Calculate optical flow for detected corners
        next_points, status, _ = cv2.calcOpticalFlowPyrLK(
            prev_frame,
            curr_frame,
            corners,
            None
        )

        # Filter valid points
        valid_mask = status.flatten() == 1
        if not np.any(valid_mask):
            self.logger.warning("No valid tracked points, returning zero motion")
            return (0.0, 0.0)

        good_old = corners[valid_mask]
        good_new = next_points[valid_mask]

        # Calculate displacement
        displacement = good_new - good_old
        dx_median = np.median(displacement[:, 0, 0])
        dy_median = np.median(displacement[:, 0, 1])

        # Camera motion = opposite of scene motion
        # Coordinate system: X right, Y up (mathematical)
        camera_motion = (-dx_median, dy_median)

        return camera_motion
