# Design Document: Bedrock Content Summarizer

## Overview

The Bedrock Content Summarizer is a Python-based web application that leverages Amazon Bedrock's Claude 3 Sonnet model to generate concise summaries of lengthy content. The application uses Streamlit for the user interface and Boto3 for AWS service integration, providing a serverless, scalable solution for content summarization without infrastructure management.

The system accepts text input up to 50KB, processes it through Claude with optimized prompts, and returns 3-5 bullet points capturing the key insights. The design emphasizes simplicity, reliability, and extensibility while maintaining production-ready error handling and logging.

## Architecture

### High-Level Architecture

```
┌─────────────┐
│    User     │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│   Streamlit Web Interface       │
│  - Text input area              │
│  - Submit button                │
│  - Summary display              │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│  BedrockSummarizer Class        │
│  - Prompt construction          │
│  - Request formatting           │
│  - Response parsing             │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│      Boto3 Client               │
│  - AWS authentication           │
│  - API request handling         │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│    Amazon Bedrock Service       │
│  - Model: Claude 3 Sonnet       │
│  - Inference execution          │
└──────────┬──────────────────────┘
           │
           ▼
┌─────────────────────────────────┐
│    Response Flow (reverse)      │
│  Summary → Parser → UI Display  │
└─────────────────────────────────┘
```

### Component Interaction Flow

1. **User Input**: User pastes content into Streamlit text area and clicks "Generate Summary"
2. **Validation**: Frontend validates input is non-empty and within size limits
3. **Processing**: BedrockSummarizer constructs optimized prompt with user content
4. **API Call**: Boto3 client sends authenticated request to Bedrock with model parameters
5. **Inference**: Claude 3 Sonnet processes the prompt and generates summary
6. **Response**: System parses JSON response and extracts summary text
7. **Display**: Streamlit renders formatted summary with bullet points

### Technology Stack

- **Frontend**: Streamlit 1.28+ (Python web framework)
- **Backend Logic**: Python 3.9+
- **AWS Integration**: Boto3 1.28+
- **AI Model**: Amazon Bedrock - Claude 3 Sonnet (anthropic.claude-3-sonnet-20240229-v1:0)
- **Configuration**: Environment variables for AWS credentials
- **Logging**: Python logging module

## Components and Interfaces

### 1. BedrockSummarizer Class

**Purpose**: Core business logic for content summarization

**Responsibilities**:
- Initialize Bedrock client with proper configuration
- Construct optimized prompts for Claude model
- Invoke Bedrock API with appropriate parameters
- Parse and validate responses
- Handle errors and edge cases

**Interface**:
```python
class BedrockSummarizer:
    def __init__(
        self,
        region_name: str = 'us-east-1',
        model_id: str = 'anthropic.claude-3-sonnet-20240229-v1:0',
        temperature: float = 0.3
    )
    
    def summarize(
        self,
        content: str,
        max_points: int = 5
    ) -> Dict[str, Any]
    
    def _build_prompt(
        self,
        content: str,
        max_points: int
    ) -> str
    
    def _validate_content(
        self,
        content: str
    ) -> bool
```

**Configuration Parameters**:
- `region_name`: AWS region for Bedrock service (default: us-east-1)
- `model_id`: Bedrock model identifier
- `temperature`: Controls output randomness (0.3 for factual consistency)
- `max_tokens`: Maximum response length (1024)
- `max_content_size`: Maximum input size in bytes (51200 = 50KB)

### 2. Streamlit UI Module

**Purpose**: User interface for content input and summary display

**Components**:
- **Title Section**: Application branding and description
- **Input Area**: Multi-line text area for content (200px height)
- **Submit Button**: Triggers summarization process
- **Loading Indicator**: Spinner during API processing
- **Output Section**: Formatted display of summary results
- **Error Display**: User-friendly error messages

**User Interaction Flow**:
```
User opens app → Sees input area → Pastes content → 
Clicks "Generate Summary" → Sees loading spinner → 
Views formatted summary OR error message
```

### 3. Prompt Engineering Module

**Purpose**: Construct optimized prompts for consistent, high-quality summaries

