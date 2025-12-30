# Implementation Plan: Smart Allergen Cartoonizer

## Overview

This implementation plan breaks down the Smart Allergen Cartoonizer system into discrete coding tasks that build incrementally. The system will be implemented using Python with AgentCore Runtime, integrating AWS services including Bedrock Nova models, Aurora PostgreSQL with pgVector, S3 storage, and Cognito authentication.

## Tasks

- [x] 1. Set up project structure and core infrastructure
  - Create separate directories for patient agent, admin API, and frontend
  - Set up Python virtual environments and dependencies
  - Configure AWS credentials and region settings
  - Initialize AgentCore project structure with bedrock_agentcore.yaml
  - _Requirements: 12.4, 12.5, 11.1_

- [-] 2. Implement core data models and database setup
  - [x] 2.1 Create Python data models for all entities
    - Define UserProfile, AllergenReport, AllergenAnalysis, CartoonProfile, TreatmentSolution, RAGDocument classes
    - Implement data validation and serialization methods
    - _Requirements: 8.1, 8.4_

  - [ ]* 2.2 Write property test for data model validation
    - **Property 15: Database Integration Consistency**
    - **Validates: Requirements 8.1, 8.3, 8.5**

  - [x] 2.3 Set up Aurora PostgreSQL database with pgVector
    - Create database schema and tables
    - Enable pgVector extension for RAG functionality
    - Configure Data API and Secret Manager integration
    - Create sample user and business data for testing
    - _Requirements: 8.1, 8.3, 8.5, 8.4_

  - [ ]* 2.4 Write unit tests for database operations
    - Test CRUD operations for all data models
    - Test pgVector functionality with sample embeddings
    - _Requirements: 8.1, 8.5_

- [x] 3. Implement authentication and authorization system
  - [x] 3.1 Set up Amazon Cognito user pools
    - Configure user pools for patients and administrators
    - Set up user groups and role-based permissions
    - Configure OAuth flows and token validation
    - _Requirements: 10.1, 10.3_

  - [x] 3.2 Implement authentication middleware
    - Create Cognito token validation functions
    - Implement role-based access control decorators
    - Add session management and security headers
    - _Requirements: 10.2, 10.4, 10.5_

  - [ ]* 3.3 Write property test for authentication system
    - **Property 18: Authentication and Authorization Consistency**
    - **Validates: Requirements 10.1, 10.2, 10.3, 10.4, 10.5**

- [x] 4. Checkpoint - Ensure database and auth systems work
  - Ensure all tests pass, ask the user if questions arise.
  - ✅ All 5 test suites passing: database, agent, auth, models, admin-api
  - ✅ Systems working in mock mode for local development

- [x] 5. Implement file upload and document processing
  - [x] 5.1 Create S3 file upload service
    - Implement secure file upload to S3 with encryption
    - Add file type validation (PDF, JPG, PNG)
    - Implement file size limits and security checks
    - ✅ FileValidator with security checks, MIME validation, and dangerous file detection
    - ✅ S3Service with encryption, presigned URLs, and comprehensive file management
    - ✅ All tests passing in mock mode for local development
    - _Requirements: 1.1, 1.3, 1.5_

  - [ ]* 5.2 Write property test for file upload security
    - **Property 1: File Upload and Storage Security**
    - **Validates: Requirements 1.1, 1.3, 1.5**

  - [x] 5.3 Implement OCR and text extraction
    - Create OCR service for image-based reports
    - Implement text extraction from PDF documents
    - Add content validation and error handling
    - ✅ TextExtractor with PDF processing using PyPDF2 and pdfplumber
    - ✅ OCRService with AWS Textract integration for images
    - ✅ Content validation for allergen report detection
    - ✅ Quality assessment and confidence scoring
    - ✅ All tests passing in mock mode for local development
    - _Requirements: 1.2_

  - [ ]* 5.4 Write property test for OCR accuracy
    - **Property 2: OCR Text Extraction Accuracy**
    - **Validates: Requirements 1.2**

