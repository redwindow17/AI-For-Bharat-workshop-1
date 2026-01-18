"""
Unit tests for BedrockSummarizer configuration

These tests verify that the summarizer initializes correctly with various configurations.
"""

import pytest
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.bedrock_summarizer import BedrockSummarizer


def test_default_configuration():
    """
    Test that BedrockSummarizer initializes with correct default parameters.
    Validates: Requirements 2.1, 2.2, 2.5
    """
    summarizer = BedrockSummarizer()
    
    assert summarizer.model_id == 'anthropic.claude-3-sonnet-20240229-v1:0'
    assert summarizer.temperature == 0.3
    assert summarizer.region_name == 'us-east-1'
    assert summarizer.max_tokens == 1024
    assert summarizer.max_content_size == 51200  # 50KB


def test_custom_region_configuration():
    """
    Test that BedrockSummarizer can be initialized with a custom region.
    Validates: Requirements 2.1
    """
    custom_region = 'us-west-2'
    summarizer = BedrockSummarizer(region_name=custom_region)
    
    assert summarizer.region_name == custom_region


def test_custom_model_configuration():
    """
    Test that BedrockSummarizer can be initialized with a custom model ID.
    Validates: Requirements 2.2
    """
    custom_model = 'anthropic.claude-3-haiku-20240307-v1:0'
    summarizer = BedrockSummarizer(model_id=custom_model)
    
    assert summarizer.model_id == custom_model


def test_custom_temperature_configuration():
    """
    Test that BedrockSummarizer can be initialized with a custom temperature.
    Validates: Requirements 2.5
    """
    custom_temp = 0.7
    summarizer = BedrockSummarizer(temperature=custom_temp)
    
    assert summarizer.temperature == custom_temp


def test_custom_max_tokens_configuration():
    """
    Test that BedrockSummarizer can be initialized with custom max_tokens.
    Validates: Requirements 2.5
    """
    custom_max_tokens = 2048
    summarizer = BedrockSummarizer(max_tokens=custom_max_tokens)
    
    assert summarizer.max_tokens == custom_max_tokens


def test_all_custom_parameters():
    """
    Test that BedrockSummarizer can be initialized with all custom parameters.
    Validates: Requirements 2.1, 2.2, 2.5
    """
    summarizer = BedrockSummarizer(
        region_name='eu-west-1',
        model_id='anthropic.claude-3-opus-20240229-v1:0',
        temperature=0.5,
        max_tokens=512
    )
    
    assert summarizer.region_name == 'eu-west-1'
    assert summarizer.model_id == 'anthropic.claude-3-opus-20240229-v1:0'
    assert summarizer.temperature == 0.5
    assert summarizer.max_tokens == 512


def test_client_initialization():
    """
    Test that the Boto3 client is properly initialized.
    Validates: Requirements 2.1
    """
    summarizer = BedrockSummarizer()
    
    assert summarizer.client is not None
    assert hasattr(summarizer.client, 'invoke_model')


def test_parameter_bounds_temperature():
    """
    Test temperature parameter bounds (should be between 0 and 1).
    Validates: Requirements 2.5
    """
    # Valid temperatures
    summarizer_low = BedrockSummarizer(temperature=0.0)
    assert summarizer_low.temperature == 0.0
    
    summarizer_high = BedrockSummarizer(temperature=1.0)
    assert summarizer_high.temperature == 1.0
    
    summarizer_mid = BedrockSummarizer(temperature=0.5)
    assert summarizer_mid.temperature == 0.5


def test_parameter_bounds_max_tokens():
    """
    Test max_tokens parameter bounds (should be positive).
    Validates: Requirements 2.5
    """
    summarizer = BedrockSummarizer(max_tokens=100)
    assert summarizer.max_tokens == 100
    
    summarizer = BedrockSummarizer(max_tokens=4096)
    assert summarizer.max_tokens == 4096
