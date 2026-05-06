# Deployment Guide

## Prerequisites

### System Requirements

- **OS**: Windows Server 2019/2022 or Linux (Ubuntu 20.04+)
- **Python**: 3.11+
- **Database**: PostgreSQL 14+ or Azure SQL Database
- **Redis**: 5.0+ or Azure Redis Cache
- **Node.js**: Not required (frontend uses CDN libraries)
- **Web Server**: nginx or IIS (for serving static files)

### Azure Resources Needed

1. **Azure App Service** (Premium P1V2 or higher)
   - Windows or Linux
   - Python 3.11 runtime
   
2. **Azure SQL Database** (Standard S2 or higher)
   - DTU: 50-100 for 2000 concurrent users
   - Storage: 250 GB minimum
   
3. **Azure Redis Cache** (Standard C1 or higher)
   - Memory: 1 GB minimum
   - Used for Celery broker and results backend

4. **Azure Storage Account** (Optional)
   - For file uploads, logs, backups

## Local Development Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd ControllershipCentral_WebApp
```

### 2. Set Up Python Environment

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Application
APP_NAME=Controllership Central
ENVIRONMENT=development
DEBUG=True

# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/controllership_central

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-super-secret-key-change-this
JWT_SECRET_KEY=your-jwt-secret-key-change-this

# SMTP (for email notifications)
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=notifications@eaton.com
SMTP_PASSWORD=your-smtp-password
SMTP_FROM=controllership-central@eaton.com
```

### 4. Set Up Database

```bash
# Create database
createdb controllership_central

# Run migrations (if using Alembic)
alembic upgrade head

# Import data
cd app/migrations
python migrate_data.py "C:/path/to/csv/files"
```

### 5. Start Services

**Terminal 1 - FastAPI Backend:**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Celery Worker:**
```bash
cd backend
celery -A app.celery_app worker --loglevel=info --pool=solo
```

**Terminal 3 - Celery Beat:**
```bash
cd backend
celery -A app.celery_app beat --loglevel=info
```

### 6. Access Application

- **Frontend**: http://localhost:8000/login.html
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Azure Deployment

### Option 1: Azure App Service (Recommended)

#### Step 1: Create Azure Resources

```bash
# Login to Azure
az login

# Create resource group
az group create --name rg-controllership-central --location eastus

# Create App Service Plan (Premium P1V2)
az appservice plan create \
  --name asp-controllership-central \
  --resource-group rg-controllership-central \
  --sku P1V2 \
  --is-linux

# Create Web App (Python 3.11)
az webapp create \
  --name app-controllership-central \
  --resource-group rg-controllership-central \
  --plan asp-controllership-central \
  --runtime "PYTHON:3.11"

# Create Azure SQL Database
az sql server create \
  --name sql-controllership-central \
  --resource-group rg-controllership-central \
  --admin-user sqladmin \
  --admin-password "YourSecurePassword123!"

az sql db create \
  --name controllership-central \
  --resource-group rg-controllership-central \
  --server sql-controllership-central \
  --service-objective S2

# Create Azure Redis Cache
az redis create \
  --name redis-controllership-central \
  --resource-group rg-controllership-central \
  --location eastus \
  --sku Standard \
  --vm-size c1
```

#### Step 2: Configure App Service

```bash
# Set Python version
az webapp config set \
  --name app-controllership-central \
  --resource-group rg-controllership-central \
  --linux-fx-version "PYTHON|3.11"

# Configure startup command
az webapp config set \
  --name app-controllership-central \
  --resource-group rg-controllership-central \
  --startup-file "gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000"
```

#### Step 3: Set Environment Variables

```bash
# Database connection string
az webapp config appsettings set \
  --name app-controllership-central \
  --resource-group rg-controllership-central \
  --settings \
    DATABASE_URL="postgresql+asyncpg://sqladmin:YourSecurePassword123!@sql-controllership-central.database.windows.net:1433/controllership-central?ssl=require" \
    REDIS_URL="rediss://:your-redis-key@redis-controllership-central.redis.cache.windows.net:6380/0" \
    SECRET_KEY="your-super-secret-key" \
    JWT_SECRET_KEY="your-jwt-secret-key" \
    ENVIRONMENT="production" \
    DEBUG="False"
```

#### Step 4: Deploy Code

**Option A: Git Deployment**

```bash
# Configure git deployment
az webapp deployment source config-local-git \
  --name app-controllership-central \
  --resource-group rg-controllership-central

# Get deployment credentials
az webapp deployment list-publishing-credentials \
  --name app-controllership-central \
  --resource-group rg-controllership-central

# Add Azure remote and push
git remote add azure <git-url>
git push azure main
```

**Option B: ZIP Deployment**

```bash
# Create deployment package
cd backend
zip -r ../deploy.zip . -x "*.pyc" -x "__pycache__/*" -x "venv/*"

# Deploy
az webapp deployment source config-zip \
  --name app-controllership-central \
  --resource-group rg-controllership-central \
  --src ../deploy.zip
```

#### Step 5: Configure Celery Workers

For production Celery workers, use **Azure Container Instances** or **Azure Kubernetes Service**.

**Using Azure Container Instances:**

```bash
# Build Docker image for Celery worker
docker build -t controllership-celery-worker -f Dockerfile.celery .

# Push to Azure Container Registry
az acr create --name acrcontrollership --resource-group rg-controllership-central --sku Basic
az acr login --name acrcontrollership
docker tag controllership-celery-worker acrcontrollership.azurecr.io/celery-worker:latest
docker push acrcontrollership.azurecr.io/celery-worker:latest

# Create container instance for worker
az container create \
  --name aci-celery-worker \
  --resource-group rg-controllership-central \
  --image acrcontrollership.azurecr.io/celery-worker:latest \
  --cpu 2 \
  --memory 4 \
  --environment-variables \
    DATABASE_URL="..." \
    REDIS_URL="..." \
    SECRET_KEY="..."

# Create container instance for beat scheduler
az container create \
  --name aci-celery-beat \
  --resource-group rg-controllership-central \
  --image acrcontrollership.azurecr.io/celery-beat:latest \
  --cpu 1 \
  --memory 1 \
  --environment-variables \
    DATABASE_URL="..." \
    REDIS_URL="..." \
    SECRET_KEY="..."
```

