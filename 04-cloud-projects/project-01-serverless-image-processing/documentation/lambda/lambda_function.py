
import boto3
import json
import logging
from io import BytesIO
from urllib.parse import unquote_plus
from PIL import Image, ImageOps

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize S3 client
s3 = boto3.client("s3")

# Maximum thumbnail dimensions
MAX_SIZE = (300, 300)


def lambda_handler(event, context):

    for record in event["Records"]:

        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        # Process only original images
        if not key.startswith("originals/"):
            logger.info("Skipping object: %s", key)
            continue

        logger.info("Processing image: %s", key)

        # Download original image from S3
        response = s3.get_object(
            Bucket=bucket,
            Key=key
        )

        image_data = response["Body"].read()

        # Open image and process it
        with Image.open(BytesIO(image_data)) as image:

            # Save original image format BEFORE transformation
            image_format = image.format

            logger.info("Original image format: %s", image_format)

            if image_format not in ("JPEG", "PNG"):
                raise ValueError(
                    f"Unsupported image format: {image_format}"
                )

            # Correct image orientation using EXIF data
            image = ImageOps.exif_transpose(image)

            # Resize image while preserving aspect ratio
            image.thumbnail(
                MAX_SIZE,
                Image.Resampling.LANCZOS
            )

            output_buffer = BytesIO()

            # Save JPEG thumbnail
            if image_format == "JPEG":

                if image.mode not in ("RGB", "L"):
                    image = image.convert("RGB")

                image.save(
                    output_buffer,
                    format="JPEG",
                    quality=85,
                    optimize=True
                )

                content_type = "image/jpeg"

            # Save PNG thumbnail
            else:

                image.save(
                    output_buffer,
                    format="PNG",
                    optimize=True
                )

                content_type = "image/png"

        # Create thumbnail object key
        filename = key.split("/")[-1]
        thumbnail_key = f"thumbnails/{filename}"

        # Upload resized image to S3
        s3.put_object(
            Bucket=bucket,
            Key=thumbnail_key,
            Body=output_buffer.getvalue(),
            ContentType=content_type
        )

        logger.info(
            "Thumbnail successfully created: %s",
            thumbnail_key
        )

    return {
        "statusCode": 200,
        "body": json.dumps(
            "Image processing completed successfully"
        )
    }