- [x] 6. Implement allergen analysis engine
  - [x] 6.1 Create Nova Pro integration for allergen analysis
    - Implement Bedrock client for Nova Pro model
    - Create prompt templates for mite allergen analysis
    - Add response parsing and validation
    - _Requirements: 1.4, 2.1, 2.3_

  - [x] 6.2 Implement severity categorization logic
    - Create severity level classification system
    - Implement risk profile generation
    - Add structured output formatting
    - _Requirements: 2.2, 2.4_

  - [ ]* 6.3 Write property test for allergen analysis
    - **Property 3: Mite Allergen Analysis Consistency**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4**

- [x] 7. Implement cartoon generation service
  - [x] 7.1 Create Nova Canvas integration
    - Implement Bedrock client for Nova Canvas model
    - Create prompt templates for cartoon generation
    - Add image processing and S3 storage
    - ✅ CartoonGenerator with Amazon Bedrock Nova Canvas integration
    - ✅ Comprehensive prompt engineering and template generation
    - ✅ S3 integration with upload_file_data method
    - ✅ Mock mode support for local development
    - ✅ All tests passing
    - _Requirements: 3.1_

  - [x] 7.2 Implement cartoon template pre-generation
    - Create templates for different severity levels
    - Implement batch generation and S3 storage
    - Add template selection logic based on severity
    - ✅ TemplateManager service for managing pre-generated templates
    - ✅ Batch generation for all severity levels and styles
    - ✅ Template caching and storage management
    - ✅ Template quality validation and statistics
    - ✅ Comprehensive test suite with all tests passing
    - _Requirements: 3.2, 3.3, 3.4_

  - [ ]* 7.3 Write property test for cartoon generation
    - **Property 4: Cartoon Generation Variation**
    - **Validates: Requirements 3.1, 3.2, 3.4**

  - [ ]* 7.4 Write property test for template pre-generation
    - **Property 5: Cartoon Template Pre-generation**
    - **Validates: Requirements 3.3**

- [x] 8. Checkpoint - Ensure core processing pipeline works
  - Ensure all tests pass, ask the user if questions arise.
  - ✅ All 10 test suites passing: database, agent, auth, models, admin-api, file upload, OCR, allergen analysis, cartoon generation, template management
  - ✅ Core processing pipeline working correctly in mock mode for local development

- [x] 9. Implement RAG knowledge base system
  - [x] 9.1 Create document vectorization service
    - Implement text embedding generation
    - Create pgVector storage and retrieval functions
    - Add document metadata management
    - ✅ DocumentVectorizer with Amazon Bedrock Titan Embeddings V2 integration
    - ✅ Document chunking with intelligent sentence boundary detection
    - ✅ Embedding quality validation and statistics
    - ✅ Batch document processing capabilities
    - ✅ All tests passing in mock mode for local development
    - _Requirements: 6.1, 6.2_

  - [x] 9.2 Implement RAG query system
    - Create semantic search functionality
    - Implement context retrieval for solution generation
    - Add relevance scoring and ranking
    - ✅ RAGQuerySystem with semantic search using vector similarity
    - ✅ Query enhancement with domain-specific context
    - ✅ Context retrieval with length limits and source tracking
    - ✅ Answer generation with confidence scoring
    - ✅ Query suggestions and relevance scoring
    - ✅ All tests passing with comprehensive error handling
    - _Requirements: 6.3, 4.4_

  - [ ]* 9.3 Write property test for RAG document processing
    - **Property 11: RAG Document Vectorization**
    - **Validates: Requirements 6.1, 6.2**

  - [ ]* 9.4 Write property test for RAG knowledge integration
    - **Property 7: RAG Knowledge Integration**
    - **Validates: Requirements 4.4, 6.3**

