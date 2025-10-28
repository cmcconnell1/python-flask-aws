"""
AWS Lambda function for API Gateway integration.

Handles API requests through API Gateway using Lambda proxy integration.
"""

import json
import os
from typing import Dict, Any


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Handle API Gateway requests.

    Args:
        event: Lambda event object from API Gateway
        context: Lambda context object

    Returns:
        API Gateway proxy response
    """
    try:
        # Parse request
        http_method = event.get('httpMethod')
        path = event.get('path')
        query_params = event.get('queryStringParameters', {})
        body = event.get('body')

        print(f"Request: {http_method} {path}")

        # Route handling
        if path == '/api/lambda/health':
            return create_response(200, {
                'status': 'healthy',
                'message': 'Lambda function is operational',
                'environment': os.getenv('ENVIRONMENT', 'development')
            })

        elif path == '/api/lambda/process':
            if http_method != 'POST':
                return create_response(405, {
                    'error': 'Method not allowed'
                })

            request_data = json.loads(body) if body else {}

            # Process the request
            result = process_data(request_data)

            return create_response(200, {
                'message': 'Data processed successfully',
                'result': result
            })

        else:
            return create_response(404, {
                'error': 'Not found'
            })

    except json.JSONDecodeError:
        return create_response(400, {
            'error': 'Invalid JSON in request body'
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        return create_response(500, {
            'error': 'Internal server error',
            'message': str(e)
        })


def process_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process incoming data.

    Args:
        data: Input data to process

    Returns:
        Processed result
    """
    # Example processing logic
    processed = {
        'input_keys': list(data.keys()),
        'processed_at': 'timestamp',
        'status': 'completed'
    }

    return processed


def create_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create API Gateway proxy response.

    Args:
        status_code: HTTP status code
        body: Response body dictionary

    Returns:
        API Gateway formatted response
    """
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,Authorization',
            'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
        },
        'body': json.dumps(body)
    }
