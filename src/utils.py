"""Utility functions for logging and argument parsing."""

from pathlib import Path
import argparse
import logging
import sys


# Constants
DEFAULT_OUTPUT_DIR = Path("./output")
DEFAULT_METHOD = "farneback"
DEFAULT_SMOOTH_WINDOW = 10
DEFAULT_STEP = 1


def setup_logging(log_file: Path) -> None:
    """Configure dual logging (console + file).

    Args:
        log_file: Path to log file.
    """
    # Create formatters
    console_formatter = logging.Formatter('%(levelname)s - %(message)s')
    file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Console handler (INFO level)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)

    # File handler (DEBUG level)
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments.

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        description='Reconstruct drone flight path from video using optical flow',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with Farneback
  python main.py --video video.mp4

  # Using Lucas-Kanade with custom smoothing
  python main.py --video video.mp4 --method lucas-kanade --smooth-window 15

  # Process every 5th frame, save only
  python main.py --video video.mp4 --step 5 --no-show

  # Live mode with real-time visualization
  python main.py --video video.mp4 --live --method lucas-kanade

  # Live mode with custom radar settings
  python main.py --video video.mp4 --live --radar-size 300 --radar-position bottom-right
        """
    )

    # Basic arguments
    parser.add_argument('--video', type=str, required=True,
                       help='Path to input video file')
    parser.add_argument('--method', type=str, default=DEFAULT_METHOD,
                       choices=['farneback', 'lucas-kanade'],
                       help=f'Optical flow method (default: {DEFAULT_METHOD})')
    parser.add_argument('--output', type=str, default=str(DEFAULT_OUTPUT_DIR),
                       help=f'Output directory (default: {DEFAULT_OUTPUT_DIR})')
    parser.add_argument('--smooth-window', type=int, default=DEFAULT_SMOOTH_WINDOW,
                       help=f'Smoothing window size (default: {DEFAULT_SMOOTH_WINDOW})')
    parser.add_argument('--step', type=int, default=DEFAULT_STEP,
                       help=f'Process every Nth frame (default: {DEFAULT_STEP})')
    parser.add_argument('--no-show', action='store_true',
                       help="Don't display plot, only save")

    # Live mode arguments
    live_group = parser.add_argument_group('live mode options')
    live_group.add_argument('--live', action='store_true',
                           help='Enable live visualization mode with real-time video and trajectory radar')
    live_group.add_argument('--radar-size', type=int, default=200,
                           help='Size of trajectory radar in pixels (default: 200, min: 100, max: 500)')
    live_group.add_argument('--radar-position', type=str, default='top-right',
                           choices=['top-right', 'top-left', 'bottom-right', 'bottom-left'],
                           help='Position of radar overlay (default: top-right)')
    live_group.add_argument('--info-position', type=str, default='top-left',
                           choices=['top-left', 'top-right', 'bottom-left', 'bottom-right'],
                           help='Position of info overlay (default: top-left)')
    live_group.add_argument('--max-window-width', type=int, default=1280,
                           help='Maximum window width for display (default: 1280)')
    live_group.add_argument('--max-window-height', type=int, default=720,
                           help='Maximum window height for display (default: 720)')
    live_group.add_argument('--processing-scale', type=float, default=1.0,
                           help='Scale factor for optical flow processing (0.5 = half resolution, faster; default: 1.0)')
    live_group.add_argument('--live-show-smoothed', action='store_true',
                           help='Show smoothed trajectory in live mode (may cause lag)')

    args = parser.parse_args()

    # Validate arguments
    if args.live and args.no_show:
        parser.error("--live and --no-show are incompatible (live mode requires display)")

    if args.radar_size < 100 or args.radar_size > 500:
        parser.error("--radar-size must be between 100 and 500")

    if args.processing_scale <= 0 or args.processing_scale > 1:
        parser.error("--processing-scale must be between 0 and 1")

    return args
