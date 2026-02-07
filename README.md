# Drone Path Reconstruction Tool

A Python tool for reconstructing relative drone flight trajectories from video using optical flow algorithms. Analyzes frame-to-frame motion to estimate camera movement and visualizes the resulting 2D flight path.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![OpenCV](https://img.shields.io/badge/opencv-4.8+-green.svg)](https://opencv.org/)
[![License](https://img.shields.io/badge/license-Educational-orange.svg)](LICENSE)

## 🎯 Features

- **Dual Optical Flow Algorithms**: Farneback (dense) and Lucas-Kanade (sparse)
- **Two Processing Modes**:
  - **Batch Mode**: Process entire video and save results
  - **Live Mode**: Real-time visualization with trajectory radar overlay
- **Trajectory Smoothing**: Gaussian filtering for noise reduction
- **Multiple Output Formats**: PNG plots, CSV data, detailed logs
- **Performance Optimization**: Frame stepping for faster processing
- **Interactive Controls**: Keyboard shortcuts in live mode
- **Professional Visualizations**: Publication-ready plots with matplotlib

## 📋 Table of Contents

- [🔧 Pre-requirements](#pre-requirements)
- [📥 Installation](#installation)
- [🚀 Quick Start](#quick-start)
- [📖 Usage](#usage)
  - [Batch Mode](#batch-mode)
  - [Live Mode](#live-mode)
- [⚙️ CLI Arguments](#cli-arguments)
- [📁 Output Files](#output-files)
- [🔬 Algorithms](#algorithms)
- [⚡ Performance](#performance)
- [⚠️ Limitations](#limitations)
- [📚 Examples](#examples)
- [🔧 Troubleshooting](#troubleshooting)
- [🏗️ Architecture](#architecture)
- [📄 License](#license)

<a id="pre-requirements"></a>
## 🔧 Pre-requirements

### System Requirements
- **Python**: 3.8 or higher
- **Operating System**: Linux, macOS, or Windows
- **Display**: Required for live mode (GUI environment)
- **RAM**: Minimum 4GB (8GB+ recommended for large videos)
- **Storage**: Space for output files (~10MB per minute of video)

### Python Dependencies
- **opencv-python** (4.8.0+): Video processing and optical flow algorithms
- **numpy** (1.24.0+): Numerical operations and array handling
- **matplotlib** (3.7.0+): Trajectory visualization and plotting

All dependencies are listed in `requirements.txt`.

<a id="installation"></a>
## 📥 Installation

### 1. Clone or Download
```bash
cd /path/to/task_1/
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install opencv-python numpy matplotlib
```

### 3. Verify Installation
```bash
python main.py --help
```

You should see the help message with all available options.

<a id="quick-start"></a>
## 🚀 Quick Start

### Batch Mode (Basic)
Process video and save results:
```bash
python main.py --video video.mp4
```

### Live Mode (Interactive)
Real-time visualization with trajectory radar:
```bash
python main.py --video video.mp4 --live
```

### Fast Preview
Quick processing for testing:
```bash
python main.py --video video.mp4 --step 10 --no-show
```

<a id="usage"></a>
## 📖 Usage

### Batch Mode

Batch mode processes the entire video and generates output files without real-time display.

**Basic usage:**
```bash
python main.py --video video.mp4
```

**With custom parameters:**
```bash
python main.py --video video.mp4 \
  --method lucas-kanade \
  --step 5 \
  --smooth-window 15 \
  --output ./results
```

**Output:**
- Trajectory plot (PNG)
- Coordinate data (CSV)
- Processing log (LOG)

### Live Mode

Live mode provides real-time visualization with a video player and trajectory radar overlay (similar to mini-maps in video games).

**Activation:**
```bash
python main.py --video video.mp4 --live
```

#### Live Mode Features

**Visual Elements:**
- ✅ Real-time video playback
- ✅ Trajectory mini-map (radar) in corner
- ✅ Information overlay (FPS, frame count, position)
- ✅ Dynamic trajectory scaling
- ✅ Optional smoothed trajectory display

**Keyboard Controls:**
| Key | Action |
|-----|--------|
| `q`, `ESC` | Exit |
| `p`, `SPACE` | Pause/Resume |
| `s` | Save current frame |
| `r` | Toggle radar on/off |
| `+`, `=` | Increase radar size |
| `-`, `_` | Decrease radar size |
| `h` | Show/hide help |
| `i` | Show/hide info overlay |

**Live Mode Screenshots:**

<div align="center">
  <img src="examples/live/1.png" width="800" alt="Live Mode - Video with Radar">
  <p><i>Live mode with trajectory radar overlay and info panel</i></p>
</div>

<div align="center">
  <img src="examples/live/2.png" width="800" alt="Live Mode - Radar Close-up">
  <p><i>Trajectory radar showing flight path in real-time</i></p>
</div>

<div align="center">
  <img src="examples/live/3.png" width="800" alt="Live Mode - Different View">
  <p><i>Live mode with custom radar positioning</i></p>
</div>

#### Live Mode Examples

**Basic live mode:**
```bash
python main.py --video video.mp4 --live
```

**Fast live mode (Lucas-Kanade):**
```bash
python main.py --video video.mp4 --live --method lucas-kanade
```

**Accelerated processing:**
```bash
python main.py --video video.mp4 --live \
  --method lucas-kanade \
  --processing-scale 0.5
```
Processes at half resolution → 2-4x faster.

**Large radar, bottom-right position:**
```bash
python main.py --video video.mp4 --live \
  --radar-size 300 \
  --radar-position bottom-right
```

**With smoothing:**
```bash
python main.py --video video.mp4 --live \
  --live-show-smoothed \
  --smooth-window 15
```

**Full customization:**
```bash
python main.py --video video.mp4 --live \
  --method lucas-kanade \
  --radar-size 250 \
  --radar-position top-right \
  --info-position bottom-left \
  --processing-scale 0.7 \
  --max-window-width 1920 \
  --max-window-height 1080 \
  --step 2
```

<a id="cli-arguments"></a>
## ⚙️ CLI Arguments

### Basic Arguments

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `--video` | **Yes** | - | Path to input video file |
| `--method` | No | `farneback` | Optical flow method: `farneback` or `lucas-kanade` |
| `--output` | No | `./output` | Output directory |
| `--smooth-window` | No | `10` | Smoothing window size (frames) |
| `--step` | No | `1` | Process every Nth frame (1 = all frames) |
| `--no-show` | No | `False` | Don't display plot, only save |

### Live Mode Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--live` | `False` | Enable live visualization mode |
| `--radar-size` | `200` | Radar size in pixels (100-500) |
| `--radar-position` | `top-right` | Radar position: `top-right`, `top-left`, `bottom-right`, `bottom-left` |
| `--info-position` | `top-left` | Info overlay position (same options as radar) |
| `--max-window-width` | `1280` | Maximum window width for display |
| `--max-window-height` | `720` | Maximum window height for display |
| `--processing-scale` | `1.0` | Scale factor for optical flow processing (0.0-1.0) |
| `--live-show-smoothed` | `False` | Show smoothed trajectory in live mode (may cause lag) |

**Note:** `--live` and `--no-show` are incompatible.

<a id="output-files"></a>
## 📁 Output Files

All files are saved to the output directory with timestamps:

**Format**: `<video_name>_YYYYMMDD_HHMMSS_<suffix>`

### 1. Trajectory Plot (`*_path.png`)

PNG image showing:
- **Raw trajectory** (light gray, thin line): Unsmoothed detected motion
- **Smoothed trajectory** (blue, thick line): Filtered path
- **Start point** (green circle): Origin (0, 0)
- **End point** (red X): Final position
- **Grid and legend**: For reference

**Resolution**: 150 DPI, publication-ready

**Example Trajectory Plots:**

<div align="center">
  <img src="examples/test_lucas_kanade_step_10/video_20260207_135859_path.png" width="600" alt="Lucas-Kanade Trajectory">
  <p><i>Lucas-Kanade method with step=10 - Fast processing with good trajectory capture</i></p>
</div>

<div align="center">
  <img src="examples/test_farneback_step_30/video_20260207_142210_path.png" width="400" alt="Farneback Trajectory">
  <p><i>Farneback method with step=30 - Quick preview with accurate smoothed path</i></p>
</div>

### 2. Coordinate Data (`*_path.csv`)

CSV file with columns:
- `frame`: Frame index (0-based)
- `x`: Raw X coordinate (pixels)
- `y`: Raw Y coordinate (pixels)
- `x_smoothed`: Smoothed X coordinate (pixels)
- `y_smoothed`: Smoothed Y coordinate (pixels)

**Example:**
```csv
frame,x,y,x_smoothed,y_smoothed
0,0.00,0.00,0.00,0.00
1,2.45,-1.32,2.41,-1.29
2,5.12,-2.87,5.04,-2.81
...
```

### 3. Log File (`*.log`)

Detailed execution log containing:
- Video metadata (resolution, FPS, total frames)
- Processing parameters
- Progress updates
- Warnings and errors
- Timing information

### 4. Live Frame Captures

When saving frames in live mode (press `s`):
- **File**: `live_frame_YYYYMMDD_HHMMSS.png`
- **Location**: Output directory

<a id="algorithms"></a>
## 🔬 Algorithms

### Farneback (Dense Optical Flow)

**How it works:**
- Computes flow for **every pixel** in the frame
- Uses polynomial expansion of pixel neighborhoods
- Comprehensive scene motion capture

**Pros:**
- More accurate overall trajectory
- Works well with textured surfaces
- Robust to lighting changes

**Cons:**
- Computationally intensive
- Slower processing
- Higher memory usage

**Best for:**
- Smooth, steady flight over textured terrain
- High-accuracy requirements
- Final production results

**Parameters:**
```python
pyr_scale = 0.5       # Pyramid scale factor
levels = 3            # Number of pyramid levels
winsize = 15          # Averaging window size
iterations = 3        # Iterations per level
poly_n = 5           # Polynomial expansion size
poly_sigma = 1.2     # Gaussian sigma
```

### Lucas-Kanade (Sparse Optical Flow)

**How it works:**
- Tracks ~200 **specific feature points** (corners, edges)
- Uses pyramidal tracking algorithm
- Lightweight feature-based tracking

**Pros:**
- Faster processing (2-3x speed)
- Lower memory usage
- Clear feature visualization

**Cons:**
- Requires distinct features in scene
- May fail over uniform surfaces (sky, water)
- Less accurate with rapid motion

**Best for:**
- Quick previews and testing
- Structured environments with clear features
- Real-time or live processing

**Parameters:**
```python
max_corners = 200      # Maximum features to track
quality_level = 0.01   # Corner quality threshold
min_distance = 10      # Minimum pixel distance between features
```

### Algorithm Comparison

| Aspect | Farneback | Lucas-Kanade |
|--------|-----------|--------------|
| **Speed** | Slow | Fast (2-3x) |
| **Accuracy** | High | Medium |
| **Memory** | High | Low |
| **Feature dependency** | Low | High |
| **Best scenario** | Textured terrain | Structured scenes |
| **Processing (1920x1080)** | ~45-60 min | ~20-30 min |

<a id="performance"></a>
## ⚡ Performance

### Expected Speed

**Batch Mode** (video: 1920x1080, 30fps, ~19000 frames):

| Method | Step | Processing Time |
|--------|------|-----------------|
| Farneback | 1 | ~45-60 min |
| Farneback | 10 | ~4-5 min |
| Lucas-Kanade | 1 | ~20-30 min |
| Lucas-Kanade | 10 | ~2-3 min |

**Live Mode** (same video):

| Configuration | FPS | Lag |
|---------------|-----|-----|
| Farneback, scale=1.0 | 5-7 | High |
| Farneback, scale=0.5 | 15-20 | Medium |
| Lucas-Kanade, scale=1.0 | 10-15 | Medium |
| Lucas-Kanade, scale=0.5 | 25-30 | Low |

### Performance Optimization Tips

**For batch mode:**
1. Use `--step 10` for quick previews
2. Choose Lucas-Kanade for faster processing
3. Reduce smoothing window if not critical

**For live mode:**
1. **Use Lucas-Kanade:** `--method lucas-kanade`
2. **Reduce processing resolution:** `--processing-scale 0.5`
3. **Skip frames:** `--step 2`
4. **Disable smoothing:** Don't use `--live-show-smoothed`

**Fastest live mode:**
```bash
python main.py --video video.mp4 --live \
  --method lucas-kanade \
  --processing-scale 0.5 \
  --step 2
```

<a id="limitations"></a>
## ⚠️ Limitations

### 1. Drift Accumulation
- **Issue**: Errors accumulate over time (dead reckoning problem)
- **Impact**: Long videos show increasing inaccuracy
- **Mitigation**: Use shorter clips or process in segments

### 2. Scale Ambiguity
- **Issue**: No depth information available
- **Impact**: Cannot determine absolute distances
- **Result**: Trajectory shows relative motion in pixels, not meters

### 3. Rotation Not Captured
- **Issue**: Only translational motion (X, Y) is estimated
- **Impact**: Drone rotation (yaw, pitch, roll) not represented
- **Limitation**: 2D trajectory only

### 4. Assumes Dominant Translation
- **Issue**: Algorithm assumes primarily translational motion
- **Fails during**:
  - Rapid spinning or rotation
  - Close proximity to objects (parallax)
  - Sudden altitude changes

### 5. Feature Dependency (Lucas-Kanade)
- **Issue**: Requires trackable features
- **Poor performance over**:
  - Clear sky (no features)
  - Uniform surfaces (ocean, desert)
  - Low-light conditions

### 6. Not Real-time (Live Mode)
- **Issue**: Processing slower than 30fps
- **Result**: Delayed playback, not strict real-time
- **Note**: Still useful for interactive exploration

### 7. No Absolute Positioning
- **Issue**: No GPS or external reference
- **Cannot determine**:
  - Geographic location
  - True distance traveled
  - Absolute altitude

<a id="examples"></a>
## 📚 Examples

### Scenario 1: Quick Preview
Fast overview of trajectory:
```bash
python main.py --video video.mp4 \
  --method lucas-kanade \
  --step 10 \
  --no-show
```
**Result**: ~2-3 minutes, basic trajectory

### Scenario 2: High Quality Output
Maximum accuracy for final results:
```bash
python main.py --video video.mp4 \
  --method farneback \
  --step 1 \
  --smooth-window 20
```
**Result**: ~45-60 minutes, publication-quality

### Scenario 3: Interactive Exploration
Real-time visualization with full control:
```bash
python main.py --video video.mp4 --live \
  --method lucas-kanade \
  --radar-size 250 \
  --processing-scale 0.7
```
**Result**: Interactive playback, ~15-20 FPS

### Scenario 4: Presentation Mode
Large display for audience:
```bash
python main.py --video video.mp4 --live \
  --radar-size 300 \
  --radar-position bottom-right \
  --max-window-width 1920
```
**Result**: Full screen visualization

### Scenario 5: Batch Processing
Automated processing without display:
```bash
python main.py --video video.mp4 \
  --method lucas-kanade \
  --step 5 \
  --output ./results \
  --no-show
```
**Result**: Saved files, no GUI needed

<a id="troubleshooting"></a>
## 🔧 Troubleshooting

### Problem: "No features detected" (Lucas-Kanade)
**Solution:**
- Switch to Farneback: `--method farneback`
- Video may lack features (sky, water, uniform surfaces)

### Problem: Erratic/noisy trajectory
**Solution:**
- Increase smoothing: `--smooth-window 20`
- Check video quality (compression artifacts)
- Try different algorithm

### Problem: Slow processing
**Solution:**
- Use Lucas-Kanade: `--method lucas-kanade`
- Skip frames: `--step 5`
- Reduce resolution before processing

### Problem: Plot doesn't display
**Solution:**
- Use `--no-show` to save without displaying
- Check matplotlib backend configuration
- Verify display environment (X11, etc.)

### Problem: "Video cannot be opened"
**Solution:**
- Verify file path
- Check video codec compatibility
- Re-encode: `ffmpeg -i input.mp4 -c:v libx264 output.mp4`

### Problem: Live mode very slow / high lag
**Solution:**
```bash
python main.py --video video.mp4 --live \
  --method lucas-kanade \
  --processing-scale 0.5 \
  --step 2
```

### Problem: Live window doesn't appear
**Solution:**
- Check display environment (not SSH session)
- Verify `DISPLAY` variable
- Test batch mode first

### Problem: "--live and --no-show are incompatible"
**Solution:**
- Remove `--no-show` flag when using `--live`

<a id="architecture"></a>
## 🏗️ Architecture

### Project Structure

```
task_1/
├── main.py                    # Entry point
├── src/                       # Source package
│   ├── __init__.py           # Package initialization
│   ├── config.py             # Configuration dataclass
│   ├── optical_flow.py       # Optical flow algorithms
│   ├── video_reader.py       # Video reading
│   ├── trajectory.py         # Trajectory estimation & smoothing
│   ├── plotter.py            # Visualization
│   ├── progress.py           # Progress tracking
│   ├── reconstructor.py      # Main orchestrator
│   ├── live_config.py        # Live mode visual constants
│   ├── live_visualizer.py    # Live mode visualization
│   └── utils.py              # Utilities (logging, args)
├── requirements.txt          # Dependencies
├── README.md                 # This file
```

### Processing Pipeline

```
Video File (.mp4)
    ↓
[VideoReader] → Grayscale frames
    ↓
[OpticalFlowEstimator] → Motion vectors (dx, dy)
    ↓
[TrajectoryEstimator] → Accumulated path
    ↓
[TrajectorySmoother] → Gaussian-filtered path
    ↓
[TrajectoryPlotter] → PNG visualization
    ↓
[CSV Export] → Coordinate data
```

**Live Mode Pipeline:**
```
Video File (.mp4)
    ↓
[VideoReader] → Grayscale frames (for flow) + Color frames (for display)
    ↓
[OpticalFlowEstimator] → Motion vectors
    ↓
[TrajectoryEstimator] → Real-time path accumulation
    ↓
[LiveVisualizer] → Real-time rendering
    │
    ├─→ Video display
    ├─→ Trajectory radar
    ├─→ Info overlay
    └─→ Keyboard controls
    ↓
[Save on exit] → PNG, CSV, LOG
```

## 🔌 Extending the Tool

### Adding a New Optical Flow Algorithm

1. **Create estimator class** in `src/optical_flow.py`:
```python
class MyFlowEstimator(OpticalFlowEstimator):
    def estimate_flow(self, prev_frame, curr_frame):
        # Your implementation
        dx, dy = my_algorithm(prev_frame, curr_frame)
        return (dx, dy)
```

2. **Register in reconstructor** in `src/reconstructor.py`:
```python
elif config.method == "my-method":
    self.flow_estimator = MyFlowEstimator()
```

3. **Add CLI option** in `src/utils.py`:
```python
parser.add_argument('--method', choices=['farneback', 'lucas-kanade', 'my-method'])
```

<a id="license"></a>
## 📄 License

This tool is provided for **educational and research purposes**.

## 🙏 Acknowledgments

- **OpenCV**: Computer vision library
- **NumPy**: Numerical computing
- **Matplotlib**: Visualization

## 🎓 References

- **Farneback Algorithm**: Farneback, G. (2003). "Two-Frame Motion Estimation Based on Polynomial Expansion"
- **Lucas-Kanade Algorithm**: Lucas, B. D., & Kanade, T. (1981). "An Iterative Image Registration Technique"
- **OpenCV Optical Flow**: https://docs.opencv.org/4.x/d4/dee/tutorial_optical_flow.html

## 📊 Version

**1.0.0** - Modular architecture with live mode support

---
