# Telecom REST API Backend

A Python-based REST API backend for a fictional Ahmedabad-based telecom startup. The project is designed to manage subscribers, prepaid plans, telecom circles, and recharge-related operations through secure and structured APIs.

## Project Overview

The Telecom REST API Backend provides backend services for a prepaid mobile application where users can explore plans, manage subscriber information, and access telecom-related services.

The project focuses on building a scalable backend using FastAPI, database integration, authentication, role-based access control, validation, and API testing.

## Key Features

- **Subscriber Management:** Create, retrieve, update, and manage subscriber records.
- **Prepaid Plan Management:** Manage and explore available prepaid plans.
- **Telecom Circle Management:** Organize telecom services based on service regions.
- **REST API Endpoints:** APIs for managing and accessing application data.
- **JWT Authentication:** Token-based authentication.
- **Role-Based Access Control:** Different access permissions for admin, staff, and end users.
- **Data Validation:** Validate incoming API requests and handle incorrect data.
- **Error Handling:** Centralized handling of application errors.
- **Logging:** Structured application logging.
- **Rate Limiting:** Help protect API endpoints from excessive requests.
- **Redis Caching:** Caching support for frequently accessed data.
- **Automated Testing:** Pytest-based testing structure.
- **Docker Support:** Docker and Docker Compose configuration for running the application and database.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| PostgreSQL | Relational database |
| SQLAlchemy | Database interaction |
| Pydantic | Data validation |
| JWT | Authentication |
| Redis | Caching |
| Pytest | Testing |
| Docker | Containerization |
| Uvicorn | ASGI server |
| k6 | Load testing |

## Project Structure

```text
telecom-rest-api/
│
├── app/
│   ├── controllers/
│   ├── services/
│   ├── repositories/
│   ├── models/
│   ├── schemas/
│   ├── core/
│   └── main.py
│
├── tests/
│
├── scripts/
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── README.md
└── .env.example
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Telecom-REST-API-Backend.git
```

### 2. Navigate to the Project Folder

```bash
cd Telecom-REST-API-Backend
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Update the database connection, JWT secret, and other required configuration values.

Do not upload your actual `.env` file or secret keys to GitHub.

### 6. Run the Application

```bash
uvicorn app.main:app --reload
```

The application should be available at:

```text
http://127.0.0.1:8000
```

### 7. Explore API Documentation

FastAPI provides interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

Alternative documentation:

```text
http://127.0.0.1:8000/redoc
```

## Running with Docker

If Docker is installed and the environment variables are configured, start the services using:

```bash
docker compose up --build
```

To stop the services:

```bash
docker compose down
```

## Running Tests

Run the test suite using:

```bash
python -m pytest -v
```

For a test coverage report, if the coverage package is installed:

```bash
python -m pytest --cov=app --cov-report=term-missing
```

## API Testing

The API can be explored using:

- FastAPI Swagger UI
- Postman
- Automated Pytest test cases

A Postman collection is included in the project files where provided.

## Security Considerations

The project includes security-oriented backend features such as:

- JWT-based authentication.
- Role-based access permissions.
- Request validation.
- Centralized exception handling.
- Rate-limiting support.
- Environment-based configuration for sensitive values.

## Learning Outcomes

Through this project, I worked with:

- REST API development using FastAPI.
- Backend application structure and layered architecture.
- Database models and data management.
- Authentication and authorization concepts.
- API validation and error handling.
- Docker-based application setup.
- Backend testing concepts.
- Caching and performance-testing tools.

## Project Status

This repository contains the project implementation and supporting configuration files. Runtime execution, database integration, automated test results, and load-testing performance should be verified in the target environment before being treated as completed results.

## Author

**Sanika Desale**

Engineering Student | Python Backend Development

