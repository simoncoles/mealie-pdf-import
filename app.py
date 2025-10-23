"""
Mealie PDF Import Web Application

A Flask web application that allows users to upload PDF files,
converts them to images, and imports them into Mealie as new recipes.
"""

import os
import tempfile
import uuid
from pathlib import Path

import requests
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from pdf2image import convert_from_bytes
from werkzeug.utils import secure_filename

app = Flask(__name__)
# Configuration constants
MAX_UPLOAD_SIZE = 16 * 1024 * 1024  # 16MB max file size

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
if not app.config['SECRET_KEY']:
    import secrets
    app.config['SECRET_KEY'] = secrets.token_hex(32)
    app.logger.warning('Using generated SECRET_KEY. Set SECRET_KEY environment variable for production.')

app.config['MAX_CONTENT_LENGTH'] = MAX_UPLOAD_SIZE

# Mealie configuration
MEALIE_BASE_URL = os.environ.get('MEALIE_BASE_URL', 'http://localhost:9925')
MEALIE_API_TOKEN = os.environ.get('MEALIE_API_TOKEN', '')

# Upload configuration
UPLOAD_FOLDER = Path('uploads')
UPLOAD_FOLDER.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {'pdf'}


def allowed_file(filename):
    """Check if uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def pdf_to_image(pdf_bytes):
    """Convert PDF bytes to images."""
    try:
        # Convert PDF to images (first page only for now)
        images = convert_from_bytes(pdf_bytes, first_page=1, last_page=1, dpi=300)
        return images[0] if images else None
    except Exception as e:
        app.logger.error(f"Error converting PDF to image: {e}")
        return None


def upload_image_to_mealie(image_data, filename):
    """Upload image to Mealie's image import endpoint."""
    if not MEALIE_API_TOKEN:
        raise ValueError("MEALIE_API_TOKEN not configured")
    
    headers = {
        'Authorization': f'Bearer {MEALIE_API_TOKEN}'
    }
    
    # Save image to temporary file
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
        image_data.save(tmp_file.name, 'PNG')
        
        try:
            # Upload to Mealie
            with open(tmp_file.name, 'rb') as f:
                files = {'image': (f'{filename}.png', f, 'image/png')}
                response = requests.post(
                    f'{MEALIE_BASE_URL}/api/recipes/image',
                    headers=headers,
                    files=files,
                    timeout=30
                )
            
            if response.status_code == 200:
                return response.json()
            else:
                # Sanitize error message to avoid exposing sensitive information
                error_msg = f"Mealie API error: {response.status_code}"
                if response.status_code == 401:
                    error_msg += " - Invalid or expired API token"
                elif response.status_code == 404:
                    error_msg += " - Mealie API endpoint not found"
                else:
                    error_msg += " - Request failed"
                raise Exception(error_msg)
                
        finally:
            # Clean up temporary file
            os.unlink(tmp_file.name)


@app.route('/')
def index():
    """Main page with drag & drop interface."""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle PDF file upload and processing."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF files are allowed'}), 400
    
    try:
        # Read PDF file
        pdf_bytes = file.read()
        
        # Convert PDF to image
        image = pdf_to_image(pdf_bytes)
        if not image:
            return jsonify({'error': 'Failed to convert PDF to image'}), 500
        
        # Generate unique filename
        base_filename = secure_filename(file.filename).rsplit('.', 1)[0]
        unique_filename = f"{base_filename}_{uuid.uuid4().hex[:8]}"
        
        # Upload to Mealie
        result = upload_image_to_mealie(image, unique_filename)
        
        return jsonify({
            'success': True,
            'message': 'PDF successfully converted and uploaded to Mealie',
            'filename': unique_filename,
            'mealie_response': result
        })
        
    except ValueError as e:
        app.logger.error(f"Configuration error: {e}")
        return jsonify({'error': 'Service configuration error'}), 500
    except Exception as e:
        app.logger.error(f"Error processing file: {e}")
        return jsonify({'error': 'Failed to process file. Please try again.'}), 500


@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'version': '1.0.0'})


if __name__ == '__main__':
    # Development server - disable debug in production
    app.run(host='0.0.0.0', port=5000, debug=False)