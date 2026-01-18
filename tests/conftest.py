"""
Shared test fixtures and configuration for pytest
"""

import pytest
import sys
import os
from unittest.mock import Mock, patch

# Add src to path for all tests
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture(autouse=True)
def mock_boto3_client():
    """
    Automatically mock boto3 client for all tests to avoid needing real AWS credentials.
    Tests that need real AWS integration can override this fixture.
    """
    with patch('boto3.client') as mock_client:
        # Create a mock client instance
        mock_bedrock_client = Mock()
        mock_client.return_value = mock_bedrock_client
        yield mock_bedrock_client
