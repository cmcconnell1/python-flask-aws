"""
AWS Lambda function for image processing.

Triggered by S3 events when images are uploaded.
Processes images and stores metadata.
"""

import json
import boto3
from typing import Dict, Any

s3_client = boto3.client('s3')


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Process S3 event for uploaded images.

    Args:
        event: Lambda event object containing S3 event data
        context: Lambda context object

    Returns:
        Response with processing status
    """
    try:
        # Extract S3 bucket and key from event
        for record in event.get('Records', []):
            bucket = record['s3']['bucket']['name']
            key = record['s3']['object']['key']

            print(f"Processing image: s3://{bucket}/{key}")

            # Get image metadata
            response = s3_client.head_object(Bucket=bucket, Key=key)
            metadata = {
                'size': response['ContentLength'],
                'content_type': response['ContentType'],
                'last_modified': response['LastModified'].isoformat()
            }

            print(f"Image metadata: {json.dumps(metadata)}")

            # Here you would typically:
            # 1. Download the image
            # 2. Process it (resize, compress, etc.)
            # 3. Upload processed versions back to S3
            # 4. Store metadata in database
            # 5. Send notifications

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Image processed successfully',
                'processed_count': len(event.get('Records', []))
            })
        }

    except Exception as e:
        print(f"Error processing image: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Error processing image',
                'error': str(e)
            })
        }
