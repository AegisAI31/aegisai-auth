# VeldrixAI Authentication Service

Production-ready authentication and authorization service built with FastAPI, providing JWT-based authentication, API key management, and Stripe billing integration for the VeldrixAI platform.

## Features

### Authentication & Authorization
- **JWT Authentication** — Secure token-based authentication with 60-minute expiry
- **User Registration & Login** — Email/password authentication with bcrypt hashing
- **Role-Based Access Control** — Support for user, developer, and admin roles
- **User Profile Management** — Complete user lifecycle with soft delete capability

### API Key Management
- **Secure API Key Generation** — Cryptographically secure `veldrix_` prefixed keys for SDK/API integrations
- **Multiple Keys per User** — Support for different environments and use cases
- **Key Rotation** — Easy activation/deactivation of API keys
- **Usage Tracking** — Automatic tracking of last usage timestamps

### Billing (Stripe)
- **Stripe Checkout** — Hosted payment pages for plan upgrades (PCI compliant)
- **Customer Portal** — Self-service billing management via Stripe Portal
- **Webhook Handling** — Real-time subscription lifecycle events
- **Plan Tiers** — Free, Grow, Scale, Enterprise with automatic enforcement

### Security
- **bcrypt Password Hashing** — Industry-standard password security
- **Hashed API Keys** — No raw keys stored in database
- **Inactive User Protection** — Automatic rejection of deactivated accounts
- **PostgreSQL Database** — Production-grade data persistence

## Tech Stack

- **Framework**: FastAPI 0.128.0
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT (python-jose) + bcrypt
- **Payments**: Stripe Python SDK
- **Python**: 3.11+

## Quick Start

### Prerequisites
- Python 3.11 or higher
- PostgreSQL 12 or higher
- Stripe account (for billing features)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd aegisai-auth
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment**
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/veldrix_auth
JWT_SECRET_KEY=<generate-with-openssl-rand-hex-32>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Stripe
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PRICE_GROW_MONTHLY=price_...
STRIPE_PRICE_GROW_ANNUAL=price_...
STRIPE_PRICE_SCALE_MONTHLY=price_...
STRIPE_PRICE_SCALE_ANNUAL=price_...
VELDRIX_UI_URL=http://localhost:5000
```

4. **Run database migration**
```bash
psql $DATABASE_URL -f migrations/add_billing_fields_to_users.sql
```

5. **Start the service**
```bash
uvicorn app.main:app --reload
```

The service will be available at:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs

## API Endpoints

### Authentication
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/login` | Login and get JWT token | No |
| GET | `/auth/me` | Get current user profile | Yes (JWT or API Key) |
| GET | `/health` | Health check | No |

### API Key Management
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api-keys` | Generate new API key | Yes (JWT) |
| GET | `/api-keys` | List user's API keys | Yes (JWT) |
| DELETE | `/api-keys/{key_id}` | Revoke API key | Yes (JWT) |

### Billing
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/billing/status` | Get current plan & usage | Yes (JWT) |
| POST | `/billing/create-checkout-session` | Start Stripe Checkout | Yes (JWT) |
| POST | `/billing/create-portal-session` | Open Stripe Customer Portal | Yes (JWT) |
| POST | `/billing/webhook` | Stripe webhook receiver | Stripe signature |
| GET | `/billing/verify-session` | Verify post-checkout session | Yes (JWT) |

## Usage Examples

### Register a User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"securepass123"}'
```

### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"securepass123"}'
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### Generate API Key
```bash
curl -X POST http://localhost:8000/api-keys \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Production Key"}'
```

Response:
```json
{
  "id": "uuid",
  "name": "Production Key",
  "api_key": "veldrix_xxxxxxxxxx",
  "created_at": "2025-..."
}
```

**⚠️ Save the API key — it's shown only once!**

### Use API Key for Authentication
```bash
curl -X GET http://localhost:8000/auth/me \
  -H "X-API-Key: veldrix_xxxxxxxxxx"
```

### Create Billing Checkout Session
```bash
curl -X POST http://localhost:8000/billing/create-checkout-session \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{"plan":"grow","cycle":"monthly"}'
```

## Project Structure

```
aegisai-auth/
├── app/
│   ├── api/              # API route handlers
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── api_keys.py   # API key management
│   │   └── billing.py    # Stripe billing endpoints
│   ├── core/             # Core functionality
│   │   ├── config.py     # Configuration management
│   │   ├── security.py   # Security utilities
│   │   └── dependencies.py # Auth dependencies
│   ├── db/               # Database layer
│   │   ├── base.py       # SQLAlchemy base
│   │   ├── models.py     # Database models (includes billing fields)
│   │   └── session.py    # Database sessions
│   ├── schemas/          # Pydantic schemas
│   │   ├── user.py       # User schemas
│   │   └── api_key.py    # API key schemas
│   ├── services/         # Business logic
│   │   ├── auth_service.py
│   │   └── api_key_service.py
│   └── main.py           # Application entry point
├── migrations/           # SQL migration scripts
│   └── add_billing_fields_to_users.sql
├── tests/                # Test suite
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── .gitignore           # Git ignore rules
```

## Database Schema

### Users Table
- `id` (UUID) — Primary key
- `email` (String) — Unique, indexed
- `hashed_password` (String) — bcrypt hashed
- `role` (Enum) — user, developer, admin
- `is_active` (Boolean) — Account status
- `stripe_customer_id` (String) — Stripe customer reference
- `subscription_id` (String) — Active Stripe subscription
- `plan_tier` (String) — free | grow | scale | enterprise
- `plan_status` (String) — active | past_due | cancelled
- `eval_count_month` (Integer) — Evaluations used this month
- `billing_period_end` (DateTime) — Next renewal date
- `created_at` (Timestamp)
- `updated_at` (Timestamp)

### API Keys Table
- `id` (UUID) — Primary key
- `user_id` (UUID) — Foreign key to users
- `key_hash` (String) — bcrypt hashed, unique
- `name` (String) — Optional key name
- `is_active` (Boolean) — Key status
- `created_at` (Timestamp)
- `last_used_at` (Timestamp)

## Stripe Setup

See [STRIPE_SETUP.md](../STRIPE_SETUP.md) at the project root for complete Stripe Dashboard configuration instructions.

For local development, forward webhooks with:
```bash
stripe listen --forward-to localhost:8000/billing/webhook
```

## Security Best Practices

1. **Never commit `.env` file** — Contains sensitive credentials
2. **Use strong JWT secrets** — Generate with `openssl rand -hex 32`
3. **Enable HTTPS in production** — Use reverse proxy (nginx/traefik)
4. **Rotate API keys regularly** — Implement key rotation policies
5. **Use PostgreSQL in production** — Not SQLite
6. **Verify Stripe webhook signatures** — Always validate `stripe-signature` header

## Development

### Running Tests
```bash
python tests/test_auth.py
python tests/test_postgres.py
```

### Database Migrations
```bash
# Apply billing fields migration
psql $DATABASE_URL -f migrations/add_billing_fields_to_users.sql
```

## Production Deployment

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### With Gunicorn
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

**Version**: 2.0.0
**Platform**: VeldrixAI — Runtime Trust Infrastructure for AI Systems
**License**: Proprietary — VeldrixAI