**Prompt Template**:
```
You are a professional content summarizer specializing in extracting 
key insights from various content types. Your task is to read the 
provided content and create a concise summary.

INSTRUCTIONS:
1. Read the entire content carefully
2. Identify the main topic and key arguments
3. Extract the most important information
4. Write exactly {max_points} bullet points
5. Keep each point clear and concise
6. Preserve technical accuracy and important details
7. Use professional language suitable for general audiences

Content to summarize:
{content}

Summary (provide exactly {max_points} bullet points):
```

**Prompt Optimization Strategies**:
- Clear role definition for the model
- Explicit output format specification
- Step-by-step instructions for consistency
- Emphasis on accuracy and factual preservation
- Constraint on number of bullet points

### 4. Error Handling Module

**Purpose**: Graceful error management and user feedback

**Error Categories**:
- **Validation Errors**: Empty input, size limits exceeded
- **Authentication Errors**: Invalid AWS credentials, permission issues
- **API Errors**: Bedrock service unavailable, rate limits
- **Network Errors**: Timeouts, connection failures
- **Parsing Errors**: Malformed responses, unexpected formats

**Error Handling Strategy**:
```python
try:
    # Validate input
    if not self._validate_content(content):
        return {'status': 'error', 'message': 'Invalid content'}
    
    # Make API call
    response = self.client.invoke_model(...)
    
except ClientError as e:
    # AWS-specific errors
    error_code = e.response['Error']['Code']
    if error_code == 'AccessDeniedException':
        return {'status': 'error', 'message': 'Authentication failed'}
    elif error_code == 'ThrottlingException':
        return {'status': 'error', 'message': 'Rate limit exceeded'}
    
except Exception as e:
    # Generic error handling
    logger.error(f"Unexpected error: {str(e)}")
    return {'status': 'error', 'message': 'Processing failed'}
```

### 5. Logging Module

**Purpose**: Application monitoring and debugging support

**Log Levels**:
- **INFO**: Successful operations, configuration details
- **WARNING**: Recoverable issues, validation failures
- **ERROR**: Failed operations, exceptions

**Logged Events**:
- Application initialization with configuration
- Successful summarization with token count and latency
- API errors with error codes and messages
- Validation failures with input characteristics
- Performance metrics (processing time, token usage)

## Data Models

### Input Model

```python
@dataclass
class SummarizationRequest:
    content: str
    max_points: int = 5
    
    def validate(self) -> Tuple[bool, Optional[str]]:
        """Validate request parameters"""
        if not content or content.strip() == '':
            return False, "Content cannot be empty"
        
        if len(content.encode('utf-8')) > 51200:  # 50KB
            return False, "Content exceeds 50KB limit"
        
        if max_points < 1 or max_points > 10:
            return False, "max_points must be between 1 and 10"
        
        return True, None
```

### Response Model

```python
@dataclass
class SummarizationResponse:
    status: str  # 'success' or 'error'
    summary: Optional[str] = None
    tokens_used: Optional[int] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            'status': self.status,
            'summary': self.summary,
            'tokens_used': self.tokens_used,
            'processing_time': self.processing_time,
            'error_message': self.error_message
        }
```

### Bedrock API Request Format

```python
{
    "anthropic_version": "bedrock-2023-06-01",
    "max_tokens": 1024,
    "temperature": 0.3,
    "messages": [
        {
            "role": "user",
            "content": "<constructed_prompt>"
        }
    ]
}
```

### Bedrock API Response Format

