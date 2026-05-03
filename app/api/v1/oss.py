import alibabacloud_oss_v2 as oss
from fastapi import APIRouter
from datetime import timedelta
import os
from app.common.logger import logger

router = APIRouter()

credentials_provider = oss.credentials.EnvironmentVariableCredentialsProvider()

cfg = oss.config.load_default()
cfg.credentials_provider = credentials_provider

cfg.region = 'ap-southeast-3'

client = oss.Client(cfg)

OSS_ENDPOINT = os.getenv("OSS_ENDPOINT", "oss-ap-southeast-3.aliyuncs.com")
OSS_BUCKET = os.getenv("OSS_BUCKET")

@router.get("/oss/presign")
def chat_endpoint(filename: str):
    try:
        if not OSS_BUCKET:
            logger.error("OSS_BUCKET not configured")
            return {
                "error": "OSS_BUCKET not configured",
                "uploadUrl": None
            }
        
        content_type_map = {
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'gif': 'image/gif',
            'webp': 'image/webp',
        }
        ext = filename.split('.')[-1].lower() if "." in filename else "jpg"
        content_type = content_type_map.get(ext, 'application/octet-stream')

        logger.info(f"Requesting presigned URL for bucket: {OSS_BUCKET}, file: {filename}")
        
        pre_result = client.presign(oss.PutObjectRequest(
            bucket=OSS_BUCKET,
            key=filename,
            content_type=content_type,
        ), expires=timedelta(seconds=3600))

        logger.info(f"Presign result type: {type(pre_result)}")
        logger.info(f"Presign result object: {pre_result}")
        
        # Extract URL from PresignResult object
        if hasattr(pre_result, 'url'):
            upload_url = pre_result.url
            logger.info(f"URL from presign.url: {upload_url}")
        elif pre_result is None:
            logger.error("Presign returned None")
            upload_url = None
        else:
            upload_url = str(pre_result)
        
        if isinstance(upload_url, str):
            upload_url = upload_url.strip('"')
        
        logger.info(f"Final upload_url type: {type(upload_url)}")
        logger.info(f"Final upload_url: {upload_url}")
        
        # Verify the URL is correct
        if upload_url and not upload_url.startswith('http'):
            logger.error(f"WARNING: URL doesn't start with http: {upload_url}")
        
        return {
            "uploadUrl": upload_url,
            "contentType": content_type,
            "accessUrl": f"https://{OSS_BUCKET}.{OSS_ENDPOINT}/{filename}"
        }
    except Exception as e:
        logger.error(f"Presign error: {str(e)}", exc_info=True)
        return {
            "error": str(e),
            "uploadUrl": None
        }