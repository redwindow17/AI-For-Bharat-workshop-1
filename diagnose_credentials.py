"""
Diagnostic script to troubleshoot AWS credential issues
"""

import os
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import json

# Load environment variables
load_dotenv()

def diagnose():
    """Diagnose credential issues"""
    
    print("=" * 70)
    print("AWS Credentials Diagnostic")
    print("=" * 70)
    print()
    
    # Step 1: Check environment variables
    print("Step 1: Checking environment variables...")
    access_key = os.getenv('AWS_ACCESS_KEY_ID')
    secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
    
    if access_key:
        print(f"✅ AWS_ACCESS_KEY_ID found: {access_key[:8]}...{access_key[-4:]}")
    else:
        print("❌ AWS_ACCESS_KEY_ID not found")
        
    if secret_key:
        print(f"✅ AWS_SECRET_ACCESS_KEY found: {secret_key[:4]}...{secret_key[-4:]}")
    else:
        print("❌ AWS_SECRET_ACCESS_KEY not found")
        
    print(f"✅ AWS_DEFAULT_REGION: {region}")
    print()
    
    if not access_key or not secret_key:
        print("❌ Missing credentials. Please check your .env file.")
        return
    
    # Step 2: Test STS (Security Token Service) to verify credentials
    print("Step 2: Verifying credentials with AWS STS...")
    try:
        sts_client = boto3.client('sts', region_name=region)
        identity = sts_client.get_caller_identity()
        
        print("✅ Credentials are VALID!")
        print(f"   Account: {identity['Account']}")
        print(f"   User ARN: {identity['Arn']}")
        print(f"   User ID: {identity['UserId']}")
        print()
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        print(f"❌ Credential verification FAILED")
        print(f"   Error: {error_code}")
        print(f"   Message: {e.response['Error']['Message']}")
        print()
        
        if error_code == 'InvalidClientTokenId':
            print("💡 The access key ID does not exist or is invalid.")
            print("   Please check your AWS_ACCESS_KEY_ID in .env file")
        elif error_code == 'SignatureDoesNotMatch':
            print("💡 The secret access key is incorrect.")
            print("   Please check your AWS_SECRET_ACCESS_KEY in .env file")
        
        print()
        print("To get new credentials:")
        print("1. Go to AWS Console: https://console.aws.amazon.com/")
        print("2. Navigate to IAM > Users > Your User > Security Credentials")
        print("3. Create a new access key")
        print("4. Update your .env file with the new credentials")
        return
        
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return
    
    # Step 3: Test Bedrock access
    print("Step 3: Testing Bedrock service access...")
    try:
        bedrock_client = boto3.client('bedrock-runtime', region_name=region)
        print("✅ Bedrock client created successfully")
        print()
        
        # Try to invoke model
        print("Step 4: Testing model invocation...")
        test_request = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 50,
            "temperature": 0.3,
            "messages": [{"role": "user", "content": "Say hello"}]
        }
        
        response = bedrock_client.invoke_model(
            modelId='anthropic.claude-3-sonnet-20240229-v1:0',
            body=json.dumps(test_request)
        )
        
        response_body = json.loads(response['body'].read())
        result = response_body['content'][0]['text']
        
        print("✅ Model invocation SUCCESSFUL!")
        print(f"   Response: {result}")
        print()
        print("=" * 70)
        print("🎉 ALL CHECKS PASSED! Your credentials are working.")
        print("=" * 70)
        print()
        print("If Streamlit still shows errors, try:")
        print("1. Stop the Streamlit app (Ctrl+C)")
        print("2. Restart it: streamlit run streamlit_app.py")
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_msg = e.response['Error']['Message']
        
        print(f"❌ Bedrock access FAILED")
        print(f"   Error: {error_code}")
        print(f"   Message: {error_msg}")
        print()
        
        if error_code == 'AccessDeniedException':
            print("💡 Your credentials work but lack Bedrock permissions.")
            print()
            print("Required IAM Policy:")
            print(json.dumps({
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Action": ["bedrock:InvokeModel"],
                    "Resource": "arn:aws:bedrock:*::foundation-model/*"
                }]
            }, indent=2))
            
        elif error_code == 'ResourceNotFoundException':
            print("💡 Model access not enabled for your account.")
            print()
            print("To enable:")
            print("1. Go to: https://console.aws.amazon.com/bedrock/home#/modelaccess")
            print("2. Click 'Manage model access'")
            print("3. Enable 'Anthropic Claude 3 Sonnet'")
            print("4. Submit the use case form")
            print("5. Wait for approval (usually instant)")
            
        elif error_code in ['InvalidClientTokenId', 'SignatureDoesNotMatch', 'UnrecognizedClientException']:
            print("💡 Your credentials appear to be invalid or expired.")
            print()
            print("To fix:")
            print("1. Go to AWS Console: https://console.aws.amazon.com/iam/")
            print("2. Create new access keys")
            print("3. Update your .env file")
            
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    diagnose()
