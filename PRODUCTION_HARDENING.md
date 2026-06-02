# Production Hardening Checklist - Grub Reward Hub

## Security & Best Practices for Production

### Application Security

#### Backend (FastAPI/Python)

- [ ] **Environment Variables**
  - [ ] All secrets in environment variables, not code
  - [ ] SECRET_KEY is 32+ characters, cryptographically secure
  - [ ] Database passwords are strong (minimum 16 chars)
  - [ ] Razorpay, FCM, Twilio keys rotated regularly

- [ ] **CORS Configuration**
  - [ ] CORS enabled only for trusted domains
  - [ ] Credentials not sent to untrusted origins
  - [ ] Preflight requests properly handled
  ```python
  ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "").split(",")
  ```

- [ ] **Authentication & Authorization**
  - [ ] JWT tokens have short expiration (15-30 min)
  - [ ] Refresh token rotation implemented
  - [ ] Role-based access control enforced on all endpoints
  - [ ] Password hashing uses bcrypt with salt rounds >= 12
  - [ ] Admin endpoints require super_admin role

- [ ] **Input Validation**
  - [ ] All user inputs validated with Pydantic
  - [ ] File uploads restricted by size and type
  - [ ] Query parameters sanitized
  - [ ] No SQL injection vulnerabilities

- [ ] **Rate Limiting**
  - [ ] API rate limits enforced (e.g., 100 req/min per IP)
  - [ ] Authentication endpoints have stricter limits (5 attempts/min)
  - [ ] Brute force protection enabled
  ```python
  from slowapi import Limiter
  limiter = Limiter(key_func=get_remote_address)
  @app.get("/api/v1/auth/login")
  @limiter.limit("5/minute")
  async def login(...): ...
  ```

- [ ] **HTTPS & SSL/TLS**
  - [ ] All endpoints use HTTPS
  - [ ] SSL certificate is valid and not expired
  - [ ] TLS version 1.2+
  - [ ] Strong cipher suites configured

- [ ] **Security Headers**
  - [ ] Content-Security-Policy set
  - [ ] X-Content-Type-Options: nosniff
  - [ ] X-Frame-Options: DENY
  - [ ] X-XSS-Protection enabled
  - [ ] Strict-Transport-Security enabled
  ```python
  @app.middleware("http")
  async def add_security_headers(request, call_next):
      response = await call_next(request)
      response.headers["X-Content-Type-Options"] = "nosniff"
      response.headers["X-Frame-Options"] = "DENY"
      response.headers["X-XSS-Protection"] = "1; mode=block"
      response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
      return response
  ```

- [ ] **Logging & Monitoring**
  - [ ] All authentication attempts logged
  - [ ] Failed requests logged with context
  - [ ] Sensitive data (passwords, tokens) never logged
  - [ ] Logs stored securely with rotation

- [ ] **Error Handling**
  - [ ] Generic error messages to clients (no stack traces)
  - [ ] Detailed errors logged internally only
  - [ ] No information leakage in 400/500 responses
  ```python
  @app.exception_handler(Exception)
  async def general_exception_handler(request, exc):
      logger.error(f"Unhandled exception: {exc}", exc_info=True)
      return JSONResponse(
          status_code=500,
          content={"detail": "Internal server error"}
      )
  ```

- [ ] **Dependencies**
  - [ ] All packages from requirements.txt are vetted
  - [ ] No known vulnerabilities: `pip audit`
  - [ ] Regular security updates: `pip list --outdated`
  - [ ] Pinned versions for production stability

#### Frontend (React/Vite)

- [ ] **Environment Variables**
  - [ ] API URL and keys in environment variables
  - [ ] No secrets hardcoded in source
  - [ ] .env files in .gitignore

- [ ] **Authentication**
  - [ ] JWT tokens stored securely (HttpOnly cookies or localStorage)
  - [ ] Token refresh before expiration
  - [ ] Logout clears all auth tokens
  - [ ] Protected routes require valid token

