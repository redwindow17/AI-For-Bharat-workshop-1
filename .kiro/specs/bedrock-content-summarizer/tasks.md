# Implementation Plan

- [x] 1. Set up project structure and dependencies


  - Create project directory structure with src/, tests/, and config/ folders
  - Create requirements.txt with boto3, streamlit, python-dotenv, hypothesis, and pytest
  - Set up logging configuration
  - Create .env.example file for AWS credentials template
  - _Requirements: 2.1, 6.1_



- [ ] 2. Implement core BedrockSummarizer class
  - Create BedrockSummarizer class with initialization method
  - Implement Boto3 client setup with region and credentials
  - Add configuration parameters (model_id, temperature, max_tokens)
  - Implement logging for initialization events


  - _Requirements: 2.1, 2.2, 2.5, 6.1_

- [ ] 2.1 Write property test for input size validation
  - **Property 1: Input size validation**
  - **Validates: Requirements 1.1, 5.3**

  - Generate random text content of varying sizes (1 byte to 100KB)
  - Verify content ≤50KB is accepted, content >50KB is rejected
  - _Requirements: 1.1, 5.3_

- [x] 2.2 Write property test for whitespace rejection

  - **Property 2: Whitespace-only input rejection**
  - **Validates: Requirements 1.4**
  - Generate strings with only whitespace characters (spaces, tabs, newlines)
  - Verify all whitespace-only inputs are rejected with validation error
  - _Requirements: 1.4_


- [ ] 3. Implement input validation module
  - Create _validate_input method to check content size and emptiness
  - Implement size limit check (50KB maximum)
  - Implement empty/whitespace-only content detection
  - Return validation result with error messages
  - _Requirements: 1.1, 1.4, 5.3_

- [x] 4. Implement prompt construction module


  - Create _build_prompt method with content and max_points parameters
  - Design prompt template with clear instructions for Claude
  - Embed user content within prompt structure
  - Specify output format (3-5 bullet points) in prompt


  - Add instructions for preserving technical accuracy
  - _Requirements: 4.1, 4.2, 4.3_

- [ ] 4.1 Write property test for content embedding
  - **Property 5: User content embedding in prompts**


  - **Validates: Requirements 4.3**
  - Generate random user content strings
  - Verify constructed prompt contains complete user content as substring
  - _Requirements: 4.3_

- [ ] 5. Implement Bedrock API invocation
  - Create method to invoke Bedrock model with constructed prompt



  - Format request body with anthropic_version, max_tokens, temperature, and messages
  - Set max_tokens to 1024 and temperature to 0.3
  - Send request using boto3 client.invoke_model()



  - _Requirements: 2.2, 2.3, 2.5, 4.4_

- [ ] 6. Implement response parsing module
  - Create method to parse Bedrock API JSON response
  - Extract summary text from response['content'][0]['text']
  - Extract token usage from response['usage']
  - Handle missing fields gracefully
  - Return structured response with status, summary, and metadata


  - _Requirements: 4.5_

- [x] 6.1 Write property test for response parsing

  - **Property 6: Response parsing correctness**
  - **Validates: Requirements 4.5**
  - Generate valid Bedrock API response structures
  - Verify summary text is correctly extracted from all valid responses
  - _Requirements: 4.5_

- [ ] 7. Implement comprehensive error handling
  - Add try-catch blocks for ClientError (AWS errors)
  - Handle AccessDeniedException with authentication error message
  - Handle ThrottlingException with rate limit error message
  - Handle ConnectionError and Timeout with network error messages
  - Handle JSON parsing errors for malformed responses
  - Implement _error_response helper method for standardized error format
  - _Requirements: 2.4, 5.1, 5.2, 5.4_

- [ ] 7.1 Write property test for error handling
  - **Property 4: Error handling completeness**
  - **Validates: Requirements 2.4, 5.1, 5.2, 5.4**
  - Simulate various error conditions (API errors, network failures, malformed responses)
  - Verify all errors return status='error' with user-friendly message without crashing
  - _Requirements: 2.4, 5.1, 5.2, 5.4_

