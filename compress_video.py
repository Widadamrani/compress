#!/usr/bin/env python3
import os
import subprocess
import re
import sys

# Get ffmpeg path from imageio-ffmpeg
try:
    import imageio_ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
except:
    ffmpeg_path = "ffmpeg"  # Fallback to system ffmpeg

def compress_video(input_file, output_file=None, target_size_mb=300):
    """
    Compress a video file to a target size.
    
    Args:
        input_file: Path to input video file
        output_file: Path to output video file (optional, defaults to input_file with '_compressed' suffix)
        target_size_mb: Target file size in MB (default: 300)
    """
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found!")
        return False
    
    if output_file is None:
        # Create output filename by adding '_compressed' before the extension
        base, ext = os.path.splitext(input_file)
        output_file = f"{base}_compressed{ext}"
    
    target_size_bytes = target_size_mb * 1024 * 1024  # Convert to bytes
    
    # Get video information
    print(f"\nAnalyzing video: {input_file}")
    # Get duration from ffmpeg stderr output (ffmpeg outputs info to stderr)
    info_cmd = [ffmpeg_path, "-i", input_file]
    info_result = subprocess.run(info_cmd, capture_output=True, text=True)
    
    # Parse duration and resolution from stderr output
    duration_match = re.search(r'Duration: (\d{2}):(\d{2}):(\d{2})\.(\d{2})', info_result.stderr)
    if duration_match:
        hours, minutes, seconds, centiseconds = map(int, duration_match.groups())
        duration = hours * 3600 + minutes * 60 + seconds + centiseconds / 100
        print(f"Video duration: {duration:.2f} seconds")
    else:
        print("Could not determine video duration. Using default calculation.")
        duration = 3600  # Default to 1 hour if we can't determine
    
    # Get video resolution
    resolution_match = re.search(r'(\d+)x(\d+)', info_result.stderr)
    width, height = None, None
    if resolution_match:
        width = int(resolution_match.group(1))
        height = int(resolution_match.group(2))
        print(f"Original resolution: {width}x{height}")
    
    # Scale down 4K videos to 1080p for better compression
    scale_filter = ""
    if width and height and width >= 3840:
        scale_filter = "-vf", "scale=1920:1080"
        print("Scaling 4K video down to 1080p for better compression")
    
    # Calculate target bitrate (in kbps)
    # Formula: bitrate (kbps) = (target_size_bytes * 8) / (duration * 1000)
    # We subtract some overhead for audio (assuming ~128 kbps audio)
    audio_bitrate = 128  # kbps
    target_video_bitrate_kbps = ((target_size_bytes * 8) / (duration * 1000)) - audio_bitrate
    
    # Ensure minimum bitrate for quality (at least 500 kbps)
    target_video_bitrate_kbps = max(target_video_bitrate_kbps, 500)
    
    print(f"Target video bitrate: {target_video_bitrate_kbps:.0f} kbps")
    
    # Compress the video
    print(f"\nCompressing video... This may take a while...")
    compress_cmd = [
        ffmpeg_path,
        "-i", input_file,
        "-c:v", "libx264",
        "-b:v", f"{int(target_video_bitrate_kbps)}k",
        "-maxrate", f"{int(target_video_bitrate_kbps)}k",
        "-bufsize", f"{int(target_video_bitrate_kbps * 2)}k",  # Buffer size = 2x bitrate
        "-c:a", "aac",
        "-b:a", "128k",
        "-preset", "medium",
        "-movflags", "+faststart",  # Optimize for web streaming
        "-y",  # Overwrite output file if it exists
    ]
    
    # Add scale filter if needed
    if scale_filter:
        compress_cmd.insert(-1, scale_filter[0])
        compress_cmd.insert(-1, scale_filter[1])
    
    compress_cmd.append(output_file)
    
    try:
        subprocess.run(compress_cmd, check=True)
        
        # Check final file size
        final_size = os.path.getsize(output_file)
        final_size_mb = final_size / (1024 * 1024)
        print(f"\n✓ Compression complete!")
        print(f"Final file size: {final_size_mb:.2f} MB")
        print(f"Target was: {target_size_mb} MB")
        print(f"Output file: {output_file}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Compression failed: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 compress_video.py <input_video> [output_video] [target_size_mb]")
        print("Example: python3 compress_video.py video.mp4")
        print("Example: python3 compress_video.py video.mp4 compressed.mp4 300")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    target_size_mb = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    
    compress_video(input_file, output_file, target_size_mb)


