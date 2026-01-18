# Bedrock Content Summarizer

An AI-powered content summarization application that leverages Amazon Bedrock's Claude 3 Sonnet model to generate concise, accurate summaries of lengthy content.

## Features

- 📝 **Intelligent Summarization**: Generate 3-5 bullet point summaries of any text content
- 🚀 **Fast Processing**: Get results in 2-5 seconds
- 🎯 **High Accuracy**: Preserves technical accuracy and key information
- 🌐 **Web Interface**: User-friendly Streamlit UI
- 🔒 **Secure**: Uses AWS IAM for authentication
- 📊 **Comprehensive Testing**: Property-based and unit tests included

## Supported Content Types

- News articles
- Blog posts
- Technical documentation
- Research papers
- Meeting notes
- Any text content up to 50KB

## Prerequisites

- Python 3.9 or higher
- AWS Account with Bedrock access
- AWS credentials configured
- IAM permissions for `bedrock:InvokeModel`

## Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd bedrock-content-summarizer
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure AWS credentials**:

Create a `.env` file from the template:
```bash
cp .env.example .env
```

Edit `.env` and add your AWS credentials:
```env
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-east-1
```

Alternatively, configure AWS credentials using one of these methods:

**Option 1: Environment Variables**
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

**Option 2: AWS Credentials File**
```bash
# Create/edit ~/.aws/credentials
[default]
aws_access_key_id = your_access_key
aws_secret_access_key = your_secret_key
region = us-east-1
```

**Option 3: IAM Role** (for EC2/Lambda)
- Attach an IAM role with Bedrock permissions to your instance

## Required IAM Permissions

Your AWS IAM user or role needs the following permissions:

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

## Usage

### Web Interface (Streamlit)

Launch the web application:
```bash
streamlit run streamlit_app.py
```

Then open your browser to `http://localhost:8501`

### Python API

Use the summarizer programmatically:

```python
from src.bedrock_summarizer import BedrockSummarizer

# Initialize the summarizer
summarizer = BedrockSummarizer()

# Summarize content
content = """
Your lengthy content here...
"""

result = summarizer.summarize(content, max_points=5)

if result['status'] == 'success':
    print(result['summary'])
    print(f"Tokens used: {result['tokens_used']}")
    print(f"Processing time: {result['processing_time']:.2f}s")
else:
    print(f"Error: {result['error_message']}")
```

### Custom Configuration

```python
from src.bedrock_summarizer import BedrockSummarizer

# Custom configuration
summarizer = BedrockSummarizer(
    region_name='us-west-2',
    model_id='anthropic.claude-3-sonnet-20240229-v1:0',
    temperature=0.5,
    max_tokens=2048
)

result = summarizer.summarize(content, max_points=3)
```

## Testing

### Run All Tests

```bash
pytest tests/
```

### Run Property-Based Tests

```bash
pytest tests/property/
```

### Run Unit Tests

```bash
pytest tests/unit/
```

### Run with Coverage

```bash
pytest --cov=src tests/
```

## Project Structure

```
bedrock-content-summarizer/
├── src/
│   ├── __init__.py
│   └── bedrock_summarizer.py      # Core summarization logic
├── config/
│   ├── __init__.py
│   └── logging_config.py          # Logging configuration
├── tests/
│   ├── property/                  # Property-based tests
│   │   ├── test_properties_input.py
│   │   ├── test_properties_output.py
│   │   ├── test_properties_error.py
│   │   └── test_properties_logging.py
│   └── unit/                      # Unit tests
│       ├── test_configuration.py
│       └── test_scenarios.py
├── streamlit_app.py               # Web UI
├── requirements.txt               # Dependencies
├── .env.example                   # Environment template
└── README.md                      # This file
```

## Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `region_name` | `us-east-1` | AWS region for Bedrock |
| `model_id` | `anthropic.claude-3-sonnet-20240229-v1:0` | Bedrock model identifier |
| `temperature` | `0.3` | Output randomness (0-1) |
| `max_tokens` | `1024` | Maximum response length |
| `max_content_size` | `51200` | Max input size (50KB) |

## Error Handling

The application handles various error scenarios gracefully:

- **Authentication Errors**: Invalid AWS credentials
- **Rate Limiting**: Automatic retry with exponential backoff
- **Network Errors**: Retry logic for transient failures
- **Validation Errors**: Input size and content validation
- **API Errors**: Bedrock service errors

## Performance

- **Latency**: 2-5 seconds per request
- **Token Usage**: ~150-300 input + 100-250 output tokens
- **Cost**: ~$0.003 per request (Claude 3 Sonnet pricing)
- **Rate Limits**: Subject to AWS Bedrock account limits

## Logging

The application logs important events:

- **INFO**: Successful operations, configuration
- **WARNING**: Validation failures
- **ERROR**: API failures, exceptions

Logs are output to stdout and can be redirected as needed.

## Troubleshooting

### Authentication Failed

**Problem**: "Authentication failed. Please check AWS credentials."

**Solution**:
- Verify AWS credentials are correctly set
- Check IAM permissions include `bedrock:InvokeModel`
- Ensure credentials haven't expired

### Rate Limit Exceeded

**Problem**: "Rate limit exceeded. Please try again later."

**Solution**:
- Wait a moment before retrying
- Check your AWS Bedrock quotas
- Consider requesting a quota increase

### Content Size Error

**Problem**: "Content exceeds 50KB limit"

**Solution**:
- Reduce content size to under 50KB
- Split large documents into smaller chunks

### Network Errors

**Problem**: "Network error: Unable to reach Bedrock service"

**Solution**:
- Check internet connectivity
- Verify AWS region is correct
- Check if Bedrock service is available in your region

## Contributing

Contributions are welcome! Please ensure:

1. All tests pass: `pytest tests/`
2. Code follows Python best practices
3. New features include tests
4. Documentation is updated

## License

[Your License Here]

## Acknowledgments

- Built with [Amazon Bedrock](https://aws.amazon.com/bedrock/)
- UI powered by [Streamlit](https://streamlit.io/)
- Testing with [Hypothesis](https://hypothesis.readthedocs.io/)

## Support

For issues and questions:
- Check the troubleshooting section
- Review AWS Bedrock documentation
- Open an issue in the repository
