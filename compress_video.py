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
    
    # Get original file size
    original_size = os.path.getsize(input_file)
    original_size_mb = original_size / (1024 * 1024)
    
    # If target size is larger than original, just return the original
    if target_size_bytes >= original_size:
        print(f"\nTarget size ({target_size_mb:.2f} MB) is larger than original size ({original_size_mb:.2f} MB)")
        print(f"No compression needed - using original file")
        import shutil
        shutil.copy2(input_file, output_file)
        return True
    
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
    
    # Get video resolution - use more robust pattern matching
    # First try to find Video: ... lines
    video_stream = re.search(r'Stream.*Video:.*?(\d+)x(\d+)', info_result.stderr)
    width, height = None, None
    
    if video_stream:
        width = int(video_stream.group(1))
        height = int(video_stream.group(2))
    else:
        # Fallback to generic resolution search
        resolution_match = re.search(r'(\d+)x(\d+)', info_result.stderr)
        if resolution_match:
            width = int(resolution_match.group(1))
            height = int(resolution_match.group(2))
    
    if width and height:
        print(f"Original resolution: {width}x{height}")
    else:
        print("Could not determine video resolution")
    
    # Scale down 4K videos to 1080p for better compression
    scale_filter = ""
    if width and height and width >= 3840:
        scale_filter = "-vf", "scale=1920:1080"
        print("Scaling 4K video down to 1080p for better compression")
    
    # Use binary search to find the optimal bitrate for the target size
    print(f"\nTarget file size: {target_size_mb:.2f} MB")
    print(f"Using precise multi-pass encoding to achieve target size...")
    
    # Define binary search parameters
    # Audio bitrate is fixed at 128 kbps
    audio_bitrate_kbps = 128
    
    # Binary search for the right bitrate
    # Initial lower bound: very low bitrate (50 kbps)
    bitrate_min = 50
    
    # Initial upper bound: original bitrate (never go higher than original)
    bitrate_max = (original_size * 8) / (duration * 1000) - audio_bitrate_kbps
    
    # Maximum number of iterations
    max_iterations = 5
    temp_file = f"{output_file}.temp.mp4"
    
    # Create temp dir for pass log files
    import tempfile
    temp_dir = tempfile.mkdtemp()
    
    for iteration in range(max_iterations):
        # Calculate midpoint bitrate
        target_video_bitrate_kbps = (bitrate_min + bitrate_max) / 2
        print(f"\nIteration {iteration+1}/{max_iterations}: Trying bitrate {target_video_bitrate_kbps:.0f} kbps...")
        
        # Two-pass encoding commands
        pass1_cmd = [
            ffmpeg_path,
            "-y",
            "-i", input_file,
            "-c:v", "libx264",
            "-b:v", f"{int(target_video_bitrate_kbps)}k",
            "-maxrate", f"{int(target_video_bitrate_kbps * 1.5)}k",
            "-bufsize", f"{int(target_video_bitrate_kbps * 2)}k",
            "-pass", "1",
            "-passlogfile", os.path.join(temp_dir, "passlog"),
            "-an",  # No audio in first pass
            "-f", "null"
        ]
        
        # Add scale filter if needed
        if scale_filter:
            pass1_cmd.insert(-1, scale_filter[0])
            pass1_cmd.insert(-1, scale_filter[1])
            
        # Add the output for pass 1
        if sys.platform == "win32":
            pass1_cmd.append("NUL")
        else:
            pass1_cmd.append("/dev/null")
        
        # Second pass
        pass2_cmd = [
            ffmpeg_path,
            "-y",
            "-i", input_file,
            "-c:v", "libx264",
            "-b:v", f"{int(target_video_bitrate_kbps)}k",
            "-maxrate", f"{int(target_video_bitrate_kbps * 1.5)}k",
            "-bufsize", f"{int(target_video_bitrate_kbps * 2)}k",
            "-pass", "2",
            "-passlogfile", os.path.join(temp_dir, "passlog"),
            "-c:a", "aac",
            "-b:a", f"{audio_bitrate_kbps}k",
            "-preset", "medium",
            "-movflags", "+faststart"  # Optimize for web streaming
        ]
        
        # Add scale filter if needed
        if scale_filter:
            pass2_cmd.insert(-1, scale_filter[0])
            pass2_cmd.insert(-1, scale_filter[1])
            
        # Add the output for pass 2
        pass2_cmd.append(temp_file)
        
        try:
            # Run first pass
            subprocess.run(pass1_cmd, check=True, capture_output=True)
            # Run second pass
            subprocess.run(pass2_cmd, check=True, capture_output=True)
            
            # Check resulting file size
            if os.path.exists(temp_file):
                current_size = os.path.getsize(temp_file)
                current_size_mb = current_size / (1024 * 1024)
                print(f"  Result: {current_size_mb:.2f} MB (Target: {target_size_mb:.2f} MB)")
                
                # Calculate accuracy
                size_diff_percent = abs(current_size - target_size_bytes) / target_size_bytes * 100
                
                # If we're within 5% of target size or on final iteration, use this result
                if size_diff_percent <= 5 or iteration == max_iterations - 1:
                    print(f"  Size is within {size_diff_percent:.1f}% of target - accepting this result")
                    # Move temp file to output
                    if os.path.exists(output_file):
                        os.remove(output_file)
                    os.rename(temp_file, output_file)
                    break
                
                # Adjust bitrate for next iteration based on result
                if current_size > target_size_bytes:
                    # File too large, decrease bitrate (move maximum down)
                    bitrate_max = target_video_bitrate_kbps
                else:
                    # File too small, increase bitrate (move minimum up)
                    bitrate_min = target_video_bitrate_kbps
                    
                # Clean up temp file for next iteration
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            else:
                print("  Error: Temp file not created")
                break
                
        except subprocess.CalledProcessError as e:
            print(f"  Error in encoding iteration {iteration+1}: {e}")
            # If we fail, try a more conservative bitrate next time
            bitrate_max = target_video_bitrate_kbps
            continue
    
    # Clean up temporary files
    try:
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)
    except:
        pass
    
    # Check final result
    if os.path.exists(output_file):
        final_size = os.path.getsize(output_file)
        original_size = os.path.getsize(input_file)
        final_size_mb = final_size / (1024 * 1024)
        original_size_mb = original_size / (1024 * 1024)
        compression_ratio = 100 * (1 - final_size / original_size)
        
        print(f"\nCompression complete!")
        print(f"Original size: {original_size_mb:.2f} MB")
        print(f"Final file size: {final_size_mb:.2f} MB")
        print(f"Target size: {target_size_mb:.2f} MB")
        print(f"Accuracy: {abs(final_size_mb - target_size_mb) / target_size_mb * 100:.1f}% off target")
        print(f"Compression ratio: {compression_ratio:.2f}%")
        print(f"Output file: {output_file}")
        return True
    else:
        print(f"\nCompression failed: Output file not found")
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


