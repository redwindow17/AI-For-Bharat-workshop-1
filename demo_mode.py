"""
Demo Mode - Simulated Content Summarizer (No AWS Required)

This demonstrates the application functionality without requiring AWS credentials.
"""

import streamlit as st
import time
import random

# Page configuration
st.set_page_config(
    page_title="Bedrock Content Summarizer (Demo Mode)",
    page_icon="📝",
    layout="centered"
)

# Demo mode banner
st.warning("⚠️ **DEMO MODE** - Using simulated AI responses (No AWS required)")

# Title and description
st.title("📝 Bedrock Content Summarizer")
st.markdown("""
Generate concise summaries of lengthy content. This demo simulates the AI summarization
without requiring AWS credentials.
""")

# Divider
st.divider()

# Input section
st.subheader("Input Content")
content = st.text_area(
    label="Paste your content here",
    placeholder="Enter the text you want to summarize...",
    height=200,
    help="Paste articles, blog posts, documentation, or any text content."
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
generate_button = st.button("🚀 Generate Summary (Demo)", type="primary", use_container_width=True)

def generate_demo_summary(content, num_points):
    """Generate a simulated summary"""
    
    # Simulate processing time
    time.sleep(random.uniform(1.5, 2.5))
    
    # Extract some key phrases from content
    words = content.split()
    
    if len(words) < 20:
        return [
            "Content is relatively short",
            "Main topic appears to be introductory",
            "Additional context would improve summary quality"
        ]
    
    # Generate demo bullet points
    summaries = [
        f"The content discusses {words[random.randint(0, min(10, len(words)-1))]} and related concepts",
        f"Key focus areas include {words[random.randint(10, min(30, len(words)-1))]} and implementation details",
        f"The document emphasizes {words[random.randint(20, min(50, len(words)-1))]} as a central theme",
        f"Important considerations mentioned: {words[random.randint(30, min(70, len(words)-1))]} and best practices",
        f"Concludes with insights about {words[random.randint(40, min(len(words)-1, 100))]} and future directions"
    ]
    
    return summaries[:num_points]

# Output section
if generate_button:
    if not content or content.strip() == '':
        st.warning("⚠️ Please enter some content to summarize.")
    else:
        # Show loading spinner
        with st.spinner("🔄 Generating demo summary..."):
            try:
                # Generate demo summary
                summary_points = generate_demo_summary(content, max_points)
                
                # Display results
                st.success("✅ Demo summary generated!")
                
                # Display summary
                st.subheader("Summary")
                for i, point in enumerate(summary_points, 1):
                    st.markdown(f"- {point}")
                
                # Display metadata
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Tokens Used", random.randint(150, 300))
                with col2:
                    st.metric("Processing Time", f"{random.uniform(1.5, 2.5):.2f}s")
                
                st.info("💡 **Note**: This is a demo simulation. Real summaries require AWS Bedrock access.")
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Sidebar with information
with st.sidebar:
    st.header("ℹ️ Demo Mode")
    st.markdown("""
    This is a **demonstration version** that simulates the AI summarization
    without requiring AWS credentials.
    
    **To use the real version:**
    1. Add a valid payment method to your AWS account
    2. Enable Bedrock model access
    3. Run: `streamlit run streamlit_app.py`
    
    **Current Issue:**
    Your AWS account needs a valid payment method to use Bedrock services.
    """)
    
    st.divider()
    
    st.header("🔧 Setup Required")
    st.markdown("""
    **Add Payment Method:**
    1. Go to [AWS Billing](https://console.aws.amazon.com/billing/home#/paymentmethods)
    2. Add credit/debit card
    3. Wait 10 minutes for verification
    4. Try again
    
    **Enable Model Access:**
    1. Go to [Bedrock Model Access](https://console.aws.amazon.com/bedrock/home#/modelaccess)
    2. Enable Claude 3 Sonnet
    3. Submit use case form
    """)

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.9em;'>
    Demo Mode - Simulated Responses | Built with Streamlit
</div>
""", unsafe_allow_html=True)
