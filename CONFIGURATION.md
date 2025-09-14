# Configuration Guide

## Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Django Settings
SECRET_KEY=django-insecure-change-me-in-production-please-use-a-secure-key
DEBUG=True

# Database Configuration
# For local development (PostgreSQL)
DB_NAME=credit_system
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# For Docker development
# DATABASE_URL=postgresql://postgres:postgres@db:5432/credit_system

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# For Docker development
# REDIS_URL=redis://redis:6379/0
```

## Setup Instructions

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create .env file:**
   Copy the environment variables above into a `.env` file in the project root.

3. **Database Setup:**
   - Install PostgreSQL
   - Create database: `credit_system`
   - Update database credentials in `.env` if needed

4. **Redis Setup:**
   - Install Redis
   - Start Redis server
   - Update Redis URL in `.env` if needed

5. **Run Migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Start the Application:**
   ```bash
   # Start Django server
   python manage.py runserver
   
   # Start Celery worker (in another terminal)
   celery -A credit_system worker --loglevel=info
   ```

## Docker Setup

1. **Build and run with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

2. **For data ingestion:**
   ```bash
   docker-compose exec web python manage.py ingest_data
   ```
