"""Trajectory visualization."""

from pathlib import Path
import logging

import numpy as np
import matplotlib.pyplot as plt


class TrajectoryPlotter:
    """Visualize and save trajectory plot."""

    def __init__(self, output_dir: Path, video_name: str, timestamp: str):
        """Initialize trajectory plotter.

        Args:
            output_dir: Directory to save plot.
            video_name: Name of source video.
            timestamp: Timestamp string for filename.
        """
        self.output_dir = output_dir
        self.video_name = video_name
        self.timestamp = timestamp
        self.logger = logging.getLogger(self.__class__.__name__)

    def plot(self, raw_trajectory: np.ndarray, smooth_trajectory: np.ndarray, show: bool = True) -> Path:
        """Plot and save trajectory.

        Args:
            raw_trajectory: Raw trajectory array.
            smooth_trajectory: Smoothed trajectory array.
            show: Whether to display plot.

        Returns:
            Path to saved plot file.
        """
        fig, ax = plt.subplots(figsize=(10, 8))

        # Plot raw trajectory
        ax.plot(raw_trajectory[:, 0], raw_trajectory[:, 1],
                color='lightgray', linewidth=1, alpha=0.5, label='Raw')

        # Plot smoothed trajectory
        ax.plot(smooth_trajectory[:, 0], smooth_trajectory[:, 1],
                color='blue', linewidth=2, label='Smoothed')

        # Mark start and end points
        ax.scatter(0, 0, color='green', s=100, marker='o', label='Start', zorder=5)
        ax.scatter(smooth_trajectory[-1, 0], smooth_trajectory[-1, 1],
                  color='red', s=100, marker='x', label='End', zorder=5)

        # Configure plot
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        ax.set_title('Drone Flight Path Reconstruction', fontsize=14, fontweight='bold')
        ax.set_xlabel('X Displacement (pixels)', fontsize=12)
        ax.set_ylabel('Y Displacement (pixels)', fontsize=12)
        ax.legend(loc='best')

        # Save plot
        plot_path = self.output_dir / f"{self.video_name}_{self.timestamp}_path.png"
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        self.logger.info(f"Plot saved to {plot_path}")

        # Display if requested
        if show:
            plt.show()
        else:
            plt.close()

        return plot_path
