# Project 01 — Serverless Image Processing System

## 1. Project Overview

This project demonstrates an event-driven, serverless image-processing workflow built with Amazon Web Services (AWS).

The solution was implemented in two phases:

- **Phase 1:** Automatically resize and optimize images uploaded to Amazon S3 using AWS Lambda and the Python Pillow library.
- **Phase 2:** Extend the workflow by storing structured image-processing metadata in Amazon DynamoDB.

**Current status:** Phase 1 and the Phase 2 extension are deployed. The Phase 2 S3-to-Lambda-to-DynamoDB workflow passed an end-to-end JPEG test on December 9, 2026. The test confirmed thumbnail creation in S3, metadata storage in DynamoDB, and successful execution in CloudWatch.

The project provides practical experience with serverless architecture, event-driven processing, object storage, database integration, IAM least-privilege permissions, deployment packaging, and cloud monitoring.

## 2. Business Objective

The objective is to automate image resizing and maintain structured metadata about processed images without operating dedicated image-processing servers.

Key objectives:

- Automatically process images after upload.
- Reduce image dimensions and file size.
- Store original and processed images separately.
- Use managed AWS services instead of maintaining servers.
- Apply least-privilege access controls.
- Store image-processing metadata in a structured database.
- Build a cost-conscious, event-driven serverless workflow.

## 3. Deployed Architecture

### 3.1 Current Phase 2 Architecture

The deployed workflow is:

1. A user uploads an image to the `originals/` prefix in Amazon S3.
2. The S3 `ObjectCreated` event notification invokes the existing Lambda function.
3. Lambda retrieves the original image from S3.
4. Python and Pillow correct EXIF orientation, resize the image, and optimize the output.
5. Lambda uploads the thumbnail to the `thumbnails/` prefix.
6. After the thumbnail upload succeeds, Lambda writes image metadata to Amazon DynamoDB.
7. Amazon CloudWatch Logs records processing and metadata-storage events; Lambda metrics provide execution information.

**Current architecture flow:**

`User → Amazon S3 (originals/) → S3 ObjectCreated Event → AWS Lambda + Pillow → Amazon S3 (thumbnails/)`

`AWS Lambda → Amazon DynamoDB (Image Metadata)`

`AWS Lambda → Amazon CloudWatch Logs and Metrics`

The S3 event notification is filtered by the `originals/` prefix. The Lambda code also checks the object key and skips objects outside that prefix, helping prevent recursive processing of generated thumbnails.

**Architecture documentation:** [View Architecture](architecture/architecture.md)

## 4. AWS Services and Technologies

| Service / Technology | Purpose | Status |
|---|---|---|
| Amazon S3 | Stores original and processed images | Deployed and tested |
| AWS Lambda | Executes image processing and metadata storage | Phase 2 deployed and tested |
| AWS IAM | Controls access to S3, DynamoDB, and CloudWatch Logs | Configured |
| Amazon CloudWatch | Stores execution logs and Lambda metrics | Verified during Phase 2 test |
| Amazon DynamoDB | Stores image-processing metadata | Deployed and tested |
| Python 3.12 | Implements processing logic | Used by Lambda |
| Pillow 12.2.0 | Resizes and processes images | Packaged for Lambda and tested with JPEG |
| Boto3 | Provides access to AWS services from Python | Used by the Lambda runtime |

## 5. Key Implementation Details

### 5.1 Image Processing

The Lambda implementation includes:

- Maximum thumbnail dimensions: `300 × 300` pixels.
- Supported formats in the application code: JPEG and PNG.
- Aspect-ratio-preserving thumbnail generation.
- No image upscaling.
- EXIF orientation correction.
- JPEG output optimization with quality set to 85.
- PNG optimization.
- Separate S3 prefixes for original and processed images.
- S3 event filtering using the `originals/` prefix.
- Application-level checks that skip keys outside `originals/` and folder markers.

### 5.2 DynamoDB Metadata Integration

The Phase 2 implementation writes metadata to the `serverless-image-metadata` table after the thumbnail has been uploaded successfully.

Each item includes:

- Source S3 bucket and original object key.
- Processed thumbnail object key.
- Original and processed image sizes in bytes.
- Image format and content type.
- Original and thumbnail dimensions.
- UTC processing timestamp.
- Processing status.

The DynamoDB table uses `image_id` as its String partition key.

A deterministic SHA-256 identifier is generated from the source bucket name and object key. Reprocessing the same source bucket/key therefore addresses the same DynamoDB item and updates it instead of creating another item with a different identifier. This design does not retain a history of previous versions of an overwritten S3 object.

### 5.3 Runtime Configuration

| Setting | Value |
|---|---|
| Lambda function | `image-resizer-function` |
| Runtime | Python 3.12 |
| Handler | `lambda_function.lambda_handler` |
| Architecture | x86_64 |
| Memory | 256 MB |
| Timeout | 10 seconds |
| Ephemeral storage | 512 MB |
| Environment variable | `METADATA_TABLE_NAME=serverless-image-metadata` |

## 6. Security Considerations

The project follows the principle of least privilege.

The Lambda execution role is `image-resizer-function-role-wyyezp51`.

### Amazon S3

- `s3:GetObject` is restricted to the `originals/*` prefix.
- `s3:PutObject` is restricted to the `thumbnails/*` prefix.

### Amazon DynamoDB

- `dynamodb:PutItem` is restricted to the `serverless-image-metadata` table.
- The current implementation does not require DynamoDB read, scan, or delete permissions.

### Additional Security Configurations

- S3 Block Public Access is enabled.
- Default server-side encryption is configured for the bucket.
- A dedicated Lambda execution role is used.
- Lambda invocation permission is scoped to the designated S3 bucket and source account.
- No long-term AWS credentials are embedded in the application code.

