"""
Bedrock Content Summarizer - Streamlit Web Application

This module provides a user-friendly web interface for the content summarization service.
"""

import streamlit as st
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from src.bedrock_summarizer import BedrockSummarizer
from config.logging_config import setup_logging

# Set up logging
logger = setup_logging()

# Page configuration
st.set_page_config(
    page_title="Bedrock Content Summarizer",
    page_icon="📝",
    layout="centered"
)

# Title and description
st.title("📝 Bedrock Content Summarizer")
st.markdown("""
Generate concise summaries of lengthy content using Amazon Bedrock's Claude 3 Sonnet model.
Simply paste your content below and click **Generate Summary** to get 3-5 key bullet points.
""")

# Divider
st.divider()

# Input section
st.subheader("Input Content")
content = st.text_area(
    label="Paste your content here (up to 50KB)",
    placeholder="Enter the text you want to summarize...",
    height=200,
    help="Paste articles, blog posts, documentation, or any text content you want to summarize."
)

# Number of bullet points selector
max_points = st.slider(
    "Number of bullet points",
    min_value=3,
    max_value=5,
    value=5,
    help="Select how many bullet points you want in the summary"
)

# Generate button
generate_button = st.button("🚀 Generate Summary", type="primary", use_container_width=True)

# Output section
if generate_button:
    if not content or content.strip() == '':
        st.warning("⚠️ Please enter some content to summarize.")
    else:
        # Show loading spinner
        with st.spinner("🔄 Generating summary... This may take a few seconds."):
            try:
                # Initialize summarizer
                summarizer = BedrockSummarizer()
                
                # Generate summary
                result = summarizer.summarize(content, max_points)
                
                # Display results
                if result['status'] == 'success':
                    st.success("✅ Summary generated successfully!")
                    
                    # Display summary
                    st.subheader("Summary")
                    st.markdown(result['summary'])
                    
                    # Display metadata
                    col1, col2 = st.columns(2)
                    with col1:
                        if result['tokens_used']:
                            st.metric("Tokens Used", result['tokens_used'])
                    with col2:
                        if result['processing_time']:
                            st.metric("Processing Time", f"{result['processing_time']:.2f}s")
                    
                else:
                    # Display error
                    st.error(f"❌ Error: {result['error_message']}")
                    
                    # Provide helpful suggestions based on error type
                    error_msg = result['error_message'].lower()
                    if 'authentication' in error_msg or 'credentials' in error_msg:
                        st.info("""
                        **💡 Tip:** Make sure your AWS credentials are properly configured:
                        - Set environment variables: `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
                        - Or configure AWS credentials file at `~/.aws/credentials`
                        - Ensure your IAM user has `bedrock:InvokeModel` permission
                        """)
                    elif 'size' in error_msg or 'limit' in error_msg:
                        st.info("**💡 Tip:** Try reducing the content size to under 50KB.")
                    elif 'rate' in error_msg:
                        st.info("**💡 Tip:** You've hit the rate limit. Please wait a moment and try again.")
                    
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")
                logger.error(f"Streamlit app error: {str(e)}")

# Sidebar with information
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This application uses **Amazon Bedrock's Claude 3 Sonnet** model to generate 
    intelligent summaries of your content.
    
    **Features:**
    - Accepts up to 50KB of text
    - Generates 3-5 concise bullet points
    - Preserves technical accuracy
    - Fast processing (2-5 seconds)
    
    **Supported Content Types:**
    - News articles
    - Blog posts
    - Technical documentation
    - Research papers
    - Meeting notes
    """)
    
    st.divider()
    
    st.header("🔧 Configuration")
    st.markdown("""
    **AWS Credentials Required:**
    - AWS Access Key ID
    - AWS Secret Access Key
    - Region: us-east-1 (default)
    
    **IAM Permissions:**
    - `bedrock:InvokeModel`
    """)
    
    st.divider()
    
    st.markdown("**Model:** Claude 3 Sonnet")
    st.markdown("**Temperature:** 0.3 (factual)")
    st.markdown("**Max Tokens:** 1024")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.9em;'>
    Powered by Amazon Bedrock | Built with Streamlit
</div>
""", unsafe_allow_html=True)
