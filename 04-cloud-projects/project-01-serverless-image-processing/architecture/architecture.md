# Serverless Image Processing — Architecture Documentation

## 1. Architecture Overview

This project implements an event-driven, serverless image-processing workflow using Amazon Web Services (AWS).

The solution is designed in two phases:

- **Phase 1 — Deployed Architecture:** Automatically processes images uploaded to Amazon S3 using AWS Lambda and the Python Pillow library.
- **Phase 2 — Prepared Architecture Extension:** Extends the existing workflow by storing image-processing metadata in Amazon DynamoDB.

Phase 1 has been successfully deployed and validated through an end-to-end test.

The Phase 2 Lambda source code and supporting AWS configuration have been prepared. However, the updated Lambda package has not yet been deployed, and the complete S3-to-Lambda-to-DynamoDB workflow remains pending end-to-end validation.

This document distinguishes the currently deployed architecture from the prepared Phase 2 target architecture.

## 2. Phase 1 — Deployed Architecture

### 2.1 Architecture Diagram

```mermaid
flowchart TD
    A[User] -->|Upload original image| B[Amazon S3 Bucket]

    B --> C[originals/ Prefix]
    C -->|ObjectCreated Event| D[AWS Lambda]

    B -.->|Invocation Permission| D

    D -->|Retrieve original image| C
    D --> E[Pillow Image Processing]
    E -->|Processed image| D

    D -->|Upload thumbnail| F[thumbnails/ Prefix]

    D -->|Execution logs| G[Amazon CloudWatch Logs]

    D -.->|Uses| H[IAM Execution Role]
    H -.->|S3 and CloudWatch permissions| B
    H -.->|Logging permissions| G
```

### 2.2 Workflow Description

1. A user uploads an image into the `originals/` prefix of the Amazon S3 bucket.
2. Amazon S3 detects the object creation event.
3. The S3 event notification invokes the configured AWS Lambda function.
4. Lambda retrieves the original image using `s3:GetObject`.
5. The Pillow library processes the image:
   - Detects the image format.
   - Corrects image orientation using EXIF metadata.
   - Resizes the image while preserving its aspect ratio.
   - Optimizes the output image.
6. Lambda uploads the processed image to the `thumbnails/` prefix using `s3:PutObject`.
7. Amazon CloudWatch Logs records execution information for monitoring and troubleshooting.

### 2.3 Phase 1 Architecture Characteristics

- Event-driven execution.
- No continuously running image-processing server.
- Separate S3 prefixes for original and processed images.
- Lambda execution permissions managed through IAM.
- Automatic invocation through S3 event notifications.
- Execution monitoring through CloudWatch Logs.

## 3. Phase 2 — Prepared Target Architecture

### 3.1 Architecture Diagram

The Phase 2 architecture extends the existing workflow with Amazon DynamoDB.

```mermaid
flowchart TD
    A[User] -->|Upload original image| B[Amazon S3 Bucket]

    B --> C[originals/ Prefix]
    C -->|ObjectCreated Event| D[AWS Lambda]

    B -.->|Invocation Permission| D

    D -->|Retrieve original image| C
    D --> E[Pillow Image Processing]
    E -->|Processed image| D

    D -->|Upload thumbnail| F[thumbnails/ Prefix]

    D -->|PutItem after thumbnail upload| H[Amazon DynamoDB]

    H --> I[serverless-image-metadata Table]

    D -->|Execution logs| G[Amazon CloudWatch Logs]

    D -.->|Uses| J[IAM Execution Role]
    J -.->|S3 read and write permissions| B
    J -.->|DynamoDB PutItem permission| H
    J -.->|Logging permissions| G
```

### 3.2 Phase 2 Workflow Description

1. A user uploads an image into the `originals/` prefix.
2. Amazon S3 generates an ObjectCreated event.
3. S3 invokes the updated Lambda function.
4. Lambda retrieves the original image from S3.
5. Pillow processes and resizes the image.
6. Lambda uploads the processed thumbnail to the `thumbnails/` prefix.
7. After the thumbnail upload succeeds, Lambda writes the corresponding image metadata to Amazon DynamoDB.
8. CloudWatch Logs records execution information, including the metadata-storage result.

The DynamoDB write operation uses `PutItem`.

