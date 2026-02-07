"""Progress tracking functionality."""

from datetime import datetime


class ProgressTracker:
    """Display progress during video processing."""

    def __init__(self, total: int, description: str = "Processing"):
        """Initialize progress tracker.

        Args:
            total: Total number of items.
            description: Description of task.
        """
        self.total = total
        self.description = description
        self.current = 0
        self.start_time = datetime.now()

    def update(self, n: int = 1) -> None:
        """Update progress.

        Args:
            n: Number of items completed.
        """
        self.current += n
        percentage = (self.current / self.total) * 100

        # Calculate ETA
        elapsed = (datetime.now() - self.start_time).total_seconds()
        if self.current > 0:
            eta_seconds = (elapsed / self.current) * (self.total - self.current)
            eta_str = f"{int(eta_seconds)}s"
        else:
            eta_str = "N/A"

        # Print progress bar
        bar_length = 40
        filled = int(bar_length * self.current / self.total)
        bar = '=' * filled + '-' * (bar_length - filled)

        print(f"\r{self.description}: [{bar}] {self.current}/{self.total} ({percentage:.1f}%) ETA: {eta_str}", end='', flush=True)

        if self.current >= self.total:
            print()  # New line when complete
