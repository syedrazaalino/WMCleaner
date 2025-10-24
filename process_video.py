from pathlib import Path
from sorawm.core import SoraWM

if __name__ == "__main__":
    # Input video file
    input_video_path = Path("20251018_0222_01k7sv2kmhfbnap4m28e919gwa.mp4")
    
    # Output video file
    output_video_path = Path("outputs/20251018_0222_01k7sv2kmhfbnap4m28e919gwa_watermark_removed.mp4")
    
    # Create outputs directory if it doesn't exist
    output_video_path.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"Processing video: {input_video_path}")
    print(f"Output will be saved to: {output_video_path}")
    print("Starting watermark removal process...")
    
    # Initialize the SoraWM processor
    sora_wm = SoraWM()
    
    # Process the video
    sora_wm.run(input_video_path, output_video_path)
    
    print("Watermark removal completed!")
    print(f"Clean video saved to: {output_video_path}")
