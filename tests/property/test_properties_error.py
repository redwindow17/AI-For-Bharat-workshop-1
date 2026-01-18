"""
Property-based tests for error handling

These tests verify that all error conditions are handled gracefully.
"""

from hypothesis import given, strategies as st, settings
from unittest.mock import Mock, patch
from botocore.exceptions import ClientError
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.bedrock_summarizer import BedrockSummarizer


@settings(max_examples=100, deadline=None)
@given(st.text(min_size=10, max_size=1000))
def test_property_4_error_handling_completeness(content):
    """
    Feature: bedrock-content-summarizer, Property 4: Error handling completeness
    Validates: Requirements 2.4, 5.1, 5.2, 5.4
    
    For any error condition (API errors, network failures, malformed responses,
    authentication failures), the Content Summarizer should return a response
    with status 'error' and a user-friendly error message without crashing.
    """
    summarizer = BedrockSummarizer()
    
    # Test 1: Simulate AccessDeniedException
    with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
        error_response = {'Error': {'Code': 'AccessDeniedException', 'Message': 'Access denied'}}
        mock_invoke.side_effect = ClientError(error_response, 'invoke_model')
        
        result = summarizer.summarize(content, 5)
        
        assert result['status'] == 'error', "Should return error status for authentication failure"
        assert result['error_message'] is not None, "Should have error message"
        assert 'authentication' in result['error_message'].lower() or 'credentials' in result['error_message'].lower()
        assert result['summary'] is None
    
    # Test 2: Simulate ThrottlingException (should retry then fail)
    with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
        error_response = {'Error': {'Code': 'ThrottlingException', 'Message': 'Rate exceeded'}}
        mock_invoke.side_effect = ClientError(error_response, 'invoke_model')
        
        result = summarizer.summarize(content, 5)
        
        assert result['status'] == 'error', "Should return error status after retries exhausted"
        assert result['error_message'] is not None
        assert 'rate' in result['error_message'].lower() or 'limit' in result['error_message'].lower()
    
    # Test 3: Simulate malformed response (JSON parsing error)
    with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
        mock_response = Mock()
        mock_response.__getitem__ = Mock(side_effect=KeyError('body'))
        mock_invoke.return_value = mock_response
        
        result = summarizer.summarize(content, 5)
        
        assert result['status'] == 'error', "Should return error status for malformed response"
        assert result['error_message'] is not None
        assert result['summary'] is None
    
    # Test 4: Simulate generic API error
    with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
        error_response = {'Error': {'Code': 'ServiceUnavailable', 'Message': 'Service down'}}
        mock_invoke.side_effect = ClientError(error_response, 'invoke_model')
        
        result = summarizer.summarize(content, 5)
        
        assert result['status'] == 'error', "Should return error status for service errors"
        assert result['error_message'] is not None
        assert result['summary'] is None


def test_validation_errors_are_handled():
    """Test that validation errors return proper error responses"""
    summarizer = BedrockSummarizer()
    
    # Test empty content
    result = summarizer.summarize('', 5)
    assert result['status'] == 'error'
    assert result['error_message'] is not None
    
    # Test oversized content
    large_content = 'x' * 60000  # Over 50KB
    result = summarizer.summarize(large_content, 5)
    assert result['status'] == 'error'
    assert 'size' in result['error_message'].lower() or 'limit' in result['error_message'].lower()
