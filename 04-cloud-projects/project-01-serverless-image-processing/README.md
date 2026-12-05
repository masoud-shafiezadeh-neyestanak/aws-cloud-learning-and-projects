# Project 01 — Serverless Image Processing System

## 1. Project Overview

This project demonstrates an event-driven, serverless image-processing workflow built using Amazon Web Services (AWS).

The solution is designed in two phases:

- **Phase 1:** Automatically processes images uploaded to Amazon S3 using AWS Lambda and the Python Pillow library.
- **Phase 2:** Extends the workflow by storing image-processing metadata in Amazon DynamoDB.

The Phase 1 workflow has been successfully deployed and validated end to end.

The Phase 2 source code and supporting AWS configuration have been prepared. Deployment of the updated Lambda package and end-to-end validation of the DynamoDB integration are pending.

The project provides practical experience with serverless architecture, event-driven processing, IAM security, object storage, database integration, and cloud monitoring.

## 2. Business Objective

The objective is to automate image resizing and maintain structured metadata about processed images without requiring dedicated image-processing servers.

Key objectives:

- Automate image processing after upload.
- Reduce image dimensions and file size.
- Store original and processed images separately.
- Use managed AWS services instead of maintaining servers.
- Apply least-privilege access controls.
- Store image-processing metadata in a structured database as a Phase 2 enhancement.
- Build a scalable and cost-conscious serverless workflow.

## 3. Architecture

### 3.1 Phase 1 — Deployed Architecture

The currently deployed workflow is:

1. A user uploads an image to the `originals/` prefix in Amazon S3.
2. Amazon S3 detects the object creation event.
3. S3 invokes the configured AWS Lambda function.
4. Lambda retrieves the original image.
5. Python and Pillow resize and optimize the image.
6. Lambda uploads the processed image to the `thumbnails/` prefix.
7. Amazon CloudWatch Logs records execution information.

**Phase 1 Architecture Flow:**

`User → Amazon S3 → S3 Event Notification → AWS Lambda → Pillow → Amazon S3`

### 3.2 Phase 2 — Prepared Extension

Phase 2 extends the processing workflow by writing image metadata to Amazon DynamoDB after the thumbnail has been successfully uploaded.

**Phase 2 Target Architecture Flow:**

`User → Amazon S3 → S3 Event Notification → AWS Lambda → Pillow → Amazon S3`

`AWS Lambda → Amazon DynamoDB (Image Metadata)`

The updated Lambda source code includes the DynamoDB integration. The updated package has not yet been deployed to AWS, and the complete Phase 2 workflow remains subject to end-to-end testing.

**Architecture documentation:** [View Architecture](architecture/architecture.md)

## 4. AWS Services and Technologies

| Service / Technology | Purpose | Status |
|---|---|---|
| Amazon S3 | Stores original and processed images | Phase 1 deployed |
| AWS Lambda | Executes image processing automatically | Phase 1 deployed; Phase 2 update pending |
| AWS IAM | Controls service permissions | Configured for Phase 1 and Phase 2 |
| Amazon CloudWatch Logs | Provides execution logs and monitoring | Phase 1 deployed |
| Amazon DynamoDB | Stores image-processing metadata | Table and IAM permission prepared; integration testing pending |
| Python 3.12 | Implements processing logic | Implemented |
| Pillow | Resizes and processes images | Implemented |
| Boto3 | Provides access to AWS services from Python | Used in Phase 2 source code |

## 5. Key Implementation Details

### 5.1 Image Processing

The Lambda source code includes the following image-processing capabilities:

- Maximum thumbnail dimensions: 300 × 300 pixels.
- Supported image formats: JPEG and PNG.
- Aspect ratio preservation.
- No image upscaling.
- EXIF orientation correction.
- JPEG output optimization with quality set to 85.
- Separate S3 prefixes for original and processed images.
- S3 event filtering using the `originals/` prefix.
- Protection against recursive processing of generated thumbnails.

### 5.2 Phase 2 Metadata Integration

The prepared Phase 2 implementation extends the existing Lambda workflow with metadata storage in Amazon DynamoDB.

The metadata model includes:

- Source S3 bucket and original object key.
- Processed thumbnail object key.
- Original and processed image sizes.
- Image format and content type.
- Original and thumbnail dimensions.
- UTC processing timestamp.
- Processing status.

The DynamoDB table uses `image_id` as its String partition key.

A deterministic SHA-256 identifier is generated from the source bucket name and object key. Reprocessing the same source key therefore updates the existing item rather than creating another item with a different identifier.

Metadata is written only after the thumbnail upload has succeeded.

These Phase 2 capabilities are present in the repository source code but remain pending AWS deployment and end-to-end validation.

## 6. Security Considerations

The project follows the principle of least privilege.

The Lambda execution role uses restricted permissions for the project's AWS resources.

