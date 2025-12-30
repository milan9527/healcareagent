# Requirements Document

## Introduction

The Smart Allergen Cartoonizer is a healthcare application that processes allergen test reports and generates cartoon visualizations to help patients better understand their allergy risk profiles. The system uses Amazon AgentCore with Bedrock LLMs to analyze uploaded reports, identify abnormal allergen levels, and create personalized cartoon representations of mite allergies with corresponding treatment solutions.

## Glossary

- **System**: The Smart Allergen Cartoonizer application
- **Agent**: AgentCore-powered AI agent that processes reports and interacts with patients
- **Administrator**: Healthcare professional or system admin managing the platform
- **Patient**: End user uploading allergen test reports
- **Report**: Allergen test document uploaded by patients
- **Cartoon_Profile**: AI-generated cartoon image representing allergy severity
- **RAG_System**: Retrieval Augmented Generation system for medical knowledge
- **Session**: AgentCore conversation session with memory storage
- **Mite_Profile**: Specific allergen profile focused on dust mite allergies

## Requirements

### Requirement 1: Report Upload and Processing

**User Story:** As a patient, I want to upload my allergen test reports, so that I can get personalized allergy analysis and visualization.

#### Acceptance Criteria

1. WHEN a patient uploads a file to S3, THE System SHALL accept PDF, image (JPG, PNG), and document formats
2. WHEN a patient takes a photo of their report, THE System SHALL process the image and extract text content
3. WHEN a report is uploaded, THE System SHALL store it securely in S3 with patient data privacy protection
4. WHEN processing begins, THE Agent SHALL analyze the report using Amazon Nova Pro LLM
5. THE System SHALL preserve all original documents for scientific research purposes

### Requirement 2: Allergen Analysis and Identification

**User Story:** As a patient, I want the system to identify abnormal allergen levels in my report, so that I can understand my specific allergy risks.

#### Acceptance Criteria

1. WHEN analyzing a report, THE Agent SHALL identify mite allergen levels using Amazon Nova Pro
2. WHEN abnormal allergen levels are detected, THE System SHALL categorize the severity level
3. THE Agent SHALL focus specifically on dust mite allergies as the primary allergen type
4. WHEN analysis is complete, THE System SHALL generate a structured allergen risk profile
5. THE System SHALL maintain scientific accuracy in all allergen level interpretations

### Requirement 3: Cartoon Visualization Generation

**User Story:** As a patient, I want to see a cartoon representation of my allergy profile, so that I can better understand my condition in a visual format.

#### Acceptance Criteria

1. WHEN allergen analysis is complete, THE System SHALL generate a cartoon image using Amazon Nova Canvas
2. THE System SHALL create different cartoon profiles based on allergy severity levels
3. WHEN generating cartoons, THE System SHALL pre-generate multiple allergy level images and store them in S3
4. THE System SHALL select appropriate cartoon profiles based on patient's specific mite allergy levels
5. THE Cartoon_Profile SHALL provide clear visual representation of allergy risk severity

### Requirement 4: Patient Interaction and Solutions

**User Story:** As a patient, I want to receive personalized treatment solutions, so that I can take appropriate action for my allergies.

#### Acceptance Criteria

1. WHEN a patient views their cartoon profile, THE Agent SHALL remind them to click Next for solutions
2. WHEN requesting solutions, THE Agent SHALL use Amazon Nova Premium for analysis
3. THE System SHALL provide personalized solutions based on individual patient data
4. THE Agent SHALL access the RAG knowledge base for expert medical recommendations
5. THE System SHALL maintain conversation history in AgentCore Memory for context

### Requirement 5: Data Privacy and Security

**User Story:** As a patient, I want my medical information to be protected, so that my privacy is maintained throughout the process.

#### Acceptance Criteria

1. THE System SHALL implement patient information desensitization for all stored data
2. WHEN storing patient data, THE System SHALL use encryption and secure access controls
3. THE System SHALL comply with healthcare data privacy regulations
4. WHEN accessing patient information, THE System SHALL require proper authentication via Cognito
5. THE System SHALL maintain audit logs for all data access and processing activities

### Requirement 6: Knowledge Base Management

**User Story:** As an administrator, I want to manage medical documentation in the RAG system, so that the agent can provide expert-level recommendations.

#### Acceptance Criteria

1. WHEN administrators upload documents, THE RAG_System SHALL vectorize and store them in pgVector database
2. THE System SHALL allow administrators to add medical industry documentation to the knowledge base
3. WHEN agents analyze cases, THE System SHALL access the RAG knowledge base for expertise
4. THE Administrator SHALL be able to view and manage all uploaded RAG documents
5. THE System SHALL maintain version control and metadata for all knowledge base documents

