"""
Unit tests for specific scenarios

These tests verify behavior in specific use cases like authentication errors,
rate limiting, and different content types.
"""

import pytest
from unittest.mock import Mock, patch
from botocore.exceptions import ClientError
import json
import sys
import os
from io import BytesIO

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.bedrock_summarizer import BedrockSummarizer


def test_authentication_error_handling():
    """
    Test graceful handling of authentication failures.
    Validates: Requirements 2.4, 5.2
    """
    summarizer = BedrockSummarizer()
    
    # Mock the invoke_bedrock method to raise AccessDeniedException
    with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
        error_response = {
            'Error': {
                'Code': 'AccessDeniedException',
                'Message': 'User is not authorized to perform: bedrock:InvokeModel'
            }
        }
        mock_invoke.side_effect = ClientError(error_response, 'invoke_model')
        
        result = summarizer.summarize("Test content for authentication error", 5)
        
        assert result['status'] == 'error'
        assert 'authentication' in result['error_message'].lower() or 'credentials' in result['error_message'].lower()
        assert result['summary'] is None


def test_rate_limiting_scenario():
    """
    Test handling of rate limiting with retries.
    Validates: Requirements 5.5
    """
    summarizer = BedrockSummarizer()
    
    # Mock to always return ThrottlingException
    with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
        error_response = {
            'Error': {
                'Code': 'ThrottlingException',
                'Message': 'Rate exceeded'
            }
        }
        mock_invoke.side_effect = ClientError(error_response, 'invoke_model')
        
        # Should retry 3 times then fail
        result = summarizer.summarize("Test content for rate limiting", 5)
        
        assert result['status'] == 'error'
        assert 'rate' in result['error_message'].lower() or 'limit' in result['error_message'].lower()
        assert mock_invoke.call_count == 3  # Should have retried 3 times


def test_network_timeout_handling():
    """
    Test handling of network timeouts with retries.
    Validates: Requirements 5.5
    """
    summarizer = BedrockSummarizer()
    
    # Mock to raise ConnectionError
    with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
        from botocore.exceptions import ConnectionError as BotoConnectionError
        mock_invoke.side_effect = BotoConnectionError(error="Connection timeout")
        
        result = summarizer.summarize("Test content for timeout", 5)
        
        assert result['status'] == 'error'
        assert 'network' in result['error_message'].lower()
        assert mock_invoke.call_count == 3  # Should have retried 3 times


def test_successful_summarization_news_article():
    """
    Test successful summarization with a sample news article.
    Validates: Requirements 8.1
    """
    summarizer = BedrockSummarizer()
    
    news_article = """
    Tech Company Announces Major AI Breakthrough
    
    SAN FRANCISCO - A leading technology company announced today a significant breakthrough
    in artificial intelligence that could revolutionize how businesses process information.
    The new system, which uses advanced machine learning algorithms, can analyze vast amounts
    of data in seconds and provide actionable insights. Industry experts are calling it a
    game-changer for the sector. The company plans to roll out the technology to enterprise
    customers starting next quarter.
    """
    
    # Mock successful response
    mock_summary = """- Tech company announces major AI breakthrough
- New system uses advanced machine learning for rapid data analysis
- Can process vast amounts of data in seconds
- Industry experts call it a game-changer
- Enterprise rollout planned for next quarter"""
    
    mock_response_data = {
        'content': [{'type': 'text', 'text': mock_summary}],
        'usage': {'input_tokens': 150, 'output_tokens': 80},
        'stop_reason': 'end_turn'
    }
    
    class MockResponse:
        def __getitem__(self, key):
            if key == 'body':
                return BytesIO(json.dumps(mock_response_data).encode('utf-8'))
            raise KeyError(key)
    
    with patch.object(summarizer, '_invoke_bedrock', return_value=MockResponse()):
        result = summarizer.summarize(news_article, 5)
        
        assert result['status'] == 'success'
        assert result['summary'] is not None
        assert result['tokens_used'] == 230  # 150 + 80
        assert result['processing_time'] is not None


def test_malformed_response_handling():
    """
    Test handling of malformed API responses.
    Validates: Requirements 5.4
    """
    summarizer = BedrockSummarizer()
    
    # Mock response with missing fields
    class MockBadResponse:
        def __getitem__(self, key):
            if key == 'body':
                # Return malformed JSON
                return BytesIO(b'{"invalid": "structure"}')
            raise KeyError(key)
    
    with patch.object(summarizer, '_invoke_bedrock', return_value=MockBadResponse()):
        result = summarizer.summarize("Test content", 5)
        
        assert result['status'] == 'error'
        assert result['error_message'] is not None


def test_empty_content_validation():
    """
    Test that empty content is properly rejected.
    Validates: Requirements 1.4
    """
    summarizer = BedrockSummarizer()
    
    result = summarizer.summarize("", 5)
    
    assert result['status'] == 'error'
    assert 'empty' in result['error_message'].lower()


def test_oversized_content_validation():
    """
    Test that content exceeding size limit is rejected.
    Validates: Requirements 5.3
    """
    summarizer = BedrockSummarizer()
    
    # Create content larger than 50KB
    large_content = "x" * 60000
    
    result = summarizer.summarize(large_content, 5)
    
    assert result['status'] == 'error'
    assert 'size' in result['error_message'].lower() or 'limit' in result['error_message'].lower()


def test_technical_documentation_content():
    """
    Test summarization with technical documentation content.
    Validates: Requirements 8.2
    """
    summarizer = BedrockSummarizer()
    
    tech_doc = """
    API Authentication Guide
    
    This API uses OAuth 2.0 for authentication. To authenticate requests, you must first
    obtain an access token by sending your client credentials to the /auth/token endpoint.
    The token expires after 3600 seconds and must be refreshed. Include the token in the
    Authorization header as a Bearer token for all subsequent requests. Rate limits apply:
    100 requests per minute for standard tier, 1000 for premium tier.
    """
    
    mock_summary = """- API uses OAuth 2.0 authentication
- Obtain access token from /auth/token endpoint using client credentials
- Tokens expire after 3600 seconds and require refresh
- Include token in Authorization header as Bearer token
- Rate limits: 100 req/min (standard), 1000 req/min (premium)"""
    
    mock_response_data = {
        'content': [{'type': 'text', 'text': mock_summary}],
        'usage': {'input_tokens': 120, 'output_tokens': 70},
        'stop_reason': 'end_turn'
    }
    
    class MockResponse:
        def __getitem__(self, key):
            if key == 'body':
                return BytesIO(json.dumps(mock_response_data).encode('utf-8'))
            raise KeyError(key)
    
    with patch.object(summarizer, '_invoke_bedrock', return_value=MockResponse()):
        result = summarizer.summarize(tech_doc, 5)
        
        assert result['status'] == 'success'
        assert 'OAuth' in result['summary'] or 'authentication' in result['summary'].lower()
