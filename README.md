# Video Compressor - Web Application

A modern, beautiful web application for compressing video files. Reduce video file sizes while maintaining quality using FFmpeg.

## Features

- 🎥 **Drag & Drop Upload** - Easy file upload interface
- ⚡ **Fast Compression** - Efficient video compression using FFmpeg
- 📊 **Progress Tracking** - Real-time compression progress
- 📈 **Compression Stats** - View original vs compressed file sizes
- 🎨 **Modern UI/UX** - Beautiful, responsive design
- 📱 **Mobile Friendly** - Works on all devices

## Requirements

- Python 3.7+
- FFmpeg (installed via `imageio-ffmpeg` or system installation)

## Installation

1. **Navigate to the compress directory:**
```bash
cd compress
```

2. **Install Python dependencies:**
   - **Option A (Recommended)**: Use the install script:
     - Windows (PowerShell): `.\install.ps1`
     - Windows (CMD): `install.bat`
   - **Option B**: Manual installation:
```bash
pip install -r requirements.txt
```
   > **Important**: Make sure you're in the `compress` directory when running this command, otherwise pip won't find `requirements.txt`.

3. FFmpeg will be automatically installed via `imageio-ffmpeg`. If you prefer to use a system installation, ensure `ffmpeg` is in your PATH.

## Usage

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

3. Upload a video file by:
   - Clicking the upload area and selecting a file, or
   - Dragging and dropping a video file onto the upload area

4. Adjust the target file size (in MB) if needed

5. Click "Compress Video" and wait for the process to complete

6. Download your compressed video

## Supported Video Formats

- MP4
- AVI
- MOV
- MKV
- WebM
- FLV
- WMV
- M4V

## Configuration

- **Max File Size**: 5GB (configurable in `app.py`)
- **Default Target Size**: 300MB (adjustable in UI)
- **Port**: 5000 (configurable in `app.py`)

## Project Structure

```
compress/
├── app.py              # Flask backend server
├── compress_video.py   # Video compression logic
├── index.html          # Frontend HTML
├── styles.css          # Styling
├── script.js           # Frontend JavaScript
├── requirements.txt    # Python dependencies
├── install.ps1         # PowerShell install script
├── install.bat         # Batch install script
└── README.md           # This file
```

## Notes

- Large video files may take several minutes to compress
- The application automatically scales 4K videos down to 1080p for better compression
- Compressed videos are optimized for web streaming
- Uploaded files are automatically cleaned up after compression
