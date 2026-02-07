"""Video reading functionality."""

from pathlib import Path
from typing import Iterator, Tuple
import logging

import cv2
import numpy as np


class VideoReader:
    """Read video frames efficiently."""

    def __init__(self, video_path: Path, step: int = 1):
        """Initialize video reader.

        Args:
            video_path: Path to video file.
            step: Process every Nth frame.

        Raises:
            FileNotFoundError: If video file doesn't exist.
            ValueError: If video cannot be opened or is empty.
        """
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        self.video_path = video_path
        self.step = step
        self.cap = cv2.VideoCapture(str(video_path))
        self.logger = logging.getLogger(self.__class__.__name__)

        if not self.cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")

        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        if self.total_frames == 0:
            raise ValueError(f"Video is empty: {video_path}")

        self.logger.info(f"Video loaded: {self.width}x{self.height}, {self.total_frames} frames @ {self.fps:.2f} fps")

    def __iter__(self) -> Iterator[Tuple[int, np.ndarray]]:
        """Iterate over video frames.

        Yields:
            Tuple of (frame_number, grayscale_frame).
        """
        frame_idx = 0

        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            if frame_idx % self.step == 0:
                # Convert to grayscale
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                yield (frame_idx, gray)

            frame_idx += 1

    def __del__(self):
        """Release video capture resource."""
        if hasattr(self, 'cap'):
            self.cap.release()
