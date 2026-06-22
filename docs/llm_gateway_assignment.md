# Enterprise-Grade LLM Gateway Platform - Assignment & Requirements

## Project Overview

The **LLM Gateway Platform** is an enterprise-grade API abstraction layer that provides a unified interface for integrating multiple AI providers (OpenAI, Anthropic, Google, Azure, Hugging Face, etc.). It handles provider-agnostic request routing, token tracking, caching, retry mechanisms, request logging, and comprehensive observability.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CLIENT APPLICATIONS                          │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                    HTTP/gRPC Requests
                           │
        ┌──────────────────▼──────────────────┐
        │    FastAPI Application Layer        │
        │  ┌───────────────────────────────┐  │
        │  │   Request Validation & Auth   │  │
        │  │   Rate Limiting & Quota Mgmt  │  │
        │  └───────────────────────────────┘  │
        └──────────────────┬──────────────────┘
                           │
        ┌──────────────────▼──────────────────┐
        │   Routing & Load Balancing Layer    │
        │  ┌───────────────────────────────┐  │
        │  │  Model Selection Logic        │  │
        │  │  Provider Routing             │  │
        │  │  Fallback Handling            │  │
        │  └───────────────────────────────┘  │
        └──────────────────┬──────────────────┘
                           │
        ┌──────────────────▼──────────────────┐
        │    Adapter Layer (Provider Agnostic)│
        │  ┌───────────────────────────────┐  │
        │  │  OpenAI Adapter               │  │
        │  │  Anthropic Adapter            │  │
        │  │  Google Vertex Adapter        │  │
        │  │  Azure OpenAI Adapter         │  │
        │  │  Hugging Face Adapter         │  │
        │  └───────────────────────────────┘  │
        └──────────────────┬──────────────────┘
                           │
    ┌──────────┬───────────┼────────────┬──────────────┐
    │          │           │            │              │
    ▼          ▼           ▼            ▼              ▼
  OpenAI   Anthropic    Google      Azure         HuggingFace
  API      Claude API   Vertex      OpenAI        Inference API
    │          │           │            │              │
    └──────────┴───────────┴────────────┴──────────────┘
                           │
    ┌──────────┬───────────┼────────────┬──────────────┐
    │          │           │            │              │
    ▼          ▼           ▼            ▼              ▼
  Redis    PostgreSQL   Kafka      OpenTelemetry   S3/GCS
  Cache    Audit Log    Events     Metrics & Traces Logging
