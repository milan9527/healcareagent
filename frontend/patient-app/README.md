# Smart Allergen Cartoonizer - Patient Frontend

A Next.js React application for patients to upload allergen test results and receive AI-powered analysis with personalized cartoon visualizations.

## Features

- **Secure Authentication**: AWS Cognito integration with sign-up/sign-in
- **File Upload**: Drag-and-drop interface for PDF, JPG, and PNG files
- **AI Analysis**: Real-time processing of allergen test results
- **Report Viewer**: Interactive display of analysis results and severity levels
- **Cartoon Display**: Personalized cartoon visualizations for better understanding
- **Solution Presentation**: Tailored treatment recommendations and action plans
- **Responsive Design**: Mobile-friendly interface with Tailwind CSS

## Technology Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Authentication**: AWS Amplify + Cognito
- **Icons**: Heroicons
- **File Upload**: React Dropzone
- **HTTP Client**: Axios

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- AWS Cognito User Pool (for production)

### Installation

1. Navigate to the frontend directory:
```bash
cd smart-allergen-cartoonizer/frontend/patient-app
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment variables:
```bash
cp .env.local.example .env.local
```

Edit `.env.local` with your configuration:
```env
NEXT_PUBLIC_COGNITO_USER_POOL_ID=your_user_pool_id
NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID=your_client_id
NEXT_PUBLIC_COGNITO_REGION=us-west-2
NEXT_PUBLIC_AGENT_API_URL=http://localhost:8080
NEXT_PUBLIC_MOCK_MODE=true
```

### Development

Run the development server:
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Building for Production

```bash
npm run build
npm start
```

## Project Structure

```
components/
├── auth/           # Authentication components
├── cartoons/       # Cartoon display components
├── layout/         # Layout components (Navbar, etc.)
├── reports/        # Report viewing components
├── solutions/      # Solution presentation components
├── ui/            # Reusable UI components
└── upload/        # File upload components

app/
├── globals.css    # Global styles
├── layout.tsx     # Root layout
└── page.tsx       # Home page
```

## Key Components

### Authentication (`components/auth/`)
- `AuthProvider.tsx`: Context provider for authentication state
- `SignInForm.tsx`: User sign-in form
- `SignUpForm.tsx`: User registration and confirmation

### File Upload (`components/upload/`)
- `FileUpload.tsx`: Drag-and-drop file upload with validation

### Report Viewer (`components/reports/`)
- `ReportViewer.tsx`: Interactive display of analysis results

### Cartoon Display (`components/cartoons/`)
- `CartoonDisplay.tsx`: Personalized cartoon visualization

### Solutions (`components/solutions/`)
- `SolutionPresentation.tsx`: Treatment recommendations and action plans

## Mock Mode

For local development, the application runs in mock mode by default:
- Mock authentication (no real Cognito calls)
- Simulated file processing
- Sample analysis results
- Placeholder cartoon generation

## Integration with Backend

The frontend integrates with:
- **AgentCore Patient Agent**: File upload and analysis processing
- **AWS Cognito**: User authentication and management
- **S3**: Secure file storage and retrieval

## Responsive Design

The application is fully responsive with:
- Mobile-first design approach
- Collapsible navigation for mobile devices
- Touch-friendly interactions
- Optimized layouts for different screen sizes

## Security Features

- Secure file upload with type and size validation
- JWT token-based authentication
- HTTPS-only in production
- Input sanitization and validation
- CORS protection

## Accessibility

- Semantic HTML structure
- ARIA labels and roles
- Keyboard navigation support
- Screen reader compatibility
- High contrast color schemes

## Performance Optimizations

- Next.js automatic code splitting
- Image optimization with Next.js Image component
- Lazy loading of components
- Efficient state management
- Minimal bundle size

## Deployment

The application can be deployed to:
- Vercel (recommended for Next.js)
- AWS Amplify
- Netlify
- Any static hosting service

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `NEXT_PUBLIC_COGNITO_USER_POOL_ID` | AWS Cognito User Pool ID | Yes (production) |
| `NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID` | Cognito App Client ID | Yes (production) |
| `NEXT_PUBLIC_COGNITO_REGION` | AWS region | Yes (production) |
| `NEXT_PUBLIC_AGENT_API_URL` | AgentCore API endpoint | Yes |
| `NEXT_PUBLIC_MOCK_MODE` | Enable mock mode for development | No |

## Contributing

1. Follow the existing code style and patterns
2. Add TypeScript types for all new components
3. Include responsive design considerations
4. Test with both mock and real authentication
5. Ensure accessibility compliance

## License

This project is part of the Smart Allergen Cartoonizer system.