- [ ] **XSS Prevention**
  - [ ] All user input sanitized
  - [ ] No innerHTML used for untrusted content
  - [ ] Content Security Policy headers respected
  - [ ] React's built-in XSS protection used

- [ ] **CSRF Protection**
  - [ ] CSRF tokens included in forms
  - [ ] SameSite cookie attribute set
  - [ ] Double submit cookie pattern where needed

- [ ] **Build & Dependencies**
  - [ ] No sensitive data in bundle
  - [ ] Production build optimized: `npm run build`
  - [ ] Source maps not included in production
  - [ ] Dependencies verified: `npm audit`

- [ ] **Content Security Policy**
  - [ ] Set via headers from backend
  - [ ] Restricts script sources
  - [ ] Restricts style sources
  - [ ] No unsafe-inline

---

### Database Security

- [ ] **PostgreSQL Configuration**
  - [ ] Database user has minimum required permissions
  - [ ] Connections use SSL/TLS
  - [ ] Connection pooling configured (PgBouncer)
  - [ ] Logging enabled for all connections

- [ ] **Backups**
  - [ ] Daily automated backups enabled
  - [ ] Backups stored in separate location
  - [ ] Backup restoration tested regularly (weekly)
  - [ ] Retention policy: 30 days minimum

- [ ] **Encryption**
  - [ ] Database encryption at rest enabled
  - [ ] Sensitive fields encrypted (PII)
  - [ ] Encryption keys rotated annually

- [ ] **Access Control**
  - [ ] Database credentials not in version control
  - [ ] SSH key for database access configured
  - [ ] IP whitelist for database access
  - [ ] Database user permissions reviewed quarterly

---

### Infrastructure Security

#### Render (Backend Hosting)

- [ ] **Service Configuration**
  - [ ] Auto-deploy disabled for production
  - [ ] Manual deployments reviewed
  - [ ] Health checks configured and monitored
  - [ ] Restart policies appropriate

- [ ] **Environment Variables**
  - [ ] All secrets in Render environment, not code
  - [ ] Secrets never logged in deployment
  - [ ] Secrets rotated via GitHub Actions if compromised

- [ ] **Networking**
  - [ ] Service behind Render's DDoS protection
  - [ ] Regional redundancy for high availability
  - [ ] Database in same region as service

- [ ] **Monitoring & Alerts**
  - [ ] CPU and memory limits set
  - [ ] Alerts configured for resource overages
  - [ ] Uptime monitoring enabled
  - [ ] Incident response plan documented

#### Vercel (Frontend Hosting)

- [ ] **Deployment Security**
  - [ ] Branch protection enabled (require PR reviews)
  - [ ] Deployments from main branch only
  - [ ] Preview deployments available for testing

- [ ] **Performance & Caching**
  - [ ] CDN enabled globally
  - [ ] Cache headers properly configured
  - [ ] Immutable assets cached for 1 year

- [ ] **SSL/TLS**
  - [ ] HTTPS enforced on all traffic
  - [ ] Auto-renewal of SSL certificates

---

### API Security

- [ ] **Versioning**
  - [ ] API versioned (/api/v1)
  - [ ] Backwards compatibility maintained
  - [ ] Deprecation policy published

- [ ] **Documentation**
  - [ ] OpenAPI/Swagger docs available
  - [ ] API documentation accessible only to authenticated users
  - [ ] Example requests and responses

- [ ] **Webhooks** (if applicable)
  - [ ] Webhook signatures verified
  - [ ] Webhook payloads encrypted
  - [ ] Retry logic with exponential backoff
  - [ ] Webhook logs retained for 90 days

---

### Payment Security (Razorpay)

- [ ] **PCI Compliance**
  - [ ] Razorpay handles PCI compliance
  - [ ] Never store or log full credit card numbers
  - [ ] Only store Razorpay payment IDs

