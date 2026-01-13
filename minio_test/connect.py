#!/usr/bin/env python3
import boto3
from botocore.exceptions import NoCredentialsError, ClientError

# MinIO (S3-compatible) connection details
MINIO_ENDPOINT = "http://localhost:9000"   # Or "http://minio:9000" if inside Docker network
ACCESS_KEY = "minioadmin"
SECRET_KEY = "minioadmin"
BUCKET_NAME = "airflow"

def connect_minio():
    """Create a boto3 S3 client for MinIO."""
    s3_client = boto3.client(
        "s3",
        endpoint_url=MINIO_ENDPOINT,
        aws_access_key_id=ACCESS_KEY,
        aws_secret_access_key=SECRET_KEY,
        region_name="us-east-1"  # MinIO doesn’t enforce regions, but boto3 expects one
    )
    return s3_client

def create_bucket(s3_client):
    """Create a bucket if it doesn't exist."""
    try:
        s3_client.head_bucket(Bucket=BUCKET_NAME)
        print(f"✅ Bucket '{BUCKET_NAME}' already exists")
    except ClientError:
        s3_client.create_bucket(Bucket=BUCKET_NAME)
        print(f"🪣 Created bucket '{BUCKET_NAME}'")

def upload_file(s3_client, file_path, object_name):
    """Upload a file to MinIO."""
    try:
        s3_client.upload_file(file_path, BUCKET_NAME, object_name)
        print(f"⬆️ Uploaded {file_path} → {BUCKET_NAME}/{object_name}")
    except FileNotFoundError:
        print("❌ File not found.")
    except NoCredentialsError:
        print("❌ Invalid credentials.")

def list_objects(s3_client):
    """List all objects in the bucket."""
    response = s3_client.list_objects_v2(Bucket=BUCKET_NAME)
    if "Contents" in response:
        print("📦 Objects in bucket:")
        for obj in response["Contents"]:
            print(f"  - {obj['Key']} (size: {obj['Size']} bytes)")
    else:
        print("📂 Bucket is empty.")

def download_file(s3_client, object_name, file_path):
    """Download a file from MinIO."""
    try:
        s3_client.download_file(BUCKET_NAME, object_name, file_path)
        print(f"⬇️ Downloaded {BUCKET_NAME}/{object_name} → {file_path}")
    except ClientError as e:
        print(f"❌ Download failed: {e}")

if __name__ == "__main__":
    s3 = connect_minio()
    create_bucket(s3)

    # Example usage
    upload_file(s3, "example.txt", "example.txt")
    list_objects(s3)
    download_file(s3, "example.txt", "downloaded_example.txt")
