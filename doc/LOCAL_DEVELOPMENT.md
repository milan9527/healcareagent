# Smart Allergen Cartoonizer - Local Development Guide

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### 1. Start Backend Services
```bash
cd smart-allergen-cartoonizer
python start_local_dev.py
```

This starts:
- **Patient Agent** (AgentCore): `http://localhost:8080`
- **Admin API** (FastAPI): `http://localhost:8001`

### 2. Start Frontend Applications

**Patient App:**
```bash
cd frontend/patient-app
npm run dev
```
Available at: `http://localhost:3000`

**Admin Dashboard:**
```bash
cd frontend/admin-dashboard
npm run dev
```
Available at: `http://localhost:3001`

### 3. Check Service Status
```bash
python check_services.py
```

## Service Architecture

### Backend Services

#### Patient Agent (Port 8080)
- **Technology**: Amazon Bedrock AgentCore
- **Purpose**: AI agent for processing allergen reports and generating recommendations
- **Endpoint**: `http://localhost:8080/invocations` (POST requests only)
- **Health Check**: Returns 404 for root `/` (normal AgentCore behavior)
- **Configuration**: `.bedrock_agentcore.yaml` in patient-agent directory
- **Features**:
  - File upload and processing
  - Allergen analysis using AI
  - Cartoon generation
  - Treatment recommendations
  - RAG-based knowledge retrieval

#### Admin API (Port 8001)
- **Technology**: FastAPI
- **Purpose**: Administrator dashboard backend
- **Documentation**: `http://localhost:8001/docs`
- **Key Endpoints**:
  - `/health` - Service health check
  - `/api/v1/stats/users` - User statistics
  - `/api/v1/users` - User management
  - `/api/v1/interactions` - User interaction history
  - `/api/v1/documents` - RAG document management
  - `/api/v1/audit/logs` - Audit logs

### Frontend Applications

#### Patient App (Port 3000)
- **Technology**: Next.js 14 + React + TypeScript
- **Purpose**: Patient-facing application
- **Features**:
  - File upload interface
  - Report analysis results
  - Cartoon visualizations
  - Treatment recommendations
  - User authentication

#### Admin Dashboard (Port 3001)
- **Technology**: Next.js 14 + React + TypeScript
- **Purpose**: Administrator interface
- **Features**:
  - User management
  - System monitoring
  - Document management
  - Audit logs
  - Analytics dashboard

## Development Configuration

### Mock Mode
All services run in **mock mode** for local development:
- No real AWS services required
- Mock data for testing
- File-based storage simulation
- Simulated AI responses

### Environment Variables
Key environment variables set automatically:
- `ENVIRONMENT=local`
- `AWS_REGION=us-west-2`
- `LOCAL_DEV=1`
- `PORT=8080` (for Patient Agent - AgentCore standard)

### Database
- Uses mock database connection
- No real PostgreSQL required for development
- Data stored in memory during development

## Testing

### Run All Tests
```bash
cd test
python run_all_tests.py
```

### Individual Test Suites
```bash
# Backend tests
python -m pytest test_agent.py
python -m pytest test_admin_api.py
python -m pytest test_models.py

# Processing tests
python -m pytest test_allergen_analysis.py
python -m pytest test_cartoon_generation.py
python -m pytest test_rag_system.py
```

## Troubleshooting

### Port Conflicts
If you get "Address already in use" errors:

1. Check what's using the ports:
```bash
lsof -i :8080  # Patient Agent (AgentCore)
lsof -i :8001  # Admin API
lsof -i :3000  # Patient App
lsof -i :3001  # Admin Dashboard
```

2. Kill conflicting processes:
```bash
kill -9 <PID>
```

3. Restart services

### Service Not Starting
1. Check Python dependencies:
```bash
pip install -r agents/patient-agent/requirements.txt
pip install -r admin-api/requirements.txt
```

2. Check Node.js dependencies:
```bash
cd frontend/patient-app && npm install
cd frontend/admin-dashboard && npm install
```

3. Check logs in the terminal where services are running

### Frontend Build Issues
If you see Next.js warnings about `appDir`:
- These are warnings, not errors
- The applications will still work correctly
- Can be ignored in development

## API Testing

### Admin API
Test the admin API endpoints:
```bash
# Health check
curl http://localhost:8001/health

# Get user statistics (requires auth in production)
curl http://localhost:8001/api/v1/stats/users

# View API documentation
open http://localhost:8001/docs
```

### Patient Agent (AgentCore)
Test the AgentCore Patient Agent:
```bash
# Test basic functionality
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "hello"}'

# Test with session context
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are dust mite allergies?", "session_id": "test-123", "user_id": "test-user"}'

# Run comprehensive AgentCore integration tests
python test_agentcore_integration.py
```

Note: AgentCore returns 404 for root `/` - this is normal behavior. Use `/invocations` endpoint.

## File Structure
```
smart-allergen-cartoonizer/
├── agents/patient-agent/          # AgentCore patient agent
├── admin-api/                     # FastAPI admin service
├── frontend/
│   ├── patient-app/              # Next.js patient application
│   └── admin-dashboard/          # Next.js admin dashboard
├── shared/                       # Shared Python modules
├── test/                         # Test suites
├── start_local_dev.py           # Backend startup script
└── check_services.py            # Service status checker
```

## Development Workflow

1. **Start Backend**: `python start_local_dev.py`
2. **Start Frontend**: Run `npm run dev` in both frontend directories
3. **Check Status**: `python check_services.py`
4. **Run Tests**: `cd test && python run_all_tests.py`
5. **Make Changes**: Edit code and services will auto-reload
6. **Test Changes**: Use frontend apps or API endpoints

## Production Deployment

For production deployment, see:
- `doc/DEPLOYMENT.md` - Production deployment guide
- `infrastructure/` - AWS infrastructure code
- `docker-compose.prod.yml` - Production Docker configuration

## Support

If you encounter issues:
1. Check service logs in the terminal
2. Run `python check_services.py` to verify status
3. Check the troubleshooting section above
4. Review test results for any failures