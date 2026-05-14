# Mini RAG Project

A minimal implementation of the RAG (Retrieval-Augmented Generation) model with FastAPI backend and vector database integration using Qdrant.

## Table of Contents
- [Requirements](#requirements)
- [Installation](#installation)
- [Setup](#setup)
- [Running the Project](#running-the-project)
- [Running with Docker](#running-with-docker)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)

## Requirements

- **Python**: 3.8 or above
- **Docker & Docker Compose**: (Optional, for containerized setup)
- **MongoDB**: For data storage
- **Qdrant**: For vector database operations

## Installation

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd mini_rag_project
```

### Step 2: Install Python Dependencies
It's recommended to use **Miniconda** to manage your Python environment:

```bash
# Create a virtual environment (if using miniconda)
conda create -n mini_rag python=3.9
conda activate mini_rag

# Install required packages
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables
Copy the example environment file and update it with your credentials:

```bash
cp .env.example .env
```

Edit `.env` file with your configuration:
- Database credentials
- API keys
- LLM settings
- Other required parameters

## Setup

### Local Setup

1. **Install Dependencies** (see Installation section above)
2. **Configure Environment** (see Setup section above)
3. **Initialize Database**:
   ```bash
   # MongoDB and Qdrant should be running
   # You can start them using Docker Compose (see next section)
   ```

### Using Docker Compose

1. **Navigate to Docker Directory**:
   ```bash
   cd docker
   ```

2. **Copy Environment File**:
   ```bash
   cp ../.env.example ../.env
   ```

3. **Update Credentials**:
   Edit the `.env` file with your:
   - Database connection strings
   - API credentials
   - LLM configuration

4. **Start Services**:
   ```bash
   docker-compose up -d
   ```

## Running the Project

### Run FastAPI Server

```bash
# From the project root directory
cd src
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

**API Documentation**:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Run with Docker Compose

From the `docker` directory:

```bash
docker-compose up
```

This will start:
- FastAPI application
- MongoDB
- Qdrant Vector Database

## Project Structure

```
src/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── controllers/            # Business logic controllers
│   ├── BaseController.py
│   ├── DataController.py
│   ├── NLPController.py
│   ├── ProcessController.py
│   └── project_controller.py
├── models/                 # Data models and schemas
│   ├── BaseDataModel.py
│   ├── ProjectModel.py
│   ├── db_schemes/         # Database schemas
│   └── enums/              # Enumeration types
├── routes/                 # API endpoints
│   ├── base.py
│   ├── data.py
│   ├── nlp.py
│   └── schemes/            # Request/response schemas
├── helpers/                # Utility functions
├── stores/                 # Storage handlers
│   ├── llm/                # LLM integration
│   └── vectordb/           # Vector database operations
└── assets/                 # Static assets and databases
    ├── files/              # Uploaded files
    └── databases/          # Local database storage

docker/
├── docker-compose.yml      # Docker compose configuration
└── mongodb/                # MongoDB data persistence
```

## API Documentation

After starting the server, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

These provide interactive documentation for all available endpoints.

## Troubleshooting

- **Port Already in Use**: If port 8000 is in use, specify a different port: `uvicorn main:app --reload --port 8001`
- **Database Connection Issues**: Ensure MongoDB and Qdrant are running and credentials in `.env` are correct
- **Module Import Errors**: Verify all dependencies are installed: `pip install -r requirements.txt`

## Notes

- Ensure `.env` file is never committed to version control
- For development, use `--reload` flag with uvicorn
- For production, use a proper ASGI server like Gunicorn with Uvicorn workers
