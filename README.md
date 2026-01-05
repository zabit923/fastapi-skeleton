# FastAPI Skeleton

Production-ready FastAPI application skeleton with modern Python stack and best practices.

## Features

- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy 2.0** - Async ORM with PostgreSQL support
- **Alembic** - Database migrations
- **Dishka** - Dependency injection container
- **Taskiq** - Distributed task queue with Redis backend
- **Kafka** - Event streaming with FastStream and aiokafka
- **Elasticsearch** - Full-text search and analytics
- **AWS S3** - File storage integration with aioboto3
- **JWT Authentication** - Token-based auth with cryptography
- **i18n** - Internationalization support with Babel
- **Testing** - Pytest with async support and mocking

## Tech Stack

- **Python 3.12**
- **FastAPI** - Web framework
- **SQLAlchemy + asyncpg** - Database ORM
- **PostgreSQL** - Primary database
- **Redis** - Caching and task queue backend
- **Kafka** - Event streaming
- **Elasticsearch** - Search engine
- **Pydantic V2** - Data validation
- **Poetry** - Dependency management

## Requirements

- Python ~3.12
- PostgreSQL
- Redis
- Kafka (optional)
- Elasticsearch (optional)
- AWS S3 (optional, for file storage)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd fastapi-skeleton
```

2. Install dependencies using Poetry:
```bash
poetry install
```

3. Activate the virtual environment:
```bash
poetry shell
```

## Configuration

Create a `.env` file in the project root based on environment variables with prefix `FASTAPI_CFG__`:

### Database Configuration
```bash
FASTAPI_CFG__POSTGRES_USER=postgres
FASTAPI_CFG__POSTGRES_PASSWORD=yourpassword
FASTAPI_CFG__POSTGRES_HOST=localhost
FASTAPI_CFG__POSTGRES_PORT=5432
FASTAPI_CFG__POSTGRES_DB=postgres
```

### Redis Configuration
```bash
FASTAPI_CFG__REDIS_PASSWORD=yourpassword
FASTAPI_CFG__CACHE_REDIS_PASSWORD=yourpassword
```

### AWS S3 Configuration
```bash
FASTAPI_CFG__AWS_ACCESS_KEY=your_access_key
FASTAPI_CFG__AWS_SECRET_KEY=your_secret_key
```

### Kafka Configuration
Environment variables are defined in `source/config/settings.py` with defaults.

### Docker Secrets
The application supports reading sensitive data from Docker secrets located in `/run/secrets/`:
- `s3_access_key`
- `s3_secret_key`
- `redis_skeleton_password`
- `redis_cache_password`
- PostgreSQL credentials

## Database Setup

1. Create database:
```bash
createdb postgres
```

2. Run migrations:
```bash
alembic upgrade head
```

3. Create new migration:
```bash
alembic revision --autogenerate -m "description"
```

## Running the Application

### Development Server
```bash
uvicorn source.main:create_app --factory --reload --host 0.0.0.0 --port 8088
```

### Production Server
Set `FASTAPI_CFG__RUN__PRODUCTION=true` for production logging.

## Project Structure

```
fastapi-skeleton/
├── source/
│   ├── api/                    # API layer
│   │   ├── api_v1/            # API version 1
│   │   │   ├── kafka/         # Kafka consumers
│   │   │   └── views/         # HTTP endpoints
│   │   ├── dependency/        # FastAPI dependencies
│   │   │   ├── auth/          # Authentication
│   │   │   ├── file/          # File handling
│   │   │   ├── i18n/          # Internationalization
│   │   │   └── kafka/         # Kafka publishers
│   │   ├── interactors/       # Business logic layer
│   │   └── routers/           # Route registration
│   ├── common/                # Common utilities
│   ├── config/                # Configuration
│   │   └── secure/            # Security configs
│   ├── db/                    # Database layer
│   │   └── models/            # SQLAlchemy models
│   ├── errors/                # Custom exceptions
│   ├── filters/               # Query filters
│   ├── schemas/               # Pydantic schemas
│   ├── services/              # Service layer
│   ├── tasks/                 # Background tasks (Taskiq)
│   │   └── scheduled/         # Scheduled tasks
│   ├── tests/                 # Tests
│   ├── types/                 # Custom types
│   ├── utils/                 # Utility functions
│   ├── ioc.py                 # Dependency injection setup
│   └── main.py                # Application entry point
├── alembic/                   # Database migrations
├── docker/                    # Docker configurations
├── init_scripts/              # Initialization scripts
├── scripts/                   # Utility scripts
├── pyproject.toml            # Poetry dependencies
└── README.md
```

## API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8088/io/docs
- **ReDoc**: http://localhost:8088/io/redoc

## Development

### Code Style
The project uses:
- **Black** for code formatting
- **Pre-commit** hooks for code quality

Install pre-commit hooks:
```bash
pre-commit install
```

### Testing
Run tests:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=source
```

### Background Tasks
Start Taskiq worker:
```bash
taskiq worker source.tasks.register:broker
```

## Key Components

### Dependency Injection (Dishka)
Configured in `source/ioc.py`. Provides scoped dependencies for database sessions, services, and repositories.

### Authentication
JWT-based authentication with support for:
- Access tokens
- Internal tokens
- Token verification

### File Upload
AWS S3 integration for file storage with automatic image compression.

### Internationalization
Multi-language support using Babel. Translation files located in `source/translations/`.

### Background Tasks
Taskiq integration for:
- Asynchronous task execution
- Scheduled tasks
- Kafka message publishing

### Error Handling
Custom exception hierarchy in `source/errors/` for consistent error responses.