```python
{
    "content": [
        {
            "type": "text",
            "text": "<generated_summary>"
        }
    ],
    "usage": {
        "input_tokens": 150,
        "output_tokens": 200
    },
    "stop_reason": "end_turn"
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Input size validation

*For any* text content, if the content size is less than or equal to 50KB, the Content Summarizer should accept it for processing, and if the content size exceeds 50KB, the system should reject it with a size limit error message.

**Validates: Requirements 1.1, 5.3**

### Property 2: Whitespace-only input rejection

*For any* string composed entirely of whitespace characters (spaces, tabs, newlines, or combinations), the Content Summarizer should reject the input and return a validation error.

**Validates: Requirements 1.4**

### Property 3: Summary format consistency

*For any* valid content input that is successfully processed, the generated summary should contain between 3 and 5 bullet points.

**Validates: Requirements 1.2**

### Property 4: Error handling completeness

*For any* error condition (API errors, network failures, malformed responses, authentication failures), the Content Summarizer should return a response with status 'error' and a user-friendly error message without crashing.

**Validates: Requirements 2.4, 5.1, 5.2, 5.4**

### Property 5: User content embedding in prompts

*For any* user-provided content string, the constructed prompt should contain the complete user content as a substring.

**Validates: Requirements 4.3**

### Property 6: Response parsing correctness

*For any* valid Bedrock API response following the expected JSON structure, the Content Summarizer should successfully extract the summary text from the response.

**Validates: Requirements 4.5**

### Property 7: Output formatting preservation

*For any* successfully generated summary, the displayed output should contain bullet point markers (such as "•", "-", or "*") indicating proper formatting.

**Validates: Requirements 3.5**

### Property 8: Logging completeness for successful operations

*For any* successful summarization request, the system should create log entries containing both the token count and processing time metrics.

**Validates: Requirements 6.2**

### Property 9: Logging completeness for errors

*For any* error that occurs during processing, the system should create a log entry at ERROR level containing the error type and message.

**Validates: Requirements 6.3**

### Property 10: Sensitive data exclusion from logs

*For any* log entry created by the system, the log message should not contain AWS credentials (access keys or secret keys).

**Validates: Requirements 6.4**

## Error Handling

### Error Categories and Responses

**1. Input Validation Errors**
- Empty or whitespace-only content
- Content exceeding 50KB size limit
- Invalid max_points parameter (outside 1-10 range)

Response format:
```python
{
    'status': 'error',
    'error_message': 'Descriptive validation error',
    'summary': None,
    'tokens_used': None
}
```

**2. AWS Authentication Errors**
- Missing credentials
- Invalid credentials
- Insufficient permissions

Response format:
```python
{
    'status': 'error',
    'error_message': 'Authentication failed. Please check AWS credentials.',
    'summary': None,
    'tokens_used': None
}
```

**3. Bedrock API Errors**
- Service unavailable (503)
- Rate limiting (ThrottlingException)
- Model not found
- Invalid request format

Response format:
```python
{
    'status': 'error',
    'error_message': 'Bedrock service error: <specific_error>',
    'summary': None,
    'tokens_used': None
}
```

**4. Network Errors**
- Connection timeout
- DNS resolution failure
- Network unreachable

Retry strategy:
- Maximum 3 retry attempts
- Exponential backoff: 1s, 2s, 4s
- Log each retry attempt

Response format after retries exhausted:
```python
{
    'status': 'error',
    'error_message': 'Network error: Unable to reach Bedrock service',
    'summary': None,
    'tokens_used': None
}
```

**5. Response Parsing Errors**
- Malformed JSON response
- Missing expected fields
- Unexpected response structure

Response format:
```python
{
    'status': 'error',
    'error_message': 'Failed to parse response from Bedrock',
    'summary': None,
    'tokens_used': None
}
```

### Error Handling Implementation Strategy

```python
def summarize(self, content: str, max_points: int = 5) -> Dict:
    """Summarize content with comprehensive error handling"""
    
    # Layer 1: Input validation
    try:
        is_valid, error_msg = self._validate_input(content, max_points)
        if not is_valid:
            logger.warning(f"Validation failed: {error_msg}")
            return self._error_response(error_msg)
    except Exception as e:
        logger.error(f"Validation error: {str(e)}")
        return self._error_response("Input validation failed")
    
    # Layer 2: API invocation with retries
    for attempt in range(3):
        try:
            response = self._invoke_bedrock(content, max_points)
            return self._parse_response(response)
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == 'AccessDeniedException':
                logger.error("Authentication failed")
                return self._error_response("Authentication failed")
            
            elif error_code == 'ThrottlingException':
                if attempt < 2:
                    wait_time = 2 ** attempt
                    logger.warning(f"Rate limited, retrying in {wait_time}s")
                    time.sleep(wait_time)
                    continue
                else:
                    return self._error_response("Rate limit exceeded")
            
            else:
                logger.error(f"Bedrock API error: {error_code}")
                return self._error_response(f"API error: {error_code}")
        
        except (ConnectionError, Timeout) as e:
            if attempt < 2:
                wait_time = 2 ** attempt
                logger.warning(f"Network error, retrying in {wait_time}s")
                time.sleep(wait_time)
                continue
            else:
                logger.error("Network error after retries")
                return self._error_response("Network error")
        
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return self._error_response("Processing failed")
    
    return self._error_response("Maximum retries exceeded")