The metadata write is performed after the thumbnail upload, so the function does not record a completed metadata item before the processed image has been successfully stored.

### 3.3 DynamoDB Table Design

The Phase 2 implementation uses the following DynamoDB configuration:

| Setting | Value |
|---|---|
| Table name | `serverless-image-metadata` |
| Partition key | `image_id` |
| Partition key type | String |
| Sort key | None |
| Capacity mode | On-demand |
| Table class | Standard |
| Secondary indexes | None |

### 3.4 Metadata Model

Each metadata item includes the following attributes:

| Attribute | Description |
|---|---|
| `image_id` | Deterministic identifier generated from the source bucket and object key |
| `source_bucket` | Source S3 bucket name |
| `original_key` | Original image object key |
| `thumbnail_key` | Processed image object key |
| `original_size_bytes` | Original image size |
| `thumbnail_size_bytes` | Processed image size |
| `content_type` | MIME type of the processed image |
| `image_format` | Original image format |
| `original_width` | Original image width |
| `original_height` | Original image height |
| `thumbnail_width` | Thumbnail width |
| `thumbnail_height` | Thumbnail height |
| `processed_at` | UTC processing timestamp |
| `status` | Processing status |

### 3.5 Deterministic Image Identifier

The Phase 2 implementation generates the `image_id` using SHA-256:

```python
image_id = hashlib.sha256(
    f"{bucket}/{key}".encode("utf-8")
).hexdigest()
```

This creates a deterministic identifier based on the source bucket name and original object key.

Reprocessing the same bucket and object key updates the existing DynamoDB item instead of creating another item with a different identifier.

This design does not maintain a separate history of previous versions of an overwritten S3 object.

## 4. AWS Services and Components

| Component | Purpose | Implementation Status |
|---|---|---|
| Amazon S3 | Stores original and processed images | Phase 1 deployed |
| Amazon S3 Event Notifications | Triggers Lambda after original image uploads | Phase 1 deployed |
| AWS Lambda | Executes image-processing logic | Phase 1 deployed; Phase 2 update pending |
| AWS IAM | Manages execution permissions | Phase 1 and Phase 2 permissions configured |
| Amazon CloudWatch Logs | Stores execution logs | Phase 1 deployed |
| Amazon DynamoDB | Stores image-processing metadata | Table and permission prepared; end-to-end integration pending |
| Python 3.12 | Implements processing logic | Implemented |
| Pillow | Resizes and optimizes images | Implemented |
| Boto3 | Provides programmatic access to AWS services | Used in Phase 2 source code |

## 5. Security Architecture

The project follows the principle of least privilege by assigning a dedicated IAM execution role to the Lambda function.

### 5.1 Lambda Execution Role

The Lambda function uses the dedicated execution role:

`image-resizer-function-role-wyyezp51`

The role provides the permissions required to access the project's AWS resources.

### 5.2 Amazon S3 Permissions

The Lambda execution role includes:

| IAM Action | Resource | Purpose |
|---|---|---|
| `s3:GetObject` | `originals/*` | Retrieve original images |
| `s3:PutObject` | `thumbnails/*` | Store processed images |

### 5.3 DynamoDB Permission — Phase 2

The Phase 2 implementation requires:

| IAM Action | Resource | Purpose |
|---|---|---|
| `dynamodb:PutItem` | `serverless-image-metadata` | Write image metadata |

The permission is restricted to the designated DynamoDB table.

The current implementation does not require `Scan`, `GetItem`, or `DeleteItem`.

### 5.4 CloudWatch Logs Permissions

The execution role provides the following logging permissions:

- `logs:CreateLogGroup`
- `logs:CreateLogStream`
- `logs:PutLogEvents`

### 5.5 Additional Security Configurations

- S3 Block Public Access is enabled.
- Default server-side encryption (SSE-S3) is enabled.
- Lambda uses a dedicated IAM execution role.
- S3 invocation permission is restricted to the designated bucket.
- No long-term AWS credentials are embedded in the application code.

## 6. Event Filtering and Loop Prevention

The S3 event notification is configured to monitor objects created under the `originals/` prefix.

The Lambda function also checks the object key and processes only objects beginning with:

`originals/`

Processed images are stored under:

`thumbnails/`

