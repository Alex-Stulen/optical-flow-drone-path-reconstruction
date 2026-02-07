"""Configuration dataclass for drone path reconstruction."""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    """Configuration for drone path reconstruction."""
    video_path: Path
    method: str
    output_dir: Path
    smooth_window: int
    step: int
    no_show: bool

    # Live mode settings
    live: bool = False
    radar_size: int = 200
    radar_position: str = 'top-right'
    info_position: str = 'top-left'
    max_window_width: int = 1280
    max_window_height: int = 720
    processing_scale: float = 1.0
    live_show_smoothed: bool = False
