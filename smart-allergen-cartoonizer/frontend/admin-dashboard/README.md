# Smart Allergen Cartoonizer - Admin Dashboard

A comprehensive administrator dashboard for managing the Smart Allergen Cartoonizer system, built with Next.js 14, TypeScript, and Tailwind CSS.

## Features

### 🏠 Dashboard Overview
- Real-time system health monitoring
- User statistics and metrics
- System performance charts
- Activity trends visualization

### 👥 User Management
- View and manage user accounts
- Filter users by type (patients/administrators)
- Search users by email
- View detailed user profiles and activity

### 📄 Document Management
- Upload and manage RAG knowledge base documents
- Support for PDF, TXT, MD, and DOCX files
- Document categorization and tagging
- Version control and document history

### 📊 System Monitoring
- Real-time system metrics (CPU, Memory, Disk usage)
- Performance charts and trends
- System health status
- Maintenance operations

### 📋 Audit Logs
- Comprehensive audit trail
- Filter by event type and severity
- Security event monitoring
- Detailed event information

### 💬 Interaction History
- User interaction tracking
- Filter by user, type, and date range
- Detailed interaction analysis
- Performance metrics

## Technology Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Authentication**: AWS Amplify + Cognito
- **API Client**: Axios
- **Icons**: Heroicons

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Admin API server running on port 8000

### Installation

1. Navigate to the admin dashboard directory:
   ```bash
   cd smart-allergen-cartoonizer/frontend/admin-dashboard
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   # Create .env.local file
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_COGNITO_USER_POOL_ID=your-pool-id
   NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID=your-client-id
   NEXT_PUBLIC_AWS_REGION=us-east-1
   NEXT_PUBLIC_MOCK_MODE=true
   ```

4. Start the development server:
   ```bash
   npm run dev
   ```

5. Open [http://localhost:3001](http://localhost:3001) in your browser

## Mock Mode

The application supports mock mode for development and testing:

- Set `NEXT_PUBLIC_MOCK_MODE=true` in your environment
- Use credentials: `admin@example.com` / `admin123`
- Mock data is provided for all dashboard features

## Authentication

### Production Mode
- Uses AWS Cognito for authentication
- Requires administrator role for access
- JWT token validation

### Mock Mode
- Bypasses Cognito authentication
- Provides mock admin user
- Suitable for development and testing

## API Integration

The dashboard integrates with the Admin API backend:

- **Base URL**: `http://localhost:8000`
- **Authentication**: Bearer token (JWT)
- **Endpoints**: User management, document management, system monitoring, audit logs

## Components Structure

```
components/
├── auth/
│   ├── AuthProvider.tsx     # Authentication context
│   └── SignInForm.tsx       # Login form
├── dashboard/
│   ├── AdminDashboard.tsx   # Main dashboard container
│   ├── Sidebar.tsx          # Navigation sidebar
│   ├── DashboardOverview.tsx # Overview page
│   ├── UserManagement.tsx   # User management
│   ├── DocumentManagement.tsx # Document management
│   ├── SystemMonitoring.tsx # System monitoring
│   ├── AuditLogs.tsx        # Audit logs
│   └── InteractionHistory.tsx # Interaction history
└── ui/
    └── LoadingSpinner.tsx   # Loading component
```

## Features in Detail

### Dashboard Overview
- System health status with service monitoring
- User statistics (total, active, patient, admin users)
- Processing metrics (reports, cartoons, solutions)
- Performance charts (weekly activity, system usage)
- Real-time system information

### User Management
- Paginated user list with search and filtering
- User type filtering (patients/administrators)
- User status indicators (active/inactive)
- Detailed user profiles with activity history
- User statistics dashboard

### Document Management
- Upload documents to RAG knowledge base
- Support for multiple file formats
- Document categorization and tagging
- Processing status tracking
- Document statistics and metrics

### System Monitoring
- Real-time system metrics display
- Resource usage charts (CPU, Memory, Disk)
- Performance trend analysis
- System maintenance operations
- Health status monitoring

### Audit Logs
- Comprehensive audit event tracking
- Event filtering by type and severity
- Security event monitoring
- Detailed event information with JSON data
- Audit statistics and reporting

### Interaction History
- User interaction tracking and analysis
- Filtering by user, type, and date range
- Detailed interaction data with request/response
- Performance metrics and duration tracking
- Error analysis and debugging information

## Styling

The application uses Tailwind CSS with a custom design system:

- **Primary Colors**: Blue palette for main UI elements
- **Admin Colors**: Slate palette for admin-specific styling
- **Component Classes**: Predefined classes for buttons, cards, tables
- **Responsive Design**: Mobile-first approach with responsive breakpoints

## Development

### Adding New Features

1. Create new components in the appropriate directory
2. Add navigation items to `Sidebar.tsx`
3. Update the main dashboard router in `AdminDashboard.tsx`
4. Add API endpoints to `lib/api.ts`

### Testing

The application includes comprehensive error handling and loading states:

- Loading spinners for async operations
- Error boundaries with retry functionality
- Form validation and user feedback
- Mock data for development testing

## Deployment

### Build for Production

```bash
npm run build
npm start
```

### Environment Configuration

Ensure all environment variables are properly configured for production:

- Set `NEXT_PUBLIC_MOCK_MODE=false`
- Configure proper Cognito credentials
- Set correct API URL for production backend

## Security

- Administrator role validation
- JWT token authentication
- CORS configuration for API access
- Input validation and sanitization
- Audit logging for all admin actions

## Performance

- Optimized bundle size with Next.js
- Lazy loading for dashboard components
- Efficient data fetching with pagination
- Responsive design for all screen sizes
- Chart optimization with Recharts