- [ ] **Transaction Security**
  - [ ] All transactions verified with Razorpay signature
  - [ ] Idempotency keys prevent duplicate charges
  - [ ] Failed transaction handling implemented

- [ ] **Webhooks**
  - [ ] Webhook signatures verified using secret
  - [ ] Webhook endpoints timeout-protected
  - [ ] Payment status always verified with Razorpay API

---

### Third-Party Integration Security

#### Firebase Cloud Messaging (FCM)

- [ ] **Credentials**
  - [ ] Service account key stored securely
  - [ ] Key permissions limited to FCM only
  - [ ] Key rotated annually

- [ ] **Message Validation**
  - [ ] Token format validated
  - [ ] Message size < 4KB
  - [ ] Tokens expired/invalid handled gracefully

#### Twilio (SMS)

- [ ] **Credentials**
  - [ ] Account SID and Auth Token secured
  - [ ] Tokens rotated if compromised

- [ ] **Rate Limiting**
  - [ ] SMS rate limited per user
  - [ ] Prevents OTP brute forcing

#### Email (SMTP)

- [ ] **Credentials**
  - [ ] App password used (not account password)
  - [ ] Credentials from environment variables
  - [ ] TLS encryption enabled

- [ ] **Email Validation**
  - [ ] Recipient email validated before sending
  - [ ] Unsubscribe links included in emails
  - [ ] Email templates reviewed for XSS

---

### Monitoring & Logging

- [ ] **Centralized Logging**
  - [ ] Logs from backend and frontend collected
  - [ ] Logs retained for 90 days minimum
  - [ ] Log rotation and archival configured
  - [ ] Sensitive data (PII, tokens) redacted from logs

- [ ] **Metrics & Alerting**
  - [ ] Error rate alerting (>5% threshold)
  - [ ] Response time monitoring (p95 < 500ms)
  - [ ] Database connection pool monitoring
  - [ ] API rate limit monitoring

- [ ] **Incident Response**
  - [ ] Runbook for common issues
  - [ ] Escalation process defined
  - [ ] Post-incident reviews scheduled

---

### Compliance & Regulations

- [ ] **Data Privacy (GDPR/CCPA)**
  - [ ] Privacy policy published and current
  - [ ] User consent mechanism for data collection
  - [ ] Data deletion process implemented
  - [ ] Data export functionality available

- [ ] **Terms of Service**
  - [ ] Terms updated and accessible
  - [ ] Payment terms clear
  - [ ] Liability limitations documented

- [ ] **Business/PII Data**
  - [ ] PII encryption at rest and in transit
  - [ ] Access logs for PII access maintained
  - [ ] Data retention policy documented
  - [ ] User data never shared without consent

---

### Regular Maintenance

- [ ] **Monthly**
  - [ ] Review access logs
  - [ ] Check for failed deployments
  - [ ] Verify backups completed successfully

- [ ] **Quarterly**
  - [ ] Security audit of environment variables
  - [ ] Dependency vulnerability scan
  - [ ] Database credentials audit
  - [ ] Test disaster recovery process

- [ ] **Annually**
  - [ ] Full security penetration test
  - [ ] SSL certificate renewal verification
  - [ ] Encryption key rotation
  - [ ] Compliance audit

---

### Incident Response

**If security breach detected:**

1. Immediately revoke compromised credentials
2. Trigger GitHub Actions to redeploy with new secrets
3. Review logs for unauthorized access
4. Notify users if personal data compromised
5. Post-incident review after 48 hours

---

### Links & Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [PostgreSQL Security](https://www.postgresql.org/docs/current/sql-syntax.html#SQL-SYNTAX-LEXICAL-SPECIAL-CHARS)
- [React Security Best Practices](https://owasp.org/www-community/attacks/xss/)
- [PCI Compliance](https://www.pcisecuritystandards.org/)
