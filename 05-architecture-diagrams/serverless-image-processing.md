# Serverless Image Processing — Deployed Architecture (Phase 2)

## Status

**Status: Phase 2 deployed and end-to-end JPEG test passed on December 9, 2026.**

The deployed implementation uses Amazon S3, AWS Lambda, Python 3.12, Pillow 12.2.0, Amazon DynamoDB, AWS IAM, and Amazon CloudWatch. Phase 2 extends the original S3-to-Lambda image-processing workflow by persisting image metadata in DynamoDB after the thumbnail has been uploaded successfully.

The recorded end-to-end test verified the workflow for one JPEG image. PNG processing and broader workload or failure testing remain additional validation tasks.

## Deployed Workflow

1. A user uploads an image to the `originals/` prefix in the existing Amazon S3 bucket.
2. The S3 `ObjectCreated` event notification invokes the existing AWS Lambda function. The notification uses the `s3:ObjectCreated:*` event type and the `originals/` prefix filter.
3. Lambda checks the object key and skips objects outside `originals/` and empty folder markers.
4. Lambda retrieves the original image from S3 using `s3:GetObject`.
5. Pillow processes the image by capturing its format, applying EXIF orientation correction, resizing while preserving aspect ratio without upscaling, and optimizing the JPEG or PNG output.
6. Lambda uploads the processed image to the `thumbnails/` prefix using `s3:PutObject`.
7. After the thumbnail upload succeeds, Lambda writes the image metadata to the `serverless-image-metadata` DynamoDB table using `dynamodb:PutItem`.
8. Amazon CloudWatch Logs records application messages and execution reports. Lambda metrics provide invocation, duration, error, and resource-usage information.

## AWS Services Used

- **Amazon S3** — stores original images and processed thumbnails.
- **Amazon S3 Event Notifications** — invokes Lambda for object creation events under `originals/`.
- **AWS Lambda** — executes image processing and metadata persistence.
- **Pillow** — corrects image orientation, resizes images, and optimizes output.
- **Amazon DynamoDB** — stores structured image-processing metadata.
- **AWS IAM** — grants the Lambda execution role scoped S3, DynamoDB, and CloudWatch Logs permissions.
- **Amazon CloudWatch** — stores execution logs and exposes Lambda runtime metrics.

## Deployed Architecture Flow

```mermaid
flowchart TD
    U[User] -->|Upload original image| S3[Amazon S3 Bucket]
    S3 --> O[originals/ prefix]
    O -->|s3:ObjectCreated event| L[AWS Lambda<br/>Python 3.12]
    L -->|GetObject| O
    L --> P[Pillow image processing]
    P -->|Resized and optimized image| L
    L -->|PutObject| T[thumbnails/ prefix]
    L -->|PutItem after successful thumbnail upload| DDB[Amazon DynamoDB<br/>serverless-image-metadata]
    L --> CW[Amazon CloudWatch Logs and Metrics]
    IAM[AWS IAM execution role] -.-> L
    IAM -.->|Scoped S3 and DynamoDB permissions| S3
    IAM -.->|PutItem permission| DDB
```

**Processing order:** The Lambda function uploads the thumbnail to S3 first. It writes the DynamoDB metadata item only after the thumbnail upload succeeds.

## Lambda Configuration

| Setting | Value |
|---|---|
| Function | `image-resizer-function` |
| Runtime | Python 3.12 |
| Handler | `lambda_function.lambda_handler` |
| Architecture | x86_64 |
| Memory | 256 MB |
| Timeout | 10 seconds |
| Ephemeral storage | 512 MB |
| Pillow | 12.2.0 |
| Environment variable | `METADATA_TABLE_NAME=serverless-image-metadata` |

## Amazon S3 Configuration

| Setting | Value |
|---|---|
| Bucket | `masoud-serverless-image-project-2026` |
| Region | `us-east-1` |
| Input prefix | `originals/` |
| Output prefix | `thumbnails/` |
| Event notification | `process-original-images` |
| Event type | `s3:ObjectCreated:*` |
| Prefix filter | `originals/` |

