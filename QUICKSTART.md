# Quick Start Guide - Bedrock Content Summarizer

Get up and running with the Bedrock Content Summarizer in 5 minutes!

## Prerequisites

- Python 3.9+
- AWS Account with Bedrock access
- AWS credentials

## Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure AWS credentials**:

Create a `.env` file:
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```env
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
AWS_DEFAULT_REGION=us-east-1
```

## Usage

### Option 1: Web Interface (Recommended)

Launch the Streamlit app:
```bash
streamlit run streamlit_app.py
```

Open your browser to `http://localhost:8501` and start summarizing!

### Option 2: Python API

```python
from src.bedrock_summarizer import BedrockSummarizer

# Initialize
summarizer = BedrockSummarizer()

# Summarize
content = "Your long content here..."
result = summarizer.summarize(content, max_points=5)

# Display result
if result['status'] == 'success':
    print(result['summary'])
else:
    print(f"Error: {result['error_message']}")
```

## Testing

Run all tests:
```bash
pytest tests/
```

## Common Issues

**Authentication Error?**
- Check your AWS credentials in `.env`
- Verify IAM permissions include `bedrock:InvokeModel`

**Content Too Large?**
- Maximum size is 50KB
- Split large documents into smaller chunks

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [sample_inputs.txt](sample_inputs.txt) for example content
- Review the design document in `.kiro/specs/bedrock-content-summarizer/design.md`

## Support

For issues, check the troubleshooting section in README.md or review the test files for usage examples.