- [x] 10. Implement solution recommendation engine
  - [x] 10.1 Create Nova Premium integration for solutions
    - Implement Bedrock client for Nova Premium model
    - Create prompt templates for personalized recommendations
    - Add RAG context integration
    - ✅ SolutionRecommender service with Amazon Bedrock Nova Premium integration
    - ✅ Comprehensive prompt engineering for personalized recommendations
    - ✅ RAG context integration with treatment knowledge base
    - ✅ Mock mode support for local development and testing
    - _Requirements: 4.2, 4.3_

  - [x] 10.2 Implement personalization logic
    - Create patient profile analysis
    - Implement recommendation customization
    - Add evidence-based sourcing from RAG
    - ✅ PersonalizationEngine for analyzing patient profiles
    - ✅ Comprehensive personalization based on age, medical history, lifestyle factors
    - ✅ Recommendation customization with contraindications and preferences
    - ✅ Evidence-based sourcing from RAG system integration
    - ✅ All tests passing with comprehensive personalization scenarios
    - _Requirements: 4.3, 4.4_

  - [x]* 10.3 Write property test for solution personalization
    - **Property 6: Solution Personalization**
    - **Validates: Requirements 4.2, 4.3**

- [x] 11. Implement AgentCore patient agent
  - [x] 11.1 Create main agent with BedrockAgentCoreApp
    - Implement agent entry point with @app.entrypoint decorator
    - Create conversation flow and state management
    - Integrate all processing services (upload, analysis, cartoon, solutions)
    - ✅ Enhanced patient agent with comprehensive workflow handling for file uploads, greetings, help requests, status checks, and general conversation
    - ✅ Integrated all processing services (file upload, analysis, cartoon generation, solution recommendations)
    - ✅ All agent tests passing with complete functionality
    - _Requirements: 9.1, 9.2, 9.3_

  - [x] 11.2 Implement AgentCore Memory integration
    - Set up memory resource for conversation persistence
    - Implement short-term and long-term memory storage
    - Add session management and context retrieval
    - ✅ Implemented conversation memory storage and retrieval system
    - ✅ Added context-aware responses based on conversation history
    - ✅ Enhanced greeting and general conversation handlers with memory integration
    - ✅ Memory functionality working correctly with all tests passing
    - _Requirements: 4.5, 9.4, 9.5_

  - [ ]* 11.3 Write property test for agent runtime integration
    - **Property 17: AgentCore Runtime Integration**
    - **Validates: Requirements 9.1, 9.2, 9.3, 9.4**

  - [ ]* 11.4 Write property test for conversation memory
    - **Property 8: Conversation Memory Persistence**
    - **Validates: Requirements 4.5, 9.5**

- [x] 12. Implement data privacy and security measures
  - [x] 12.1 Create data desensitization service
    - Implement PII detection and masking
    - Add encryption for sensitive data storage
    - Create secure data access patterns
    - _Requirements: 5.1, 5.2_

  - [x] 12.2 Implement audit logging system
    - Create comprehensive audit trail functionality
    - Add log storage and retrieval mechanisms
    - Implement log analysis and monitoring
    - _Requirements: 5.5_

  - [ ]* 12.3 Write property test for data privacy protection
    - **Property 9: Data Privacy Protection**
    - **Validates: Requirements 5.1, 5.2, 5.4**

  - [ ]* 12.4 Write property test for audit trail completeness
    - **Property 10: Audit Trail Completeness**
    - **Validates: Requirements 5.5**

- [x] 13. Checkpoint - Ensure complete agent functionality works
  - Ensure all tests pass, ask the user if questions arise.

