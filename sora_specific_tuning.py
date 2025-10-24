from pathlib import Path
import cv2
import numpy as np
from ultralytics import YOLO
from sorawm.utils.devices_utils import get_device
from sorawm.utils.video_utils import VideoLoader
import matplotlib.pyplot as plt

class SoraWatermarkTuner:
    def __init__(self, model_path="resources/best.pt"):
        self.model = YOLO(model_path)
        self.model.to(str(get_device()))
        
    def analyze_sora_watermarks(self, video_path, sample_frames=50):
        """Analyze Sora watermarks to understand their characteristics"""
        print("Analyzing Sora watermark characteristics...")
        
        video_loader = VideoLoader(video_path)
        watermark_regions = []
        frame_info = []
        
        for idx, frame in enumerate(video_loader):
            if idx >= sample_frames:
                break
                
            # Try different confidence thresholds
            for conf in [0.1, 0.2, 0.3, 0.4, 0.5]:
                results = self.model(frame, verbose=False, conf=conf)
                result = results[0]
                
                if len(result.boxes) > 0:
                    for box in result.boxes:
                        conf_score = float(box.conf[0].cpu().numpy())
                        xyxy = box.xyxy[0].cpu().numpy()
                        x1, y1, x2, y2 = map(int, xyxy)
                        
                        # Extract watermark region
                        watermark_region = frame[y1:y2, x1:x2]
                        if watermark_region.size > 0:
                            watermark_regions.append(watermark_region)
                            frame_info.append({
                                'frame_idx': idx,
                                'bbox': (x1, y1, x2, y2),
                                'confidence': conf_score,
                                'size': (x2-x1, y2-y1),
                                'position': (x1/frame.shape[1], y1/frame.shape[0])  # normalized
                            })
                    break  # Found detection, move to next frame
        
        return watermark_regions, frame_info
    
    def find_optimal_confidence(self, video_path, test_frames=100):
        """Find optimal confidence threshold for Sora videos"""
        print("Finding optimal confidence threshold...")
        
        video_loader = VideoLoader(video_path)
        confidence_thresholds = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5]
        results = {}
        
        for conf_thresh in confidence_thresholds:
            detected_count = 0
            total_frames = 0
            confidences = []
            
            for idx, frame in enumerate(video_loader):
                if idx >= test_frames:
                    break
                    
                detection_result = self.model(frame, verbose=False, conf=conf_thresh)
                result = detection_result[0]
                
                if len(result.boxes) > 0:
                    detected_count += 1
                    # Collect confidence scores
                    for box in result.boxes:
                        confidences.append(float(box.conf[0].cpu().numpy()))
                
                total_frames += 1
            
            detection_rate = (detected_count / total_frames) * 100
            avg_conf = np.mean(confidences) if confidences else 0
            
            results[conf_thresh] = {
                'detection_rate': detection_rate,
                'detected_frames': detected_count,
                'avg_confidence': avg_conf,
                'total_detections': len(confidences)
            }
            
            print(f"Conf {conf_thresh:.2f}: {detected_count}/{total_frames} frames ({detection_rate:.1f}%) - Avg conf: {avg_conf:.3f}")
        
        # Find best threshold (balance between detection rate and confidence)
        best_thresh = max(results.keys(), key=lambda k: results[k]['detection_rate'])
        print(f"\nBest confidence threshold: {best_thresh} (Detection rate: {results[best_thresh]['detection_rate']:.1f}%)")
        
        return best_thresh, results
    
    def find_optimal_image_size(self, video_path, test_frames=50):
        """Find optimal input image size for Sora videos"""
        print("Finding optimal image size...")
        
        video_loader = VideoLoader(video_path)
        image_sizes = [320, 416, 512, 640, 800, 1024, 1280]
        results = {}
        
        for imgsz in image_sizes:
            detected_count = 0
            total_frames = 0
            
            for idx, frame in enumerate(video_loader):
                if idx >= test_frames:
                    break
                    
                # Resize frame while maintaining aspect ratio
                h, w = frame.shape[:2]
                scale = imgsz / max(h, w)
                new_h, new_w = int(h * scale), int(w * scale)
                resized_frame = cv2.resize(frame, (new_w, new_h))
                
                detection_result = self.model(resized_frame, verbose=False, imgsz=imgsz, conf=0.1)
                result = detection_result[0]
                
                if len(result.boxes) > 0:
                    detected_count += 1
                total_frames += 1
            
            detection_rate = (detected_count / total_frames) * 100
            results[imgsz] = detection_rate
            print(f"Image size {imgsz}: {detected_count}/{total_frames} frames ({detection_rate:.1f}%)")
        
        best_size = max(results.keys(), key=lambda k: results[k])
        print(f"\nBest image size: {best_size} (Detection rate: {results[best_size]:.1f}%)")
        
        return best_size, results
    
    def analyze_watermark_positions(self, frame_info):
        """Analyze where Sora watermarks typically appear"""
        if not frame_info:
            print("No watermark detections to analyze")
            return
        
        positions_x = [info['position'][0] for info in frame_info]
        positions_y = [info['position'][1] for info in frame_info]
        sizes = [info['size'] for info in frame_info]
        
        print(f"\nWatermark Position Analysis:")
        print(f"X positions: {min(positions_x):.3f} - {max(positions_x):.3f} (avg: {np.mean(positions_x):.3f})")
        print(f"Y positions: {min(positions_y):.3f} - {max(positions_y):.3f} (avg: {np.mean(positions_y):.3f})")
        print(f"Width range: {min([s[0] for s in sizes])} - {max([s[0] for s in sizes])} pixels")
        print(f"Height range: {min([s[1] for s in sizes])} - {max([s[1] for s in sizes])} pixels")
        
        # Check for common Sora watermark positions
        corners = {
            'top_left': sum(1 for x, y in zip(positions_x, positions_y) if x < 0.3 and y < 0.3),
            'top_right': sum(1 for x, y in zip(positions_x, positions_y) if x > 0.7 and y < 0.3),
            'bottom_left': sum(1 for x, y in zip(positions_x, positions_y) if x < 0.3 and y > 0.7),
            'bottom_right': sum(1 for x, y in zip(positions_x, positions_y) if x > 0.7 and y > 0.7),
            'center': sum(1 for x, y in zip(positions_x, positions_y) if 0.3 <= x <= 0.7 and 0.3 <= y <= 0.7)
        }
        
        print(f"\nPosition distribution:")
        for pos, count in corners.items():
            print(f"  {pos}: {count} watermarks")
    
    def create_optimized_detector(self, optimal_conf, optimal_size):
        """Create an optimized detector with tuned parameters"""
        
        class OptimizedSoraDetector:
            def __init__(self, model, conf_thresh, img_size):
                self.model = model
                self.conf_thresh = conf_thresh
                self.img_size = img_size
            
            def detect(self, frame):
                # Resize frame for optimal detection
                h, w = frame.shape[:2]
                scale = self.img_size / max(h, w)
                new_h, new_w = int(h * scale), int(w * scale)
                resized_frame = cv2.resize(frame, (new_w, new_h))
                
                results = self.model(resized_frame, verbose=False, 
                                   conf=self.conf_thresh, imgsz=self.img_size)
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
        
        return OptimizedSoraDetector(self.model, optimal_conf, optimal_size)

