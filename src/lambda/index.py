import boto3
import json
import urllib.parse

s3_client = boto3.client('s3', endpoint_url='http://localhost.localstack.cloud:4566', region_name='us-east-1')
sqs_client = boto3.client('sqs', endpoint_url='http://localhost.localstack.cloud:4566', region_name='us-east-1')

def handler(event, context):
    for record in event['Records']:
        source_bucket = record['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(record['s3']['object']['key'], encoding='utf-8')
        target_bucket = "s3-finish"
        
        copy_source = {'Bucket': source_bucket, 'Key': key}
        
        try:
            s3_client.copy_object(CopySource=copy_source, Bucket=target_bucket, Key=key)
            print(f"[SUCCESS] Copied {key} from {source_bucket} to {target_bucket}")

            queue_url = "http://sqs.us-east-1.localhost.localstack.cloud:4566/000000000000/success-metadata-queue"
            
            message_payload = {
                "event": "FILE_COPIED_AUTOMATICALLY",
                "file_name": key,
                "origin_bucket": source_bucket,
                "destination_bucket": target_bucket
            }
            
            sqs_client.send_message(
                QueueUrl=queue_url,
                MessageBody=json.dumps(message_payload)
            )
            print(f"[SUCCESS] Message sent to SQS Queue")
            
        except Exception as e:
            print(f"[ERROR] Failed to process file {key}: {str(e)}")
            raise e