# Grub Reward Hub

**Multi-tenant SaaS platform for Indian food businesses** with loyalty programs, rewards, QR scanning, and referral systems.

**Status**: MVP Complete ✓ (Backend + Frontend + Tests + CI/CD)

---

## Tech Stack

### Backend
- **Framework**: FastAPI 0.95.2
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.1.0
- **Auth**: JWT with role-based access control
- **Payment**: Razorpay integration
- **QR Codes**: qrcode + Pillow
- **Notifications**: FCM, Email (SMTP), SMS (Twilio)
- **Testing**: pytest with asyncio support

### Frontend
- **Framework**: React 18.2.0 + TypeScript
- **Build Tool**: Vite 5.1.0
- **Routing**: React Router 6.14.1
- **Styling**: Tailwind CSS 3.4.7
- **Testing**: Vitest 1.0.0 + React Testing Library
- **State**: React Hooks (useState, useEffect)

---

## Project Structure

```
grub-reward-hub/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app entry
│   │   ├── models.py               # SQLAlchemy ORM models
│   │   ├── core/
│   │   │   ├── database.py         # DB connection & session
│   │   │   └── security.py         # JWT, password hashing
│   │   ├── services/               # Business logic
│   │   │   ├── auth.py
│   │   │   ├── qr.py
│   │   │   ├── loyalty.py
│   │   │   ├── billing.py
│   │   │   ├── analytics.py
│   │   │   └── ...
│   │   ├── api/v1/                 # API endpoints
│   │   │   ├── auth.py
│   │   │   ├── qr.py
│   │   │   └── ...
│   │   └── db/migrations/          # Alembic migrations
│   ├── tests/
│   │   ├── conftest.py             # Pytest fixtures
│   │   ├── test_security_unit.py
│   │   ├── test_auth_integration.py
│   │   └── test_endpoints_integration.py
│   ├── requirements.txt
│   ├── pytest.ini
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx                 # Root component with routing
│   │   ├── components/
│   │   │   └── AnalyticsCard.tsx
│   │   ├── pages/
│   │   │   ├── SuperAdmin.tsx      # Platform control center
│   │   │   ├── Merchant.tsx        # Restaurant management
│   │   │   ├── Staff.tsx           # Counter operations
│   │   │   └── Customer.tsx        # Digital membership
│   │   ├── lib/
│   │   │   └── api.ts              # Fetch utilities
│   │   ├── tests/
│   │   │   ├── setup.ts
│   │   │   ├── AnalyticsCard.test.tsx
│   │   │   ├── api.test.ts
│   │   │   └── ...
│   │   ├── main.tsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.ts
│   ├── vitest.config.ts
│   ├── tsconfig.json
│   ├── Dockerfile
│   ├── .env.example
│   └── vercel.json
│
├── .github/workflows/
│   ├── backend.yml                 # Backend test & lint
│   ├── frontend.yml                # Frontend test & build
│   └── deploy.yml                  # Production deployment
│
├── docker-compose.yml              # Local development
├── Dockerfile                      # Backend container
├── render.yaml                     # Render deployment config
├── .dockerignore
├── .env.example                    # Backend env template
│
├── TESTING.md                      # Testing guide
├── DEPLOYMENT.md                   # CI/CD & deployment
├── PRODUCTION_HARDENING.md         # Security checklist
└── README.md                       # This file
```

---

## Quick Start

### Prerequisites

- Node.js 18+ (frontend)
- Python 3.9+ (backend)
- PostgreSQL 15 (database)
- Docker & Docker Compose (optional, for containerized setup)

### Option 1: Local Development (Recommended for First Time)

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API is now available at: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

#### Frontend Setup (in new terminal)

```bash
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env
# Edit .env if needed (defaults to localhost:8000)

# Start dev server
npm run dev
```

Frontend is now available at: http://localhost:5173

### Option 2: Docker Compose (All-in-One)

```bash
# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access the app
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# PostgreSQL: localhost:5432
```

---

## Running Tests

### Backend Tests

```bash
cd backend

# Run all tests
pytest -v

# Run with coverage report
pytest --cov=app tests/

# Run specific test file
pytest tests/test_auth_integration.py -v

# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration
```

### Frontend Tests

```bash
cd frontend

# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm test -- --watch

# Run with UI
npm run test:ui
```

---

## API Documentation

### Authentication Endpoints

**Register:**
```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure-password",
  "role": "merchant",
  "tenant_id": "tenant-1"
}
```

**Login:**
```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure-password"
}
```

### QR Code Endpoints

**Generate Customer QR:**
```bash
GET /api/v1/qr/customer/{customer_id}/qr
Authorization: Bearer {token}
```

**Scan QR Code:**
```bash
POST /api/v1/qr/scan
Authorization: Bearer {token}
Content-Type: application/json

{
  "merchant_id": "merchant-1",
  "qr_code": "customer-qr",
  "amount": 100
}
```

### Analytics Endpoints

**Platform Analytics:**
```bash
GET /api/v1/analytics/platform
Authorization: Bearer {token}
```

