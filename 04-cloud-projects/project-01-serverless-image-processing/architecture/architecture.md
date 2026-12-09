# Serverless Image Processing — Architecture Documentation

## 1. Architecture Overview

This project implements an event-driven, serverless image-processing workflow using Amazon Web Services (AWS).

The solution was implemented in two phases:

- **Phase 1:** Resize and optimize images uploaded to Amazon S3 using AWS Lambda and the Python Pillow library.
- **Phase 2:** Extend the existing workflow to persist image-processing metadata in Amazon DynamoDB.

**Current status:** The Phase 2 implementation is deployed. An end-to-end JPEG test completed successfully on December 9, 2026, verifying S3 event invocation, image processing, thumbnail storage, DynamoDB metadata persistence, and CloudWatch logging.

This document describes the deployed Phase 2 architecture and records the Phase 1 implementation as the foundation on which it was built.

## 2. Current Deployed Architecture — Phase 2

### 2.1 Architecture Diagram

```mermaid
flowchart TD
    A[User] -->|Upload original image| B[Amazon S3 Bucket]
    B --> C[originals/ Prefix]
    C -->|ObjectCreated Event| D[AWS Lambda]
    B -.->|Invocation permission scoped to source bucket| D

    D -->|GetObject| C
    D --> E[Pillow Image Processing]
    E -->|Resized and optimized image| D
    D -->|PutObject| F[thumbnails/ Prefix]

    D -->|PutItem after thumbnail upload| G[Amazon DynamoDB]
    G --> H[serverless-image-metadata Table]

    D -->|Application logs and execution report| I[Amazon CloudWatch Logs]
    D -->|Runtime metrics| J[Amazon CloudWatch Metrics]

    D -.->|Uses| K[IAM Execution Role]
    K -.->|S3 read/write permissions| B
    K -.->|DynamoDB PutItem permission| G
    K -.->|Logging permissions| I
```

### 2.2 Deployed Workflow

1. A user uploads an image into the `originals/` prefix of the S3 bucket.
2. The S3 `ObjectCreated` event notification invokes the configured Lambda function.
3. Lambda checks the object key and skips objects outside `originals/` or empty folder markers.
4. Lambda retrieves the original image using `s3:GetObject`.
5. Pillow processes the image:
   - Captures the original image format.
   - Applies EXIF orientation correction.
   - Resizes the image while preserving its aspect ratio and without upscaling.
   - Optimizes the JPEG or PNG output.
6. Lambda uploads the thumbnail to the `thumbnails/` prefix using `s3:PutObject`.
7. After the thumbnail upload succeeds, Lambda writes the metadata item to DynamoDB using `dynamodb:PutItem`.
8. CloudWatch Logs records processing messages and the result of the metadata write. Lambda metrics provide execution duration, error, and resource-usage information.

### 2.3 Architecture Characteristics

- Event-driven execution initiated by S3 object creation.
- No continuously running image-processing server.
- Separate prefixes for source images and generated thumbnails.
- S3 prefix filtering and application-level key checks to help prevent recursive processing.
- Managed metadata storage using DynamoDB on-demand capacity.
- Least-privilege IAM permissions for S3 and DynamoDB operations.
- Execution observability through CloudWatch Logs and Lambda metrics.

## 3. Phase 1 — Initial Implementation

Phase 1 established the S3-to-Lambda image-processing path before the DynamoDB extension was added.

The initial workflow retrieved images from `originals/`, processed them with Pillow, stored thumbnails under `thumbnails/`, and emitted execution logs to CloudWatch.

An earlier test using `beach.jpg` produced an example file-size reduction from approximately 85.8 KB to 14.3 KB (about 83.3%). Phase 1 is the foundation of the currently deployed Phase 2 workflow.

## 4. DynamoDB Data Design

### 4.1 Table Configuration

| Setting | Value |
|---|---|
| Table name | `serverless-image-metadata` |
| Partition key | `image_id` |
| Partition key type | String |
| Sort key | None |
| Capacity mode | On-demand |
| Table class | Standard |
| Secondary indexes | None |

### 4.2 Metadata Model

Each item contains the following attributes:

