"""Configuration constants for live visualization mode.

All visual parameters are collected here for easy customization.
"""

from typing import Tuple


class LiveConfig:
    """Configuration constants for live visualization.

    All parameters can be easily modified here to customize the appearance
    of the live visualization without changing the code logic.
    """

    # ============ RADAR SETTINGS ============

    # Radar dimensions
    RADAR_DEFAULT_SIZE: int = 200  # Default radar size in pixels
    RADAR_MIN_SIZE: int = 100      # Minimum radar size
    RADAR_MAX_SIZE: int = 500      # Maximum radar size

    # Radar background
    RADAR_BG_COLOR: Tuple[int, int, int] = (50, 50, 50)  # Dark gray (BGR)
    RADAR_BG_ALPHA: float = 0.7  # Background opacity (0.0 - 1.0)

    # Radar border
    RADAR_BORDER_COLOR: Tuple[int, int, int] = (0, 0, 0)  # Black (BGR)
    RADAR_BORDER_THICKNESS: int = 2
    RADAR_BORDER_RADIUS: int = 0  # 0 = sharp corners, >0 = rounded

    # Radar margins
    RADAR_MARGIN_X: int = 20  # Distance from screen edge (horizontal)
    RADAR_MARGIN_Y: int = 20  # Distance from screen edge (vertical)
    RADAR_INTERNAL_PADDING: int = 15  # Padding inside radar

    # ============ TRAJECTORY SETTINGS ============

    # Trajectory line
    TRAJECTORY_COLOR: Tuple[int, int, int] = (0, 255, 0)  # Green (BGR)
    TRAJECTORY_THICKNESS: int = 2
    TRAJECTORY_FADE: bool = False  # Gradient fade for old points (not implemented yet)

    # Current position marker
    CURRENT_POS_COLOR: Tuple[int, int, int] = (0, 0, 255)  # Red (BGR)
    CURRENT_POS_RADIUS: int = 5
    CURRENT_POS_THICKNESS: int = -1  # -1 = filled circle

    # Start position marker
    START_POS_COLOR: Tuple[int, int, int] = (0, 255, 0)  # Green (BGR)
    START_POS_RADIUS: int = 4
    START_POS_THICKNESS: int = -1  # -1 = filled circle

    # Direction arrow (optional)
    SHOW_DIRECTION_ARROW: bool = True
    DIRECTION_ARROW_COLOR: Tuple[int, int, int] = (255, 255, 0)  # Cyan (BGR)
    DIRECTION_ARROW_LENGTH: int = 15
    DIRECTION_ARROW_THICKNESS: int = 2

    # Smoothed trajectory (when enabled)
    SMOOTHED_COLOR: Tuple[int, int, int] = (255, 165, 0)  # Orange (BGR)
    SMOOTHED_THICKNESS: int = 2

    # ============ GRID SETTINGS ============

    SHOW_GRID: bool = True
    GRID_COLOR: Tuple[int, int, int] = (80, 80, 80)  # Light gray (BGR)
    GRID_THICKNESS: int = 1
    GRID_DIVISIONS: int = 4  # Number of grid divisions

    # ============ INFO OVERLAY SETTINGS ============

    # Info background
    INFO_BG_COLOR: Tuple[int, int, int] = (0, 0, 0)  # Black (BGR)
    INFO_BG_ALPHA: float = 0.5  # Background opacity
    INFO_PADDING: int = 10
    INFO_MARGIN_X: int = 10
    INFO_MARGIN_Y: int = 10

    # Info text
    INFO_FONT: int = 0  # cv2.FONT_HERSHEY_SIMPLEX
    INFO_FONT_SCALE: float = 0.5
    INFO_FONT_COLOR: Tuple[int, int, int] = (255, 255, 255)  # White (BGR)
    INFO_FONT_THICKNESS: int = 1
    INFO_LINE_SPACING: int = 25  # Pixels between lines

    # What to show in info
    SHOW_FRAME_COUNT: bool = True
    SHOW_FPS: bool = True
    SHOW_METHOD: bool = True
    SHOW_COORDINATES: bool = True
    SHOW_INSTRUCTIONS: bool = True

    # ============ WINDOW SETTINGS ============

    WINDOW_NAME: str = "Drone Path Reconstruction - Live"
    WINDOW_DEFAULT_MAX_WIDTH: int = 1280  # Maximum window width
    WINDOW_DEFAULT_MAX_HEIGHT: int = 720  # Maximum window height

    # ============ PERFORMANCE SETTINGS ============

    # Display update frequency
    DISPLAY_UPDATE_EVERY_N_FRAMES: int = 1  # Update display every N frames
    RADAR_UPDATE_EVERY_N_FRAMES: int = 1    # Update radar every N frames

    # OpenCV waitKey delay (milliseconds)
    WAITKEY_DELAY: int = 1  # 1ms = maximum speed, 33ms ≈ 30fps

    # Processing scale for optical flow (to improve speed)
    PROCESSING_SCALE_DEFAULT: float = 1.0  # 1.0 = original, 0.5 = half resolution

    # ============ KEYBOARD CONTROLS ============

    KEY_QUIT: Tuple[int, ...] = (ord('q'), 27)  # 'q' or ESC
    KEY_PAUSE: Tuple[int, ...] = (ord('p'), ord(' '))  # 'p' or SPACE
    KEY_SAVE: Tuple[int, ...] = (ord('s'),)
    KEY_TOGGLE_RADAR: Tuple[int, ...] = (ord('r'),)
    KEY_INCREASE_RADAR: Tuple[int, ...] = (ord('+'), ord('='))
    KEY_DECREASE_RADAR: Tuple[int, ...] = (ord('-'), ord('_'))
    KEY_HELP: Tuple[int, ...] = (ord('h'),)
    KEY_TOGGLE_INFO: Tuple[int, ...] = (ord('i'),)

    # ============ HELP TEXT ============

    HELP_TEXT: str = """
    === KEYBOARD CONTROLS ===
    q / ESC  - Quit
    p / SPACE - Pause/Resume
    s        - Save current frame
    r        - Toggle radar
    + / -    - Resize radar
    h        - Toggle help
    i        - Toggle info
    """

    # ============ FINAL FRAME SETTINGS ============

    FINAL_FRAME_TEXT: str = "=== VIDEO COMPLETE === Press any key to exit"
    FINAL_FRAME_TEXT_COLOR: Tuple[int, int, int] = (0, 255, 0)  # Green
    FINAL_FRAME_FONT_SCALE: float = 1.0
    FINAL_FRAME_THICKNESS: int = 2