### Option 2: Docker Deployment

#### Dockerfile for FastAPI

Create `Dockerfile` in backend directory:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Docker Compose (Development)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:14
    environment:
      POSTGRES_DB: controllership_central
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/controllership_central
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis

  celery_worker:
    build: ./backend
    command: celery -A app.celery_app worker --loglevel=info
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/controllership_central
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis

  celery_beat:
    build: ./backend
    command: celery -A app.celery_app beat --loglevel=info
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/controllership_central
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis

volumes:
  postgres_data:
```

Run with:
```bash
docker-compose up -d
```

## Production Configuration

### 1. Security Settings

```env
# Production settings
ENVIRONMENT=production
DEBUG=False
ALLOWED_HOSTS=your-domain.com,*.azurewebsites.net

# Strong secrets (generate with: python -c "import secrets; print(secrets.token_urlsafe(32))")
SECRET_KEY=<generated-secret>
JWT_SECRET_KEY=<generated-secret>

# Database SSL
DATABASE_URL=postgresql+asyncpg://user:pass@server:5432/db?ssl=require

# Redis SSL
REDIS_URL=rediss://:password@server:6380/0?ssl_cert_reqs=required
```

### 2. Database Optimization

```sql
-- Create indexes (run after data migration)
CREATE INDEX idx_activity_site_id ON activities_central_repository(site_id);
CREATE INDEX idx_activity_owner_id ON activities_central_repository(current_owner_id);
CREATE INDEX idx_activity_data_gathering_id ON activities_central_repository(data_gathering_id);
CREATE INDEX idx_activity_in_transition ON activities_central_repository(in_transition_scope);
CREATE INDEX idx_activity_in_mec ON activities_central_repository(in_mec);

CREATE INDEX idx_work_transition_activity_id ON work_transitions(activity_id);
CREATE INDEX idx_work_transition_current_owner ON work_transitions(current_owner_id);
CREATE INDEX idx_work_transition_future_owner ON work_transitions(future_owner_id);

CREATE INDEX idx_issue_status ON issue_logs(issue_status);
CREATE INDEX idx_issue_severity ON issue_logs(severity);
CREATE INDEX idx_issue_requestor ON issue_logs(requestor_id);
```

### 3. Performance Tuning

**PostgreSQL Connection Pool:**
```env
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=3600
```

**Gunicorn Workers:**
```bash
# Formula: (2 x num_cores) + 1
gunicorn -w 9 -k uvicorn.workers.UvicornWorker app.main:app
```

### 4. Monitoring & Logging

**Application Insights (Azure):**

```python
# Add to requirements.txt
opencensus-ext-azure
opencensus-ext-fastapi

# Add to main.py
from opencensus.ext.azure.log_exporter import AzureLogHandler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.addHandler(AzureLogHandler(
    connection_string='InstrumentationKey=<your-key>'
))
```

## Post-Deployment Checklist

- [ ] Database migrations completed
- [ ] CSV data imported successfully
- [ ] Admin account created and tested
- [ ] Environment variables configured
- [ ] HTTPS/SSL certificate installed
- [ ] CORS settings configured
- [ ] Background workers running
- [ ] Email notifications working
- [ ] Error logging configured
- [ ] Backup strategy implemented
- [ ] Monitoring alerts configured
- [ ] Load testing completed
- [ ] User acceptance testing passed
- [ ] Documentation updated

## Backup & Recovery

### Database Backup

```bash
# Automated daily backup (Azure SQL)
az sql db create \
  --name controllership-central-backup \
  --resource-group rg-controllership-central \
  --server sql-controllership-central \
  --create-mode Copy \
  --source-database-id /subscriptions/.../controllership-central

# Manual backup
pg_dump -h server -U user -d controllership_central > backup.sql

# Restore
psql -h server -U user -d controllership_central < backup.sql
```

## Troubleshooting

### Application won't start
- Check logs: `az webapp log tail`
- Verify environment variables
- Check Python version compatibility

### Database connection errors
- Verify connection string
- Check firewall rules (Azure SQL allows Azure services)
- Test connection with psql/sqlcmd

### Celery workers not processing tasks
- Verify Redis connection
- Check worker logs
- Ensure database accessible from worker containers

### Performance issues
- Check database query performance
- Review connection pool settings
- Monitor Azure SQL DTU usage
- Scale up App Service plan if needed

## Support & Maintenance

### Regular Maintenance Tasks

1. **Weekly**: Review error logs
2. **Monthly**: Database backup verification
3. **Quarterly**: Security updates, dependency updates
4. **Annually**: Performance review, capacity planning

### Scaling Recommendations

- **100-500 users**: Basic setup (S2 database, P1V2 app service)
- **500-1000 users**: Scale up (S3 database, P2V2 app service)
- **1000-2000 users**: Scale out (S4 database, multiple app service instances)
- **2000+ users**: Premium tier (P2 database, P3V2+ app service, load balancer)

## Additional Resources

- [Azure App Service Documentation](https://docs.microsoft.com/azure/app-service/)
- [Azure SQL Database Documentation](https://docs.microsoft.com/azure/sql-database/)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Celery Production](https://docs.celeryproject.org/en/stable/userguide/deployment.html)
