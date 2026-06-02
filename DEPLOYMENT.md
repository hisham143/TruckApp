# CI/CD & Deployment Guide - Grub Reward Hub

## Overview

This guide covers Continuous Integration, Continuous Deployment, and infrastructure setup for Grub Reward Hub. The project uses GitHub Actions for CI/CD, Vercel for frontend hosting, and Render for backend API hosting.

---

## GitHub Actions Workflows

### 1. Backend Testing Workflow (`.github/workflows/backend.yml`)

**Triggers:**
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop`
- Changes in `backend/` directory

**Jobs:**
- **Test**: Runs pytest on Python 3.9, 3.10, 3.11
  - Installs dependencies
  - Runs tests with coverage
  - Uploads coverage to Codecov
  - Generates coverage report

- **Security**: Runs security checks
  - Uses Bandit for Python security scanning
  - Fails on critical issues

**Running locally:**
```bash
cd backend
pytest --cov=app tests/
```

### 2. Frontend Testing Workflow (`.github/workflows/frontend.yml`)

**Triggers:**
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop`
- Changes in `frontend/` directory

**Jobs:**
- **Test**: Runs Vitest on Node 18.x, 20.x
  - Installs dependencies
  - Runs tests with coverage
  - Uploads coverage to Codecov

- **Build**: Builds the production bundle
  - Runs `npm run build`
  - Uploads build artifacts for deployment

