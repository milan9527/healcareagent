# Test Directory

This directory contains all test scripts, test data, and testing utilities for the Smart Allergen Cartoonizer system.

## Structure

```
test/
├── unit/                   # Unit tests for individual components
├── integration/            # Integration tests for system components
├── property/              # Property-based tests using Hypothesis
├── data/                  # Test data and fixtures
│   ├── sample_reports/    # Sample allergen test reports
│   ├── sample_images/     # Sample images for OCR testing
│   └── rag_documents/     # Sample medical documents for RAG
├── scripts/               # Test execution scripts
└── fixtures/              # Test fixtures and utilities
```

## Running Tests

### Unit Tests
```bash
pytest test/unit/ -v
```

### Integration Tests
```bash
pytest test/integration/ -v
```

### Property-Based Tests
```bash
pytest test/property/ -v --hypothesis-show-statistics
```

### All Tests
```bash
pytest test/ -v
```

## Test Data

- **Sample Reports**: Synthetic allergen test reports in various formats
- **Sample Images**: Test images with known text content for OCR validation
- **RAG Documents**: Medical documentation for knowledge base testing

## Property-Based Testing

Property tests use Hypothesis to generate random test data and validate system properties across many input variations. Each property test runs a minimum of 100 iterations.

## Test Configuration

Tests are configured to use:
- Synthetic data only (no real patient information)
- Separate test databases and S3 buckets
- Mock AWS services for unit tests
- Real AWS services for integration tests (with test data)