```

---

## System Architecture Components

### 1. **Core Components**

| Component | Purpose | Technology |
|-----------|---------|-----------|
| **Request Handler** | Validates, authenticates, and routes requests | FastAPI, Pydantic |
| **Provider Adapters** | Abstracts provider-specific APIs | Custom Adapter Pattern |
| **Prompt Management** | Versioning, caching, and optimization | PostgreSQL + Redis |
| **Token Tracker** | Real-time token counting and cost calculation | Custom Token Counter |
| **Request Logger** | Comprehensive audit trail | PostgreSQL + Kafka |
| **Caching Layer** | Response caching and semantic similarity | Redis + Milvus |
| **Retry Engine** | Exponential backoff and fallback strategies | APScheduler |
| **Model Router** | Intelligent model selection and LB | Custom Routing Engine |
| **Observability** | Metrics, traces, and logs | OpenTelemetry, Prometheus |

---

## API Endpoints

### **1. Chat Completion Endpoints**

#### 1.1 **Create Chat Completion** (Streaming & Non-Streaming)

```
POST /v1/chat/completions
```

**Purpose:** Primary endpoint for chat-based interactions with multiple AI providers.

**Request Body:**
```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant."
    },
    {
      "role": "user",
      "content": "Explain quantum computing in simple terms."
    }
  ],
  "model": "gpt-4-turbo",
  "provider": "openai",
  "temperature": 0.7,
  "top_p": 0.9,
  "max_tokens": 2000,
  "stream": false,
  "cache_enabled": true,
  "timeout_seconds": 30,
  "retry_config": {
    "max_retries": 3,
    "backoff_factor": 2.0,
    "retry_on_status": [429, 500, 502, 503]
  },
  "metadata": {
    "user_id": "user_123",
    "session_id": "sess_456",
    "tags": ["support", "urgent"]
  }
}
```

**Response (Non-Streaming):**
```json
{
  "id": "chatcmpl-8K4jZvK9",
  "object": "chat.completion",
  "created": 1699564800,
  "model": "gpt-4-turbo",
  "provider": "openai",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Quantum computing leverages quantum bits (qubits)..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 45,
    "completion_tokens": 156,
    "total_tokens": 201,
    "estimated_cost": 0.00621
  },
  "cache_hit": false,
  "latency_ms": 2341,
  "request_id": "req_abc123xyz",
  "traced": true
}
```

**Response (Streaming):**
```
data: {"id":"chatcmpl-8K4jZvK9","choices":[{"delta":{"role":"assistant","content":"Quantum"},"index":0}]}
data: {"id":"chatcmpl-8K4jZvK9","choices":[{"delta":{"content":" computing"},"index":0}]}
...
data: [DONE]
```

**Query Parameters:**
- `include_usage`: Include token usage statistics (default: true)
- `include_trace_id`: Include OpenTelemetry trace ID (default: true)

**Requirements:**
- Valid API key in `Authorization: Bearer <key>` header
- Message list cannot be empty
- Model must be supported by selected provider
- Max tokens must be within model limits
- Temperature: 0.0 - 2.0
- Top_p: 0.0 - 1.0

---

#### 1.2 **Batch Chat Completions**

```
POST /v1/chat/completions/batch
```

**Purpose:** Submit multiple completion requests for efficient batch processing.

**Request Body:**
```json
{
  "requests": [
    {
      "id": "batch_1",
      "messages": [{"role": "user", "content": "What is AI?"}],
      "model": "gpt-4-turbo",
      "provider": "openai"
    },
    {
      "id": "batch_2",
      "messages": [{"role": "user", "content": "What is ML?"}],
      "model": "claude-3-opus",
      "provider": "anthropic"
    }
  ],
  "webhook_url": "https://your-app.com/webhook/batch-results",
  "timeout_minutes": 60
}
```

**Response:**
```json
{
  "batch_id": "batch_67890xyz",
  "status": "queued",
  "created_at": "2024-01-15T10:30:00Z",
  "request_count": 2,
  "webhook_url": "https://your-app.com/webhook/batch-results",
  "estimated_completion": "2024-01-15T11:30:00Z"
}
```

**Requirements:**
- Maximum 10,000 requests per batch
- Webhook URL must be HTTPS and publicly accessible
- Timeout must be between 1 and 1440 minutes
- Each request must have unique ID within batch

---

### **2. Prompt Management Endpoints**

#### 2.1 **Create Prompt Template**

```
POST /v1/prompts
```

**Purpose:** Create reusable prompt templates with versioning and dynamic variables.

**Request Body:**
```json
{
  "name": "customer_support_v1",
  "description": "General customer support prompt",
  "content": "You are a helpful customer support agent. Customer query: {user_query}\n\nContext: {context}\n\nRespond professionally and concisely.",
  "variables": [
    {
      "name": "user_query",
      "type": "string",
      "required": true,
      "description": "The customer's question"
    },
    {
      "name": "context",
      "type": "string",
      "required": false,
      "description": "Relevant customer information"
    }
  ],
  "tags": ["support", "customer-service"],
  "optimizations": {
    "cache": true,
    "compression": true,
    "token_optimization": true
  }
}
```

**Response:**
```json
{
  "id": "prompt_abc123",
  "name": "customer_support_v1",
  "version": 1,
  "created_at": "2024-01-15T10:30:00Z",
  "created_by": "user_123",
  "status": "active",
  "content": "You are a helpful customer support agent...",
  "variable_count": 2,
  "estimated_tokens": 85
}
```

---

#### 2.2 **Execute Prompt with Variables**

```
POST /v1/prompts/{prompt_id}/execute
```

**Purpose:** Execute a template-based prompt with variable substitution.

**Request Body:**
```json
{
  "model": "gpt-4-turbo",
  "provider": "openai",
  "variables": {
    "user_query": "How do I reset my password?",
    "context": "User account created 2 years ago, no recent activity"
  },
  "temperature": 0.7,
  "stream": false
}
```

**Response:** Same as Chat Completion endpoint

**Requirements:**
- All required variables must be provided
- Variable values must match declared types
- Prompt must exist and be in 'active' status

---

#### 2.3 **Get Prompt History & Versions**

```
GET /v1/prompts/{prompt_id}/versions
```

**Query Parameters:**
- `limit`: Number of versions to return (1-100, default: 10)
- `offset`: Pagination offset (default: 0)
- `include_content`: Include full prompt content (default: false)

**Response:**
```json
{
  "prompt_id": "prompt_abc123",
  "versions": [
    {
      "version": 3,
      "created_at": "2024-01-15T12:00:00Z",
      "created_by": "user_456",
      "change_summary": "Improved tone and clarity",
      "status": "active"
    },
    {
      "version": 2,
      "created_at": "2024-01-14T15:30:00Z",
      "created_by": "user_123",
      "change_summary": "Initial draft",
      "status": "archived"
    }
  ],
  "total_versions": 3
}
```

---

### **3. Provider Management Endpoints**

#### 3.1 **List Available Providers & Models**

```
GET /v1/providers
```

**Purpose:** Retrieve all configured providers and their supported models.

**Response:**
```json
{
  "providers": [
    {
      "id": "openai",
      "name": "OpenAI",
      "status": "active",
      "models": [
        {
          "id": "gpt-4-turbo",
          "display_name": "GPT-4 Turbo",
          "context_window": 128000,
          "cost_per_1k_input": 0.01,
          "cost_per_1k_output": 0.03,
          "supported_features": ["vision", "function_calling", "streaming"],
          "rate_limit": 3500,
          "availability": "available"
        },
        {
          "id": "gpt-3.5-turbo",
          "display_name": "GPT-3.5 Turbo",
          "context_window": 4096,
          "cost_per_1k_input": 0.0015,
          "cost_per_1k_output": 0.002,
          "availability": "available"
        }
      ]
    },
    {
      "id": "anthropic",
      "name": "Anthropic Claude",
      "status": "active",
      "models": [
        {
          "id": "claude-3-opus",
          "display_name": "Claude 3 Opus",
          "context_window": 200000,
          "cost_per_1k_input": 0.015,
          "cost_per_1k_output": 0.075,
          "availability": "available"
        }
      ]
    }
  ],
  "total_providers": 5,
  "last_updated": "2024-01-15T10:30:00Z"
}
```

---

#### 3.2 **Get Provider Health Status**

```
GET /v1/providers/{provider_id}/health
```

**Purpose:** Check provider availability and performance metrics.

**Response:**
```json
{
  "provider_id": "openai",
  "status": "healthy",
  "uptime_percentage": 99.98,
  "last_check": "2024-01-15T10:30:00Z",
  "response_time_ms": 245,
  "rate_limit_remaining": 3400,
  "rate_limit_reset_at": "2024-01-15T11:00:00Z",
  "estimated_tokens_available": 95000,
  "alerts": []
}
```

---

#### 3.3 **Add/Configure New Provider**

```
POST /v1/providers
```

**Request Body:**
```json
{
  "provider_type": "openai",
  "config": {
    "api_key": "sk-...",
    "base_url": "https://api.openai.com/v1",
    "timeout": 30,
    "max_retries": 3
  },
  "rate_limits": {
    "requests_per_minute": 60,
    "tokens_per_minute": 90000
  },
  "priority": 1,
  "fallback_order": ["anthropic", "google"]
}
```

**Requirements:**
- Valid API key required
- Provider type must be supported
- Rate limits must be positive integers
- Base URL must be HTTPS (except localhost for testing)

---

### **4. Caching & Optimization Endpoints**

#### 4.1 **Check Cache Hit Probability**

```
POST /v1/cache/similarity-check
```

**Purpose:** Check if a similar prompt exists in cache to optimize costs.

**Request Body:**
```json
{
  "prompt": "Explain machine learning in simple terms",
  "model": "gpt-4-turbo",
  "provider": "openai",
  "similarity_threshold": 0.85
}
```

**Response:**
```json
{
  "cached_prompts": [
    {
      "cache_key": "cache_key_123",
      "similarity_score": 0.92,
      "prompt": "What is machine learning? Explain in simple terms.",
      "cached_at": "2024-01-14T15:30:00Z",
      "ttl_remaining_seconds": 86400,
      "estimated_savings": 0.00145
    }
  ],
  "recommendation": "Similar cached response found. Consider using cache_id instead."
}
```

---

#### 4.2 **Invalidate Cache**

```
DELETE /v1/cache/{cache_key}
```

**Purpose:** Manually invalidate specific cached responses.

**Query Parameters:**
- `cascade`: Clear related cached entries (boolean)
- `pattern`: Invalidate by pattern matching (e.g., "user_123:*")

**Response:**
```json
{
  "cache_key": "cache_key_123",
  "status": "invalidated",
  "related_entries_cleared": 5,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

### **5. Token Tracking & Analytics Endpoints**

#### 5.1 **Get Token Usage Statistics**

```
GET /v1/analytics/tokens
```

**Query Parameters:**
- `start_date`: ISO 8601 format (required)
- `end_date`: ISO 8601 format (required)
- `provider`: Filter by provider (optional)
- `model`: Filter by model (optional)
- `user_id`: Filter by user (optional)
- `granularity`: hourly, daily, monthly (default: daily)

**Response:**
```json
{
  "period": {
    "start": "2024-01-01T00:00:00Z",
    "end": "2024-01-15T23:59:59Z"
  },
  "summary": {
    "total_tokens": 1250000,
    "prompt_tokens": 850000,
    "completion_tokens": 400000,
    "estimated_cost": 156.75,
    "average_cost_per_request": 0.052
  },
  "by_provider": {
    "openai": {
      "tokens": 750000,
      "cost": 95.25,
      "requests": 2500
    },
    "anthropic": {
      "tokens": 500000,
      "cost": 61.50,
      "requests": 1200
    }
  },
  "by_model": {
    "gpt-4-turbo": {
      "tokens": 600000,
      "cost": 72.00
    },
    "claude-3-opus": {
      "tokens": 500000,
      "cost": 61.50
    }
  },
  "daily_breakdown": [
    {
      "date": "2024-01-01",
      "tokens": 85000,
      "cost": 10.50,
      "requests": 250
    }
  ]
}
```

---

#### 5.2 **Get Cost Estimates**

```
POST /v1/analytics/cost-estimate
```

**Purpose:** Estimate costs before executing requests.

**Request Body:**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "Long prompt that needs cost estimation..."
    }
  ],
  "model": "gpt-4-turbo",
  "provider": "openai",
  "estimated_output_tokens": 1000
}
```

**Response:**
```json
{
  "model": "gpt-4-turbo",
  "provider": "openai",
  "estimated_input_tokens": 85,
  "estimated_output_tokens": 1000,
  "total_estimated_tokens": 1085,
  "cost": {
    "input_cost": 0.00085,
    "output_cost": 0.03,
    "total_cost": 0.03085
  },
  "confidence_level": 0.92
}
```

---

### **6. Request Management & Logging Endpoints**

#### 6.1 **Get Request Details**

```
GET /v1/requests/{request_id}
```

**Purpose:** Retrieve detailed information about a specific request.

**Response:**
```json
{
  "request_id": "req_abc123xyz",
  "user_id": "user_123",
  "session_id": "sess_456",
  "status": "completed",
  "model": "gpt-4-turbo",
  "provider": "openai",
  "created_at": "2024-01-15T10:30:00Z",
  "completed_at": "2024-01-15T10:32:21Z",
  "duration_ms": 2341,
  "request_body": {
    "messages": [...],
    "temperature": 0.7
  },
  "response_summary": {
    "finish_reason": "stop",
    "content_length": 156,
    "tokens_used": 201
  },
  "cache_info": {
    "cache_hit": false,
    "cache_key": "cache_key_123"
  },
  "retries": {
    "attempt_count": 1,
    "total_retries": 0
  },
  "trace_id": "trace_xyz789",
  "metadata": {
    "tags": ["support", "urgent"],
    "custom_field": "custom_value"
  }
}
```

---

#### 6.2 **Search Request Logs**

```
GET /v1/requests/search
```

**Query Parameters:**
- `user_id`: Filter by user
- `model`: Filter by model
- `provider`: Filter by provider
- `status`: completed, failed, pending
- `start_date`: ISO 8601 format
- `end_date`: ISO 8601 format
- `limit`: 1-500 (default: 50)
- `offset`: Pagination offset
- `sort_by`: created_at, duration, cost (default: created_at)

**Response:**
```json
{
  "total": 1250,
  "limit": 50,
  "offset": 0,
  "requests": [
    {
      "request_id": "req_abc123",
      "user_id": "user_123",
      "created_at": "2024-01-15T10:30:00Z",
      "duration_ms": 2341,
      "status": "completed",
      "tokens_used": 201,
      "cost": 0.00621
    }
  ],
  "aggregates": {
    "total_requests": 1250,
    "successful": 1240,
    "failed": 10,
    "average_duration_ms": 1850
  }
}
```

---

### **7. Observability & Monitoring Endpoints**

#### 7.1 **Get System Metrics**

```
GET /v1/monitoring/metrics
```

**Purpose:** Real-time system health and performance metrics.

**Response:**
```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "system": {
    "uptime_seconds": 864000,
    "requests_per_second": 125.5,
    "active_connections": 450,
    "queue_size": 23
  },
  "performance": {
    "p50_latency_ms": 245,
    "p95_latency_ms": 1200,
    "p99_latency_ms": 2100,
    "average_latency_ms": 580
  },
  "reliability": {
    "success_rate": 99.2,
    "error_rate": 0.8,
    "timeout_rate": 0.05,
    "cache_hit_rate": 32.5
  },
  "providers": {
    "openai": {
      "status": "healthy",
      "requests_last_hour": 8500,
      "error_rate": 0.3
    },
    "anthropic": {
      "status": "healthy",
      "requests_last_hour": 5200,
      "error_rate": 0.1
    }
  },
  "resources": {
    "memory_usage_percent": 65.2,
    "cpu_usage_percent": 42.1,
    "database_connections": 15,
    "redis_memory_mb": 450
  }
}
```

---

#### 7.2 **Get Distributed Traces**

```
GET /v1/monitoring/traces/{trace_id}
```

**Purpose:** Retrieve detailed OpenTelemetry trace for a request.

**Response:**
```json
{
  "trace_id": "trace_xyz789",
  "spans": [
    {
      "span_id": "span_1",
      "parent_span_id": null,
      "operation": "chat_completion",
      "start_time": "2024-01-15T10:30:00Z",
      "duration_ms": 2341,
      "status": "OK",
      "attributes": {
        "model": "gpt-4-turbo",
        "provider": "openai",
        "cache_hit": false
      }
    },
    {
      "span_id": "span_2",
      "parent_span_id": "span_1",
      "operation": "validate_request",
      "duration_ms": 15,
      "status": "OK"
    },
    {
      "span_id": "span_3",
      "parent_span_id": "span_1",
      "operation": "check_cache",
      "duration_ms": 8,
      "status": "OK",
      "attributes": {
        "cache_hit": false
      }
    },
    {
      "span_id": "span_4",
      "parent_span_id": "span_1",
      "operation": "call_openai_api",
      "duration_ms": 2300,
      "status": "OK",
      "attributes": {
        "tokens_used": 201
      }
    }
  ]
}
```

---

#### 7.3 **Get Alerts & Incidents**

```
GET /v1/monitoring/alerts
```

**Query Parameters:**
- `severity`: critical, warning, info
- `status`: active, resolved
- `limit`: 1-100 (default: 20)

**Response:**
```json
{
  "alerts": [
    {
      "alert_id": "alert_123",
      "severity": "warning",
      "title": "High Error Rate on OpenAI",
      "description": "Error rate exceeded 5% threshold",
      "created_at": "2024-01-15T10:15:00Z",
      "status": "active",
      "affected_provider": "openai",
      "metrics": {
        "current_error_rate": 7.2,
        "threshold": 5.0
      },
      "suggested_action": "Check OpenAI service status or scale fallback provider"
    }
  ],
  "total_active": 3
}
```

---

### **8. Admin & Configuration Endpoints**

#### 8.1 **Manage API Keys**

```
POST /v1/admin/api-keys
```

**Request Body:**
```json
{
  "name": "Production API Key",
  "description": "For production traffic",
  "permissions": ["chat.completions", "prompts.read", "analytics.read"],
  "rate_limit": {
    "requests_per_minute": 1000,
    "tokens_per_day": 10000000
  },
  "expires_in_days": 365,
  "ip_whitelist": ["203.0.113.0/24"],
  "allowed_models": ["gpt-4-turbo", "gpt-3.5-turbo"],
  "allowed_providers": ["openai"]
}
```

**Response:**
```json
{
  "api_key_id": "key_abc123",
  "api_key": "sk-gw-...",
  "created_at": "2024-01-15T10:30:00Z",
  "expires_at": "2025-01-15T10:30:00Z",
  "note": "Store API key securely. You won't be able to see it again."
}
```

---

#### 8.2 **Get Usage & Quota**

```
GET /v1/admin/quota
```

**Response:**
```json
{
  "api_key_id": "key_abc123",
  "limits": {
    "requests_per_minute": 1000,
    "tokens_per_day": 10000000
  },
  "usage_current_period": {
    "requests_this_minute": 245,
    "tokens_today": 3500000,
    "cost_today": 425.50
  },
  "quota_remaining": {
    "requests": 755,
    "tokens": 6500000,
    "cost": 1024.50
  },
  "reset_at": "2024-01-16T00:00:00Z"
}
```

---

## System Requirements

### **1. Infrastructure Requirements**

| Component | Requirement | Notes |
|-----------|-----------|-------|
| **Memory** | 16 GB minimum, 32 GB recommended | 4 GB per application instance, rest for data stores |
| **CPU** | 8+ cores (2.4 GHz) | 4 cores minimum for small deployments |
| **Storage** | 500 GB+ SSD | For PostgreSQL, logs, and cache |
| **Network** | 1 Gbps+ | Low latency critical for streaming responses |
| **OS** | Linux (Ubuntu 20.04+) or macOS | Docker recommended for portability |

---

### **2. Software Dependencies**

```
Core Framework:
- Python 3.10+
- FastAPI 0.104+
- Uvicorn 0.24+
- Pydantic 2.0+