- [x] 14. Implement administrator dashboard backend
  - [x] 14.1 Create admin API service
    - Implement REST API for admin operations
    - Add user statistics and analytics endpoints
    - Create RAG document management endpoints
    - ✅ Enhanced admin API with comprehensive functionality including user statistics, user management with pagination and filtering, interaction history, RAG document management, audit log access, system maintenance operations, and comprehensive health checks
    - ✅ Integrated with security services for audit logging and data desensitization
    - ✅ Added Pydantic models for request/response validation
    - ✅ Full CRUD operations for documents, user management, audit trail access, and system maintenance capabilities
    - _Requirements: 7.1, 7.2, 7.3, 7.4_

  - [x] 14.2 Implement admin-specific functionality
    - Create user interaction history retrieval
    - Implement system monitoring and health checks
    - Add RAG document version control
    - ✅ Added detailed user interaction history retrieval with filtering by user, date range, and interaction type
    - ✅ Implemented comprehensive system monitoring with real-time metrics (CPU, memory, disk usage, request rates)
    - ✅ Added complete RAG document version control with version history, creation, and deletion capabilities
    - ✅ Enhanced system health checks with service status monitoring
    - ✅ All admin-specific functionality integrated with audit logging and security measures
    - ✅ All tests passing with comprehensive admin API functionality
    - _Requirements: 7.3, 7.5, 6.5_

  - [ ]* 14.3 Write property test for admin dashboard data access
    - **Property 13: Admin Dashboard Data Access**
    - **Validates: Requirements 7.2, 7.3, 7.4**

  - [ ]* 14.4 Write property test for admin module independence
    - **Property 14: Admin Module Independence**
    - **Validates: Requirements 7.5**

  - [ ]* 14.5 Write property test for document version control
    - **Property 12: Document Version Control**
    - **Validates: Requirements 6.5**

- [x] 15. Implement Next.js frontend applications
  - [x] 15.1 Create patient frontend interface
    - Build React components for file upload and report viewing
    - Implement cartoon display and solution presentation
    - Add Cognito authentication integration
    - Create responsive design for mobile and desktop
    - ✅ Complete Next.js 14 application with TypeScript and Tailwind CSS
    - ✅ AWS Amplify + Cognito authentication with mock mode for development
    - ✅ Comprehensive file upload component with drag-and-drop functionality
    - ✅ Interactive report viewer with severity analysis and allergen levels
    - ✅ Cartoon display component with download, share, and print features
    - ✅ Solution presentation with expandable recommendations and action plans
    - ✅ Responsive design with mobile-friendly navigation and layouts
    - ✅ Complete component library with loading states, error handling, and UI components
    - ✅ All frontend tests passing with comprehensive structure validation
    - _Requirements: 7.1, 10.1_

  - [x] 15.2 Create administrator dashboard frontend
    - Build admin interface for user statistics and management
    - Implement RAG document upload and management UI
    - Add system monitoring and analytics dashboards
    - Create user management and access control interfaces
    - ✅ Complete Next.js 14 application with TypeScript and Tailwind CSS
    - ✅ AWS Amplify + Cognito authentication with mock mode for development
    - ✅ Comprehensive admin dashboard with 6 main sections:
      - Dashboard Overview: System health, user statistics, performance charts
      - User Management: Paginated user list, search/filtering, detailed user profiles
      - Document Management: RAG document upload, categorization, version control
      - System Monitoring: Real-time metrics, performance charts, maintenance operations
      - Audit Logs: Comprehensive audit trail with filtering and detailed event information
      - Interaction History: User interaction tracking with detailed analysis
    - ✅ Responsive design with professional admin interface
    - ✅ Complete API integration with comprehensive error handling
    - ✅ All admin dashboard tests passing with comprehensive structure validation
    - _Requirements: 7.1, 7.2, 7.4_

  - [x] 15.3 Write integration tests for frontend functionality
    - Test complete user workflows from upload to solutions
    - Test admin workflows for document and user management
    - ✅ Enhanced frontend test suite with comprehensive integration tests
    - ✅ Patient app integration tests: component exports, API integration, environment configuration
    - ✅ Admin dashboard integration tests: admin-specific components, API functions, navigation, charts
    - ✅ User workflow integration tests: complete patient and admin workflows, authentication integration
    - ✅ Responsive design integration tests: Tailwind CSS integration, responsive classes
    - ✅ All 9 frontend test suites passing with comprehensive validation
    - _Requirements: 7.1, 7.2_