This separation prevents generated thumbnail objects from triggering another image-processing execution.

The prefix filtering is applied both in the S3 event notification configuration and in the Lambda application logic.

## 7. Key Architecture Decisions

### 7.1 Why AWS Lambda?

AWS Lambda provides event-driven execution without requiring permanently running servers.

It is suitable for workloads that execute in response to events, such as image uploads.

### 7.2 Why Amazon S3?

Amazon S3 provides durable and scalable object storage for original and processed images.

It also integrates with Lambda through event notifications.

### 7.3 Why Separate S3 Prefixes?

Separating original and processed images improves object organization and helps prevent recursive event processing.

### 7.4 Why Amazon DynamoDB?

DynamoDB provides a managed NoSQL database for storing image metadata without requiring the project to maintain database servers.

The on-demand capacity mode is used for the current learning workload.

### 7.5 Why IAM Execution Roles?

IAM execution roles provide Lambda with temporary permissions without embedding long-term AWS credentials in the application code.

The role follows the principle of least privilege by restricting access to the specific S3 prefixes and DynamoDB table required by the workflow.

### 7.6 Why a Deterministic Identifier?

A deterministic `image_id` allows repeated processing of the same source bucket and object key to address the same DynamoDB item.

This supports predictable metadata updates without generating a new identifier for every repeated invocation.

## 8. Testing and Validation

### 8.1 Phase 1 — Validated Results

The deployed Phase 1 workflow was successfully tested.

Verified capabilities include:

- S3 event notification successfully invoked Lambda.
- Lambda retrieved original images.
- Pillow processed and resized images.
- Processed thumbnails were stored in the `thumbnails/` prefix.
- CloudWatch Logs recorded execution information.

Example test result:

| Measurement | Original | Thumbnail |
|---|---:|---:|
| File size | 85.8 KB | 14.3 KB |
| File name | `beach.jpg` | `beach.jpg` |

The example produced an approximate file size reduction of 83.3%.

### 8.2 Phase 2 — Pending Validation

The Phase 2 implementation is prepared but has not yet been deployed as the active Lambda version.

The following tests remain pending:

- Upload a new image to the `originals/` prefix.
- Verify that the updated Lambda function is invoked.
- Verify that the thumbnail is generated successfully.
- Confirm that a metadata item is created in DynamoDB.
- Validate the metadata attributes and image dimensions.
- Confirm that the status is recorded as `COMPLETED`.
- Inspect CloudWatch Logs and Lambda execution metrics.
- Evaluate actual memory usage and execution duration.

Phase 2 should be marked as validated only after the complete workflow has passed these tests.

## 9. Current Implementation Scope

### Phase 1 — Deployed

The current deployed implementation includes:

- Amazon S3
- Amazon S3 Event Notifications
- AWS Lambda
- AWS IAM
- Amazon CloudWatch Logs
- Python 3.12
- Pillow image processing

### Phase 2 — Prepared, Deployment Pending

The prepared extension includes:

- Amazon DynamoDB metadata table.
- Updated Lambda source code.
- DynamoDB `PutItem` permission.
- Lambda environment variable `METADATA_TABLE_NAME`.
- Updated Lambda memory and timeout configuration.
- Metadata generation and storage logic.

The Phase 2 deployment and end-to-end validation remain pending.

## 10. Future Architecture Enhancements

Potential future improvements include:

- Structured exception handling and improved retry strategies.
- CloudWatch alarms and enhanced monitoring.
- API Gateway integration for API-based image processing.
- Infrastructure as Code using AWS CloudFormation or Terraform.
- Automated testing and deployment pipelines.
- Support for additional image formats.
- Improved handling of large images and resource-intensive workloads.

These enhancements are outside the current deployed scope.

## 11. Conclusion

This project demonstrates how managed AWS services can be combined to build an event-driven serverless image-processing workflow.

Phase 1 provides a validated implementation using Amazon S3, AWS Lambda, IAM, CloudWatch Logs, Python, and Pillow.

Phase 2 extends the architecture with Amazon DynamoDB to store structured metadata about processed images.

The separation between deployed functionality and prepared enhancements provides a clear view of the project's current implementation status and its planned technical evolution.

---

*This project is part of an ongoing AWS Cloud Learning and Projects portfolio.*