Async & Concurrency:
- asyncio (built-in)
- aiohttp 3.9+
- httpx 0.25+

Data Storage:
- PostgreSQL 14+ (async driver: asyncpg 0.29+)
- Redis 7.0+ (async driver: redis 5.0+)
- SQLAlchemy 2.0+ (async support)
- Alembic 1.13+ (migrations)

Message Queue:
- Apache Kafka 3.0+ (driver: aiokafka 0.8+)
- Or RabbitMQ 3.12+ (driver: aio-pika 9.0+)

Observability:
- OpenTelemetry 1.21+ (core)
- opentelemetry-exporter-prometheus 0.42b0+
- opentelemetry-exporter-jaeger 1.21+
- Prometheus 2.45+ (for metrics)
- Jaeger 1.50+ (for distributed tracing)

Caching & Vector Search:
- Redis Cluster (for distributed caching)
- Milvus 2.3+ (for semantic similarity)
- numpy 1.24+
- scikit-learn 1.3+ (for embeddings)

Provider SDKs:
- openai 1.3+
- anthropic 0.7+
- google-cloud-aiplatform 1.42+
- azure-ai-openai 1.8+
- transformers 4.35+ (for HuggingFace)

Utilities:
- python-dotenv 1.0+
- pydantic-settings 2.0+
- jwt (PyJWT 2.8+)
- bcrypt 4.1+ (password hashing)
- tenacity 8.2+ (retry library)
- apscheduler 3.10+ (job scheduling)
- structlog 23.2+ (structured logging)
```

---

### **3. Database Requirements**

**PostgreSQL Schema:**
```sql
-- Users & Authentication
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- API Keys
CREATE TABLE api_keys (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    permissions JSONB,
    rate_limits JSONB,
    expires_at TIMESTAMP,
    created_at TIMESTAMP
);