- [x] 16. Implement user data retrieval and display
  - [x] 16.1 Create user data service
    - Implement current and historical report retrieval
    - Add data formatting for frontend display
    - Create user profile management
    - _Requirements: 8.2_

  - [ ]* 16.2 Write property test for user data retrieval
    - **Property 16: User Data Retrieval Completeness**
    - **Validates: Requirements 8.2**

- [ ] 17. Configure deployment and infrastructure
  - [x] 17.1 Set up local development environment
    - Configure "pdx" credentials for local development
    - Set up AgentCore dev server configuration
    - Create local testing scripts and documentation
    - _Requirements: 12.1_

  - [x] 17.2 Configure production deployment
    - Set up IAM roles for all AWS service access
    - Configure AgentCore Runtime deployment
    - Set up Docker containerization for deployment
    - Create production environment configuration
    - ✅ Created comprehensive production deployment infrastructure:
      - IAM roles CloudFormation template with proper permissions for Bedrock, Aurora, S3, Cognito, and Textract
      - Docker containers for both patient agent and admin API with proper health checks
      - ECS task definition with Fargate configuration and proper resource allocation
      - Nginx reverse proxy with SSL termination, rate limiting, and security headers
      - Docker Compose production configuration with proper networking and dependencies
      - Comprehensive deployment script with ECR integration, CloudWatch setup, and environment configuration
      - Detailed deployment documentation with step-by-step instructions
      - Complete deployment validation test suite with 8 comprehensive tests
    - ✅ All deployment configurations validated and tested successfully
    - _Requirements: 12.2, 12.3, 11.5_

  - [ ]* 17.3 Write property test for service integration
    - **Property 19: Service Integration Correctness**
    - **Validates: Requirements 11.2, 11.3, 11.5**

  - [ ]* 17.4 Write property test for deployment configuration
    - **Property 20: Deployment Configuration Consistency**
    - **Validates: Requirements 12.2, 12.4**

- [ ] 18. Create comprehensive testing and documentation
  - [ ] 18.1 Create test scripts and test data
    - Implement comprehensive test suite with Hypothesis for property-based testing
    - Create synthetic test data for all system components
    - Add performance and load testing scripts
    - _Requirements: 12.5_

  - [ ] 18.2 Create system documentation
    - Write API documentation and user guides
    - Create deployment and maintenance documentation
    - Add troubleshooting guides and best practices
    - _Requirements: 12.5_

- [ ] 19. Final integration and end-to-end testing
  - [ ] 19.1 Perform complete system integration
    - Wire all components together for end-to-end functionality
    - Test complete patient workflow from upload to solutions
    - Test complete admin workflow for system management
    - Verify all AgentCore integrations work correctly
    - _Requirements: All requirements_

  - [ ]* 19.2 Run comprehensive property-based test suite
    - Execute all 20 correctness properties with 100+ iterations each
    - Verify system behavior across all input variations
    - Test error handling and edge cases
    - _Requirements: All requirements_

- [ ] 20. Final checkpoint - Complete system verification
  - Ensure all tests pass, ask the user if questions arise.
  - Verify system meets all requirements and design specifications
  - Confirm deployment readiness for both local and production environments

- [ ] 21. Implement ECS Fargate frontend deployment infrastructure
  - [ ] 21.1 Create Dockerfiles for Next.js frontend applications
    - Create optimized Dockerfile for patient frontend (port 3000)
    - Create optimized Dockerfile for admin dashboard (port 3001)
    - Configure proper Node.js production builds and health checks
    - _Requirements: 13.1, 13.2_

  - [ ]* 21.2 Write property test for frontend service deployment
    - **Property 21: Frontend Service Deployment**
    - **Validates: Requirements 13.1, 13.2**

  - [ ] 21.3 Configure Application Load Balancer and target groups
    - Create ALB with proper listener rules for routing
    - Set up target groups for frontend and backend services
    - Configure health checks for all target groups
    - Implement SSL termination and security headers
    - _Requirements: 13.4_

  - [ ]* 21.4 Write property test for load balancer traffic routing
    - **Property 23: Load Balancer Traffic Routing**
    - **Validates: Requirements 13.4**

  - [ ] 21.5 Create ECS task definitions for frontend services
    - Define task definitions with proper resource allocation
    - Configure environment variables for backend API endpoints
    - Set up CloudWatch logging configuration
    - Configure health check commands and timeouts
    - _Requirements: 13.3, 13.8, 13.9, 13.11_

  - [ ]* 21.6 Write property test for frontend environment configuration
    - **Property 22: Frontend Environment Configuration**
    - **Validates: Requirements 13.3**

