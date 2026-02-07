"""Live visualization for drone path reconstruction."""

from typing import Tuple, Optional
import logging
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from .live_config import LiveConfig


class LiveVisualizer:
    """Real-time visualization of video processing with trajectory radar."""

    def __init__(
        self,
        radar_size: int = None,
        radar_position: str = 'top-right',
        info_position: str = 'top-left',
        max_window_width: int = None,
        max_window_height: int = None,
        processing_scale: float = None,
        show_smoothed: bool = False,
        output_dir: Path = None
    ):
        """Initialize live visualizer.

        Args:
            radar_size: Size of radar in pixels (default from LiveConfig).
            radar_position: Position of radar ('top-right', 'top-left', 'bottom-right', 'bottom-left').
            info_position: Position of info overlay ('top-left', 'top-right', 'bottom-left', 'bottom-right').
            max_window_width: Maximum window width.
            max_window_height: Maximum window height.
            processing_scale: Scale factor for optical flow processing.
            show_smoothed: Whether to show smoothed trajectory in live mode.
            output_dir: Directory to save frames when 's' is pressed.
        """
        self.logger = logging.getLogger(self.__class__.__name__)

        # Configuration
        self.radar_size = radar_size or LiveConfig.RADAR_DEFAULT_SIZE
        self.radar_position = radar_position
        self.info_position = info_position
        self.max_window_width = max_window_width or LiveConfig.WINDOW_DEFAULT_MAX_WIDTH
        self.max_window_height = max_window_height or LiveConfig.WINDOW_DEFAULT_MAX_HEIGHT
        self.processing_scale = processing_scale or LiveConfig.PROCESSING_SCALE_DEFAULT
        self.show_smoothed = show_smoothed
        self.output_dir = output_dir

        # State
        self.paused = False
        self.show_radar = True
        self.show_info = True
        self.show_help = False
        self.frame_count = 0
        self.fps = 0.0
        self.last_fps_update = datetime.now()
        self.fps_frame_count = 0

        # Create window
        cv2.namedWindow(LiveConfig.WINDOW_NAME, cv2.WINDOW_NORMAL)

        self.logger.info(f"Live visualizer initialized: radar={self.radar_size}px, position={self.radar_position}")

    def update(
        self,
        frame: np.ndarray,
        trajectory: np.ndarray,
        smoothed_trajectory: Optional[np.ndarray] = None,
        method: str = "farneback",
        total_frames: int = 0
    ) -> bool:
        """Update visualization with new frame and trajectory.

        Args:
            frame: Current video frame (BGR).
            trajectory: Raw trajectory points array (N, 2).
            smoothed_trajectory: Smoothed trajectory points (optional).
            method: Optical flow method name.
            total_frames: Total number of frames in video.

        Returns:
            True to continue processing, False to stop.
        """
        self.frame_count += 1

        # Handle pause
        if self.paused:
            return self._handle_pause()

        # Update FPS
        self._update_fps()

        # Scale frame if needed for display
        display_frame = self._scale_frame_for_display(frame)

        # Create radar
        if self.show_radar and len(trajectory) > 1:
            radar = self._create_radar(trajectory, smoothed_trajectory)
            display_frame = self._overlay_radar(display_frame, radar)

        # Add info overlay
        if self.show_info:
            current_pos = trajectory[-1] if len(trajectory) > 0 else (0, 0)
            display_frame = self._overlay_info(
                display_frame,
                method,
                total_frames,
                current_pos
            )

        # Add help overlay
        if self.show_help:
            display_frame = self._overlay_help(display_frame)

        # Show frame
        cv2.imshow(LiveConfig.WINDOW_NAME, display_frame)

        # Handle keyboard input
        return self._handle_keyboard(display_frame)

    def show_final_frame(
        self,
        frame: np.ndarray,
        trajectory: np.ndarray,
        smoothed_trajectory: Optional[np.ndarray] = None
    ) -> None:
        """Show final frame and wait for user action.

        Args:
            frame: Final video frame.
            trajectory: Complete trajectory.
            smoothed_trajectory: Complete smoothed trajectory (optional).
        """
        # Scale frame
        display_frame = self._scale_frame_for_display(frame)

        # Add radar
        if len(trajectory) > 1:
            radar = self._create_radar(trajectory, smoothed_trajectory)
            display_frame = self._overlay_radar(display_frame, radar)

        # Add completion message
        text = LiveConfig.FINAL_FRAME_TEXT
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = LiveConfig.FINAL_FRAME_FONT_SCALE
        thickness = LiveConfig.FINAL_FRAME_THICKNESS
        color = LiveConfig.FINAL_FRAME_TEXT_COLOR

        # Get text size for centering
        (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
        x = (display_frame.shape[1] - text_width) // 2
        y = display_frame.shape[0] - 50

        # Draw text with background
        cv2.rectangle(
            display_frame,
            (x - 10, y - text_height - 10),
            (x + text_width + 10, y + baseline + 10),
            (0, 0, 0),
            -1
        )
        cv2.putText(display_frame, text, (x, y), font, font_scale, color, thickness)

        # Show and wait
        cv2.imshow(LiveConfig.WINDOW_NAME, display_frame)
        self.logger.info("Video complete. Waiting for user input...")
        cv2.waitKey(0)

    def close(self) -> None:
        """Close visualization window."""
        cv2.destroyAllWindows()
        self.logger.info("Live visualizer closed")

    def _scale_frame_for_display(self, frame: np.ndarray) -> np.ndarray:
        """Scale frame to fit window constraints.

        Args:
            frame: Original frame.

        Returns:
            Scaled frame.
        """
        height, width = frame.shape[:2]

        # Calculate scale factor
        scale_w = self.max_window_width / width
        scale_h = self.max_window_height / height
        scale = min(scale_w, scale_h, 1.0)  # Don't upscale

        if scale < 1.0:
            new_width = int(width * scale)
            new_height = int(height * scale)
            return cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)

        return frame.copy()

    def _create_radar(
        self,
        trajectory: np.ndarray,
        smoothed_trajectory: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """Create radar visualization of trajectory.

        Args:
            trajectory: Raw trajectory points.
            smoothed_trajectory: Smoothed trajectory points (optional).

        Returns:
            Radar image (BGRA with alpha channel).
        """
        # Create radar canvas with alpha channel
        radar = np.zeros((self.radar_size, self.radar_size, 4), dtype=np.uint8)

        # Fill background
        bg_color = LiveConfig.RADAR_BG_COLOR + (int(LiveConfig.RADAR_BG_ALPHA * 255),)
        radar[:] = bg_color

        # Draw grid
        if LiveConfig.SHOW_GRID:
            self._draw_grid(radar)

        # Scale trajectory to fit radar
        scaled_traj = self._scale_trajectory_to_radar(trajectory)

        # Draw smoothed trajectory if available and enabled
        if self.show_smoothed and smoothed_trajectory is not None and len(smoothed_trajectory) > 1:
            scaled_smooth = self._scale_trajectory_to_radar(smoothed_trajectory)
            cv2.polylines(
                radar,
                [scaled_smooth],
                False,
                LiveConfig.SMOOTHED_COLOR + (255,),
                LiveConfig.SMOOTHED_THICKNESS,
                cv2.LINE_AA
            )

        # Draw raw trajectory
        if len(scaled_traj) > 1:
            cv2.polylines(
                radar,
                [scaled_traj],
                False,
                LiveConfig.TRAJECTORY_COLOR + (255,),
                LiveConfig.TRAJECTORY_THICKNESS,
                cv2.LINE_AA
            )

        # Draw start point
        if len(scaled_traj) > 0:
            start_pt = tuple(scaled_traj[0])
            cv2.circle(
                radar,
                start_pt,
                LiveConfig.START_POS_RADIUS,
                LiveConfig.START_POS_COLOR + (255,),
                LiveConfig.START_POS_THICKNESS
            )

        # Draw current position
        if len(scaled_traj) > 0:
            current_pt = tuple(scaled_traj[-1])
            cv2.circle(
                radar,
                current_pt,
                LiveConfig.CURRENT_POS_RADIUS,
                LiveConfig.CURRENT_POS_COLOR + (255,),
                LiveConfig.CURRENT_POS_THICKNESS
            )

            # Draw direction arrow
            if LiveConfig.SHOW_DIRECTION_ARROW and len(scaled_traj) > 1:
                prev_pt = tuple(scaled_traj[-2])
                self._draw_arrow(radar, prev_pt, current_pt)

        # Draw border
        cv2.rectangle(
            radar,
            (0, 0),
            (self.radar_size - 1, self.radar_size - 1),
            LiveConfig.RADAR_BORDER_COLOR + (255,),
            LiveConfig.RADAR_BORDER_THICKNESS
        )

        return radar

    def _draw_grid(self, radar: np.ndarray) -> None:
        """Draw grid on radar.

        Args:
            radar: Radar image to draw on.
        """
        divisions = LiveConfig.GRID_DIVISIONS
        step = self.radar_size // divisions

        for i in range(1, divisions):
            pos = i * step
            # Vertical lines
            cv2.line(
                radar,
                (pos, 0),
                (pos, self.radar_size),
                LiveConfig.GRID_COLOR + (255,),
                LiveConfig.GRID_THICKNESS
            )
            # Horizontal lines
            cv2.line(
                radar,
                (0, pos),
                (self.radar_size, pos),
                LiveConfig.GRID_COLOR + (255,),
                LiveConfig.GRID_THICKNESS
            )

    def _draw_arrow(self, radar: np.ndarray, pt1: Tuple[int, int], pt2: Tuple[int, int]) -> None:
        """Draw direction arrow on radar.

        Args:
            radar: Radar image.
            pt1: Start point.
            pt2: End point.
        """
        # Calculate direction
        dx = pt2[0] - pt1[0]
        dy = pt2[1] - pt1[1]
        length = np.sqrt(dx**2 + dy**2)

        if length > 0:
            # Normalize and scale
            dx = dx / length * LiveConfig.DIRECTION_ARROW_LENGTH
            dy = dy / length * LiveConfig.DIRECTION_ARROW_LENGTH

            # Arrow end point
            arrow_end = (int(pt2[0] + dx), int(pt2[1] + dy))

            cv2.arrowedLine(
                radar,
                pt2,
                arrow_end,
                LiveConfig.DIRECTION_ARROW_COLOR + (255,),
                LiveConfig.DIRECTION_ARROW_THICKNESS,
                tipLength=0.3
            )

    def _scale_trajectory_to_radar(self, trajectory: np.ndarray) -> np.ndarray:
        """Scale trajectory to fit radar dimensions.

        Args:
            trajectory: Original trajectory points.

        Returns:
            Scaled trajectory points for radar.
        """
        if len(trajectory) == 0:
            return np.array([], dtype=np.int32)

        # Find bounds
        min_x, max_x = trajectory[:, 0].min(), trajectory[:, 0].max()
        min_y, max_y = trajectory[:, 1].min(), trajectory[:, 1].max()

        # Calculate scale to fit in radar (with padding)
        padding = LiveConfig.RADAR_INTERNAL_PADDING
        available_size = self.radar_size - 2 * padding

        width = max_x - min_x
        height = max_y - min_y

        if width == 0 and height == 0:
            # Single point
            center = self.radar_size // 2
            return np.array([[center, center]], dtype=np.int32)

        # Scale to fit (maintaining aspect ratio)
        scale_x = available_size / (width + 1)
        scale_y = available_size / (height + 1)
        scale = min(scale_x, scale_y)

        # Apply scale and center
        scaled = (trajectory - [min_x, min_y]) * scale + padding

        # Flip Y axis (trajectory has Y-up, image has Y-down)
        scaled[:, 1] = self.radar_size - scaled[:, 1]

        return scaled.astype(np.int32)

    def _overlay_radar(self, frame: np.ndarray, radar: np.ndarray) -> np.ndarray:
        """Overlay radar on frame.

        Args:
            frame: Video frame.
            radar: Radar image with alpha channel.

        Returns:
            Frame with radar overlay.
        """
        frame_h, frame_w = frame.shape[:2]

        # Calculate radar position
        if self.radar_position == 'top-right':
            x = frame_w - self.radar_size - LiveConfig.RADAR_MARGIN_X
            y = LiveConfig.RADAR_MARGIN_Y
        elif self.radar_position == 'top-left':
            x = LiveConfig.RADAR_MARGIN_X
            y = LiveConfig.RADAR_MARGIN_Y
        elif self.radar_position == 'bottom-right':
            x = frame_w - self.radar_size - LiveConfig.RADAR_MARGIN_X
            y = frame_h - self.radar_size - LiveConfig.RADAR_MARGIN_Y
        else:  # bottom-left
            x = LiveConfig.RADAR_MARGIN_X
            y = frame_h - self.radar_size - LiveConfig.RADAR_MARGIN_Y

        # Ensure radar fits in frame
        x = max(0, min(x, frame_w - self.radar_size))
        y = max(0, min(y, frame_h - self.radar_size))

        # Extract region of interest
        roi = frame[y:y + self.radar_size, x:x + self.radar_size]

        # Blend radar with frame using alpha channel
        radar_bgr = radar[:, :, :3]
        radar_alpha = radar[:, :, 3:4] / 255.0

        blended = (roi * (1 - radar_alpha) + radar_bgr * radar_alpha).astype(np.uint8)

        # Place blended region back
        frame[y:y + self.radar_size, x:x + self.radar_size] = blended

        return frame

    def _overlay_info(
        self,
        frame: np.ndarray,
        method: str,
        total_frames: int,
        current_pos: Tuple[float, float]
    ) -> np.ndarray:
        """Overlay info text on frame.

        Args:
            frame: Video frame.
            method: Optical flow method.
            total_frames: Total frames in video.
            current_pos: Current position (x, y).

        Returns:
            Frame with info overlay.
        """
        lines = []

        if LiveConfig.SHOW_FRAME_COUNT:
            lines.append(f"Frame: {self.frame_count}/{total_frames}")

        if LiveConfig.SHOW_FPS:
            lines.append(f"FPS: {self.fps:.1f}")

        if LiveConfig.SHOW_METHOD:
            lines.append(f"Method: {method}")

        if LiveConfig.SHOW_COORDINATES:
            lines.append(f"Position: ({current_pos[0]:.1f}, {current_pos[1]:.1f})")

        if LiveConfig.SHOW_INSTRUCTIONS:
            lines.append("Press 'h' for help")

        if not lines:
            return frame

        # Calculate text block size
        font = LiveConfig.INFO_FONT
        font_scale = LiveConfig.INFO_FONT_SCALE
        thickness = LiveConfig.INFO_FONT_THICKNESS
        line_spacing = LiveConfig.INFO_LINE_SPACING

        max_width = 0
        for line in lines:
            (w, h), _ = cv2.getTextSize(line, font, font_scale, thickness)
            max_width = max(max_width, w)

        block_width = max_width + 2 * LiveConfig.INFO_PADDING
        block_height = len(lines) * line_spacing + 2 * LiveConfig.INFO_PADDING

        # Calculate position
        frame_h, frame_w = frame.shape[:2]

        if self.info_position == 'top-left':
            x = LiveConfig.INFO_MARGIN_X
            y = LiveConfig.INFO_MARGIN_Y
        elif self.info_position == 'top-right':
            x = frame_w - block_width - LiveConfig.INFO_MARGIN_X
            y = LiveConfig.INFO_MARGIN_Y
        elif self.info_position == 'bottom-left':
            x = LiveConfig.INFO_MARGIN_X
            y = frame_h - block_height - LiveConfig.INFO_MARGIN_Y
        else:  # bottom-right
            x = frame_w - block_width - LiveConfig.INFO_MARGIN_X
            y = frame_h - block_height - LiveConfig.INFO_MARGIN_Y

        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (x, y),
            (x + block_width, y + block_height),
            LiveConfig.INFO_BG_COLOR,
            -1
        )
        cv2.addWeighted(overlay, LiveConfig.INFO_BG_ALPHA, frame, 1 - LiveConfig.INFO_BG_ALPHA, 0, frame)

        # Draw text
        text_x = x + LiveConfig.INFO_PADDING
        text_y = y + LiveConfig.INFO_PADDING + 15

        for i, line in enumerate(lines):
            cv2.putText(
                frame,
                line,
                (text_x, text_y + i * line_spacing),
                font,
                font_scale,
                LiveConfig.INFO_FONT_COLOR,
                thickness,
                cv2.LINE_AA
            )

        return frame

    def _overlay_help(self, frame: np.ndarray) -> np.ndarray:
        """Overlay help text on frame.

        Args:
            frame: Video frame.

        Returns:
            Frame with help overlay.
        """
        lines = LiveConfig.HELP_TEXT.strip().split('\n')

        # Calculate text block size
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 1
        line_spacing = 25
        padding = 20

        max_width = 0
        for line in lines:
            (w, h), _ = cv2.getTextSize(line, font, font_scale, thickness)
            max_width = max(max_width, w)

        block_width = max_width + 2 * padding
        block_height = len(lines) * line_spacing + 2 * padding

        # Center the help block
        frame_h, frame_w = frame.shape[:2]
        x = (frame_w - block_width) // 2
        y = (frame_h - block_height) // 2

        # Draw background
        cv2.rectangle(frame, (x, y), (x + block_width, y + block_height), (0, 0, 0), -1)
        cv2.rectangle(frame, (x, y), (x + block_width, y + block_height), (255, 255, 255), 2)

        # Draw text
        text_x = x + padding
        text_y = y + padding + 20

        for i, line in enumerate(lines):
            cv2.putText(
                frame,
                line,
                (text_x, text_y + i * line_spacing),
                font,
                font_scale,
                (255, 255, 255),
                thickness,
                cv2.LINE_AA
            )

        return frame

    def _handle_keyboard(self, current_frame: np.ndarray) -> bool:
        """Handle keyboard input.

        Args:
            current_frame: Current display frame (for saving).

        Returns:
            True to continue, False to quit.
        """
        key = cv2.waitKey(LiveConfig.WAITKEY_DELAY) & 0xFF

        # Quit
        if key in LiveConfig.KEY_QUIT:
            self.logger.info("User requested quit")
            return False

        # Pause
        if key in LiveConfig.KEY_PAUSE:
            self.paused = True
            self.logger.info("Paused")
            return True

        # Save frame
        if key in LiveConfig.KEY_SAVE:
            self._save_frame(current_frame)
            return True

        # Toggle radar
        if key in LiveConfig.KEY_TOGGLE_RADAR:
            self.show_radar = not self.show_radar
            self.logger.info(f"Radar: {'ON' if self.show_radar else 'OFF'}")
            return True

        # Increase radar size
        if key in LiveConfig.KEY_INCREASE_RADAR:
            self.radar_size = min(self.radar_size + 50, LiveConfig.RADAR_MAX_SIZE)
            self.logger.info(f"Radar size: {self.radar_size}px")
            return True

        # Decrease radar size
        if key in LiveConfig.KEY_DECREASE_RADAR:
            self.radar_size = max(self.radar_size - 50, LiveConfig.RADAR_MIN_SIZE)
            self.logger.info(f"Radar size: {self.radar_size}px")
            return True

        # Toggle help
        if key in LiveConfig.KEY_HELP:
            self.show_help = not self.show_help
            return True

        # Toggle info
        if key in LiveConfig.KEY_TOGGLE_INFO:
            self.show_info = not self.show_info
            self.logger.info(f"Info: {'ON' if self.show_info else 'OFF'}")
            return True

        return True

    def _handle_pause(self) -> bool:
        """Handle paused state.

        Returns:
            True to continue, False to quit.
        """
        key = cv2.waitKey(100) & 0xFF

        # Quit
        if key in LiveConfig.KEY_QUIT:
            return False

        # Resume
        if key in LiveConfig.KEY_PAUSE:
            self.paused = False
            self.logger.info("Resumed")
            return True

        return True

    def _save_frame(self, frame: np.ndarray) -> None:
        """Save current frame to file.

        Args:
            frame: Frame to save.
        """
        if self.output_dir is None:
            self.logger.warning("Cannot save frame: output_dir not set")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.output_dir / f"live_frame_{timestamp}.png"

        cv2.imwrite(str(filename), frame)
        self.logger.info(f"Frame saved to {filename}")

    def _update_fps(self) -> None:
        """Update FPS calculation."""
        self.fps_frame_count += 1

        elapsed = (datetime.now() - self.last_fps_update).total_seconds()

        if elapsed >= 1.0:  # Update every second
            self.fps = self.fps_frame_count / elapsed
            self.fps_frame_count = 0
            self.last_fps_update = datetime.now()