| Attribute | Description |
|---|---|
| `image_id` | Deterministic identifier generated from the source bucket and object key |
| `source_bucket` | Source S3 bucket name |
| `original_key` | Original image object key |
| `thumbnail_key` | Processed image object key |
| `original_size_bytes` | Original image size in bytes |
| `thumbnail_size_bytes` | Processed image size in bytes |
| `content_type` | MIME type of the processed image |
| `image_format` | Original image format |
| `original_width` | Original image width |
| `original_height` | Original image height |
| `thumbnail_width` | Thumbnail width |
| `thumbnail_height` | Thumbnail height |
| `processed_at` | UTC processing timestamp |
| `status` | Processing status; written as `COMPLETED` after successful thumbnail upload |

### 4.3 Deterministic Image Identifier

The implementation generates `image_id` using SHA-256 from the source bucket and object key:

```python
image_id = hashlib.sha256(
    f"{bucket}/{key}".encode("utf-8")
).hexdigest()
```

This creates a stable identifier for a given source bucket/object-key pair. Reprocessing the same pair addresses the same DynamoDB item and updates it rather than creating a different item ID.

This approach does not maintain a history of previous versions when an object at the same S3 key is overwritten. It also does not by itself provide exactly-once processing semantics; S3 event delivery and retry behavior must still be considered when designing a production system.

## 5. AWS Services and Components

| Component | Purpose | Current status |
|---|---|---|
| Amazon S3 | Stores original and processed images | Deployed and tested |
| Amazon S3 Event Notifications | Invokes Lambda after original image uploads | Configured and verified |
| AWS Lambda | Executes image processing and metadata logic | Phase 2 deployed and tested |
| AWS IAM | Manages execution permissions | Configured |
| Amazon DynamoDB | Stores image-processing metadata | Deployed and tested |
| Amazon CloudWatch Logs | Stores application logs and execution reports | Verified during test |
| Amazon CloudWatch Metrics | Provides Lambda invocation and runtime metrics | Verified during test |
| Python 3.12 | Implements processing logic | Used by Lambda |
| Pillow 12.2.0 | Resizes and optimizes images | Packaged and tested with JPEG |
| Boto3 | Provides programmatic access to AWS services | Used by the Lambda runtime |

## 6. Security Architecture

The project follows the principle of least privilege. The Lambda function uses a dedicated execution role:

`image-resizer-function-role-wyyezp51`

### 6.1 Amazon S3 Permissions

| IAM Action | Resource scope | Purpose |
|---|---|---|
| `s3:GetObject` | `originals/*` in the project bucket | Retrieve original images |
| `s3:PutObject` | `thumbnails/*` in the project bucket | Store processed images |

### 6.2 DynamoDB Permission

| IAM Action | Resource scope | Purpose |
|---|---|---|
| `dynamodb:PutItem` | `serverless-image-metadata` table | Write image metadata |

The current function does not require `Scan`, `GetItem`, or `DeleteItem` for its processing path.

### 6.3 CloudWatch Logs Permissions

The Lambda execution role provides the permissions required to create log groups/streams and publish log events, including:

- `logs:CreateLogGroup`
- `logs:CreateLogStream`
- `logs:PutLogEvents`

### 6.4 Additional Security Configurations

- S3 Block Public Access is enabled.
- Default server-side encryption is configured on the bucket.
- Lambda uses a dedicated execution role.
- The S3 invocation permission is scoped to the designated bucket and source account.
- No long-term AWS credentials are embedded in application code.

## 7. Event Filtering and Loop Prevention

The S3 event notification is configured with:

| Setting | Value |
|---|---|
| Event notification | `process-original-images` |
| Event type | `s3:ObjectCreated:*` |
| Prefix filter | `originals/` |
| Destination | `image-resizer-function` |

The Lambda handler independently checks that the key starts with `originals/`. Generated files are stored under `thumbnails/`, which does not match the event notification prefix.

This two-layer design helps prevent generated thumbnail objects from initiating another image-processing cycle. The December 9, 2026 test recorded one invocation for the selected test window.

## 8. Key Architecture Decisions and Trade-offs