- [ ] 22. Configure ECS services and auto-scaling
  - [ ] 22.1 Create ECS services for frontend applications
    - Deploy patient frontend service with desired task count
    - Deploy admin dashboard service with desired task count
    - Configure service discovery and load balancer integration
    - Set up proper networking and security group rules
    - _Requirements: 13.1, 13.2, 13.5_

  - [ ]* 22.2 Write property test for inter-service network communication
    - **Property 24: Inter-Service Network Communication**
    - **Validates: Requirements 13.5**

  - [ ] 22.3 Implement auto-scaling policies for all services
    - Configure CPU-based auto-scaling for frontend services (70% threshold)
    - Configure memory-based auto-scaling for frontend services (80% threshold)
    - Set up scaling policies with proper cooldown periods
    - Configure CloudWatch alarms for scaling triggers
    - _Requirements: 13.10_

  - [ ]* 22.4 Write property test for auto-scaling policy configuration
    - **Property 28: Auto-Scaling Policy Configuration**
    - **Validates: Requirements 13.10**

- [ ] 23. Set up container registry and image management
  - [ ] 23.1 Configure Amazon ECR repositories
    - Create ECR repositories for patient frontend and admin dashboard
    - Set up repository policies and lifecycle rules
    - Configure image scanning and vulnerability assessment
    - _Requirements: 13.8_

  - [ ]* 23.2 Write property test for ECR image storage consistency
    - **Property 26: ECR Image Storage Consistency**
    - **Validates: Requirements 13.8**

  - [ ] 23.3 Create CI/CD pipeline for frontend deployments
    - Set up automated Docker image builds
    - Configure ECR push and ECS service updates
    - Implement blue-green deployment strategy
    - Add deployment validation and rollback mechanisms
    - _Requirements: 13.8_

- [ ] 24. Implement monitoring and logging for ECS deployment
  - [ ] 24.1 Configure CloudWatch logging for all services
    - Set up log groups for frontend and backend services
    - Configure log retention policies and log streaming
    - Implement structured logging with proper log levels
    - _Requirements: 13.11_

  - [ ]* 24.2 Write property test for CloudWatch logging and monitoring
    - **Property 29: CloudWatch Logging and Monitoring**
    - **Validates: Requirements 13.11**

  - [ ] 24.3 Set up CloudWatch dashboards and alarms
    - Create comprehensive ECS cluster dashboard
    - Configure alarms for service health and performance
    - Set up notification channels for critical alerts
    - Implement cost monitoring and optimization alerts
    - _Requirements: 13.11_

  - [ ]* 24.4 Write property test for ECS service health monitoring
    - **Property 27: ECS Service Health Monitoring**
    - **Validates: Requirements 13.9**

- [ ] 25. Validate AgentCore functionality preservation
  - [ ] 25.1 Create comprehensive API compatibility tests
    - Test all existing AgentCore endpoints for identical behavior
    - Validate response formats and data structures unchanged
    - Verify conversation memory and session management works
    - Test file upload and processing workflows
    - _Requirements: 13.6, 13.7_

  - [ ]* 25.2 Write property test for AgentCore functionality preservation
    - **Property 25: AgentCore Functionality Preservation**
    - **Validates: Requirements 13.6, 13.7**

  - [ ] 25.3 Perform end-to-end integration testing
    - Test complete patient workflow through load balancer
    - Test complete admin workflow through load balancer
    - Verify all frontend-backend integrations work correctly
    - Test auto-scaling behavior under load
    - _Requirements: 13.1, 13.2, 13.4, 13.10_

