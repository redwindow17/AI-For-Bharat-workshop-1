"""
Test script to verify AWS credentials and Bedrock access
"""

import os
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Load environment variables
load_dotenv()

def test_credentials():
    """Test AWS credentials and Bedrock access"""
    
    print("=" * 70)
    print("AWS Credentials Test")
    print("=" * 70)
    print()
    
    # Check if credentials are loaded
    access_key = os.getenv('AWS_ACCESS_KEY_ID')
    secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    
    if not access_key or not secret_key:
        print("❌ ERROR: AWS credentials not found in .env file")
        print()
        print("Please ensure your .env file contains:")
        print("  AWS_ACCESS_KEY_ID=your_key")
        print("  AWS_SECRET_ACCESS_KEY=your_secret")
        print("  AWS_DEFAULT_REGION=us-east-1")
        return False
    
    print(f"✅ Credentials loaded from .env")
    print(f"   Access Key: {access_key[:8]}..." if access_key else "   Access Key: Not found")
    print(f"   Region: {region}")
    print()
    
    # Test AWS connection
    print("Testing AWS connection...")
    try:
        # Create Bedrock client
        client = boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )
        
        print("✅ Successfully created Bedrock client")
        print()
        
        # Try to list available models (this will verify permissions)
        print("Testing Bedrock access...")
        
        # Try a simple invoke with minimal content
        test_request = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 100,
            "temperature": 0.3,
            "messages": [
                {
                    "role": "user",
                    "content": "Say 'Hello' in one word."
                }
            ]
        }
        
        import json
        response = client.invoke_model(
            modelId='anthropic.claude-3-sonnet-20240229-v1:0',
            body=json.dumps(test_request)
        )
        
        # Parse response
        response_body = json.loads(response['body'].read())
        result_text = response_body['content'][0]['text']
        
        print("✅ Successfully invoked Bedrock model!")
        print(f"   Test response: {result_text}")
        print()
        print("=" * 70)
        print("🎉 All tests passed! Your credentials are working correctly.")
        print("=" * 70)
        print()
        print("You can now run the application:")
        print("  streamlit run streamlit_app.py")
        print()
        return True
        
    except NoCredentialsError:
        print("❌ ERROR: No AWS credentials found")
        print("   Please configure your credentials in .env file")
        return False
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        
        print(f"❌ ERROR: AWS API Error")
        print(f"   Code: {error_code}")
        print(f"   Message: {error_message}")
        print()
        
        if error_code == 'AccessDeniedException':
            print("💡 This means your credentials are valid but lack permissions.")
            print("   Please ensure your IAM user/role has 'bedrock:InvokeModel' permission.")
            print()
            print("   Required IAM policy:")
            print("   {")
            print('     "Effect": "Allow",')
            print('     "Action": ["bedrock:InvokeModel"],')
            print('     "Resource": "arn:aws:bedrock:*::foundation-model/*"')
            print("   }")
        elif error_code == 'UnrecognizedClientException':
            print("💡 Your credentials appear to be invalid.")
            print("   Please check your AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
        
        return False
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    test_credentials()
