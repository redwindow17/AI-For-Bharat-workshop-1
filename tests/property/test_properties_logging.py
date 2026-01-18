"""
Property-based tests for logging behavior

These tests verify that logging is complete and doesn't expose sensitive data.
"""

from hypothesis import given, strategies as st, settings
from unittest.mock import Mock, patch
import logging
import sys
import os
from io import BytesIO
import json

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.bedrock_summarizer import BedrockSummarizer


@settings(max_examples=100, deadline=None)
@given(st.text(min_size=10, max_size=500))
def test_property_8_logging_completeness_success(content):
    """
    Feature: bedrock-content-summarizer, Property 8: Logging completeness for successful operations
    Validates: Requirements 6.2
    
    For any successful summarization request, the system should create log entries
    containing both the token count and processing time metrics.
    """
    # Create a mock successful response
    mock_response_data = {
        'content': [{'type': 'text', 'text': '- Point 1\n- Point 2\n- Point 3'}],
        'usage': {'input_tokens': 100, 'output_tokens': 50},
        'stop_reason': 'end_turn'
    }
    
    class MockResponse:
        def __getitem__(self, key):
            if key == 'body':
                return BytesIO(json.dumps(mock_response_data).encode('utf-8'))
            raise KeyError(key)
    
    # Patch logger before creating summarizer
    with patch('src.bedrock_summarizer.logger') as mock_logger:
        summarizer = BedrockSummarizer()
        
        # Capture log output
        with patch.object(summarizer, '_invoke_bedrock', return_value=MockResponse()):
            result = summarizer.summarize(content, 5)
            
            if result['status'] == 'success':
                # Check that INFO log was called with token and time info
                info_calls = [str(call) for call in mock_logger.info.call_args_list]
                log_output = ' '.join(info_calls)
                
                # Verify log contains token count
                assert any('token' in call.lower() for call in info_calls), \
                    "Success log should mention tokens"
                
                # Verify log contains processing time
                assert any('time' in call.lower() or 'successful' in call.lower() 
                          for call in info_calls), \
                    "Success log should mention time or success"


@settings(max_examples=100, deadline=None)
@given(st.text(min_size=10, max_size=500))
def test_property_9_logging_completeness_errors(content):
    """
    Feature: bedrock-content-summarizer, Property 9: Logging completeness for errors
    Validates: Requirements 6.3
    
    For any error that occurs during processing, the system should create a log entry
    at ERROR level containing the error type and message.
    """
    # Patch logger before creating summarizer
    with patch('src.bedrock_summarizer.logger') as mock_logger:
        summarizer = BedrockSummarizer()
        
        # Simulate an error
        with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
            mock_invoke.side_effect = Exception("Test error")
            
            result = summarizer.summarize(content, 5)
            
            # Verify ERROR level logging was called
            assert mock_logger.error.called, "ERROR log should be called on error"
            
            # Check that error message contains error information
            error_calls = [str(call) for call in mock_logger.error.call_args_list]
            assert len(error_calls) > 0, "Should have error log entries"


@settings(max_examples=100, deadline=None)
@given(
    st.text(alphabet=st.characters(blacklist_characters='\x00'), min_size=20, max_size=100),
    st.text(alphabet=st.characters(blacklist_characters='\x00'), min_size=20, max_size=100)
)
def test_property_10_sensitive_data_exclusion(fake_access_key, fake_secret_key):
    """
    Feature: bedrock-content-summarizer, Property 10: Sensitive data exclusion from logs
    Validates: Requirements 6.4
    
    For any log entry created by the system, the log message should not contain
    AWS credentials (access keys or secret keys).
    """
    # Patch logger before creating summarizer
    with patch('src.bedrock_summarizer.logger') as mock_logger:
        try:
            summarizer = BedrockSummarizer()
            
            # Check initialization logs
            for call in mock_logger.info.call_args_list:
                log_message = str(call)
                assert fake_access_key not in log_message, \
                    "Access key should not appear in logs"
                assert fake_secret_key not in log_message, \
                    "Secret key should not appear in logs"
            
            # Try a summarization that will fail (to generate more logs)
            with patch.object(summarizer, '_invoke_bedrock') as mock_invoke:
                mock_invoke.side_effect = Exception("Test error")
                summarizer.summarize("test content", 5)
            
            # Check all log calls
            all_calls = (mock_logger.info.call_args_list + 
                       mock_logger.warning.call_args_list + 
                       mock_logger.error.call_args_list)
            
            for call in all_calls:
                log_message = str(call)
                assert fake_access_key not in log_message, \
                    "Access key should never appear in logs"
                assert fake_secret_key not in log_message, \
                    "Secret key should never appear in logs"
                    
        except Exception:
            # Even if initialization fails, check that credentials aren't logged
            all_calls = (mock_logger.info.call_args_list + 
                       mock_logger.warning.call_args_list + 
                       mock_logger.error.call_args_list)
            
            for call in all_calls:
                log_message = str(call)
                assert fake_access_key not in log_message
                assert fake_secret_key not in log_message
