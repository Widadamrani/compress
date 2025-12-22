// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const uploadSection = document.getElementById('uploadSection');
const settingsPanel = document.getElementById('settingsPanel');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const targetSizeInput = document.getElementById('targetSize');
const compressBtn = document.getElementById('compressBtn');
const progressSection = document.getElementById('progressSection');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const progressDetails = document.getElementById('progressDetails');
const resultSection = document.getElementById('resultSection');
const originalSize = document.getElementById('originalSize');
const compressedSize = document.getElementById('compressedSize');
const compressionRatio = document.getElementById('compressionRatio');
const downloadBtn = document.getElementById('downloadBtn');
const compressAnotherBtn = document.getElementById('compressAnotherBtn');
const errorSection = document.getElementById('errorSection');
const errorMessage = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');

// State
let selectedFile = null;
let fileId = null;
let compressionInterval = null;

// Initialize
init();

function init() {
    // File input change
    fileInput.addEventListener('change', handleFileSelect);
    
    // Upload area click
    uploadArea.addEventListener('click', () => fileInput.click());
    
    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Compress button
    compressBtn.addEventListener('click', handleCompress);
    
    // Download button
    downloadBtn.addEventListener('click', handleDownload);
    
    // Compress another button
    compressAnotherBtn.addEventListener('click', resetForm);
    
    // Retry button
    retryBtn.addEventListener('click', resetForm);
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        processFile(file);
    }
}

function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.remove('dragover');
    
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('video/')) {
        processFile(file);
    } else {
        showError('Please drop a valid video file.');
    }
}

function processFile(file) {
    selectedFile = file;
    
    // Validate file size (5GB max)
    const maxSize = 5 * 1024 * 1024 * 1024; // 5GB
    if (file.size > maxSize) {
        showError('File size exceeds 5GB limit. Please choose a smaller file.');
        return;
    }
    
    // Show file info
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.style.display = 'block';
    
    // Show settings panel
    settingsPanel.style.display = 'block';
    
    // Auto-adjust target size based on file size (suggest 50% reduction)
    const fileSizeMB = file.size / (1024 * 1024);
    const suggestedSize = Math.max(50, Math.floor(fileSizeMB * 0.5));
    targetSizeInput.value = Math.min(suggestedSize, 5000);
}

function handleCompress() {
    if (!selectedFile) {
        showError('Please select a video file first.');
        return;
    }
    
    const targetSizeMB = parseInt(targetSizeInput.value);
    if (!targetSizeMB || targetSizeMB < 1 || targetSizeMB > 5000) {
        showError('Please enter a valid target size between 1 and 5000 MB.');
        return;
    }
    
    // Hide other sections
    uploadSection.style.display = 'none';
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';
    
    // Show progress
    progressSection.style.display = 'block';
    progressFill.style.width = '0%';
    progressText.textContent = '0%';
    progressDetails.textContent = 'Preparing compression...';
    
    // Disable compress button
    compressBtn.disabled = true;
    
    // Start progress simulation
    simulateProgress();
    
    // Upload and compress
    uploadAndCompress(selectedFile, targetSizeMB);
}

async function uploadAndCompress(file, targetSizeMB) {
    try {
        // Add warning for large files when using serverless deployment
        if (file.size > 50 * 1024 * 1024) {  // 50MB
            progressDetails.textContent = "Large file detected. Processing may take longer in serverless mode...";
        }
        
        const formData = new FormData();
        formData.append('file', file);
        formData.append('target_size_mb', targetSizeMB);
        
        // Set longer timeout for larger files (serverless functions have time limits)
        const timeoutMs = Math.min(120000, file.size / 1024 / 100);  // Roughly based on file size
        
        const response = await fetch('/api/compress', {
            method: 'POST',
            body: formData,
            // Increase timeout for large files
            signal: AbortSignal.timeout(timeoutMs)
        });
        
        const data = await response.json();
        
        // Stop progress simulation
        if (compressionInterval) {
            clearInterval(compressionInterval);
            compressionInterval = null;
        }
        
        if (response.ok && data.success) {
            // Show success
            progressFill.style.width = '100%';
            progressText.textContent = '100%';
            progressDetails.textContent = 'Compression complete!';
            
            // Wait a moment then show results
            setTimeout(() => {
                showResults(data);
            }, 1000);
        } else {
            showError(data.error || 'Compression failed. Please try again.');
        }
    } catch (error) {
        // Stop progress simulation
        if (compressionInterval) {
            clearInterval(compressionInterval);
            compressionInterval = null;
        }
        
        // Special handling for timeout errors
        if (error.name === 'TimeoutError' || error.name === 'AbortError') {
            showError('Request timed out. The file may be too large for serverless processing. Try a smaller file or a lower target size.');
        } else {
            showError('Network error: ' + error.message);
        }
    }
}

function simulateProgress() {
    let progress = 0;
    const maxProgress = 90; // Don't go to 100% until actual completion
    
    compressionInterval = setInterval(() => {
        progress += Math.random() * 5;
        if (progress > maxProgress) {
            progress = maxProgress;
        }
        
        progressFill.style.width = progress + '%';
        progressText.textContent = Math.floor(progress) + '%';
        
        // Update details with random messages
        const messages = [
            'Analyzing video properties...',
            'Calculating optimal bitrate...',
            'Compressing video frames...',
            'Processing audio stream...',
            'Optimizing for web playback...',
            'Finalizing compression...'
        ];
        const messageIndex = Math.floor((progress / maxProgress) * messages.length);
        progressDetails.textContent = messages[Math.min(messageIndex, messages.length - 1)];
    }, 500);
}

function showResults(data) {
    fileId = data.file_id;
    
    // Update stats
    originalSize.textContent = data.original_size_mb + ' MB';
    compressedSize.textContent = data.compressed_size_mb + ' MB';
    compressionRatio.textContent = data.compression_ratio + '%';
    
    // Hide progress, show results
    progressSection.style.display = 'none';
    resultSection.style.display = 'block';
}

function handleDownload() {
    if (!fileId) {
        showError('No file to download.');
        return;
    }
    
    // Create download link
    const downloadUrl = `/api/download/${fileId}`;
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.download = '';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function showError(message) {
    errorMessage.textContent = message;
    
    // Hide other sections
    uploadSection.style.display = 'none';
    progressSection.style.display = 'none';
    resultSection.style.display = 'none';
    
    // Show error
    errorSection.style.display = 'block';
    
    // Stop progress simulation if running
    if (compressionInterval) {
        clearInterval(compressionInterval);
        compressionInterval = null;
    }
    
    // Re-enable compress button
    compressBtn.disabled = false;
}

function resetForm() {
    // Reset state
    selectedFile = null;
    fileId = null;
    fileInput.value = '';
    
    // Hide all sections
    progressSection.style.display = 'none';
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';
    settingsPanel.style.display = 'none';
    fileInfo.style.display = 'none';
    
    // Show upload section
    uploadSection.style.display = 'block';
    
    // Re-enable compress button
    compressBtn.disabled = false;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