**Merchant Analytics:**
```bash
GET /api/v1/analytics/merchant/{merchant_id}
Authorization: Bearer {token}
```

---

## Portal Features

### Super Admin Portal
- ✅ Platform analytics (customers, merchants, revenue)
- ✅ Merchant management (create, list, edit)
- ✅ Subscription billing oversight
- ✅ Top performing merchants ranking

### Merchant Owner Portal
- ✅ Business analytics dashboard
- ✅ Loyalty tier configuration
- ✅ Campaign management (promotions)
- ✅ Staff member management

### Staff Portal
- ✅ QR code scanning at counter
- ✅ Visit registration with amount
- ✅ Automatic points awarding
- ✅ Daily visit history tracking

### Customer Portal
- ✅ Digital membership QR code
- ✅ Loyalty points balance
- ✅ Referral rewards tracking

---

## Deployment

### Backend (Render.com)

1. Connect GitHub repository to Render
2. Create PostgreSQL database
3. Deploy using `render.yaml`:
   ```bash
   git push main  # Automatically triggers deployment
   ```
4. Set environment variables in Render dashboard

**Or manual deployment:**
```bash
# Push to main branch
git push origin main

# Render auto-deploys from main
```

### Frontend (Vercel)

1. Connect GitHub repository to Vercel
2. Select `frontend` directory as root
3. Deploy:
   ```bash
   git push origin main  # Automatically triggers deployment
   ```

**Or manual deployment:**
```bash
# From Vercel dashboard > Deployments > Redeploy
```

---

## Environment Variables

### Backend (.env)

```bash
ENVIRONMENT=development
DATABASE_URL=postgresql://user:password@localhost:5432/grub_reward_hub
SECRET_KEY=your-secure-key-32-chars-min
RAZORPAY_KEY_ID=your-key-id
RAZORPAY_KEY_SECRET=your-key-secret
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
TWILIO_PHONE_NUMBER=+1234567890
```

### Frontend (.env)

```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_ENV=development
```

---

## Database Setup

### Local PostgreSQL

```bash
# Create database
createdb grub_reward_hub

# Create user
createuser grub_user

# Set password
psql -c "ALTER USER grub_user WITH PASSWORD 'grub_password';"

# Grant privileges
psql -c "GRANT ALL PRIVILEGES ON DATABASE grub_reward_hub TO grub_user;"
```

### Migrations

```bash
cd backend

# Auto-generate migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1
```

---

## Troubleshooting

### Backend Issues

**"Module not found" error:**
```bash
cd backend
pip install -r requirements.txt
```

**Database connection error:**
```bash
# Check DATABASE_URL in .env
# Verify PostgreSQL is running
psql -c "SELECT version();"
```

**Port 8000 already in use:**
```bash
# Kill process on port 8000
# macOS/Linux:
lsof -ti :8000 | xargs kill -9
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Frontend Issues

**"npm ERR! code ERESOLVE":**
```bash
npm install --legacy-peer-deps
```

**Port 5173 already in use:**
```bash
npm run dev -- --port 3000
```

---

## Documentation

- [TESTING.md](./TESTING.md) - Complete testing guide
- [DEPLOYMENT.md](./DEPLOYMENT.md) - CI/CD and deployment setup
- [PRODUCTION_HARDENING.md](./PRODUCTION_HARDENING.md) - Security checklist

---

## Key Features Implemented

### Backend Features
- ✅ Multi-tenant architecture with role-based access
- ✅ JWT authentication with 2 roles (super_admin, merchant, staff, customer)
- ✅ PostgreSQL with SQLAlchemy ORM
- ✅ QR code generation and visit tracking
- ✅ Loyalty points engine with tier system
- ✅ Referral and onboarding flow
- ✅ Subscription billing with Razorpay
- ✅ Notification hooks (FCM, Email, SMS)
- ✅ Analytics for platform, merchants, customers
- ✅ Comprehensive error handling and logging

### Frontend Features
- ✅ React 18 + TypeScript + Vite
- ✅ Four portal UIs (Super Admin, Merchant, Staff, Customer)
- ✅ Responsive Tailwind CSS design
- ✅ Tabbed navigation and forms
- ✅ API integration with error handling
- ✅ Component testing with Vitest

### DevOps Features
- ✅ GitHub Actions CI/CD workflows
- ✅ Automated testing on PR
- ✅ Docker & Docker Compose setup
- ✅ Deployment to Render (backend) and Vercel (frontend)
- ✅ Environment variable management
- ✅ Database migrations with Alembic
- ✅ Test coverage reporting

---

## Contributing

1. Create feature branch: `git checkout -b feature/your-feature`
2. Commit changes: `git commit -am 'Add feature'`
3. Push to branch: `git push origin feature/your-feature`
4. Open Pull Request

### Before Committing
```bash
# Run tests
cd backend && pytest tests/
cd ../frontend && npm test

# Run linter
cd backend && flake8 app --max-line-length=100
cd ../frontend && npx eslint src
```

---

## License

MIT License - See LICENSE file for details

---

## Support

For issues or questions:
1. Check existing issues on GitHub
2. Create a detailed bug report with:
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment info (OS, versions)
   - Error logs
