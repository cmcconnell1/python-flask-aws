"""
AWS S3 service module.

Provides methods for uploading, downloading, and managing files in S3.
"""

from typing import Optional
import boto3
from botocore.exceptions import ClientError
from flask import current_app


class S3Service:
    """AWS S3 service for file storage operations."""

    def __init__(self):
        """Initialize S3 service with AWS configuration."""
        self.s3_client = boto3.client(
            "s3",
            region_name=current_app.config.get("AWS_REGION"),
            aws_access_key_id=current_app.config.get("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=current_app.config.get("AWS_SECRET_ACCESS_KEY")
        )
        self.bucket_name = current_app.config.get("S3_BUCKET_NAME")

    def upload_file(
        self,
        file_content: bytes,
        key: str,
        content_type: Optional[str] = None
    ) -> bool:
        """
        Upload file to S3 bucket.

        Args:
            file_content: File content as bytes
            key: S3 object key (path)
            content_type: MIME type of the file

        Returns:
            True if successful, False otherwise
        """
        try:
            extra_args = {}
            if content_type:
                extra_args["ContentType"] = content_type

            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=file_content,
                **extra_args
            )
            return True
        except ClientError as e:
            current_app.logger.error(f"S3 upload error: {str(e)}")
            return False

    def download_file(self, key: str) -> Optional[bytes]:
        """
        Download file from S3 bucket.

        Args:
            key: S3 object key (path)

        Returns:
            File content as bytes if successful, None otherwise
        """
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=key
            )
            return response["Body"].read()
        except ClientError as e:
            current_app.logger.error(f"S3 download error: {str(e)}")
            return None

    def delete_file(self, key: str) -> bool:
        """
        Delete file from S3 bucket.

        Args:
            key: S3 object key (path)

        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
            return True
        except ClientError as e:
            current_app.logger.error(f"S3 delete error: {str(e)}")
            return False

    def generate_presigned_url(
        self,
        key: str,
        expiration: int = 3600
    ) -> Optional[str]:
        """
        Generate a presigned URL for temporary access to an S3 object.

        Args:
            key: S3 object key (path)
            expiration: URL expiration time in seconds

        Returns:
            Presigned URL if successful, None otherwise
        """
        try:
            url = self.s3_client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket_name, "Key": key},
                ExpiresIn=expiration
            )
            return url
        except ClientError as e:
            current_app.logger.error(f"S3 presigned URL error: {str(e)}")
            return None

    def list_files(self, prefix: str = "") -> list:
        """
        List files in S3 bucket with optional prefix filter.

        Args:
            prefix: Key prefix to filter results

        Returns:
            List of file keys
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )

            if "Contents" not in response:
                return []

            return [obj["Key"] for obj in response["Contents"]]
        except ClientError as e:
            current_app.logger.error(f"S3 list error: {str(e)}")
            return []