-- Audit Logs
CREATE TABLE request_logs (
    id UUID PRIMARY KEY,
    request_id VARCHAR(255) UNIQUE,
    user_id UUID REFERENCES users(id),
    model VARCHAR(100),
    provider VARCHAR(50),
    tokens_used INTEGER,
    cost DECIMAL(10, 6),
    status VARCHAR(20),
    created_at TIMESTAMP,
    completed_at TIMESTAMP,
    metadata JSONB,
    INDEX idx_user_created (user_id, created_at),
    INDEX idx_request_id (request_id)
);

-- Prompt Templates
CREATE TABLE prompts (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    name VARCHAR(255),
    content TEXT,
    version INTEGER,
    variables JSONB,
    tags TEXT[],
    created_at TIMESTAMP,
    created_by UUID REFERENCES users(id),
    status VARCHAR(20)
);

-- Provider Credentials (encrypted)
CREATE TABLE provider_credentials (
    id UUID PRIMARY KEY,
    provider VARCHAR(50),
    api_key_encrypted TEXT,
    config JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

---

### **4. Redis Requirements**

```
Configuration:
- maxmemory: 16GB minimum
- maxmemory-policy: allkeys-lru
- appendfsync: everysec
- requirepass: <strong_password>

Data Structures Used:
- Strings: Cache responses
- Hashes: Session/token data
- Sets: User request tracking
- Sorted Sets: Rate limiting, leaderboards
- Streams: Event logging

Memory Allocation:
- 40% for response caching
- 30% for session/token data
- 20% for rate limiting
- 10% buffer
```

---

### **5. Kafka Requirements**

```
Configuration:
- Number of brokers: 3 minimum (HA setup)
- Replication factor: 3
- min.insync.replicas: 2
- log.retention.hours: 168 (7 days)

Topics Required:
Topic: api_requests
  - Partitions: 12
  - Replication: 3
  - Retention: 7 days

Topic: provider_events
  - Partitions: 6
  - Replication: 3
  - Retention: 30 days

Topic: error_logs
  - Partitions: 6
  - Replication: 3
  - Retention: 30 days

Topic: audit_logs
  - Partitions: 3
  - Replication: 3
  - Retention: 1 year
```

---

### **6. OpenTelemetry Configuration**

```yaml
Jaeger Configuration:
  host: localhost
  port: 6831
  
Prometheus Configuration:
  scrape_interval: 15s
  retention: 15d
  
Trace Sampling:
  Production: 10% (adjustable per endpoint)
  Development: 100%

Metrics to Track:
- Request latency (p50, p95, p99)
- Error rates by provider
- Token usage by model
- Cache hit rates
- Cost per request
- Provider health scores
```

---

### **7. Security Requirements**

| Requirement | Implementation |
|-------------|-----------------|
| **API Authentication** | JWT tokens with RSA 2048-bit keys |
| **Request Signing** | HMAC-SHA256 for webhook callbacks |
| **Encryption at Rest** | AES-256 for sensitive data (API keys, credentials) |
| **Encryption in Transit** | TLS 1.3 for all HTTPS connections |
| **Rate Limiting** | Token bucket algorithm with Redis |
| **Input Validation** | Pydantic with strict type checking |
| **CORS** | Configurable per environment |
| **SQL Injection** | Parameterized queries via SQLAlchemy ORM |
| **API Key Rotation** | Supported with grace period |
| **Audit Trail** | All actions logged with immutable timestamps |

---

### **8. Deployment Environment Variables**

```bash
# Application
ENVIRONMENT=production
LOG_LEVEL=INFO
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
ENABLE_DOCS=false

# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/llm_gateway
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
DATABASE_ECHO=false

# Cache
REDIS_URL=redis://:password@localhost:6379/0
REDIS_CLUSTER_ENABLED=false
CACHE_TTL_SECONDS=3600

# Message Queue
KAFKA_BROKERS=broker1:9092,broker2:9092,broker3:9092
KAFKA_SECURITY_PROTOCOL=SSL
KAFKA_CONSUMER_GROUP=llm_gateway

# Observability
OTEL_EXPORTER_JAEGER_HOST=localhost
OTEL_EXPORTER_JAEGER_PORT=6831
PROMETHEUS_METRICS_PORT=8001
ENABLE_TRACING=true
TRACE_SAMPLE_RATE=0.1

# Provider Credentials
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
AZURE_OPENAI_KEY=...
HUGGINGFACE_API_KEY=...

# Security
JWT_SECRET_KEY=<random_secret_256_bits>
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
API_KEY_ENCRYPTION_KEY=<random_key_256_bits>

# Feature Flags
ENABLE_CACHING=true
ENABLE_STREAMING=true
ENABLE_BATCH_PROCESSING=true
ENABLE_PROMPT_OPTIMIZATION=true
MAX_REQUEST_SIZE_MB=50
```

---

### **9. Performance & Load Requirements**

| Metric | Target | Notes |
|--------|--------|-------|
| **Throughput** | 1,000+ req/sec | Depends on provider limits |
| **p50 Latency** | < 500ms | Excluding provider latency |
| **p99 Latency** | < 2000ms | Excluding provider latency |
| **Cache Hit Rate** | > 30% | With semantic similarity |
| **Availability** | 99.9% | With HA setup |
| **Error Rate** | < 0.5% | Excluding user errors |
| **Recovery Time** | < 5 minutes | For provider failures |

---

## Key Features & Implementation Details

### **1. Provider Adapters**

Each provider requires:
- Request normalization
- Response transformation
- Error handling
- Rate limit management
- Token counting (provider-specific)
- Streaming support
- Retry logic

Example structure:
```
adapters/
├── base.py (Abstract Adapter)
├── openai_adapter.py
├── anthropic_adapter.py
├── google_adapter.py
├── azure_adapter.py
└── huggingface_adapter.py
```

---

### **2. Prompt Optimization**

- Variable substitution
- Token prediction
- Cost estimation
- Compression techniques
- Caching heuristics

---

### **3. Token Tracking**

- Real-time counting
- Provider-specific algorithms
- Cost calculation
- Usage aggregation
- Billing integration

---

### **4. Request Logging & Audit**

- Complete request/response logging
- Audit trail for compliance
- User action tracking
- Cost attribution
- Performance analytics

---

### **5. Caching Strategy**

- Exact match caching
- Semantic similarity (vector search)
- TTL-based expiration
- Distributed cache invalidation
- Cache warming strategies

---

### **6. Retry Mechanisms**

- Exponential backoff (2^n + jitter)
- Provider-specific retry codes
- Fallback to alternate providers
- Circuit breaker pattern
- Timeout management

---

### **7. Model Routing**

- Cost-based routing
- Latency-based routing
- Availability-based routing
- User preference routing
- A/B testing support

---

### **8. Observability**

- Distributed tracing (OpenTelemetry)
- Metrics collection (Prometheus)
- Structured logging (JSON logs)
- Health checks
- Performance dashboards

---

## Assessment Criteria for Candidates

### **Required Knowledge:**
1. ✅ FastAPI fundamentals and async programming
2. ✅ SQL databases and ORM (SQLAlchemy)
3. ✅ Redis and caching strategies
4. ✅ Message queues (Kafka or RabbitMQ)
5. ✅ API design and RESTful principles
6. ✅ Authentication & authorization
7. ✅ Distributed systems concepts

### **Nice-to-Have:**
1. 🎁 OpenTelemetry and observability
2. 🎁 gRPC and streaming protocols
3. 🎁 Kubernetes and containerization
4. 🎁 ML/LLM knowledge
5. 🎁 Cloud platforms (AWS, GCP, Azure)

---

## Assignment Challenges

### **Difficulty Levels:**

**Level 1 - Junior (2-3 years):**
- Implement a basic provider adapter
- Create a simple prompt template system
- Build token counting for one provider
- Implement basic error handling and retries

**Level 2 - Mid-Level (4-6 years):**
- Implement multi-provider routing
- Build semantic caching with similarity search
- Create comprehensive logging and auditing
- Implement distributed rate limiting
- Set up observability with OpenTelemetry

**Level 3 - Senior (7+ years):**
- Optimize the entire system for latency/cost
- Implement advanced retry strategies with circuit breakers
- Design and implement multi-tenant architecture
- Build custom provider adapters for new services
- Create self-healing and auto-scaling mechanisms

---

## Testing & Validation Checklist

- [ ] Unit tests for all adapters (>80% coverage)
- [ ] Integration tests with provider APIs (use mock servers)
- [ ] Load testing (k6 or Locust)
- [ ] Security testing (API key handling, SQL injection, XSS)
- [ ] Streaming response validation
- [ ] Cache coherency tests
- [ ] Fallback mechanism tests
- [ ] Distributed tracing validation
- [ ] Error scenario handling

---

## Documentation Artifacts

1. **API Documentation** - OpenAPI/Swagger spec
2. **Architecture Diagrams** - System design, data flow
3. **Database Schema** - ER diagrams, migrations
4. **Deployment Guide** - Docker, K8s configs
5. **Troubleshooting Guide** - Common issues and solutions
6. **Performance Baseline** - Benchmarks and metrics

---

## Expected Deliverables

1. ✅ Fully functional FastAPI application
2. ✅ Docker image for deployment
3. ✅ Docker Compose for local development
4. ✅ Database migrations
5. ✅ Comprehensive test suite
6. ✅ API documentation (Swagger/OpenAPI)
7. ✅ Deployment scripts (K8s manifests if applicable)
8. ✅ Monitoring dashboards (Grafana)
9. ✅ Error handling and logging
10. ✅ Security best practices implementation

---

## Interview Discussion Points

1. How would you handle provider API failures?
2. Design approach for multi-tenant cost attribution?
3. How to optimize token usage across providers?
4. Caching strategy for semantic similarity?
5. Scaling challenges and solutions?
6. Security concerns and mitigations?
7. Observability and monitoring approach?
8. Database design decisions?

---

**Last Updated:** January 2024
**Version:** 1.0
**Status:** Ready for Interview Assessment