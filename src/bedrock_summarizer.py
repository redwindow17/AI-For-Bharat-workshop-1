"""
Bedrock Content Summarizer - Core Module

This module provides the BedrockSummarizer class for generating concise summaries
of lengthy content using Amazon Bedrock's Claude 3 Sonnet model.
"""

import json
import time
import os
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError, ConnectionError
from typing import Dict, Any, Tuple, Optional
from config.logging_config import logger

# Load environment variables from .env file
load_dotenv()


class BedrockSummarizer:
    """
    A class for summarizing content using Amazon Bedrock's Claude model.
    
    This class handles initialization of the Bedrock client, prompt construction,
    API invocation, response parsing, and comprehensive error handling.
    """
    
    def __init__(
        self,
        region_name: str = 'us-east-1',
        model_id: str = 'anthropic.claude-3-sonnet-20240229-v1:0',
        temperature: float = 0.3,
        max_tokens: int = 1024
    ):
        """
        Initialize the BedrockSummarizer with AWS Bedrock configuration.
        
        Args:
            region_name: AWS region for Bedrock service (default: us-east-1)
            model_id: Bedrock model identifier (default: Claude 3 Sonnet)
            temperature: Controls output randomness, 0-1 (default: 0.3 for factual)
            max_tokens: Maximum response length (default: 1024)
        """
        self.region_name = region_name
        self.model_id = model_id
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_content_size = 51200  # 50KB in bytes
        
        # Initialize Bedrock client
        try:
            self.client = boto3.client(
                service_name='bedrock-runtime',
                region_name=self.region_name
            )
            logger.info(
                f"BedrockSummarizer initialized - Model: {self.model_id}, "
                f"Region: {self.region_name}, Temperature: {self.temperature}"
            )
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {str(e)}")
            raise
    
    def _validate_input(self, content: str, max_points: int) -> Tuple[bool, Optional[str]]:
        """
        Validate input content and parameters.
        
        Args:
            content: Text content to validate
            max_points: Number of bullet points to generate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if content is empty or whitespace-only
        if not content or content.strip() == '':
            return False, "Content cannot be empty or whitespace-only"
        
        # Check content size
        content_bytes = len(content.encode('utf-8'))
        if content_bytes > self.max_content_size:
            return False, f"Content exceeds 50KB limit (current size: {content_bytes} bytes)"
        
        # Check max_points parameter
        if max_points < 1 or max_points > 10:
            return False, "max_points must be between 1 and 10"
        
        return True, None
    
    def _build_prompt(self, content: str, max_points: int) -> str:
        """
        Construct an optimized prompt for Claude model.
        
        Args:
            content: User content to summarize
            max_points: Number of bullet points to generate
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are a professional content summarizer specializing in extracting 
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

Summary (provide exactly {max_points} bullet points):"""
        
        return prompt
    
    def _invoke_bedrock(self, prompt: str) -> Dict[str, Any]:
        """
        Invoke Bedrock API with the constructed prompt.
        
        Args:
            prompt: Formatted prompt string
            
        Returns:
            Raw response from Bedrock API
            
        Raises:
            ClientError: AWS-specific errors
            Exception: Other errors during invocation
        """
        # Format request body according to Claude's message API format
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        # Invoke the model
        response = self.client.invoke_model(
            modelId=self.model_id,
            body=json.dumps(request_body)
        )
        
        return response
    
    def _parse_response(self, response: Any, processing_time: float) -> Dict[str, Any]:
        """
        Parse Bedrock API response and extract summary.
        
        Args:
            response: Raw response from Bedrock API
            processing_time: Time taken for processing
            
        Returns:
            Dictionary with status, summary, tokens_used, and processing_time
            
        Raises:
            Exception: If response parsing fails
        """
        try:
            # Read and parse response body
            response_body = json.loads(response['body'].read())
            
            # Extract summary text from response structure
            summary_text = response_body['content'][0]['text']
            
            # Extract token usage
            tokens_used = None
            if 'usage' in response_body:
                input_tokens = response_body['usage'].get('input_tokens', 0)
                output_tokens = response_body['usage'].get('output_tokens', 0)
                tokens_used = input_tokens + output_tokens
            
            return {
                'status': 'success',
                'summary': summary_text,
                'tokens_used': tokens_used,
                'processing_time': processing_time
            }
            
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            logger.error(f"Failed to parse response: {str(e)}")
            raise Exception(f"Failed to parse response from Bedrock: {str(e)}")
    
    def _error_response(self, message: str) -> Dict[str, Any]:
        """
        Construct standardized error response.
        
        Args:
            message: Error message
            
        Returns:
            Dictionary with error status and message
        """
        return {
            'status': 'error',
            'error_message': message,
            'summary': None,
            'tokens_used': None,
            'processing_time': None
        }
    
    def summarize(self, content: str, max_points: int = 5) -> Dict[str, Any]:
        """
        Generate a summary of the provided content.
        
        This is the main public method that orchestrates the summarization process
        including validation, prompt construction, API invocation, and error handling.
        
        Args:
            content: Text content to summarize
            max_points: Number of bullet points (default: 5)
            
        Returns:
            Dictionary containing status, summary, tokens_used, and processing_time
        """
        start_time = time.time()
        
        # Layer 1: Input validation
        try:
            is_valid, error_msg = self._validate_input(content, max_points)
            if not is_valid:
                logger.warning(f"Validation failed: {error_msg}")
                return self._error_response(error_msg)
        except Exception as e:
            logger.error(f"Validation error: {str(e)}")
            return self._error_response("Input validation failed")
        
        # Build prompt
        prompt = self._build_prompt(content, max_points)
        
        # Layer 2: API invocation with retry logic (exponential backoff)
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Invoke Bedrock API
                response = self._invoke_bedrock(prompt)
                
                # Parse response
                processing_time = time.time() - start_time
                result = self._parse_response(response, processing_time)
                
                # Log success
                logger.info(
                    f"Summarization successful - Tokens: {result['tokens_used']}, "
                    f"Time: {result['processing_time']:.2f}s"
                )
                
                return result
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                
                if error_code == 'AccessDeniedException':
                    logger.error("Authentication failed - Invalid AWS credentials")
                    return self._error_response("Authentication failed. Please check AWS credentials.")
                
                elif error_code == 'ThrottlingException':
                    if attempt < max_retries - 1:
                        wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                        logger.warning(f"Rate limited, retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})")
                        time.sleep(wait_time)
                        continue
                    else:
                        logger.error("Rate limit exceeded after retries")
                        return self._error_response("Rate limit exceeded. Please try again later.")
                
                else:
                    logger.error(f"Bedrock API error: {error_code} - {str(e)}")
                    return self._error_response(f"Bedrock service error: {error_code}")
            
            except ConnectionError as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.warning(f"Network error, retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    logger.error(f"Network error after {max_retries} retries: {str(e)}")
                    return self._error_response("Network error: Unable to reach Bedrock service")
            
            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error: {str(e)}")
                return self._error_response("Failed to parse response from Bedrock")
            
            except Exception as e:
                logger.error(f"Unexpected error during summarization: {str(e)}")
                return self._error_response("Processing failed. Please try again.")
        
        # If we exhausted all retries
        return self._error_response("Maximum retries exceeded")
