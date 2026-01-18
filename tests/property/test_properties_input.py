"""
Property-based tests for input validation

These tests verify universal properties that should hold across all inputs
using the Hypothesis framework for property-based testing.
"""

from hypothesis import given, strategies as st, settings, HealthCheck
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.bedrock_summarizer import BedrockSummarizer


@settings(max_examples=100)
@given(st.text(min_size=1))
def test_property_1_input_size_validation(content):
    """
    Feature: bedrock-content-summarizer, Property 1: Input size validation
    Validates: Requirements 1.1, 5.3
    
    For any text content, if the content size is less than or equal to 50KB,
    the Content Summarizer should accept it for processing, and if the content
    size exceeds 50KB, the system should reject it with a size limit error message.
    """
    summarizer = BedrockSummarizer()
    content_bytes = len(content.encode('utf-8'))
    
    is_valid, error_msg = summarizer._validate_input(content, 5)
    
    if content_bytes <= 51200:  # 50KB
        # Should accept (unless it's whitespace-only, which is tested separately)
        if content.strip() != '':
            assert is_valid == True, f"Content of {content_bytes} bytes should be accepted"
    else:
        # Should reject with size error
        assert is_valid == False, f"Content of {content_bytes} bytes should be rejected"
        assert error_msg is not None
        assert 'size' in error_msg.lower() or 'limit' in error_msg.lower() or '50kb' in error_msg.lower()


@settings(max_examples=100)
@given(st.text(alphabet=' \t\n\r', min_size=1, max_size=100))
def test_property_2_whitespace_rejection(whitespace_content):
    """
    Feature: bedrock-content-summarizer, Property 2: Whitespace-only input rejection
    Validates: Requirements 1.4
    
    For any string composed entirely of whitespace characters (spaces, tabs,
    newlines, or combinations), the Content Summarizer should reject the input
    and return a validation error.
    """
    summarizer = BedrockSummarizer()
    is_valid, error_msg = summarizer._validate_input(whitespace_content, 5)
    
    assert is_valid == False, "Whitespace-only content should be rejected"
    assert error_msg is not None
    assert 'empty' in error_msg.lower() or 'whitespace' in error_msg.lower()


@settings(max_examples=100)
@given(st.text(min_size=10, max_size=1000))
def test_property_5_content_embedding(user_content):
    """
    Feature: bedrock-content-summarizer, Property 5: User content embedding in prompts
    Validates: Requirements 4.3
    
    For any user-provided content string, the constructed prompt should contain
    the complete user content as a substring.
    """
    summarizer = BedrockSummarizer()
    prompt = summarizer._build_prompt(user_content, 5)
    
    assert user_content in prompt, "User content must be embedded in the prompt"


# Additional edge case test for empty string
def test_empty_string_rejection():
    """Test that empty string is rejected"""
    summarizer = BedrockSummarizer()
    is_valid, error_msg = summarizer._validate_input('', 5)
    
    assert is_valid == False
    assert error_msg is not None
    assert 'empty' in error_msg.lower()
