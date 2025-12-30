# Smart Allergen Cartoonizer

A healthcare AI application built on Amazon AgentCore that processes allergen test reports and generates personalized cartoon visualizations to help patients understand their mite allergy profiles.

## Architecture Overview

The system combines document processing, AI analysis, image generation, and patient interaction through a conversational agent interface using:

- **AgentCore Runtime** - Agent orchestration and session management
- **Amazon Bedrock** - Nova Pro (analysis), Nova Canvas (images), Nova Premium (solutions)
- **Aurora PostgreSQL** - Data storage with pgVector for RAG capabilities
- **Amazon S3** - File and image storage
- **Amazon Cognito** - User authentication
- **Next.js** - Frontend interfaces for patients and administrators

## Project Structure

```
smart-allergen-cartoonizer/
├── agents/
│   └── patient-agent/          # Main AgentCore patient agent
├── admin-api/                  # Administrator API service
├── frontend/
│   ├── patient-ui/            # Patient Next.js interface
│   └── admin-ui/              # Administrator Next.js interface
├── shared/
│   ├── models/                # Shared data models
│   ├── services/              # Shared services (AWS, database)
│   └── utils/                 # Utility functions
├── test/                      # Test scripts and data
├── doc/                       # Documentation
└── infrastructure/            # AWS infrastructure code
```

## Development Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- AWS CLI configured with 'pdx' profile for local development
- uv package manager for Python
- AgentCore CLI installed

### Local Development

1. Set up Python environment:
```bash
cd agents/patient-agent
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

2. Start AgentCore development server:
```bash
agentcore dev
```

3. Start frontend development:
```bash
cd frontend/patient-ui
npm install
npm run dev
```

## Deployment

- **Local**: Uses 'pdx' AWS credentials
- **Production**: Uses IAM roles for service access
- **Region**: us-west-2

## License

This project is for healthcare research and development purposes.