The S3 event filter and the Lambda application's object-key check both restrict processing to the `originals/` prefix. Generated files are stored under `thumbnails/`, which does not match the event filter and helps prevent recursive processing.

## DynamoDB Table Design

| Setting | Value |
|---|---|
| Table name | `serverless-image-metadata` |
| Partition key | `image_id` (String) |
| Sort key | None |
| Capacity mode | On-demand |
| Table class | Standard |
| Secondary indexes | None |

Each metadata item includes:

- `image_id` — deterministic SHA-256 identifier derived from the source bucket and object key.
- `source_bucket` — source S3 bucket name.
- `original_key` and `thumbnail_key` — source and processed object keys.
- `original_size_bytes` and `thumbnail_size_bytes` — image sizes in bytes.
- `content_type` and `image_format` — output content type and source image format.
- `original_width`, `original_height`, `thumbnail_width`, and `thumbnail_height` — image dimensions.
- `processed_at` — UTC processing timestamp.
- `status` — `COMPLETED` after successful thumbnail storage and metadata persistence.

The deterministic identifier means reprocessing the same source bucket and object key addresses the same DynamoDB item. It does not preserve a history of overwritten S3 object versions or provide exactly-once event processing semantics.

## IAM Security

The Lambda function uses the dedicated execution role `image-resizer-function-role-wyyezp51`.

The application-specific inline policy grants:

| IAM Action | Resource scope | Purpose |
|---|---|---|
| `s3:GetObject` | `originals/*` in the project bucket | Read original images |
| `s3:PutObject` | `thumbnails/*` in the project bucket | Write processed images |
| `dynamodb:PutItem` | `serverless-image-metadata` table | Store image metadata |

The role also has the Lambda basic execution policy for CloudWatch Logs. The S3 resource-based permission allows the designated bucket and source account to invoke the Lambda function. Long-term AWS credentials are not embedded in the application code.

## Recorded End-to-End Test — December 9, 2026

The test used the JPEG object:

`originals/phase2-test-20261209.jpg`

The generated thumbnail was stored at:

`thumbnails/phase2-test-20261209.jpg`

### Image Results

| Measurement | Original | Thumbnail |
|---|---:|---:|
| Format | JPEG | JPEG |
| Dimensions | 800 × 583 px | 300 × 219 px |
| File size | 110,985 bytes | 17,730 bytes |

**Observed file-size reduction:** approximately 84.0% for this test image.

### DynamoDB Result

The corresponding item was present in `serverless-image-metadata` with the expected source and thumbnail keys, dimensions, file sizes, UTC timestamp, and `status=COMPLETED`.

### CloudWatch Result

The application logs recorded successful image processing, thumbnail creation, metadata storage, and `Processed: 1; skipped: 0`.

Observed Lambda metrics for the selected invocation:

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

These values describe one JPEG test invocation and are not a benchmark for other image sizes or production workloads.

## Implementation Boundaries and Further Validation

The current application code supports JPEG and PNG, but the recorded Phase 2 end-to-end test covered a JPEG image only. Further validation may include:

- PNG image processing.
- Images containing EXIF orientation metadata.
- Unsupported formats and corrupted images.
- Large images and high-pixel-count inputs.
- Duplicate or repeated S3 event delivery.
- S3 or DynamoDB failures and retry behavior.
- Concurrent uploads and workload scaling.

Before production use, additional input-size safeguards, structured error handling, retry/failure handling, monitoring alarms, and broader automated tests should be considered.

## Conclusion

The deployed Phase 2 architecture integrates S3 event notifications, Lambda image processing, S3 thumbnail storage, DynamoDB metadata persistence, IAM least-privilege permissions, and CloudWatch observability. The December 9, 2026 test verified the complete workflow for one JPEG image.

---

*This diagram and document describe the deployed learning implementation, not a production-readiness certification.*
