#!/usr/bin/env python3
"""
Test DigitalOcean Spaces connectivity and configuration
"""

import os
import json
from datetime import datetime
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError

load_dotenv()


def test_spaces_connection():
    """Test connection to DigitalOcean Spaces"""
    print("\n" + "=" * 60)
    print("  DIGITALOCEAN SPACES - CONNECTION TEST")
    print("=" * 60 + "\n")
    
    # Load configuration
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        spaces_config = config['spaces']
    except Exception as e:
        print(f"❌ Error loading config.json: {e}")
        return False
    
    # Check if enabled
    if not spaces_config.get('enabled', False):
        print("⚠️  Spaces upload is disabled in config.json")
        print("   Set 'enabled': true to enable Spaces upload")
        return False
    
    # Get credentials
    access_key = os.getenv('SPACES_ACCESS_KEY')
    secret_key = os.getenv('SPACES_SECRET_KEY')
    
    if not access_key or not secret_key:
        print("❌ Spaces credentials not found in .env file")
        print("   Required variables:")
        print("     - SPACES_ACCESS_KEY")
        print("     - SPACES_SECRET_KEY")
        return False
    
    print("✅ Credentials found")
    print(f"   Access Key: {access_key[:8]}...")
    
    # Initialize client
    try:
        bucket_name = spaces_config['bucket_name']
        region = spaces_config['region']
        
        print(f"\n📍 Target configuration:")
        print(f"   Bucket: {bucket_name}")
        print(f"   Region: {region}")
        print(f"   Endpoint: https://{region}.digitaloceanspaces.com")
        
        client = boto3.client(
            's3',
            endpoint_url=f"https://{region}.digitaloceanspaces.com",
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
        
        print("\n✅ Client initialized")
        
    except Exception as e:
        print(f"\n❌ Error initializing client: {e}")
        return False
    
    # Test bucket access
    try:
        print("\n🔍 Testing bucket access...")
        response = client.head_bucket(Bucket=bucket_name)
        print(f"✅ Successfully connected to bucket '{bucket_name}'")
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '404':
            print(f"❌ Bucket '{bucket_name}' not found")
        elif error_code == '403':
            print(f"❌ Access denied to bucket '{bucket_name}'")
        else:
            print(f"❌ Error accessing bucket: {error_code}")
        return False
    except Exception as e:
        print(f"❌ Error accessing bucket: {e}")
        return False
    
    # Test file upload
    try:
        print("\n📤 Testing file upload...")
        test_content = {
            "test": True,
            "timestamp": datetime.utcnow().isoformat() + 'Z',
            "message": "This is a test file from NBA Odds Fetcher"
        }
        
        test_filename = "test_upload.json"
        
        client.put_object(
            Bucket=bucket_name,
            Key=test_filename,
            Body=json.dumps(test_content, indent=2),
            ACL='public-read',
            ContentType='application/json'
        )
        
        url = f"https://{bucket_name}.{region}.digitaloceanspaces.com/{test_filename}"
        print(f"✅ Test file uploaded successfully!")
        print(f"   URL: {url}")
        
        # Test file deletion
        print("\n🗑️  Cleaning up test file...")
        client.delete_object(Bucket=bucket_name, Key=test_filename)
        print("✅ Test file deleted")
        
    except ClientError as e:
        print(f"❌ Upload failed: {e.response['Error']['Message']}")
        return False
    except Exception as e:
        print(f"❌ Upload failed: {e}")
        return False
    
    # List recent files
    try:
        print("\n📋 Recent files in bucket:")
        response = client.list_objects_v2(
            Bucket=bucket_name,
            MaxKeys=10
        )
        
        if 'Contents' in response and response['Contents']:
            for obj in response['Contents']:
                size_kb = obj['Size'] / 1024
                modified = obj['LastModified'].strftime('%Y-%m-%d %H:%M:%S')
                print(f"   - {obj['Key']} ({size_kb:.1f} KB) - {modified}")
        else:
            print("   (No files found)")
    
    except Exception as e:
        print(f"⚠️  Could not list files: {e}")
    
    print("\n" + "=" * 60)
    print("  ✅ ALL TESTS PASSED!")
    print("=" * 60)
    print("\nYour DigitalOcean Spaces is configured correctly.")
    print("The NBA odds fetcher will automatically upload files to:")
    print(f"  https://{bucket_name}.{region}.digitaloceanspaces.com/nba_odds.json")
    print(f"  https://{bucket_name}.{region}.digitaloceanspaces.com/nba_odds.min.json")
    
    return True


def main():
    """Main entry point"""
    try:
        success = test_spaces_connection()
        return 0 if success else 1
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    import sys
    sys.exit(main())