### Amazon S3

- `s3:GetObject` for objects under `originals/*`.
- `s3:PutObject` for objects under `thumbnails/*`.

### Amazon DynamoDB — Phase 2

- `dynamodb:PutItem` restricted to the `serverless-image-metadata` table.

### Additional Security Configurations

- S3 Block Public Access enabled.
- Default server-side encryption enabled (SSE-S3).
- Dedicated Lambda execution role.
- Lambda invocation permission restricted to the designated S3 bucket and AWS account.
- CloudWatch Logs permissions provided through the Lambda execution role.
- No long-term AWS credentials embedded in the application code.

**Security documentation:** [IAM Permissions](documentation/01-iam-permissions.md)

## 7. Testing and Validation

### 7.1 Phase 1 End-to-End Test

The Phase 1 implementation was successfully validated through an end-to-end test.

Verified workflow:

- S3 event notification successfully triggered Lambda.
- Lambda retrieved the original image.
- Pillow image processing completed successfully.
- The processed image was stored in the `thumbnails/` prefix.
- CloudWatch Logs were used to inspect execution behavior.

### Example Test Result

| Metric | Original | Thumbnail |
|---|---:|---:|
| File name | `beach.jpg` | `beach.jpg` |
| File size | 85.8 KB | 14.3 KB |

**Result:** Approximately 83.3% reduction in file size.

The thumbnail was generated approximately four seconds after the original image upload.

### Screenshot Evidence

[View S3 Original and Thumbnail Images](screenshots/01-s3-originals-and-thumbnails.png)

### 7.2 Phase 2 Validation Plan

The Phase 2 workflow will be validated after deploying the updated Lambda package.

Planned verification includes:

- Uploading a new image to the `originals/` prefix.
- Confirming automatic Lambda invocation.
- Verifying the generated thumbnail in S3.
- Confirming that image metadata is stored in DynamoDB.
- Verifying image dimensions, file sizes, timestamp, and processing status.
- Inspecting CloudWatch Logs and Lambda execution metrics.

Phase 2 will be marked as successfully implemented only after these checks have passed.

Additional testing details are available in:

[Testing and Troubleshooting](documentation/03-testing-and-troubleshooting.md)

## 8. Troubleshooting and Lessons Learned

During Phase 1 testing, the Lambda function initially returned:

`ValueError: Unsupported image format: None`

The issue occurred because the image format was accessed after applying `ImageOps.exif_transpose()`.

The implementation was corrected by capturing the original image format before applying the EXIF orientation transformation.

This troubleshooting exercise reinforced the importance of:

- Understanding image metadata behavior.
- Validating application dependencies.
- Preparing compatible deployment packages.
- Inspecting AWS Lambda execution logs.
- Testing event-driven workflows end to end.

Phase 2 also introduces practical considerations around IAM permissions, database integration, deterministic identifiers, and metadata consistency.

## 9. Deployment Documentation

The project was deployed and configured using the AWS Management Console and a local Windows development environment.

The deployment guide covers:

- Amazon S3 configuration.
- AWS Lambda configuration.
- Pillow dependency packaging.
- IAM execution role permissions.
- S3 event notification setup.
- DynamoDB table configuration.
- Lambda environment variables.
- Phase 1 validation and Phase 2 testing procedures.

[Deployment Guide](documentation/02-deployment-guide.md)

## 10. Project Scope and Future Enhancements

### Current Deployed Implementation — Phase 1

- Amazon S3
- AWS Lambda
- AWS IAM
- Amazon CloudWatch Logs
- Python 3.12
- Pillow image processing
- S3 event notifications

### Prepared Extension — Phase 2

- Amazon DynamoDB metadata table.
- Updated Lambda source code.
- Restricted DynamoDB write permission.
- Lambda environment variable configuration.
- Metadata storage workflow.

The Phase 2 deployment and end-to-end validation remain pending.

### Potential Future Enhancements

- Structured error handling and improved retry strategies.
- CloudWatch alarms and enhanced monitoring.
- API Gateway integration.
- Infrastructure as Code using AWS CloudFormation or Terraform.
- Automated testing and deployment pipelines.
- Additional image formats and configurable thumbnail sizes.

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

## 12. Project Status

**Project:** Serverless Image Processing System

**Phase 1:** Successfully implemented and end-to-end tested.

**Phase 2:** Source code and supporting AWS configuration prepared; deployment and end-to-end validation pending.

**Project Type:** Hands-on AWS Serverless Cloud Project

**Primary Learning Areas:**

- Serverless Architecture
- Event-Driven Computing
- AWS Lambda
- Amazon S3
- Amazon DynamoDB
- AWS IAM
- Cloud Monitoring
- Python Application Deployment

---

*This project is part of an ongoing AWS Cloud Learning and Projects portfolio.*
