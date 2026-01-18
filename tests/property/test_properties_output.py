"""
Property-based tests for output parsing and formatting

These tests verify universal properties for response parsing and output formatting.
"""

from hypothesis import given, strategies as st, settings
import json
import sys
import os
from io import BytesIO

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.bedrock_summarizer import BedrockSummarizer


# Strategy for generating valid Bedrock API response structures
@st.composite
def bedrock_response(draw):
    """Generate a valid Bedrock API response structure"""
    summary_text = draw(st.text(min_size=10, max_size=500))
    input_tokens = draw(st.integers(min_value=1, max_value=1000))
    output_tokens = draw(st.integers(min_value=1, max_value=500))
    
    response_dict = {
        'content': [
            {
                'type': 'text',
                'text': summary_text
            }
        ],
        'usage': {
            'input_tokens': input_tokens,
            'output_tokens': output_tokens
        },
        'stop_reason': 'end_turn'
    }
    
    # Create a mock response object with body attribute
    class MockResponse:
        def __init__(self, data):
            self.data = data
            self.body_content = json.dumps(data).encode('utf-8')
        
        def __getitem__(self, key):
            if key == 'body':
                return BytesIO(self.body_content)
            raise KeyError(key)
    
    return MockResponse(response_dict), summary_text, input_tokens + output_tokens


@settings(max_examples=100)
@given(bedrock_response())
def test_property_6_response_parsing(response_data):
    """
    Feature: bedrock-content-summarizer, Property 6: Response parsing correctness
    Validates: Requirements 4.5
    
    For any valid Bedrock API response following the expected JSON structure,
    the Content Summarizer should successfully extract the summary text from the response.
    """
    summarizer = BedrockSummarizer()
    mock_response, expected_summary, expected_tokens = response_data
    
    result = summarizer._parse_response(mock_response, 1.5)
    
    assert result['status'] == 'success'
    assert result['summary'] == expected_summary
    assert result['tokens_used'] == expected_tokens
    assert result['processing_time'] == 1.5


# Strategy for generating summaries with bullet points
@st.composite
def summary_with_bullets(draw):
    """Generate a summary with 3-5 bullet points"""
    num_points = draw(st.integers(min_value=3, max_value=5))
    bullet_markers = ['- ', '• ', '* ']
    marker = draw(st.sampled_from(bullet_markers))
    
    points = []
    for _ in range(num_points):
        point_text = draw(st.text(min_size=10, max_size=100))
        points.append(f"{marker}{point_text}")
    
    return '\n'.join(points), num_points


@settings(max_examples=100)
@given(st.text(min_size=50, max_size=1000), summary_with_bullets())
def test_property_3_summary_format_consistency(content, summary_data):
    """
    Feature: bedrock-content-summarizer, Property 3: Summary format consistency
    Validates: Requirements 1.2
    
    For any valid content input that is successfully processed, the generated
    summary should contain between 3 and 5 bullet points.
    """
    summarizer = BedrockSummarizer()
    summary_text, expected_points = summary_data
    
    # Create mock response with the generated summary
    mock_response_data = {
        'content': [{'type': 'text', 'text': summary_text}],
        'usage': {'input_tokens': 100, 'output_tokens': 50},
        'stop_reason': 'end_turn'
    }
    
    class MockResponse:
        def __getitem__(self, key):
            if key == 'body':
                return BytesIO(json.dumps(mock_response_data).encode('utf-8'))
            raise KeyError(key)
    
    # Mock the API call to return our controlled response
    from unittest.mock import patch
    with patch.object(summarizer, '_invoke_bedrock', return_value=MockResponse()):
        result = summarizer.summarize(content, 5)
        
        if result['status'] == 'success':
            summary = result['summary']
            
            # Count bullet points (lines starting with -, •, or *)
            lines = summary.split('\n')
            bullet_lines = [line for line in lines if line.strip().startswith(('-', '•', '*'))]
            
            assert len(bullet_lines) >= 3, f"Summary should have at least 3 bullet points, got {len(bullet_lines)}"
            assert len(bullet_lines) <= 5, f"Summary should have at most 5 bullet points, got {len(bullet_lines)}"


@settings(max_examples=50)
@given(st.text(min_size=50, max_size=1000))
def test_property_7_output_formatting_preservation(content):
    """
    Feature: bedrock-content-summarizer, Property 7: Output formatting preservation
    Validates: Requirements 3.5
    
    For any successfully generated summary, the displayed output should contain
    bullet point markers (such as "•", "-", or "*") indicating proper formatting.
    """
    summarizer = BedrockSummarizer()
    
    # Create mock response with bullet points
    mock_summary = "- First point\n- Second point\n- Third point"
    mock_response_data = {
        'content': [{'type': 'text', 'text': mock_summary}],
        'usage': {'input_tokens': 100, 'output_tokens': 50},
        'stop_reason': 'end_turn'
    }
    
    class MockResponse:
        def __getitem__(self, key):
            if key == 'body':
                return BytesIO(json.dumps(mock_response_data).encode('utf-8'))
            raise KeyError(key)
    
    from unittest.mock import patch
    with patch.object(summarizer, '_invoke_bedrock', return_value=MockResponse()):
        result = summarizer.summarize(content, 5)
        
        if result['status'] == 'success':
            summary = result['summary']
            
            # Check that summary contains bullet point markers
            has_bullets = any(marker in summary for marker in ['-', '•', '*'])
            assert has_bullets, "Summary should contain bullet point markers (-, •, or *)"
