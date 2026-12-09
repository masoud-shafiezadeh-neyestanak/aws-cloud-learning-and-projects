# Project Screenshots

This directory contains visual evidence of the deployment and testing activities for the Serverless Image Processing project.

## Phase 1 — Initial S3 Image Processing

### Original and Thumbnail Images

![Phase 1 S3 Original and Thumbnail Images](01-s3-originals-and-thumbnails.png)

**Description:**

This screenshot demonstrates the initial image-processing workflow:

- The original image is stored under the `originals/` prefix.
- S3 ObjectCreated events trigger the Lambda function.
- The generated thumbnail is stored under the `thumbnails/` prefix.

**Observed test result:**

| Metric | Original | Thumbnail |
|---|---:|---:|
| File name | `beach.jpg` | `beach.jpg` |
| File size | 85.8 KB | 14.3 KB |

**Result:** Approximately 83.3% file-size reduction.

---

## Phase 2 — S3, Lambda, and DynamoDB Integration

**Test date:** December 9, 2026

**Test image:** `phase2-test-20261209.jpg`

### 1. Original Image Stored in S3

![Phase 2 S3 Original Object](01-phase2-s3-original-object.png)

**Description:**

Shows the original JPEG object stored under the `originals/` prefix, including its file type, size, and S3 object properties.

### 2. Processed Thumbnail Stored in S3

![Phase 2 S3 Thumbnail Object](02-phase2-s3-thumbnail-object.png)

**Description:**

Shows the generated thumbnail stored under the `thumbnails/` prefix after successful Lambda image processing.

### 3. Image Metadata Stored in DynamoDB

![Phase 2 DynamoDB Metadata Item](03-phase2-dynamodb-metadata-item.png)

**Description:**

Shows the metadata item written to the `serverless-image-metadata` table.

The recorded attributes include:

- Deterministic `image_id`.
- Original and thumbnail object keys.
- Original and thumbnail file sizes.
- Original and thumbnail dimensions.
- Image format and content type.
- UTC processing timestamp.
- Processing status: `COMPLETED`.

### 4. Successful Lambda Execution in CloudWatch

![Phase 2 CloudWatch Successful Invocation](04-phase2-cloudwatch-successful-invocation.png)

**Description:**

Shows the application log messages confirming:

- Original image processing started.
- JPEG format was detected.
- Thumbnail creation succeeded.
- Metadata was saved to DynamoDB.
- The invocation completed with `Processed: 1; skipped: 0`.

## Phase 2 — Recorded Test Results

| Measurement | Original | Thumbnail |
|---|---:|---:|
| Format | JPEG | JPEG |
| Dimensions | 800 × 583 px | 300 × 219 px |
| File size | 110,985 bytes | 17,730 bytes |

**Observed file-size reduction:** Approximately 84.0%.

The test confirms the successful S3-to-Lambda-to-DynamoDB workflow for the tested JPEG image.

Additional image formats and production-scale scenarios remain candidates for future testing.

---

*These screenshots are supporting evidence for the implementation and test results documented in the project README and testing documentation.*
