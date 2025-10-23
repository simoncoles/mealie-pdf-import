// Mealie PDF Import JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const uploadStatus = document.getElementById('upload-status');
    const statusMessage = document.getElementById('status-message');
    const spinner = document.getElementById('spinner');
    const results = document.getElementById('results');
    const resultsContent = document.getElementById('results-content');

    // Browse button click
    browseBtn.addEventListener('click', () => {
        fileInput.click();
    });

    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFiles(e.target.files);
        }
    });

    // Drag and drop events
    dropZone.addEventListener('click', () => {
        fileInput.click();
    });

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });

    dropZone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFiles(files);
        }
    });

    function handleFiles(files) {
        // Filter for PDF files only
        const pdfFiles = Array.from(files).filter(file => 
            file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')
        );

        if (pdfFiles.length === 0) {
            showResult('No PDF files found. Please select PDF files only.', 'error');
            return;
        }

        // Process each PDF file
        pdfFiles.forEach(file => uploadFile(file));
    }

    function uploadFile(file) {
        showUploadStatus(`Uploading and processing ${file.name}...`);

        const formData = new FormData();
        formData.append('file', file);

        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            hideUploadStatus();
            
            if (data.success) {
                showResult(
                    `Successfully processed ${file.name}`,
                    'success',
                    `Converted to image and uploaded to Mealie as "${data.filename}"`
                );
            } else {
                showResult(
                    `Failed to process ${file.name}`,
                    'error',
                    data.error || 'Unknown error occurred'
                );
            }
        })
        .catch(error => {
            hideUploadStatus();
            console.error('Upload error:', error);
            showResult(
                `Failed to upload ${file.name}`,
                'error',
                'Network error or server unavailable'
            );
        });
    }

    function showUploadStatus(message) {
        statusMessage.textContent = message;
        spinner.style.display = 'block';
        uploadStatus.style.display = 'block';
        results.style.display = 'none';
    }

    function hideUploadStatus() {
        uploadStatus.style.display = 'none';
        spinner.style.display = 'none';
    }

    function showResult(title, type, details = '') {
        const resultItem = document.createElement('div');
        resultItem.className = `result-item result-${type}`;
        
        resultItem.innerHTML = `
            <strong>${title}</strong>
            ${details ? `<div>${details}</div>` : ''}
        `;

        resultsContent.appendChild(resultItem);
        results.style.display = 'block';

        // Auto-scroll to results
        results.scrollIntoView({ behavior: 'smooth' });
    }

    // Clear results when clicking on drop zone
    dropZone.addEventListener('click', () => {
        resultsContent.innerHTML = '';
        results.style.display = 'none';
    });
});