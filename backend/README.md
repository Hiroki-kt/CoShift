# Shift Scheduling Backend

FastAPI backend for the Shift Scheduling MVP using `uv` for Python package management.

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager

## Quick Start

### 1. Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Setup the project

```bash
# Run the setup script
./scripts/setup.sh

# Or manually
uv sync
```

### 3. Run the development server

```bash
# Using uv
uv run uvicorn main:app --reload

# Using Make
make run

# Using npm (from root directory)
npm run dev:backend
```

## Available Commands

### Using Make

```bash
make help          # Show all available commands
make install       # Install dependencies
make dev           # Install dev dependencies
make test          # Run tests
make lint          # Run linting
make format        # Format code
make run           # Run development server
make clean         # Clean temporary files
```

### Using uv directly

```bash
uv sync                    # Install dependencies
uv sync --dev             # Install with dev dependencies
uv run uvicorn main:app   # Run the application
uv run pytest            # Run tests
uv add <package>          # Add a new dependency
uv add --dev <package>    # Add a dev dependency
uv lock                   # Generate/update lock file
```

### Using npm (from root directory)

```bash
npm run setup:backend     # Setup backend environment
npm run dev:backend       # Run development server
npm run test:backend      # Run tests
npm run lint:backend      # Run linting
npm run format:backend    # Format code
```

## Project Structure

```
backend/
├── app/                  # Application code
│   ├── core/            # Core configuration
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── services/        # Business logic
│   └── routers/         # API routes
├── scripts/             # Utility scripts
├── tests/               # Test files
├── pyproject.toml       # Project configuration
├── uv.lock             # Dependency lock file
├── Makefile            # Development commands
└── Dockerfile          # Container configuration
```

## Development

### Adding Dependencies

```bash
# Add a runtime dependency
uv add fastapi

# Add a development dependency
uv add --dev pytest

# Add with version constraint
uv add "fastapi>=0.100.0"
```

### Code Quality

The project uses several tools for code quality:

- **Black**: Code formatting
- **isort**: Import sorting
- **flake8**: Linting
- **mypy**: Type checking
- **pytest**: Testing

Run all quality checks:

```bash
make format  # Format code
make lint    # Run linting
make test    # Run tests
```

### Environment Variables

Create a `.env` file in the backend directory:

```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/shift_scheduling
VERTEX_AI_PROJECT_ID=your-project-id
VERTEX_AI_LOCATION=us-central1
SECRET_KEY=your-secret-key
```

## Docker

### Build and run with Docker

```bash
# Build the image
docker build -t shift-scheduling-backend .

# Run the container
docker run -p 8000:8000 shift-scheduling-backend
```

### Using Docker Compose

```bash
# From the root directory
docker-compose up backend
```

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app --cov-report=html

# Run specific test file
uv run pytest tests/test_models.py

# Run with verbose output
uv run pytest -v
```

## Deployment

### GCP Cloud Run

```bash
# Build and deploy
gcloud run deploy shift-scheduling-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Using Docker

```bash
# Build production image
docker build -t shift-scheduling-backend .

# Run production server
docker run -p 8000:8000 shift-scheduling-backend
```

## Troubleshooting

### Common Issues

1. **uv not found**: Make sure uv is installed and in your PATH
2. **Python version mismatch**: Ensure you're using Python 3.12+
3. **Dependency conflicts**: Run `uv lock --upgrade` to update dependencies

### Performance Tips

- Use `uv sync --frozen` for faster installs in CI/CD
- Use `uv run` instead of activating virtual environments
- Use `uv lock` to generate reproducible builds

## Contributing

1. Install dev dependencies: `make dev`
2. Make your changes
3. Run tests: `make test`
4. Format code: `make format`
5. Run linting: `make lint`
6. Commit your changes

## License

This project is licensed under the MIT License.