- **Lint**: Type checking with TypeScript
  - Checks for TypeScript errors
  - Continues on error (warnings don't fail)

**Running locally:**
```bash
cd frontend
npm test
npm run build
```

### 3. Deployment Workflow (`.github/workflows/deploy.yml`)

**Triggers:**
- Push to `main` branch (automatic)
- Manual trigger via GitHub UI (`workflow_dispatch`)

**Prerequisites:**
- All tests must pass
- Branch must be `main`

**Jobs:**
- **Test**: Runs full test suite before deployment
- **Deploy Backend**: Deploys to Render
- **Deploy Frontend**: Deploys to Vercel

---

## Local Development with Docker

### Quick Start

```bash
# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start all services
docker-compose up -d

# Access the app
# Frontend: http://localhost:5173
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop services
docker-compose down
```

### Docker Compose Services

- **postgres**: PostgreSQL 15 database on port 5432
- **backend**: FastAPI application on port 8000
- **frontend**: Vite dev server on port 5173

---

## Backend Deployment to Render

### Prerequisites

1. Create a Render account at https://render.com
2. Connect your GitHub repository
3. Set up PostgreSQL database on Render

### Setup Steps

1. **Create a new Web Service:**
   - Select your GitHub repository
   - Runtime: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Health check path: `/api/v1/health`

2. **Configure environment variables:**
   ```
   ENVIRONMENT=production
   DATABASE_URL=<from PostgreSQL database>
   SECRET_KEY=<generate strong key>
   RAZORPAY_KEY_ID=<your key>
   RAZORPAY_KEY_SECRET=<your secret>
   FCM_SERVICE_ACCOUNT_KEY=<your JSON>
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=<your email>
   SMTP_PASSWORD=<your app password>
   TWILIO_ACCOUNT_SID=<your SID>
   TWILIO_AUTH_TOKEN=<your token>
   TWILIO_PHONE_NUMBER=<your number>
   ```

3. **Deploy using render.yaml:**
   ```bash
   # Option 1: Use the render.yaml file (automatic)
   # Render reads render.yaml on push to main

   # Option 2: Manual GitHub Actions deployment
   # Set secrets in GitHub:
   # - RENDER_API_KEY: your Render API key
   # - RENDER_SERVICE_ID: your service ID
   ```

### Health Check

Verify deployment:
```bash
curl https://your-app.onrender.com/api/v1/health
```

---

## Frontend Deployment to Vercel

### Prerequisites

1. Create a Vercel account at https://vercel.com
2. Connect your GitHub repository

### Setup Steps

1. **Import project from GitHub:**
   - Select your repository
   - Select `frontend` directory as root
   - Framework: Vite
   - Build command: `npm run build`
   - Output directory: `dist`

2. **Configure environment variables:**
   ```
   VITE_API_BASE_URL=https://your-api.onrender.com
   VITE_APP_ENV=production
   ```

3. **Deploy:**
   - Push to `main` branch for automatic deployment
   - Or manually trigger via Vercel dashboard

### GitHub Actions Integration

Set up secrets in GitHub for automatic deployment:
```
Settings > Secrets > New repository secret
- VERCEL_TOKEN: your Vercel token
- VERCEL_ORG_ID: your Vercel org ID
- VERCEL_PROJECT_ID: your Vercel project ID
```

---

## Environment Configuration

### Backend (.env)

```bash
# Copy template
cp backend/.env.example backend/.env

# Fill in required values
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@host/db
SECRET_KEY=your-secure-key-here
RAZORPAY_KEY_ID=your-key
RAZORPAY_KEY_SECRET=your-secret
# ... other variables
```

### Frontend (.env)

```bash
# Copy template
cp frontend/.env.example frontend/.env

# Fill in API URL
VITE_API_BASE_URL=https://api.yourdomain.com
```

---

## Database Migrations

### Local Development

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "Add new field"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1
```

### Production (Render)

Migrations run automatically via health check script. To run manually:
```bash
# SSH into Render service
render run alembic upgrade head
```

---

## Monitoring & Logs

### GitHub Actions

View workflow runs:
```
GitHub > Actions > Select workflow > View run details
```

### Render

Logs available in Render dashboard:
```
Service > Logs > View real-time logs
```

### Vercel

Logs available in Vercel dashboard:
```
Project > Logs > Deployments
```

---

## Rollback

### Backend (Render)

1. Go to Render dashboard
2. Select service
3. Go to "Deploy" section
4. Click "Redeploy" on previous deployment

### Frontend (Vercel)

1. Go to Vercel dashboard
2. Select project
3. Go to "Deployments"
4. Click "Redeploy" on previous deployment

---

## Production Checklist

Before deploying to production:

- [ ] All tests pass locally
- [ ] Environment variables configured
- [ ] Database backups enabled
- [ ] HTTPS/SSL enabled
- [ ] CORS settings configured
- [ ] Rate limiting enabled
- [ ] Security headers set
- [ ] Logging enabled
- [ ] Monitoring/alerting configured
- [ ] API documentation accessible
- [ ] Secrets not in version control
- [ ] Database migrations tested

---

## Troubleshooting

### Backend deployment fails

1. Check build logs in Render dashboard
2. Verify database connection string
3. Ensure all environment variables are set
4. Run tests locally: `pytest tests/`

### Frontend build fails

1. Check build logs in Vercel dashboard
2. Verify all dependencies installed: `npm install`
3. Check for TypeScript errors: `npx tsc --noEmit`
4. Run locally: `npm run build`

### Database connection issues

1. Verify DATABASE_URL format
2. Check PostgreSQL service is running
3. Verify credentials and permissions
4. Test connection: `psql <connection-string>`

---

## Performance Optimization

### Backend

- Enable caching headers
- Implement database query optimization
- Add API rate limiting
- Monitor response times

### Frontend

- Bundle analysis: `npm run build -- --stats`
- Lazy load components
- Image optimization
- Code splitting

---

## Security Best Practices

1. **Secrets Management:**
   - Use GitHub Secrets for sensitive data
   - Rotate secrets regularly
   - Never commit .env files

2. **Database:**
   - Enable encryption at rest
   - Regular backups
   - Limited database user permissions

3. **API:**
   - Implement rate limiting
   - Validate all inputs
   - Use HTTPS only
   - Set security headers

4. **Dependencies:**
   - Run `npm audit` regularly
   - Keep dependencies updated
   - Monitor for vulnerabilities

---

## Additional Resources

- [Render Documentation](https://render.com/docs)
- [Vercel Documentation](https://vercel.com/docs)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Docker Documentation](https://docs.docker.com)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment)
- [Vite Build Guide](https://vitejs.dev/guide/build.html)
