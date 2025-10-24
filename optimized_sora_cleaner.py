from pathlib import Path
import cv2
import numpy as np
from ultralytics import YOLO
from sorawm.utils.devices_utils import get_device
from sorawm.utils.video_utils import VideoLoader
from sorawm.watermark_cleaner import WaterMarkCleaner
from sorawm.utils.imputation_utils import (
    find_2d_data_bkps,
    get_interval_average_bbox,
    find_idxs_interval,
)
import ffmpeg
from loguru import logger
from tqdm import tqdm

class OptimizedSoraWatermarkCleaner:
    def __init__(self, model_path="resources/best.pt"):
        # Load YOLO model with optimized parameters
        self.model = YOLO(model_path)
        self.model.to(str(get_device()))
        self.model.eval()
        
        # Optimized parameters based on tuning
        self.confidence_threshold = 0.05  # Much lower than default
        self.image_size = 320  # Smaller, faster processing
        self.device = get_device()
        
        # Initialize watermark cleaner
        self.cleaner = WaterMarkCleaner()
        
        logger.info(f"Optimized Sora Watermark Cleaner initialized")
        logger.info(f"Confidence threshold: {self.confidence_threshold}")
        logger.info(f"Image size: {self.image_size}")
    
    def detect_watermark(self, frame):
        """Optimized watermark detection for Sora videos"""
        # Resize frame for optimal detection
        h, w = frame.shape[:2]
        scale = self.image_size / max(h, w)
        new_h, new_w = int(h * scale), int(w * scale)
        resized_frame = cv2.resize(frame, (new_w, new_h))
        
        # Run detection with optimized parameters
        results = self.model(resized_frame, verbose=False, 
                           conf=self.confidence_threshold, imgsz=self.image_size)
        result = results[0]
        
        if len(result.boxes) == 0:
            return {"detected": False, "bbox": None, "confidence": None, "center": None}
        
        # Get the best detection
        box = result.boxes[0]
        xyxy = box.xyxy[0].cpu().numpy()
        confidence = float(box.conf[0].cpu().numpy())
        
        # Scale coordinates back to original frame size
        x1, y1, x2, y2 = xyxy / scale
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        
        # Clamp to frame boundaries
        x1 = max(0, min(x1, w-1))
        y1 = max(0, min(y1, h-1))
        x2 = max(0, min(x2, w))
        y2 = max(0, min(y2, h))
        
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        
        return {
            "detected": True,
            "bbox": (x1, y1, x2, y2),
            "confidence": confidence,
            "center": (int(center_x), int(center_y)),
        }
    
    def process_video(self, input_video_path, output_video_path, progress_callback=None):
        """Process video with optimized detection"""
        input_video_loader = VideoLoader(input_video_path)
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        
        width = input_video_loader.width
        height = input_video_loader.height
        fps = input_video_loader.fps
        total_frames = input_video_loader.total_frames
        
        temp_output_path = output_video_path.parent / f"temp_{output_video_path.name}"
        output_options = {
            "pix_fmt": "yuv420p",
            "vcodec": "libx264",
            "preset": "slow",
        }
        
        if input_video_loader.original_bitrate:
            output_options["video_bitrate"] = str(
                int(int(input_video_loader.original_bitrate) * 1.2)
            )
        else:
            output_options["crf"] = "18"
        
        process_out = (
            ffmpeg.input(
                "pipe:",
                format="rawvideo",
                pix_fmt="bgr24",
                s=f"{width}x{height}",
                r=fps,
            )
            .output(str(temp_output_path), **output_options)
            .overwrite_output()
            .global_args("-loglevel", "error")
            .run_async(pipe_stdin=True)
        )
        
        frame_and_mask = {}
        detect_missed = []
        bbox_centers = []
        bboxes = []
        
        logger.info(f"Processing {total_frames} frames with optimized detection...")
        
        # Detection phase with optimized parameters
        for idx, frame in enumerate(
            tqdm(input_video_loader, total=total_frames, desc="Detect watermarks (optimized)")
        ):
            detection_result = self.detect_watermark(frame)
            
            if detection_result["detected"]:
                frame_and_mask[idx] = {"frame": frame, "bbox": detection_result["bbox"]}
                x1, y1, x2, y2 = detection_result["bbox"]
                bbox_centers.append((int((x1 + x2) / 2), int((y1 + y2) / 2)))
                bboxes.append((x1, y1, x2, y2))
            else:
                frame_and_mask[idx] = {"frame": frame, "bbox": None}
                detect_missed.append(idx)
                bbox_centers.append(None)
                bboxes.append(None)
            
            if progress_callback and idx % 10 == 0:
                progress = 10 + int((idx / total_frames) * 40)
                progress_callback(progress)
        
        logger.info(f"Detection complete. Missed frames: {len(detect_missed)}")
        
        # Smart interpolation for missed frames
        if detect_missed:
            logger.info("Applying smart interpolation for missed frames...")
            bkps = find_2d_data_bkps(bbox_centers)
            bkps_full = [0] + bkps + [total_frames]
            interval_bboxes = get_interval_average_bbox(bboxes, bkps_full)
            missed_intervals = find_idxs_interval(detect_missed, bkps_full)
            
            for missed_idx, interval_idx in zip(detect_missed, missed_intervals):
                if (interval_idx < len(interval_bboxes) and 
                    interval_bboxes[interval_idx] is not None):
                    frame_and_mask[missed_idx]["bbox"] = interval_bboxes[interval_idx]
                    logger.debug(f"Filled missed frame {missed_idx} with bbox: {interval_bboxes[interval_idx]}")
                else:
                    # Fallback to nearest neighbor
                    before = max(missed_idx - 1, 0)
                    after = min(missed_idx + 1, total_frames - 1)
                    before_box = frame_and_mask[before]["bbox"]
                    after_box = frame_and_mask[after]["bbox"]
                    if before_box:
                        frame_and_mask[missed_idx]["bbox"] = before_box
                    elif after_box:
                        frame_and_mask[missed_idx]["bbox"] = after_box
        
        # Watermark removal phase
        for idx in tqdm(range(total_frames), desc="Remove watermarks"):
            frame_info = frame_and_mask[idx]
            frame = frame_info["frame"]
            bbox = frame_info["bbox"]
            
            if bbox is not None:
                x1, y1, x2, y2 = bbox
                mask = np.zeros((height, width), dtype=np.uint8)
                mask[y1:y2, x1:x2] = 255
                cleaned_frame = self.cleaner.clean(frame, mask)
            else:
                cleaned_frame = frame
            
            process_out.stdin.write(cleaned_frame.tobytes())
            
            if progress_callback and idx % 10 == 0:
                progress = 50 + int((idx / total_frames) * 45)
                progress_callback(progress)
        
        process_out.stdin.close()
        process_out.wait()
        
        if progress_callback:
            progress_callback(95)
        
        # Merge audio
        self.merge_audio_track(input_video_path, temp_output_path, output_video_path)
        
        if progress_callback:
            progress_callback(100)
        
        logger.info(f"Processing complete! Output saved to: {output_video_path}")
    
    def merge_audio_track(self, input_video_path, temp_output_path, output_video_path):
        """Merge audio track with processed video"""
        logger.info("Merging audio track...")
        video_stream = ffmpeg.input(str(temp_output_path))
        audio_stream = ffmpeg.input(str(input_video_path)).audio
        
        (
            ffmpeg.output(
                video_stream,
                audio_stream,
                str(output_video_path),
                vcodec="copy",
                acodec="aac",
            )
            .overwrite_output()
            .run(quiet=True)
        )
        
        # Clean up temporary file
        temp_output_path.unlink()
        logger.info(f"Final video saved to: {output_video_path}")

def main():
    # Process the video with optimized parameters
    input_video_path = Path("20251018_0222_01k7sv2kmhfbnap4m28e919gwa.mp4")
    output_video_path = Path("outputs/20251018_0222_01k7sv2kmhfbnap4m28e919gwa_optimized_clean.mp4")
    
    print("=== Optimized Sora Watermark Cleaner ===")
    print(f"Input: {input_video_path}")
    print(f"Output: {output_video_path}")
    print("Using optimized parameters:")
    print("- Confidence threshold: 0.05 (vs default 0.25)")
    print("- Image size: 320 (vs default 640)")
    print("- Expected detection rate: ~99%")
    
    cleaner = OptimizedSoraWatermarkCleaner()
    cleaner.process_video(input_video_path, output_video_path)
    
    print("Optimized processing complete!")

if __name__ == "__main__":
    main()