- [ ] 26. Create deployment automation and documentation
  - [ ] 26.1 Create deployment scripts and CloudFormation templates
    - Develop infrastructure-as-code templates for all resources
    - Create deployment automation scripts with validation
    - Implement environment-specific configuration management
    - Add deployment rollback and disaster recovery procedures
    - _Requirements: 13.1, 13.2, 13.4, 13.5_

  - [ ] 26.2 Create comprehensive deployment documentation
    - Document ECS Fargate deployment architecture and procedures
    - Create troubleshooting guides for common deployment issues
    - Document monitoring and alerting setup
    - Create operational runbooks for maintenance tasks
    - _Requirements: All Requirement 13 criteria_

- [ ] 27. Final ECS Fargate deployment validation
  - [ ] 27.1 Perform complete system validation
    - Validate all ECS services are running and healthy
    - Test load balancer routing and auto-scaling behavior
    - Verify CloudWatch logging and monitoring functionality
    - Confirm AgentCore functionality remains unchanged
    - _Requirements: All Requirement 13 criteria_

  - [ ]* 27.2 Run comprehensive ECS deployment property tests
    - Execute all 9 new correctness properties (Properties 21-29) with 100+ iterations each
    - Verify deployment behavior across all configuration variations
    - Test error handling and recovery scenarios
    - _Requirements: All Requirement 13 criteria_

- [x] 28. Resolve AgentCore Observability Dashboard Visibility Issue
  - [x] 28.1 Investigate AgentCore observability configuration
    - Verify observability is enabled in .bedrock_agentcore.yaml configuration
    - Confirm AgentCore SDK is properly integrated and generating traces
    - Validate that bedrock_agentcore.app logs show successful invocations
    - _Status: ✅ Observability enabled, AgentCore SDK working, logs show invocations_

  - [x] 28.2 Generate observable traces for dashboard testing
    - Run test_observability_traces.py to create multiple trace scenarios
    - Generate traces with different session IDs and request patterns
    - Verify traces are created with proper AgentCore metadata
    - _Status: ✅ Generated 3 successful traces with session IDs for dashboard lookup_

  - [x] 28.3 Verify AgentCore runtime environment and trace generation
    - Confirm agent is running with proper AgentCore runtime ARN
    - Validate OpenTelemetry integration and trace sampling configuration
    - Check CloudWatch logs for bedrock_agentcore.app invocation messages
    - _Status: ✅ Runtime ARN confirmed: arn:aws:bedrock-agentcore:us-west-2:632930644527:runtime/smart_allergen_cartoonizer-4MuC488BBc_

  - [x] 28.4 Provide observability dashboard guidance
    - Document correct dashboard location and filtering criteria
    - Explain AgentCore SDK vs AgentCore Runtime Service architecture differences
    - Provide session IDs and timeframes for trace lookup
    - _Status: ✅ Dashboard guidance provided with specific lookup criteria_

- [ ] 29. Final checkpoint - ECS Fargate deployment complete
  - Ensure all tests pass, ask the user if questions arise.
  - Verify complete system runs on ECS Fargate with frontend and backend
  - Confirm all AgentCore functionality preserved and unchanged
  - Validate auto-scaling, monitoring, and operational readiness

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP development
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation and provide opportunities for user feedback
- Property tests validate universal correctness properties with minimum 100 iterations
- Unit tests validate specific examples and edge cases
- The implementation follows AgentCore best practices with proper SDK integration
- All AWS services use IAM roles for secure access
- The system supports both local development and production deployment configurations
- **NEW**: Tasks 21-28 implement ECS Fargate deployment for frontend applications while preserving all existing AgentCore backend functionality unchanged
- **NEW**: The deployment includes Application Load Balancer, auto-scaling, CloudWatch monitoring, and ECR image management
- **NEW**: All existing AgentCore services (Patient Agent, Admin API, Memory) remain completely unchanged during ECS deployment