import boto3
import os
from uuid import uuid4
from botocore.exceptions import NoCredentialsError, ClientError

# ✅ Read environment variables
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

# ✅ Debug logs (IMPORTANT for ECS logs)
print("🔍 AWS_REGION:", AWS_REGION)
print("🔍 S3_BUCKET_NAME:", BUCKET_NAME)

# ✅ Create S3 client
s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION
)


def upload_file(file_obj, filename: str):
    try:
        # 🚨 Step 1 — Validate environment
        if not BUCKET_NAME:
            print("❌ ERROR: S3_BUCKET_NAME is missing")
            return None

        # 🚨 Step 2 — Validate file object
        if file_obj is None:
            print("❌ ERROR: File object is None")
            return None

        # 🚨 Step 3 — Handle filename safely
        if not filename or not isinstance(filename, str):
            print("⚠️ WARNING: Invalid filename, using default")
            filename = "audio.wav"

        # ✅ Step 4 — Generate unique filename
        unique_filename = f"{uuid4()}_{filename}"

        print("⬆️ Uploading file:", unique_filename)

        # ✅ Step 5 — Upload to S3
        s3_client.upload_fileobj(
            file_obj,
            BUCKET_NAME,
            unique_filename,
            ExtraArgs={
                "ContentType": "application/octet-stream"
            },
        )

        # ✅ Step 6 — Generate file URL
        file_url = f"https://{BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{unique_filename}"

        print("✅ Upload successful:", file_url)

        return file_url

    except NoCredentialsError:
        print("❌ AWS credentials not available (IAM role issue)")
        return None

    except ClientError as e:
        print("❌ AWS Client Error:", e.response["Error"]["Message"])
        return None

    except Exception as e:
        print("❌ S3 Upload Error:", str(e))
        return None