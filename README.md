# Mealie PDF Import

A Python-based web application that allows you to drag & drop PDF files to convert them to images and import them into Mealie as new recipes.

![License](https://img.shields.io/github/license/simoncoles/mealie-pdf-import)
![Docker Build](https://github.com/simoncoles/mealie-pdf-import/workflows/Build%20and%20Push%20Docker%20Image/badge.svg)

## Features

- **Drag & Drop Interface**: Simple web interface for uploading PDF files
- **PDF to Image Conversion**: Automatically converts PDF pages to high-quality images
- **Mealie Integration**: Seamlessly imports converted images into Mealie as new recipes
- **Docker Support**: Easy deployment with Docker and Docker Compose
- **DevContainer**: Full development environment setup for VS Code
- **Health Checks**: Built-in health monitoring for production deployments

## Quick Start

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/simoncoles/mealie-pdf-import.git
cd mealie-pdf-import
```

2. Copy the environment file and configure it:
```bash
cp .env.example .env
```

3. Edit `.env` file with your Mealie configuration:
```bash
MEALIE_BASE_URL=http://your-mealie-instance:9925
MEALIE_API_TOKEN=your-mealie-api-token
SECRET_KEY=your-secret-key-here
```

4. Start the application:
```bash
docker-compose up -d
```

5. Open your browser and navigate to `http://localhost:5000`

### Using Pre-built Docker Image

If you prefer to use the pre-built image from GitHub Container Registry:

```bash
docker run -d \
  --name mealie-pdf-import \
  -p 5000:5000 \
  -e MEALIE_BASE_URL=http://your-mealie-instance:9925 \
  -e MEALIE_API_TOKEN=your-mealie-api-token \
  -e SECRET_KEY=your-secret-key \
  ghcr.io/simoncoles/mealie-pdf-import:latest
```

## Development

### Using DevContainer (Recommended)

1. Open the project in VS Code
2. When prompted, click "Reopen in Container"
3. The development environment will be automatically set up
4. Run the application:
```bash
python app.py
```

### Local Development

1. Install Python 3.11 and system dependencies:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3.11 python3-pip poppler-utils

# macOS
brew install python@3.11 poppler

# Windows (using chocolatey)
choco install python poppler
```

2. Create and activate a virtual environment:
```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
export MEALIE_BASE_URL=http://localhost:9925
export MEALIE_API_TOKEN=your-mealie-api-token
export FLASK_ENV=development
export FLASK_DEBUG=1
```

5. Run the application:
```bash
python app.py
```

## Configuration

The application can be configured using environment variables:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `MEALIE_BASE_URL` | URL of your Mealie instance | `http://localhost:9925` | Yes |
| `MEALIE_API_TOKEN` | Mealie API token for authentication | - | Yes |
| `SECRET_KEY` | Flask secret key for sessions | `dev-secret-key-change-in-production` | No |

### Getting a Mealie API Token

1. Log into your Mealie instance
2. Go to User Settings → API Tokens
3. Create a new token with appropriate permissions
4. Copy the token and use it as `MEALIE_API_TOKEN`

## Usage

1. Open the web interface in your browser
2. Drag and drop PDF files onto the upload area, or click to browse files
3. The application will:
   - Convert the first page of the PDF to a high-quality image
   - Upload the image to Mealie's image import endpoint
   - Display the results

## API Endpoints

- `GET /` - Main web interface
- `POST /upload` - Upload and process PDF files
- `GET /health` - Health check endpoint

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Browser   │ -> │  Flask Web App   │ -> │     Mealie      │
│   (Drag & Drop) │    │  (PDF->Image)    │    │  (Recipe Import)│
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

The application uses:
- **Flask** for the web framework
- **pdf2image** for PDF to image conversion
- **Pillow** for image processing
- **requests** for Mealie API communication

## Deployment

### Production Deployment

1. Use the provided `docker-compose.yml` file
2. Set up proper environment variables
3. Use a reverse proxy (nginx/traefik) for SSL termination
4. Consider using Docker secrets for sensitive data

### GitHub Actions

The repository includes a GitHub Action that automatically builds and pushes Docker images to GitHub Container Registry on every push to the main branch.

### Health Monitoring

The application includes a `/health` endpoint that can be used for monitoring:

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

## Security Considerations

- Change the default `SECRET_KEY` in production
- Use proper authentication for Mealie API tokens
- Consider rate limiting for the upload endpoint
- Run the container as a non-root user (included in Dockerfile)
- Keep dependencies updated

## Troubleshooting

### Common Issues

1. **PDF conversion fails**: Ensure `poppler-utils` is installed
2. **Mealie API errors**: Verify the API token and base URL
3. **Large files fail**: Check the `MAX_CONTENT_LENGTH` setting (default: 16MB)
4. **Memory issues**: Adjust the number of gunicorn workers

### Logs

Check application logs:
```bash
docker-compose logs mealie-pdf-import
```

### Debug Mode

For development, set `FLASK_DEBUG=1` to enable debug mode.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Mealie](https://github.com/mealie-recipes/mealie) - The recipe management system
- [pdf2image](https://github.com/Belval/pdf2image) - PDF to image conversion
- [Flask](https://flask.palletsprojects.com/) - Web framework