- [ ] 8. Implement retry logic with exponential backoff
  - Add retry loop with maximum 3 attempts
  - Implement exponential backoff (1s, 2s, 4s)
  - Log each retry attempt
  - Only retry on transient errors (network, throttling)
  - Return error after exhausting retries
  - _Requirements: 5.5_

- [x] 9. Implement logging throughout the application

  - Add INFO log for successful summarization with token count and processing time
  - Add WARNING log for validation failures
  - Add ERROR log for API failures, authentication errors, and exceptions
  - Ensure logs don't contain AWS credentials or sensitive data
  - Use appropriate log levels (INFO, WARNING, ERROR)
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 9.1 Write property test for successful operation logging


  - **Property 8: Logging completeness for successful operations**
  - **Validates: Requirements 6.2**
  - For any successful summarization, verify logs contain token count and processing time
  - _Requirements: 6.2_


- [ ] 9.2 Write property test for error logging
  - **Property 9: Logging completeness for errors**
  - **Validates: Requirements 6.3**
  - For any error condition, verify ERROR level log entry with error type and message
  - _Requirements: 6.3_


- [ ] 9.3 Write property test for sensitive data exclusion
  - **Property 10: Sensitive data exclusion from logs**
  - **Validates: Requirements 6.4**

  - For any log entry, verify it doesn't contain AWS credentials (access keys, secret keys)
  - _Requirements: 6.4_

- [ ] 10. Implement main summarize method
  - Create public summarize(content, max_points) method
  - Call _validate_input and return error if validation fails
  - Call _build_prompt to construct prompt
  - Call Bedrock API invocation with retry logic
  - Parse response and return structured result
  - Measure and include processing time in response


  - Log success or failure appropriately
  - _Requirements: 1.1, 1.2, 1.4, 1.5_

- [x] 10.1 Write property test for summary format consistency



  - **Property 3: Summary format consistency**
  - **Validates: Requirements 1.2**
  - Generate random valid content inputs
  - Verify all successful summaries contain 3-5 bullet points
  - _Requirements: 1.2_

- [ ] 11. Create Streamlit UI application
  - Create streamlit_app.py with title and description

  - Add text_area widget for content input (200px height)
  - Add "Generate Summary" button with clear labeling
  - Implement button click handler to call summarizer
  - Add spinner/loading indicator during processing


  - Display summary in formatted output section
  - Display error messages for failed requests
  - _Requirements: 3.1, 3.2, 3.3, 3.4_



- [ ] 11.1 Write property test for output formatting
  - **Property 7: Output formatting preservation**
  - **Validates: Requirements 3.5**
  - For any successful summary, verify output contains bullet point markers (•, -, *)
  - _Requirements: 3.5_



- [ ] 12. Write unit tests for configuration
  - Test default parameter initialization (model_id, temperature, region)
  - Test custom configuration with different parameters
  - Verify parameter bounds and validation
  - _Requirements: 2.1, 2.2, 2.5_




- [ ] 13. Write unit tests for specific scenarios
  - Test successful summarization with sample news article
  - Test authentication error handling with invalid credentials
  - Test rate limiting scenario
  - Test network timeout handling
  - _Requirements: 2.4, 5.1, 5.2, 5.5, 8.1_

- [ ] 14. Create documentation and examples
  - Write README.md with setup instructions and usage examples
  - Document AWS credentials configuration options
  - Document required IAM permissions
  - Create sample_inputs.txt with test content examples
  - Add code comments throughout implementation
  - _Requirements: 2.1_

- [ ] 15. Final integration testing and validation
  - Test end-to-end flow with real Bedrock API
  - Verify all error scenarios work correctly
  - Test with various content types (news, technical, blog posts)
  - Verify logging output is correct
  - Ensure all tests pass
  - _Requirements: All_
