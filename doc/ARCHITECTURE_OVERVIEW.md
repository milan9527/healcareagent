# Smart Allergen Cartoonizer - Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              AWS CLOUD                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  [Users] ──→ [Internet Gateway] ──→ [Application Load Balancer]             │
│                                              │                              │
│                                              ▼                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    ECS FARGATE CLUSTER                             │    │
│  │                                                                     │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │    │
│  │  │   Patient   │  │    Admin    │  │   Patient   │  │   Admin     │ │    │
│  │  │  Frontend   │  │  Dashboard  │  │    Agent    │  │     API     │ │    │
│  │  │  (Next.js)  │  │  (Next.js)  │  │ (AgentCore) │  │  Service    │ │    │
│  │  │  Port 3000  │  │  Port 3001  │  │  Port 8000  │  │  Port 8001  │ │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │    │
│  │                                                                     │    │
│  │  Auto-Scaling: 2-10 tasks (Frontend) | 2-5 tasks (Backend)         │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                              │                              │
│                                              ▼                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    AGENTCORE RUNTIME                               │    │
│  │                                                                     │    │
│  │  ┌─────────────────┐  ┌─────────────────────────────────────────┐   │    │
│  │  │ AgentCore Memory│  │         Session Management              │   │    │
│  │  │   (STM & LTM)   │  │      (Short & Long Term Memory)        │   │    │
│  │  └─────────────────┘  └─────────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                              │                              │
│                                              ▼                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    AI SERVICES (AMAZON BEDROCK)                    │    │
│  │                                                                     │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │    │
│  │  │   Nova Pro  │  │Nova Canvas  │  │Nova Premium │  │   Titan     │ │    │
│  │  │ (Analysis)  │  │ (Images)    │  │(Solutions)  │  │(Embeddings) │ │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                              │                              │
│                                              ▼                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        DATA LAYER                                  │    │
│  │                                                                     │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │    │
│  │  │ S3 Storage  │  │   Aurora    │  │  Secrets    │  │  Textract   │ │    │
│  │  │(Files/Imgs) │  │ PostgreSQL  │  │  Manager    │  │    (OCR)    │ │    │
│  │  │             │  │(+pgVector)  │  │             │  │             │ │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                              │                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    AUTHENTICATION                                  │    │
│  │                                                                     │    │
│  │  ┌─────────────────────────────────────────────────────────────────┐ │    │
│  │  │                 Amazon Cognito User Pools                      │ │    │
│  │  │                                                                 │ │    │
│  │  │  ┌─────────────┐  ┌─────────────────────────────────────────┐   │ │    │
│  │  │  │  Patients   │  │           Administrators                │   │ │    │
│  │  │  │   Group     │  │              Group                     │   │ │    │
│  │  │  └─────────────┘  └─────────────────────────────────────────┘   │ │    │
│  │  └─────────────────────────────────────────────────────────────────┘ │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                              │                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                 MONITORING & OPERATIONS                            │    │
│  │                                                                     │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │    │
│  │  │ CloudWatch  │  │ Amazon ECR  │  │ Amazon SNS  │  │ IAM Roles   │ │    │
│  │  │Logs/Metrics │  │(Containers) │  │(Alerts)     │  │& Policies   │ │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Traffic Flow

### 1. User Access
- **Users/Administrators** → **Internet Gateway** → **Application Load Balancer**
- ALB routes traffic based on path:
  - `/` → Patient Frontend (port 3000)
  - `/admin` → Admin Dashboard (port 3001)
  - `/api/agentcore` → Patient Agent (port 8000)
  - `/api/admin` → Admin API (port 8001)

### 2. Frontend to Backend Communication
- **Patient Frontend** → **Patient Agent** (AgentCore)
- **Admin Dashboard** → **Admin API Service**
- All communication secured with Cognito authentication

### 3. AI Processing Pipeline
- **Patient Agent** → **AgentCore Memory** (session management)
- **Patient Agent** → **Amazon Bedrock**:
  - Nova Pro for allergen analysis
  - Nova Canvas for cartoon generation
  - Nova Premium for treatment recommendations
  - Titan Embeddings for RAG operations

### 4. Data Storage
- **File Uploads** → **S3 Storage** (encrypted)
- **User Data** → **Aurora PostgreSQL** (with pgVector for RAG)
- **Secrets** → **AWS Secrets Manager**
- **OCR Processing** → **Amazon Textract**

### 5. Authentication Flow
- **All Users** → **Amazon Cognito User Pools**
- Role-based access control (Patients vs Administrators)
- JWT token validation for API access

### 6. Monitoring & Operations
- **All Services** → **CloudWatch** (logs and metrics)
- **Container Images** → **Amazon ECR**
- **Alerts** → **Amazon SNS**
- **Security** → **IAM Roles & Policies**

## Key Features

### Auto-Scaling
- **Frontend Services**: 2-10 tasks based on CPU/Memory (70%/80% thresholds)
- **Backend Services**: 2-5 tasks based on CPU/Memory (60%/75% thresholds)

### High Availability
- Multi-AZ deployment across public and private subnets
- Load balancer health checks with automatic failover
- Database clustering with automated backups

### Security
- All traffic encrypted in transit (HTTPS/TLS)
- Data encrypted at rest (S3, Aurora, Secrets Manager)
- Network isolation with VPC and security groups
- IAM roles with least privilege access

### Observability
- Comprehensive logging to CloudWatch
- Real-time metrics and dashboards
- SNS notifications for critical alerts
- AgentCore observability for AI interactions

## Deployment Architecture

### Container Registry (Amazon ECR)
- `patient-frontend`: Next.js application (linux/amd64)
- `admin-dashboard`: Next.js application (linux/amd64)
- `patient-agent`: AgentCore application (linux/arm64)
- `admin-api`: Python FastAPI service (linux/amd64)

### Network Configuration
- **Public Subnets**: Application Load Balancer
- **Private Subnets**: ECS services, Aurora database
- **Security Groups**: Restrictive ingress/egress rules
- **Internet Gateway**: Public internet access

### Resource Allocation
- **Frontend Tasks**: 512 CPU, 1024 MB memory
- **Backend Tasks**: 1024 CPU, 2048 MB memory
- **Database**: Aurora Serverless (2-16 ACU auto-scaling)
- **Load Balancer**: Application Load Balancer with SSL termination

This architecture provides a production-ready, scalable, and secure healthcare AI application that can handle varying loads while maintaining high availability and comprehensive monitoring.