import boto3
import hashlib
import json
import logging
import os
from datetime import datetime, timezone
from io import BytesIO
from urllib.parse import unquote_plus

from PIL import Image, ImageOps

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients/resources outside the handler so Lambda can reuse them
# across warm invocations.
s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")

# Maximum thumbnail dimensions
MAX_SIZE = (300, 300)


def lambda_handler(event, context):
    """Resize images uploaded under originals/ and store metadata in DynamoDB."""

    table_name = os.environ.get("METADATA_TABLE_NAME")
    if not table_name:
        raise RuntimeError("The METADATA_TABLE_NAME environment variable is not set.")

    metadata_table = dynamodb.Table(table_name)
    processed_count = 0
    skipped_count = 0

    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        # Process only original images to prevent recursive processing.
        if not key.startswith("originals/"):
            logger.info("Skipping object outside originals/ prefix: %s", key)
            skipped_count += 1
            continue

        # Ignore an S3 folder marker if one is ever delivered as an event.
        relative_key = key[len("originals/"):]
        if not relative_key or relative_key.endswith("/"):
            logger.info("Skipping empty key or folder marker: %s", key)
            skipped_count += 1
            continue

        logger.info("Processing image: s3://%s/%s", bucket, key)

        # Download the original image from S3.
        response = s3.get_object(Bucket=bucket, Key=key)
        image_data = response["Body"].read()
        original_size_bytes = int(response.get("ContentLength", len(image_data)))

        # Open and process the image.
        with Image.open(BytesIO(image_data)) as source_image:
            # Capture the format before EXIF orientation transformation.
            image_format = source_image.format
            logger.info("Original image format: %s", image_format)

            if image_format not in ("JPEG", "PNG"):
                raise ValueError(f"Unsupported image format: {image_format}")

            # Apply EXIF orientation before recording display dimensions/resizing.
            image = ImageOps.exif_transpose(source_image)
            original_width, original_height = image.size

            # Resize while preserving aspect ratio; no upscaling is performed.
            image.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)
            thumbnail_width, thumbnail_height = image.size

            output_buffer = BytesIO()

            if image_format == "JPEG":
                if image.mode not in ("RGB", "L"):
                    image = image.convert("RGB")

                image.save(
                    output_buffer,
                    format="JPEG",
                    quality=85,
                    optimize=True,
                )
                content_type = "image/jpeg"
            else:
                image.save(
                    output_buffer,
                    format="PNG",
                    optimize=True,
                )
                content_type = "image/png"

        thumbnail_data = output_buffer.getvalue()

        # Preserve any subfolder structure under originals/ to avoid filename
        # collisions when different folders contain the same filename.
        thumbnail_key = f"thumbnails/{relative_key}"

        # First, store the processed image in S3.
        s3.put_object(
            Bucket=bucket,
            Key=thumbnail_key,
            Body=thumbnail_data,
            ContentType=content_type,
        )

        logger.info("Thumbnail successfully created: s3://%s/%s", bucket, thumbnail_key)

        # Use a deterministic ID for the bucket + source object key. Reprocessing
        # the same S3 object updates its existing DynamoDB item instead of creating
        # a duplicate item with a new identifier.
        image_id = hashlib.sha256(f"{bucket}/{key}".encode("utf-8")).hexdigest()
        processed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

        metadata_item = {
            "image_id": image_id,
            "source_bucket": bucket,
            "original_key": key,
            "thumbnail_key": thumbnail_key,
            "original_size_bytes": original_size_bytes,
            "thumbnail_size_bytes": len(thumbnail_data),
            "content_type": content_type,
            "image_format": image_format,
            "original_width": original_width,
            "original_height": original_height,
            "thumbnail_width": thumbnail_width,
            "thumbnail_height": thumbnail_height,
            "processed_at": processed_at,
            "status": "COMPLETED",
        }

        # Write metadata only after the thumbnail upload has succeeded.
        # If this write fails, the exception is raised so the async invocation
        # can be retried; the deterministic image_id prevents duplicate items.
        metadata_table.put_item(Item=metadata_item)

        logger.info(
            "Image metadata saved to DynamoDB table %s for image_id %s",
            table_name,
            image_id,
        )
        processed_count += 1

    logger.info(
        "Invocation completed. Processed: %s; skipped: %s",
        processed_count,
        skipped_count,
    )

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "message": "Image processing completed successfully",
                "processed": processed_count,
                "skipped": skipped_count,
            }
        ),
    }
