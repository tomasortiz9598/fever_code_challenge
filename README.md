# Fever Events Integration Service

A high-performance microservice that integrates event plans from external providers into the Fever marketplace. The system is designed for scalability, reliability, and maintainability, handling real-time data ingestion and providing fast search capabilities.

## Solution Overview

This service addresses the challenge of integrating external event data into Fever's marketplace while maintaining high performance and reliability. The solution implements a decoupled architecture to handle data ingestion asynchronously, ensuring the API remains responsive even under heavy load or when external services are unavailable.

The system fetches event data from external providers, processes it through a message queue system, and stores it in a PostgreSQL database optimized for fast queries. The API provides sub-second response times regardless of external service availability.

## Architecture

### System Architecture Diagram


```mermaid
graph TB
    subgraph "External Services"
        EXT[External Provider API<br/>https://provider.code-challenge.feverup.com]
    end

    subgraph "Data Ingestion Layer"
        PROD[Producer Service<br/>Fetches XML data every 60s]
    end

    subgraph "Message Queue"
        RMQ[RabbitMQ<br/>Message Broker]
    end

    subgraph "Data Processing Layer"
        WORKER[Worker Service<br/>Processes messages]
    end

    subgraph "Data Storage"
        DB[(PostgreSQL Database<br/>Event data storage)]
    end

    subgraph "API Layer"
        API[FastAPI Service<br/>Search endpoint]
    end

    subgraph "External Clients"
        CLIENT[Client Applications<br/>Search requests]
    end

    EXT -->|XML Data| PROD
    PROD -->|JSON Messages| RMQ
    RMQ -->|Consume Messages| WORKER
    WORKER -->|Upsert Data| DB
    CLIENT -->|Search Requests| API
    API -->|Query Data| DB
    API -->|JSON Response| CLIENT
```

### Database Schema

```mermaid
erDiagram
    BASE_PLANS {
        uuid id PK
        string provider_base_plan_id UK
        string title
        boolean sell_mode_online
        string organizer_company_id
        datetime created_time
        datetime updated_time
    }

    PLANS {
        uuid id PK
        uuid base_plan_id FK
        string provider_plan_id
        datetime starts_at
        datetime ends_at
        datetime sell_from
        datetime sell_to
        boolean ever_online
        datetime created_time
        datetime updated_time
    }

    ZONES {
        uuid id PK
        uuid plan_id FK
        string provider_zone_id
        string name
        decimal price
        integer capacity
        boolean numbered
        datetime created_time
        datetime updated_time
    }

    BASE_PLANS ||--o{ PLANS : "has many"
    PLANS ||--o{ ZONES : "has many"
```

## Functional Requirements

- **Data Ingestion**: Automatically fetch event data from external providers every 60 seconds
- **Data Processing**: Parse XML data and transform it into structured database records
- **Search API**: Provide a single endpoint to search events by date range
- **Data Persistence**: Store all historical event data for future retrieval
- **Error Handling**: Gracefully handle external API failures and network issues

## Non-Functional Requirements

- **Performance**: API responses in hundreds of milliseconds
- **Reliability**: System continues to function when external services are down
- **Scalability**: Handle thousands of events with hundreds of zones per event
- **Availability**: High uptime with minimal service interruptions
- **Data Consistency**: Ensure data integrity across all operations

## Architecture Decisions

### 1. Provider Data Model Alignment
**Decision**: Model database schema closely to provider data structure rather than API response format.

**Rationale**: Assuming all providers will have similar formats, I designed database models to match the provider's data structure rather than the API response. The requirements indicate future operations on this data, so storing maximum data upfront is preferable. Starting with simpler models and later complexifying them with unstable providers could lead to consistency issues. While public API models are simpler for read operations, we may need more data for future operations.

### 2. Asynchronous Processing with Message Queues
**Decision**: Implement RabbitMQ for decoupling data ingestion from API serving.

**Rationale**: The ingestion process is write-heavy and could saturate the database during bulk upserts, making it unavailable for read operations. By using message queues, we ensure API responsiveness while allowing background processing of large data volumes. Service is currently processing base plans one by one for testing and demo purposes but it's prepared to make bulk upserts in small batches


## Technical Debt

- **Producer Connections**: The Producer never closes connections; this could be fixed with a lambda that opens and closes the connection. Lambda should be triggered when the Rabbit queue is empty
- **Error Handling**: Error handling is not ideal; we should add logic for different types of exceptions across the app
- **Error Monitoring**: Add a comprehensive error tracking and alerting system
- **Logging System**: Replace print statements with a proper structured logging system (e.g., Python logging with JSON formatting)
- **Database Migrations**: Implement Alembic for handling database schema changes across environments
- **Database Retries**: Implement retry logic on api service for DB reads
- **Performance Monitoring**: Implement APM tools for system performance tracking
- **Configuration Management**: Move from environment variables to a centralized configuration system
- **Testing Coverage**: Increase test coverage for edge cases and error scenarios
- **Security issues**: We should add SQL injection validations inside the worker/producer. Providers might be vulnerable, so we cannot completely trust their information. Also, the API could be overwhelmed, so we should add a rate limiter
- **Testing**: More tests should be added, especially an e2e test

## Scalability Solutions

### Handling Thousands of Plans with Hundreds of Zones

**Current Implementation**: Each worker processes one base plan at a time to prevent database overload.

**Optimization Strategy**:
- Implement batch processing where workers consume small batches of base plans (5-10 plans per batch)
- Use database connection pooling to handle concurrent operations
- Implement horizontal scaling by adding more worker instances
- Use database partitioning for large datasets

### High Traffic Response (5k-10k requests/second)

**Solution**:
- **Load Balancing**: Implement multiple API instances behind a load balancer
- **Database Optimization**:
  - Add read replicas for query distribution
  - Implement database indexing strategy for common query patterns
  - Use connection pooling and query optimization

### Performance Optimization Under Heavy Load

**Strategies**:
- **Query Optimization**: Use database views for complex queries and implement query result caching
- **Pagination**: The endpoint could be paginated to return a few events and avoid network overload
- **Resource Monitoring**: Implement real-time monitoring to identify bottlenecks and scale resources accordingly

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Python 3.12+
- pipenv

### Running the Application

```bash
# Install dependencies and start the application
make run

# Or manually install dependencies
make install-deps

# Clean up containers and volumes
make clean
```

The application will start all services:
- **PostgreSQL** database on port **5432**
- **FastAPI** service on port **80**
- **RabbitMQ** on ports 5672 and **15672**
- **Producer** and **Worker** services

### API Usage

```bash
# Search events in a date range
curl "http://localhost:80/?starts_at=2024-01-01T00:00:00&ends_at=2024-12-31T23:59:59"
```

## Development


### Key Components
- **Producer**: Fetches data from external API and publishes to RabbitMQ
- **Worker**: Consumes messages and performs database upserts
- **API**: FastAPI service providing search endpoint
- **Database**: PostgreSQL with optimized schema for event data

## Monitoring and Observability

The system includes monitoring capabilities:
- Health checks for all services
- Database connection monitoring
- Message queue status tracking
- API response time monitoring