### Requirement 7: Administrator Dashboard

**User Story:** As an administrator, I want to view user statistics and manage the system, so that I can monitor platform usage and maintain quality.

#### Acceptance Criteria

1. THE System SHALL provide a web-based administrator interface with front-end and back-end components
2. WHEN administrators access the dashboard, THE System SHALL display user statistics and usage metrics
3. THE Administrator SHALL be able to view all patient interactions and report processing history
4. THE System SHALL allow administrators to manage RAG documents through the web interface
5. THE Administrator module SHALL operate independently without requiring Agent runtime

### Requirement 8: Database and Data Management

**User Story:** As a patient, I want to access my current and historical report data, so that I can track my allergy status over time.

#### Acceptance Criteria

1. THE System SHALL store user data in Aurora PostgreSQL Serverless database
2. WHEN patients log in, THE System SHALL display current report data and historical records
3. THE Database SHALL use Data API and Secret Manager for secure access
4. THE System SHALL create sample user and business data for testing purposes
5. THE Database SHALL enable pgVector extension for RAG document storage and retrieval

### Requirement 9: Agent Runtime and Communication

**User Story:** As a patient, I want to communicate with an AI agent, so that I can get personalized assistance throughout the process.

#### Acceptance Criteria

1. THE System SHALL run AgentCore Runtime using the AgentCore Agent SDK
2. WHEN patients interact with the system, THE Agent SHALL communicate and answer questions
3. THE Agent SHALL execute business processes for report analysis and solution generation
4. WHEN conversations occur, THE System SHALL generate AgentCore Runtime Sessions
5. THE System SHALL store conversation history in both short-term and long-term AgentCore Memory

### Requirement 10: Authentication and Authorization

**User Story:** As a user, I want secure login access, so that my account and data are protected.

#### Acceptance Criteria

1. THE System SHALL use Amazon Cognito as the user authentication system
2. WHEN users log in, THE AgentCore Runtime SHALL integrate with Cognito authentication
3. THE System SHALL support both patient and administrator user roles
4. WHEN accessing protected resources, THE System SHALL verify user permissions
5. THE System SHALL maintain secure session management throughout user interactions

### Requirement 11: Technical Infrastructure

**User Story:** As a system administrator, I want reliable cloud infrastructure, so that the application runs efficiently and securely.

#### Acceptance Criteria

1. THE System SHALL deploy in AWS us-west-2 region
2. THE System SHALL use Amazon Nova Premium for agent processing and analysis
3. THE System SHALL use Amazon Nova Canvas for image generation
4. THE System SHALL expose HTTP endpoints on port 8080 with /invocations and /ping paths
5. THE System SHALL use IAM roles for accessing all AWS services including Bedrock, AgentCore, Database, and S3

### Requirement 12: Development and Deployment

**User Story:** As a developer, I want clear deployment processes, so that I can develop locally and deploy to production efficiently.

#### Acceptance Criteria

1. THE System SHALL support local development using "pdx" credentials
2. WHEN deploying to production, THE System SHALL switch to IAM role-based authentication
3. THE System SHALL use Docker for AgentCore deployment configuration
4. THE System SHALL provide separate directories for each agent with AgentCore Runtime entry points
5. THE System SHALL include comprehensive testing scripts in the test directory and documentation in the doc directory

### Requirement 13: AWS ECS Fargate Frontend Deployment

**User Story:** As a system administrator, I want to deploy both frontend and backend applications to AWS ECS Fargate, so that the entire system runs in a scalable cloud environment without local dependencies.

#### Acceptance Criteria

1. THE System SHALL deploy Next.js patient frontend application to ECS Fargate as a containerized service
2. THE System SHALL deploy Next.js admin dashboard frontend application to ECS Fargate as a containerized service
3. WHEN frontend containers start, THE System SHALL configure proper environment variables for backend API endpoints
4. THE System SHALL use Application Load Balancer to route traffic between frontend and backend services
5. THE System SHALL configure proper networking and security groups for inter-service communication
6. THE System SHALL maintain existing AgentCore backend services on ECS Fargate without any code modifications
7. THE System SHALL preserve all existing AgentCore functionality and API endpoints unchanged
8. THE System SHALL use ECR for storing all Docker images (frontend and backend)
9. THE System SHALL implement proper health checks for all ECS services
10. THE System SHALL configure auto-scaling policies for frontend and backend services based on CPU and memory utilization
11. THE System SHALL use CloudWatch for centralized logging and monitoring of all ECS services