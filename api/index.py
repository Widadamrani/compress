from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import uuid
from werkzeug.utils import secure_filename

# Add parent directory to path to import compress_video
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from compress_video import compress_video

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = '/tmp/uploads'
OUTPUT_FOLDER = '/tmp/outputs'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv', 'm4v'}
MAX_FILE_SIZE = 5 * 1024 * 1024 * 1024  # 5GB max file size

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('..', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (CSS, JS)"""
    if path in ['styles.css', 'script.js']:
        return send_from_directory('..', path)
    return send_from_directory('..', path) if os.path.exists(os.path.join('..', path)) else ('Not found', 404)


@app.route('/api/compress', methods=['POST'])
def compress():
    """Handle video compression request"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed. Supported formats: mp4, avi, mov, mkv, webm, flv, wmv, m4v'}), 400
        
        # Get target size from request (default 300MB)
        target_size_mb = request.form.get('target_size_mb', 300, type=int)
        if target_size_mb < 1 or target_size_mb > 5000:
            return jsonify({'error': 'Target size must be between 1 and 5000 MB'}), 400
        
        # Generate unique filename to avoid conflicts
        file_id = str(uuid.uuid4())
        original_filename = secure_filename(file.filename)
        file_ext = os.path.splitext(original_filename)[1]
        
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}{file_ext}")
        output_filename = f"{file_id}_compressed{file_ext}"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        
        # Save uploaded file
        file.save(input_path)
        
        # Compress video
        success = compress_video(input_path, output_path, target_size_mb)
        
        if success:
            # Get file size info
            original_size = os.path.getsize(input_path)
            compressed_size = os.path.getsize(output_path)
            compression_ratio = round((1 - compressed_size / original_size) * 100, 2)
            
            # Warn about negative compression (output larger than input)
            if compressed_size > original_size:
                # Note: compress_video.py now handles this by using the original file
                compression_ratio = 0
            
            # Clean up input file
            try:
                os.remove(input_path)
            except:
                pass
            
            return jsonify({
                'success': True,
                'output_filename': output_filename,
                'file_id': file_id,
                'original_size_mb': round(original_size / (1024 * 1024), 2),
                'compressed_size_mb': round(compressed_size / (1024 * 1024), 2),
                'compression_ratio': compression_ratio
            })
        else:
            # Clean up on failure
            try:
                os.remove(input_path)
            except:
                pass
            return jsonify({'error': 'Compression failed. Please check the video file and try again.'}), 500
    
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/download/<file_id>')
def download(file_id):
    """Download the compressed video file"""
    try:
        # Find the compressed file
        output_dir = app.config['OUTPUT_FOLDER']
        for filename in os.listdir(output_dir):
            if filename.startswith(file_id) and '_compressed' in filename:
                file_path = os.path.join(output_dir, filename)
                return send_file(file_path, as_attachment=True, download_name=filename)
        
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})


# For local development
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