def _error_response(self, message: str) -> Dict:
    """Construct standardized error response"""
    return {
        'status': 'error',
        'error_message': message,
        'summary': None,
        'tokens_used': None,
        'processing_time': None
    }
```

### User-Facing Error Messages

All error messages should be:
- Clear and actionable
- Free of technical jargon when possible
- Helpful for troubleshooting
- Never expose sensitive information (credentials, internal paths)

Examples:
- ❌ "boto3.exceptions.NoCredentialsError: Unable to locate credentials"
- ✅ "Authentication failed. Please check your AWS credentials."

- ❌ "JSONDecodeError: Expecting value: line 1 column 1 (char 0)"
- ✅ "Failed to process response. Please try again."

## Testing Strategy

### Dual Testing Approach

The Bedrock Content Summarizer will employ both unit testing and property-based testing to ensure comprehensive coverage. Unit tests verify specific examples and integration points, while property tests verify universal properties across all inputs. Together, they provide confidence in both concrete behavior and general correctness.

### Unit Testing

**Framework**: pytest 7.4+

**Test Categories**:

1. **Configuration Tests**
   - Verify default parameters (model_id, temperature, region)
   - Test custom configuration initialization
   - Validate parameter bounds

2. **Integration Tests**
   - Test successful end-to-end summarization with real Bedrock API
   - Verify response parsing with actual API responses
   - Test authentication with valid credentials

3. **Error Handling Tests**
   - Simulate specific API errors (AccessDenied, Throttling)
   - Test network timeout scenarios
   - Verify error message formatting

4. **UI Component Tests**
   - Verify Streamlit components render correctly
   - Test button click handlers
   - Validate output display formatting

**Example Unit Tests**:
```python
def test_default_configuration():
    """Verify summarizer initializes with correct defaults"""
    summarizer = BedrockSummarizer()
    assert summarizer.model_id == 'anthropic.claude-3-sonnet-20240229-v1:0'
    assert summarizer.temperature == 0.3
    assert summarizer.region_name == 'us-east-1'

def test_authentication_error_handling():
    """Verify graceful handling of authentication failures"""
    summarizer = BedrockSummarizer()
    # Simulate invalid credentials
    result = summarizer.summarize("test content")
    assert result['status'] == 'error'
    assert 'authentication' in result['error_message'].lower()
```

### Property-Based Testing

**Framework**: Hypothesis 6.92+

**Configuration**: Each property test should run a minimum of 100 iterations to ensure thorough coverage of the input space.

**Property Test Requirements**:
- Each property-based test MUST be tagged with a comment referencing the correctness property from this design document
- Tag format: `# Feature: bedrock-content-summarizer, Property {number}: {property_text}`
- Each correctness property MUST be implemented by a SINGLE property-based test

**Test Strategies**:

1. **Input Generation Strategies**
   - Generate random text content of varying sizes (1 byte to 100KB)
   - Generate whitespace-only strings with different whitespace characters
   - Generate valid content with different characteristics (short, long, technical, narrative)
   - Generate malformed JSON responses for parsing tests

2. **Property Test Examples**:

```python
from hypothesis import given, strategies as st

@given(st.text(min_size=1, max_size=51200))
def test_property_1_input_size_validation(content):
    """
    Feature: bedrock-content-summarizer, Property 1: Input size validation
    Validates: Requirements 1.1, 5.3
    """
    summarizer = BedrockSummarizer()
    content_bytes = content.encode('utf-8')
    
    if len(content_bytes) <= 51200:  # 50KB
        # Should accept
        result = summarizer._validate_input(content, 5)
        assert result[0] == True
    else:
        # Should reject
        result = summarizer._validate_input(content, 5)
        assert result[0] == False
        assert 'size' in result[1].lower()

@given(st.text().filter(lambda s: s.strip() == ''))
def test_property_2_whitespace_rejection(whitespace_content):
    """
    Feature: bedrock-content-summarizer, Property 2: Whitespace-only input rejection
    Validates: Requirements 1.4
    """
    summarizer = BedrockSummarizer()
    result = summarizer._validate_input(whitespace_content, 5)
    assert result[0] == False
    assert 'empty' in result[1].lower() or 'whitespace' in result[1].lower()

@given(st.text(min_size=10, max_size=1000))
def test_property_5_content_embedding(user_content):
    """
    Feature: bedrock-content-summarizer, Property 5: User content embedding in prompts
    Validates: Requirements 4.3
    """
    summarizer = BedrockSummarizer()
    prompt = summarizer._build_prompt(user_content, 5)
    assert user_content in prompt
```