### 8.1 AWS Lambda

Lambda provides event-driven execution without requiring a continuously running image-processing server. It is suitable for workloads initiated by object-upload events.

### 8.2 Amazon S3

S3 stores the original and processed objects and integrates with Lambda through event notifications.

### 8.3 Separate S3 Prefixes

Separating originals and thumbnails improves object organization and makes it possible to filter input events without invoking the function for its own output objects.

### 8.4 Amazon DynamoDB

DynamoDB provides managed NoSQL storage for image metadata without requiring database servers. On-demand capacity is used for this learning workload; on-demand mode does not imply that requests or storage are free.

### 8.5 IAM Execution Role

The execution role gives Lambda temporary permissions to access only the required S3 prefixes, DynamoDB table, and CloudWatch Logs operations. Long-term credentials are not embedded in the code.

### 8.6 Deterministic Identifier

The deterministic `image_id` makes repeated processing of the same source bucket/key pair address the same DynamoDB item. This makes metadata updates predictable, but it does not create an audit history of object versions or guarantee exactly-once event processing.

## 9. Tested Results — December 9, 2026

The Phase 2 end-to-end test used the JPEG object:

`originals/phase2-test-20261209.jpg`

The thumbnail was stored at:

`thumbnails/phase2-test-20261209.jpg`

### 9.1 Image Processing Results

| Measurement | Original | Thumbnail |
|---|---:|---:|
| Dimensions | 800 × 583 px | 300 × 219 px |
| Size | 110,985 bytes | 17,730 bytes |
| Format | JPEG | JPEG |

The observed file-size reduction was approximately 84.0%.

### 9.2 DynamoDB Result

The `serverless-image-metadata` table contained the corresponding item with:

- A deterministic `image_id`.
- Matching source bucket, original key, and thumbnail key.
- Original and thumbnail byte sizes.
- Original and thumbnail dimensions.
- `content_type` set to `image/jpeg`.
- `status` set to `COMPLETED`.
- A UTC `processed_at` timestamp.

### 9.3 CloudWatch Result

The application logs recorded:

- Image processing started for the expected S3 object.
- The original format was detected as JPEG.
- The thumbnail was successfully created.
- Metadata was saved to DynamoDB.
- The invocation completed with `Processed: 1; skipped: 0`.

Observed execution metrics for the selected invocation:

| Metric | Value |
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

These values reflect one JPEG test and are not a performance benchmark for other image sizes or workloads.

## 10. Current Implementation Scope and Limitations

The deployed implementation supports JPEG and PNG formats in its application code, but the recorded Phase 2 end-to-end test covered a JPEG image only.

The following cases remain candidates for further validation:

- PNG images.
- EXIF orientation behavior with suitable test images.
- Unsupported formats and corrupted files.
- Large images and high-pixel-count inputs.
- Duplicate event delivery and repeated processing.
- DynamoDB/S3 failure and retry behavior.
- Concurrent uploads and workload scaling.

The current implementation records a completed metadata item only after the thumbnail upload succeeds. Additional input validation, image-size safeguards, structured error handling, retry/failure handling, and monitoring alarms would be valuable before production use.

## 11. Future Architecture Enhancements

Potential future improvements include:

- Structured exception handling and improved retry strategies.
- CloudWatch alarms and enhanced monitoring.
- API Gateway integration for API-based image processing.
- Infrastructure as Code using AWS CloudFormation or Terraform.
- Automated tests and CI/CD deployment pipelines.
- Additional image formats and configurable thumbnail dimensions.
- Image-size and decompression-bomb safeguards.
- Version-aware metadata history where required.

These enhancements are outside the currently tested scope.

## 12. Conclusion

The deployed Phase 2 architecture successfully connects Amazon S3, AWS Lambda, Pillow, Amazon DynamoDB, IAM, and CloudWatch. The December 9, 2026 test verified the complete JPEG workflow from S3 upload through thumbnail creation and metadata persistence.

The implementation is a validated learning project. Further test coverage and operational safeguards would be required before considering it production-ready.

---

*This project is part of an ongoing AWS Cloud Learning and Projects portfolio.*
