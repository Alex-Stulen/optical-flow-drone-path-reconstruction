"""Main orchestrator for drone path reconstruction."""

from datetime import datetime
import logging

import cv2
import numpy as np

from .config import Config
from .optical_flow import FarnebackFlowEstimator, LucasKanadeFlowEstimator
from .video_reader import VideoReader
from .trajectory import TrajectoryEstimator, TrajectorySmoother
from .plotter import TrajectoryPlotter
from .progress import ProgressTracker
from .live_visualizer import LiveVisualizer


class DronePathReconstructor:
    """Main orchestrator class for drone path reconstruction."""

    def __init__(self, config: Config):
        """Initialize drone path reconstructor.

        Args:
            config: Configuration object.
        """
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)

        # Initialize components
        self.video_reader = VideoReader(config.video_path, config.step)

        if config.method == "farneback":
            self.flow_estimator = FarnebackFlowEstimator()
        elif config.method == "lucas-kanade":
            self.flow_estimator = LucasKanadeFlowEstimator()
        else:
            raise ValueError(f"Unknown method: {config.method}")

        self.trajectory_estimator = TrajectoryEstimator()
        self.trajectory_smoother = TrajectorySmoother(config.smooth_window)

        # Create timestamp for output files
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_name = config.video_path.stem

    def process(self) -> None:
        """Process video and reconstruct trajectory.

        Routes to live or batch processing based on configuration.
        """
        if self.config.live:
            self._process_live()
        else:
            self._process_batch()

    def _process_batch(self) -> None:
        """Process video in batch mode (original behavior)."""
        self.logger.info(f"Starting trajectory reconstruction using {self.config.method} method")
        self.logger.info(f"Processing every {self.config.step} frame(s)")

        # Estimate total frames to process
        total_to_process = self.video_reader.total_frames // self.config.step
        progress = ProgressTracker(total_to_process, "Processing frames")

        prev_frame = None
        frame_count = 0

        for frame_idx, curr_frame in self.video_reader:
            if prev_frame is not None:
                # Estimate motion
                try:
                    dx, dy = self.flow_estimator.estimate_flow(prev_frame, curr_frame)
                    self.trajectory_estimator.add_motion(dx, dy)
                except Exception as e:
                    self.logger.error(f"Error processing frame {frame_idx}: {e}")
                    # Add zero motion on error
                    self.trajectory_estimator.add_motion(0.0, 0.0)

            prev_frame = curr_frame
            frame_count += 1
            progress.update()

        self.logger.info(f"Processed {frame_count} frames")

        # Get trajectories
        raw_trajectory = self.trajectory_estimator.get_trajectory()
        smooth_trajectory = self.trajectory_smoother.smooth(raw_trajectory)

        self.logger.info(f"Trajectory points: {len(raw_trajectory)}")

        # Save outputs
        self._save_csv(raw_trajectory, smooth_trajectory)

        # Plot trajectory
        plotter = TrajectoryPlotter(self.config.output_dir, self.video_name, self.timestamp)
        plotter.plot(raw_trajectory, smooth_trajectory, show=not self.config.no_show)

        self.logger.info("Processing complete")

    def _process_live(self) -> None:
        """Process video in live mode with real-time visualization."""
        self.logger.info("=" * 60)
        self.logger.info("LIVE MODE: Real-time visualization")
        self.logger.info("=" * 60)
        self.logger.info(f"Optical flow method: {self.config.method}")
        self.logger.info(f"Processing scale: {self.config.processing_scale}")
        self.logger.info(f"Frame step: {self.config.step}")
        self.logger.info(f"Radar: {self.config.radar_size}px at {self.config.radar_position}")
        self.logger.info("=" * 60)

        # Create live visualizer
        visualizer = LiveVisualizer(
            radar_size=self.config.radar_size,
            radar_position=self.config.radar_position,
            info_position=self.config.info_position,
            max_window_width=self.config.max_window_width,
            max_window_height=self.config.max_window_height,
            processing_scale=self.config.processing_scale,
            show_smoothed=self.config.live_show_smoothed,
            output_dir=self.config.output_dir
        )

        prev_frame = None
        prev_frame_original = None
        frame_count = 0
        # Calculate total frames to process with step
        total_frames = self.video_reader.total_frames // self.config.step

        try:
            for frame_idx, curr_frame_gray in self.video_reader:
                # Read original color frame for display
                curr_frame_original = self._read_color_frame(frame_idx)

                if prev_frame is not None and curr_frame_original is not None:
                    # Scale frame for optical flow processing if needed
                    if self.config.processing_scale < 1.0:
                        prev_frame_scaled = self._scale_frame(prev_frame, self.config.processing_scale)
                        curr_frame_scaled = self._scale_frame(curr_frame_gray, self.config.processing_scale)
                    else:
                        prev_frame_scaled = prev_frame
                        curr_frame_scaled = curr_frame_gray

                    # Estimate motion
                    try:
                        dx, dy = self.flow_estimator.estimate_flow(prev_frame_scaled, curr_frame_scaled)

                        # Scale motion back if we scaled the frame
                        if self.config.processing_scale < 1.0:
                            dx = dx / self.config.processing_scale
                            dy = dy / self.config.processing_scale

                        self.trajectory_estimator.add_motion(dx, dy)
                    except Exception as e:
                        self.logger.error(f"Error processing frame {frame_idx}: {e}")
                        self.trajectory_estimator.add_motion(0.0, 0.0)

                    # Get trajectories
                    raw_trajectory = self.trajectory_estimator.get_trajectory()
                    smooth_trajectory = None

                    if self.config.live_show_smoothed and len(raw_trajectory) > self.config.smooth_window:
                        smooth_trajectory = self.trajectory_smoother.smooth(raw_trajectory)

                    # Update visualization
                    should_continue = visualizer.update(
                        curr_frame_original,
                        raw_trajectory,
                        smooth_trajectory,
                        self.config.method,
                        total_frames
                    )

                    if not should_continue:
                        self.logger.info("User requested stop")
                        break

                prev_frame = curr_frame_gray
                prev_frame_original = curr_frame_original
                frame_count += 1

            # Show final frame
            if prev_frame_original is not None:
                raw_trajectory = self.trajectory_estimator.get_trajectory()
                smooth_trajectory = self.trajectory_smoother.smooth(raw_trajectory)

                visualizer.show_final_frame(
                    prev_frame_original,
                    raw_trajectory,
                    smooth_trajectory
                )

        finally:
            visualizer.close()

        self.logger.info(f"Live mode completed. Processed {frame_count} frames")

        # Save results
        raw_trajectory = self.trajectory_estimator.get_trajectory()
        smooth_trajectory = self.trajectory_smoother.smooth(raw_trajectory)

        self.logger.info(f"Trajectory points: {len(raw_trajectory)}")
        self.logger.info("Saving results...")

        # Save CSV
        self._save_csv(raw_trajectory, smooth_trajectory)

        # Save plot
        plotter = TrajectoryPlotter(self.config.output_dir, self.video_name, self.timestamp)
        plotter.plot(raw_trajectory, smooth_trajectory, show=False)

        self.logger.info("Live mode processing complete")

    def _read_color_frame(self, frame_idx: int) -> np.ndarray:
        """Read color frame from video at specific index.

        Args:
            frame_idx: Frame index.

        Returns:
            Color frame (BGR) or None if error.
        """
        # Re-open video and seek to frame
        cap = cv2.VideoCapture(str(self.config.video_path))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        cap.release()

        return frame if ret else None

    def _scale_frame(self, frame: np.ndarray, scale: float) -> np.ndarray:
        """Scale frame for processing.

        Args:
            frame: Original frame.
            scale: Scale factor (0-1).

        Returns:
            Scaled frame.
        """
        if scale >= 1.0:
            return frame

        height, width = frame.shape[:2]
        new_width = int(width * scale)
        new_height = int(height * scale)

        return cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)

    def _save_csv(self, raw_trajectory, smooth_trajectory) -> None:
        """Save trajectory coordinates to CSV file.

        Args:
            raw_trajectory: Raw trajectory array.
            smooth_trajectory: Smoothed trajectory array.
        """
        csv_path = self.config.output_dir / f"{self.video_name}_{self.timestamp}_path.csv"

        with open(csv_path, 'w') as f:
            # Write header
            f.write("frame,x,y,x_smoothed,y_smoothed\n")

            # Write data
            for i, (raw, smooth) in enumerate(zip(raw_trajectory, smooth_trajectory)):
                f.write(f"{i},{raw[0]:.2f},{raw[1]:.2f},{smooth[0]:.2f},{smooth[1]:.2f}\n")

        self.logger.info(f"CSV saved to {csv_path}")