**Security documentation:** [IAM Permissions](documentation/01-iam-permissions.md)

## 7. End-to-End Test Results

### 7.1 Phase 1 Baseline Test

An earlier Phase 1 test using `beach.jpg` produced the following example result:

| Metric | Original | Thumbnail |
|---|---:|---:|
| File size | 85.8 KB | 14.3 KB |

The observed file-size reduction was approximately 83.3%.

### 7.2 Phase 2 Integration Test — December 9, 2026

A new JPEG image was uploaded to the `originals/` prefix:

`originals/phase2-test-20261209.jpg`

The S3 event invoked the deployed Lambda function. The image was resized and stored under `thumbnails/`, and a metadata item was written to DynamoDB.

**Observed image results:**

| Measurement | Original | Thumbnail |
|---|---:|---:|
| Object key | `originals/phase2-test-20261209.jpg` | `thumbnails/phase2-test-20261209.jpg` |
| Dimensions | 800 × 583 px | 300 × 219 px |
| Size | 110,985 bytes | 17,730 bytes |
| Format | JPEG | JPEG |

The file-size reduction was approximately **84.0%**.

**DynamoDB verification:**

- Table: `serverless-image-metadata`
- Partition key: `image_id` (String)
- Item status: `COMPLETED`
- Original and thumbnail keys matched the S3 objects.
- Original and thumbnail dimensions and byte sizes were recorded.
- `processed_at` contained a UTC timestamp.

**CloudWatch verification:**

The selected invocation showed the expected application log messages:

- `Processing image: ...`
- `Original image format: JPEG`
- `Thumbnail successfully created: ...`
- `Image metadata saved to DynamoDB table ...`
- `Invocation completed. Processed: 1; skipped: 0`

Observed Lambda execution metrics for this invocation:

| Metric | Observed value |
|---|---:|
| Invocations in selected test window | 1 |
| Errors | 0 |
| Success rate | 100% |
| Throttles | 0 |
| Duration | 1,205.25 ms |
| Billed duration | 1,838 ms |
| Initialization duration | 631.88 ms |
| Configured memory | 256 MB |
| Maximum memory used | 113 MB |

These measurements describe the single observed test invocation; they are not a performance benchmark across different image sizes or workloads.

**Detailed test evidence:** [Testing and Troubleshooting](documentation/03-testing-and-troubleshooting.md)

## 8. Troubleshooting and Lessons Learned

During an earlier test, the Lambda function returned:

`ValueError: Unsupported image format: None`

The issue occurred because the original image format was accessed after applying the EXIF orientation transformation. The implementation was corrected by capturing `source_image.format` before calling `ImageOps.exif_transpose()`.

The Phase 2 deployment also required a Linux-compatible Pillow wheel because the package was prepared on a Windows machine for the Linux Lambda runtime. The resulting ZIP was checked to confirm that `lambda_function.py` and `PIL/__init__.py` were both located at the archive root.

These troubleshooting activities provided practical experience with image metadata, dependency packaging, Lambda deployment structure, IAM permissions, database integration, and CloudWatch log analysis.

## 9. Deployment Documentation

The deployment and update procedure uses the AWS Management Console and a local Windows development environment. The existing Lambda function, S3 bucket, event notification, IAM role, and DynamoDB table are reused; the Phase 2 update does not require creating duplicate resources.

[Deployment Guide](documentation/02-deployment-guide.md)

## 10. Scope and Future Enhancements

### Current Deployed Implementation

- Amazon S3 and S3 event notifications.
- AWS Lambda with Python 3.12 and Pillow.
- Thumbnail generation under `thumbnails/`.
- DynamoDB metadata storage.
- IAM least-privilege permissions.
- CloudWatch Logs and Lambda metrics.

### Additional Testing and Potential Enhancements

The December 9, 2026 end-to-end test covered one JPEG image. Further validation could include:

- Testing PNG images.
- Testing images with EXIF orientation metadata.
- Testing unsupported and corrupted image files.
- Testing larger images and memory/timeout behavior.
- Testing repeated delivery or reprocessing of the same S3 key.
- Adding structured error handling and monitoring alarms.
- Introducing Infrastructure as Code using AWS CloudFormation or Terraform.
- Adding automated tests and a CI/CD pipeline.
- Supporting additional image formats or configurable thumbnail sizes.

## 11. Project Structure

```text
project-01-serverless-image-processing/
│
├── README.md
│
├── architecture/
│   └── architecture.md
│
├── lambda/
│   ├── lambda_function.py
│   └── requirements.txt
│
├── documentation/
│   ├── 01-iam-permissions.md
│   ├── 02-deployment-guide.md
│   └── 03-testing-and-troubleshooting.md
│
└── screenshots/
    ├── README.md
    └── 01-s3-originals-and-thumbnails.png
```

The local deployment package (`lambda-package/` and `lambda-deployment-package.zip`) is generated during deployment preparation and is not part of the source-code structure shown above.

## 12. Project Status

**Project:** Serverless Image Processing System

**Phase 1:** Successfully implemented and tested.

**Phase 2:** Deployed and passed an end-to-end JPEG integration test on December 9, 2026, including S3 thumbnail storage, DynamoDB metadata storage, and CloudWatch verification.

**Project Type:** Hands-on AWS Serverless Cloud Project

**Primary Learning Areas:**

- Serverless Architecture
- Event-Driven Computing
- AWS Lambda
- Amazon S3
- Amazon DynamoDB
- AWS IAM
- Cloud Monitoring
- Python Dependency Packaging and Deployment

---

*This project is part of an ongoing AWS Cloud Learning and Projects portfolio.*
