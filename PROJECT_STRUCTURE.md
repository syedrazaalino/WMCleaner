# SoraWatermarkCleaner - Clean Project Structure

## Essential Files Kept

### Core Application
- `sorawm/` - Main watermark cleaning library
- `pyproject.toml` - Python dependencies and project configuration
- `uv.lock` - Dependency lock file

### Our Optimized Scripts
- `optimized_sora_cleaner.py` - **Main optimized cleaner** (96.7% detection rate)
- `sora_specific_tuning.py` - Parameter optimization script
- `process_video.py` - Simple video processing script

### Documentation
- `README.md` - Original project documentation
- `README-zh.md` - Chinese documentation
- `optimization_summary.md` - Our optimization results
- `one-click-portable.md` - Portable setup guide
- `LICENSE` - Project license

### Input/Output Videos
- `20251018_0222_01k7sv2kmhfbnap4m28e919gwa.mp4` - Input video
- `20251020_1004_01k7zbf5s2fzebre1sjk11fxx9.mp4` - Input video
- `outputs/` - Cleaned video outputs

### Resources
- `resources/` - Model weights and sample files
- `ffmpeg/` - FFmpeg binaries (minimal, bin/ only)

## Files Removed

### Temporary/Experimental Scripts
- `improve_detection.py`
- `tune_detection.py`
- `diagnose_removal.py`
- `process_new_video.py`
- `process_video_minimal_blur.py`
- `retrain_sora_model.py`
- `start_server.py`
- `app.py`
- `example.py`

### PowerShell Scripts
- `run_diagnostic.ps1`
- `run_minimal_blur.ps1`
- `run_new_video.ps1`
- `run_watermark_removal.ps1`

### Temporary Directories
- `diagnostic_output/`
- `working_dir/`
- `logs/`
- `data/`
- `output/`
- `notebooks/`
- `datasets/`
- `train/`

### FFmpeg Cleanup
- `ffmpeg.zip`
- `ffmpeg/README.md`
- `ffmpeg/ffmpeg-master-latest-win64-gpl/LICENSE.txt`
- `ffmpeg/ffmpeg-master-latest-win64-gpl/doc/`
- `ffmpeg/ffmpeg-master-latest-win64-gpl/presets/`

## Usage

### Quick Start
```bash
# Activate environment
.venv\Scripts\activate

# Process video with optimized settings
python optimized_sora_cleaner.py
```

### Simple Processing
```bash
python process_video.py
```

### Parameter Tuning
```bash
python sora_specific_tuning.py
```

## Key Optimizations Applied
- **Confidence Threshold**: 0.05 (vs 0.25 default)
- **Image Size**: 320px (vs 640px default)
- **Detection Rate**: 96.7% (vs 10.9% original)
- **Processing Speed**: 2x faster detection