3. **Smart Generators**
   - Constrain input space intelligently to focus on relevant test cases
   - Use Hypothesis strategies to generate realistic content
   - Filter out invalid inputs that don't test meaningful behavior

4. **Edge Cases Covered by Generators**
   - Empty strings and whitespace-only content (Property 2)
   - Content at exactly 50KB boundary (Property 1)
   - Unicode and special characters in content
   - Very short content (1-10 characters)
   - Content with various bullet point formats

### Test Execution Strategy

1. **Development Phase**
   - Run unit tests on every code change
   - Run property tests before committing
   - Aim for 80%+ code coverage

2. **CI/CD Pipeline**
   - Run full test suite on pull requests
   - Run property tests with 100+ iterations
   - Fail build on any test failure

3. **Performance Testing**
   - Measure latency for various content sizes
   - Monitor token usage and costs
   - Test concurrent request handling

### Test Organization

```
tests/
├── unit/
│   ├── test_summarizer.py
│   ├── test_prompt_builder.py
│   ├── test_error_handling.py
│   └── test_validation.py
├── property/
│   ├── test_properties_input.py
│   ├── test_properties_output.py
│   ├── test_properties_error.py
│   └── test_properties_logging.py
├── integration/
│   ├── test_bedrock_integration.py
│   └── test_end_to_end.py
└── conftest.py  # Shared fixtures
```

### Mocking Strategy

- **Avoid mocking for property tests**: Property tests should test real logic without mocks when possible
- **Mock external services in unit tests**: Mock Bedrock API calls to avoid costs and ensure deterministic tests
- **Use real API for integration tests**: Run a subset of tests against actual Bedrock service to verify integration

### Test Data

**Sample Inputs**:
- News article (500 words)
- Technical documentation (1000 words)
- Blog post (750 words)
- Research abstract (300 words)
- Short note (50 words)

**Expected Behaviors**:
- All should produce 3-5 bullet points
- All should complete without errors
- All should preserve key information

## Implementation Notes

### AWS Credentials Configuration

The application requires AWS credentials with Bedrock access. Credentials can be provided via:

1. **Environment Variables** (Recommended for development):
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

2. **AWS Credentials File** (~/.aws/credentials):
```ini
[default]
aws_access_key_id = your_access_key
aws_secret_access_key = your_secret_key
region = us-east-1
```

3. **IAM Role** (Recommended for production):
- Attach IAM role to EC2 instance or Lambda function
- Grant `bedrock:InvokeModel` permission

### Required IAM Permissions

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel"
            ],
            "Resource": [
                "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"
            ]
        }
    ]
}
```

### Dependencies

```
boto3>=1.28.0
streamlit>=1.28.0
python-dotenv>=1.0.0
hypothesis>=6.92.0  # For property-based testing
pytest>=7.4.0       # For unit testing
```

### Performance Considerations

1. **Latency**: Expected 2-5 seconds per request depending on content size
2. **Token Usage**: Approximately 150-300 input tokens + 100-250 output tokens per request
3. **Cost**: ~$0.003 per request with Claude 3 Sonnet pricing
4. **Rate Limits**: Bedrock default limits apply (varies by account)

### Future Enhancements

1. **Batch Processing**: Process multiple documents via Bedrock batch API
2. **Caching**: Cache summaries for repeated content using Redis
3. **Multi-Model Support**: Allow users to select different Claude models
4. **Custom Styles**: Support different summary styles (executive, technical, brief)
5. **Multi-Language**: Add support for non-English content
6. **RAG Integration**: Add knowledge base for context-aware summaries
7. **Export Options**: Allow downloading summaries as PDF or Markdown
