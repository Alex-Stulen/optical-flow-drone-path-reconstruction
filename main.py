#!/usr/bin/env python3
"""
Drone Path Reconstruction Tool

Reconstructs relative drone flight trajectory from video using optical flow.
"""

from pathlib import Path
from datetime import datetime
import logging
import sys

from src.config import Config
from src.utils import setup_logging, parse_arguments
from src.reconstructor import DronePathReconstructor


def main() -> None:
    """Main entry point."""
    # Parse arguments
    args = parse_arguments()

    # Create configuration
    config = Config(
        video_path=Path(args.video),
        method=args.method,
        output_dir=Path(args.output),
        smooth_window=args.smooth_window,
        step=args.step,
        no_show=args.no_show,
        live=args.live,
        radar_size=args.radar_size,
        radar_position=args.radar_position,
        info_position=args.info_position,
        max_window_width=args.max_window_width,
        max_window_height=args.max_window_height,
        processing_scale=args.processing_scale,
        live_show_smoothed=args.live_show_smoothed
    )

    # Create output directory
    config.output_dir.mkdir(parents=True, exist_ok=True)

    # Setup logging
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    video_name = config.video_path.stem
    log_file = config.output_dir / f"{video_name}_{timestamp}.log"
    setup_logging(log_file)

    logger = logging.getLogger("main")
    logger.info("=" * 60)
    logger.info("Drone Path Reconstruction Tool")
    logger.info("=" * 60)
    logger.info(f"Video: {config.video_path}")
    logger.info(f"Method: {config.method}")
    logger.info(f"Output: {config.output_dir}")
    logger.info(f"Smooth window: {config.smooth_window}")
    logger.info(f"Frame step: {config.step}")
    logger.info("=" * 60)

    try:
        # Run reconstruction
        reconstructor = DronePathReconstructor(config)
        reconstructor.process()

        logger.info("=" * 60)
        logger.info("SUCCESS: Trajectory reconstruction completed")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Error during processing: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