def main():
    video_path = Path("20251018_0222_01k7sv2kmhfbnap4m28e919gwa.mp4")
    
    tuner = SoraWatermarkTuner()
    
    # Step 1: Analyze watermark characteristics
    print("=== Step 1: Analyzing Sora Watermark Characteristics ===")
    watermark_regions, frame_info = tuner.analyze_sora_watermarks(video_path)
    tuner.analyze_watermark_positions(frame_info)
    
    # Step 2: Find optimal confidence threshold
    print("\n=== Step 2: Finding Optimal Confidence Threshold ===")
    optimal_conf, conf_results = tuner.find_optimal_confidence(video_path)
    
    # Step 3: Find optimal image size
    print("\n=== Step 3: Finding Optimal Image Size ===")
    optimal_size, size_results = tuner.find_optimal_image_size(video_path)
    
    # Step 4: Create optimized detector
    print("\n=== Step 4: Creating Optimized Detector ===")
    optimized_detector = tuner.create_optimized_detector(optimal_conf, optimal_size)
    
    # Step 5: Test optimized detector
    print("\n=== Step 5: Testing Optimized Detector ===")
    video_loader = VideoLoader(video_path)
    detected_count = 0
    total_frames = 0
    
    for idx, frame in enumerate(video_loader):
        if idx >= 100:  # Test first 100 frames
            break
            
        result = optimized_detector.detect(frame)
        if result["detected"]:
            detected_count += 1
        total_frames += 1
    
    final_detection_rate = (detected_count / total_frames) * 100
    print(f"Optimized detector: {detected_count}/{total_frames} frames ({final_detection_rate:.1f}%)")
    
    print(f"\n=== Optimization Summary ===")
    print(f"Optimal confidence threshold: {optimal_conf}")
    print(f"Optimal image size: {optimal_size}")
    print(f"Final detection rate: {final_detection_rate:.1f}%")
    
    return optimized_detector, optimal_conf, optimal_size

if __name__ == "__main__":
    optimized_detector, conf, size = main()
