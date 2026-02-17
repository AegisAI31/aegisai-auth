# AegisAI Authentication Service

Production-ready authentication and authorization service built with FastAPI, providing JWT-based authentication and API key management for the AegisAI platform.

## Features

### Authentication & Authorization
- **JWT Authentication** - Secure token-based authentication with 60-minute expiry
- **User Registration & Login** - Email/password authentication with bcrypt hashing
- **Role-Based Access Control** - Support for user, developer, and admin roles
- **User Profile Management** - Complete user lifecycle with soft delete capability

### API Key Management
- **Secure API Key Generation** - Cryptographically secure keys for SDK/API integrations
- **Multiple Keys per User** - Support for different environments and use cases
- **Key Rotation** - Easy activation/deactivation of API keys
- **Usage Tracking** - Automatic tracking of last usage timestamps

### Security
- **bcrypt Password Hashing** - Industry-standard password security
- **Hashed API Keys** - No raw keys stored in database
- **Inactive User Protection** - Automatic rejection of deactivated accounts
- **PostgreSQL Database** - Production-grade data persistence

## Tech Stack

- **Framework**: FastAPI 0.128.0
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT (python-jose) + bcrypt
- **Python**: 3.11+

## Quick Start

### Prerequisites
- Python 3.11 or higher
- PostgreSQL 12 or higher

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
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/database
JWT_SECRET_KEY=<generate-with-openssl-rand-hex-32>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

4. **Start the service**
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
  "api_key": "aegis_xxxxxxxxxx",
  "created_at": "2024-..."
}
```

**⚠️ Save the API key - it's shown only once!**

### Use API Key for Authentication
```bash
curl -X GET http://localhost:8000/auth/me \
  -H "X-API-Key: aegis_xxxxxxxxxx"
```

## Project Structure

```
aegisai-auth/
├── app/
│   ├── api/              # API route handlers
│   │   ├── auth.py       # Authentication endpoints
│   │   └── api_keys.py   # API key management
│   ├── core/             # Core functionality
│   │   ├── config.py     # Configuration management
│   │   ├── security.py   # Security utilities
│   │   └── dependencies.py # Auth dependencies
│   ├── db/               # Database layer
│   │   ├── base.py       # SQLAlchemy base
│   │   ├── models.py     # Database models
│   │   └── session.py    # Database sessions
│   ├── schemas/          # Pydantic schemas
│   │   ├── user.py       # User schemas
│   │   └── api_key.py    # API key schemas
│   ├── services/         # Business logic
│   │   ├── auth_service.py
│   │   └── api_key_service.py
│   └── main.py           # Application entry point
├── tests/                # Test suite
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── .gitignore           # Git ignore rules
```

## Database Schema

### Users Table
- `id` (UUID) - Primary key
- `email` (String) - Unique, indexed
- `hashed_password` (String) - bcrypt hashed
- `role` (Enum) - user, developer, admin
- `is_active` (Boolean) - Account status
- `created_at` (Timestamp)
- `updated_at` (Timestamp)

### API Keys Table
- `id` (UUID) - Primary key
- `user_id` (UUID) - Foreign key to users
- `key_hash` (String) - bcrypt hashed, unique
- `name` (String) - Optional key name
- `is_active` (Boolean) - Key status
- `created_at` (Timestamp)
- `last_used_at` (Timestamp)

## Security Best Practices

1. **Never commit `.env` file** - Contains sensitive credentials
2. **Use strong JWT secrets** - Generate with `openssl rand -hex 32`
3. **Enable HTTPS in production** - Use reverse proxy (nginx/traefik)
4. **Rotate API keys regularly** - Implement key rotation policies
5. **Use PostgreSQL in production** - SQLite is for development only
6. **Monitor API key usage** - Track and audit key access patterns

## Development

### Running Tests
```bash
python tests/test_auth.py
python tests/test_postgres.py
```

### Database Migrations
Migration scripts are provided for schema updates. Run them once:
```bash
python migrate_add_updated_at.py
python migrate_add_api_keys.py
```

## Production Deployment

### Environment Variables
```env
DATABASE_URL=postgresql+psycopg://user:pass@host:5432/db
JWT_SECRET_KEY=<secure-random-key>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### Docker Deployment (Optional)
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

## Implemented Features (JIRA)

- ✅ **KAN-5**: User Authentication & Authorization
- ✅ **KAN-6**: User Profile & Account Management
- ✅ **KAN-27**: API Key Generation & Validation

## Contributing

1. Create a feature branch from `main`
2. Make your changes
3. Ensure all tests pass
4. Submit a pull request

## License

Proprietary - AegisAI Platform

## Support

For issues or questions, please contact the development team or create an issue in the repository.

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production Ready
