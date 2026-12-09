# Deployment Guide — Serverless Image Processing

## 1. Overview

This guide describes how the Serverless Image Processing project was configured and how the Phase 2 update was deployed using Amazon S3, AWS Lambda, IAM, Amazon DynamoDB, CloudWatch, Python 3.12, and Pillow 12.2.0.

The project was implemented in two phases:

- **Phase 1:** Event-driven image resizing using S3, Lambda, Pillow, and CloudWatch.
- **Phase 2:** Extension of the existing Lambda workflow to write image metadata to DynamoDB.

**Current deployment status:** Phase 2 is deployed to the existing `image-resizer-function` Lambda function and passed an end-to-end JPEG test on December 9, 2026.

The deployment used the AWS Management Console and a local Windows development environment. The Phase 2 update reused the existing S3 bucket, Lambda function, event notification, IAM role, and DynamoDB table. It did not require creating duplicate AWS resources.

## 2. Prerequisites

- An AWS account with access to S3, Lambda, IAM, DynamoDB, and CloudWatch.
- AWS Region: `us-east-1` (N. Virginia).
- Python 3.12 installed on the local Windows development environment.
- The project repository downloaded locally.
- Pillow version 12.2.0, installed for the Lambda Linux environment as described below.
- Basic familiarity with Lambda functions, S3 event notifications, IAM roles, and DynamoDB tables.

## 3. Amazon S3 Configuration

The project uses the following existing S3 bucket:

| Setting | Value |
|---|---|
| Bucket name | `masoud-serverless-image-project-2026` |
| AWS Region | `us-east-1` |
| Bucket type | General purpose |
| Input prefix | `originals/` |
| Output prefix | `thumbnails/` |

The bucket is configured with Block Public Access and default server-side encryption. Original images are stored under `originals/`; generated thumbnails are stored under `thumbnails/`.

Separating input and output prefixes prevents generated thumbnail objects from matching the input event filter.

## 4. AWS Lambda Configuration

The existing Lambda function is:

| Setting | Value |
|---|---|
| Function name | `image-resizer-function` |
| Runtime | Python 3.12 |
| Architecture | x86_64 |
| AWS Region | `us-east-1` |
| Handler | `lambda_function.lambda_handler` |
| Execution role | `image-resizer-function-role-wyyezp51` |
| Memory | 256 MB |
| Timeout | 10 seconds |
| Ephemeral storage | 512 MB |

The Phase 2 deployment updates the code package of this existing function. Keep the existing function configuration unless a separately justified change is required.

## 5. Prepare the Lambda Deployment Package on Windows

### 5.1 Dependency Declaration

The repository's `lambda/requirements.txt` contains:

```text
Pillow==12.2.0
```

The application uses `boto3` to access S3 and DynamoDB. This deployment uses the Boto3 library supplied by the AWS Lambda Python runtime rather than bundling a separate Boto3 installation.

### 5.2 Install Pillow for the Lambda Runtime

Because the local development computer uses Windows and Lambda executes in a Linux environment, install a Linux-compatible Pillow wheel for Python 3.12 and x86_64.

From the project root directory (the directory containing `lambda/`, `documentation/`, and `architecture/`), run:

```cmd
python -m pip install --platform manylinux2014_x86_64 --target lambda-package --implementation cp --python-version 3.12 --abi cp312 --only-binary=:all: Pillow==12.2.0
```

This creates the `lambda-package/` directory and installs Pillow and its dependencies there.

### 5.3 Assemble the ZIP Archive

The deployment archive must contain:

- `lambda_function.py` at the archive root.
- The contents of `lambda-package/` at the archive root.

The handler file is sourced from `lambda/lambda_function.py`. Do not place the `lambda/` or `lambda-package/` parent directories inside the ZIP as additional top-level folders.

The following Windows CMD command creates `lambda-deployment-package.zip` in the project root:

```cmd
python -c "import os,zipfile; z=zipfile.ZipFile('lambda-deployment-package.zip','w',zipfile.ZIP_DEFLATED); z.write(os.path.join('lambda','lambda_function.py'),'lambda_function.py'); [(z.write(os.path.join(root,f),os.path.relpath(os.path.join(root,f),'lambda-package'))) for root,dirs,files in os.walk('lambda-package') for f in files]; z.close(); print('ZIP created successfully')"
```

### 5.4 Verify the ZIP Structure

Run:

```cmd
python -c "import zipfile; z=zipfile.ZipFile('lambda-deployment-package.zip'); n=z.namelist(); print('lambda_function.py at root:', 'lambda_function.py' in n); print('Pillow package present:', 'PIL/__init__.py' in n); print('Total files:', len(n)); z.close()"
```

The observed Phase 2 package verification returned:

```text
lambda_function.py at root: True
Pillow package present: True
Total files: 239
```

The created ZIP was 8,517,424 bytes. These values describe the package used for the December 9, 2026 deployment; package size and dependency file count may vary if dependency versions change.

## 6. IAM Execution Role and Permissions

The existing Lambda execution role is:

`image-resizer-function-role-wyyezp51`

It has two permission policies:

- A Lambda basic execution policy for CloudWatch Logs.
- The inline policy `ImageResizerS3Access` for the project's S3 and DynamoDB resources.

The application-specific policy includes:

| IAM Action | Resource scope | Purpose |
|---|---|---|
| `s3:GetObject` | `arn:aws:s3:::masoud-serverless-image-project-2026/originals/*` | Read original images |
| `s3:PutObject` | `arn:aws:s3:::masoud-serverless-image-project-2026/thumbnails/*` | Write thumbnails |
| `dynamodb:PutItem` | The `serverless-image-metadata` table ARN in `us-east-1` | Write image metadata |

The current application does not require DynamoDB `Scan`, `GetItem`, or `DeleteItem` permissions.

The execution role also has the CloudWatch Logs permissions required to create log streams and publish log events.

For the detailed IAM policy and security notes, see [01-iam-permissions.md](01-iam-permissions.md).

## 7. Amazon DynamoDB Configuration

The existing metadata table is:

| Setting | Value |
|---|---|
| Table name | `serverless-image-metadata` |
| Status | Active |
| Partition key | `image_id` |
| Partition key type | String |
| Sort key | None |
| Capacity mode | On-demand |
| Table class | Standard |
| Secondary indexes | None |
| Deletion protection | Off |

The table stores one item per deterministic source bucket/object-key identifier. Reprocessing the same source key updates that item; the current design does not maintain a version history of overwritten S3 objects.

### 7.1 Metadata Attributes

| Attribute | Description |
|---|---|
| `image_id` | SHA-256 identifier generated from the source bucket and object key |
| `source_bucket` | Source S3 bucket name |
| `original_key` | Original image object key |
| `thumbnail_key` | Processed image object key |
| `original_size_bytes` | Original image size in bytes |
| `thumbnail_size_bytes` | Thumbnail size in bytes |
| `content_type` | MIME type of the processed image |
| `image_format` | Original image format |
| `original_width` | Original image width |
| `original_height` | Original image height |
| `thumbnail_width` | Thumbnail width |
| `thumbnail_height` | Thumbnail height |
| `processed_at` | UTC processing timestamp |
| `status` | Processing status; `COMPLETED` is written after successful thumbnail storage |

## 8. Lambda Environment Variable

The deployed Phase 2 function reads the DynamoDB table name from this environment variable:

| Key | Value |
|---|---|
| `METADATA_TABLE_NAME` | `serverless-image-metadata` |

The application reads the setting using:

```python
os.environ.get("METADATA_TABLE_NAME")
```

The function raises an error if this environment variable is missing.

## 9. Upload the Phase 2 Package to the Existing Lambda Function

1. Open the AWS Lambda console in `us-east-1`.
2. Open the existing function `image-resizer-function`.
3. Navigate to the **Code** tab.
4. Select **Upload from** and choose **.zip file**.
5. Select `lambda-deployment-package.zip`.
6. Upload the package and save the code update.
7. Confirm that the handler remains `lambda_function.lambda_handler`.

After upload, verify the following configuration values:

| Setting | Expected value |
|---|---|
| Runtime | Python 3.12 |
| Handler | `lambda_function.lambda_handler` |
| Architecture | x86_64 |
| Memory | 256 MB |
| Timeout | 10 seconds |
| Environment variable | `METADATA_TABLE_NAME=serverless-image-metadata` |

Do not create a second Lambda function for this update. Do not remove or recreate the existing event notification, execution role, S3 bucket, or DynamoDB table.

**SAM template caution:** The automatically generated SAM template shown in the Lambda console may contain placeholder resources for triggers. In this project, the actual S3 trigger was verified separately in the Lambda function overview. Do not deploy an automatically generated template unchanged if it defines a new placeholder S3 bucket instead of referencing the existing bucket.

## 10. S3 Event Notification

The existing S3 notification is configured as follows:

| Setting | Value |
|---|---|
| Event notification name | `process-original-images` |
| Event type | `s3:ObjectCreated:*` |
| Prefix filter | `originals/` |
| Suffix filter | None |
| Destination | `image-resizer-function` |
| Source bucket | `masoud-serverless-image-project-2026` |

The S3 bucket's Lambda invocation permission is scoped to the designated source bucket and account. The Lambda handler also checks the object key and skips keys outside `originals/`.

## 11. End-to-End Testing and Validation

### 11.1 Phase 2 Test Procedure

1. Prepare a new JPEG or PNG test image.
2. Upload it under the `originals/` prefix of the existing bucket.
3. Confirm that Lambda is invoked.
4. Open the `thumbnails/` prefix and confirm that the processed object exists.
5. Open the `serverless-image-metadata` table and explore the table items.
6. Confirm that the metadata item contains the expected source and thumbnail keys, sizes, dimensions, timestamp, and `COMPLETED` status.
7. Open the latest CloudWatch log stream for the function and inspect the application messages and execution report.

Use a new S3 object key when performing a new test so that the resulting event and metadata item are easy to identify.

### 11.2 Recorded Phase 2 Test — December 9, 2026

The recorded test used:

`originals/phase2-test-20261209.jpg`

The thumbnail was created at:

`thumbnails/phase2-test-20261209.jpg`

Observed results:

| Measurement | Original | Thumbnail |
|---|---:|---:|
| Dimensions | 800 × 583 px | 300 × 219 px |
| File size | 110,985 bytes | 17,730 bytes |
| Format | JPEG | JPEG |

The file-size reduction was approximately 84.0%.

The DynamoDB item was present with `status=COMPLETED` and matching S3 object keys. CloudWatch recorded successful thumbnail creation, metadata storage, and `Processed: 1; skipped: 0`.

### 11.3 Observed Lambda Execution Metrics

| Metric | Observed value |
|---|---:|
| Invocations in selected test window | 1 |
| Errors | 0 |
| Success rate | 100% |
| Throttles | 0 |
| Duration | 1,205.25 ms |
| Billed duration | 1,838 ms |
| Initialization duration | 631.88 ms |
| Memory size | 256 MB |
| Maximum memory used | 113 MB |

These values describe one test invocation and should not be generalized to larger images or production workloads.

## 12. Troubleshooting

### 12.1 Unsupported Image Format: None

**Issue:** The Lambda function previously returned `ValueError: Unsupported image format: None`.

**Cause:** The original image format was accessed after EXIF orientation transformation.

**Resolution:** Capture the format before transformation:

```python
image_format = source_image.format
image = ImageOps.exif_transpose(source_image)
```

### 12.2 Pillow Deployment Package Compatibility

**Issue:** A Windows Pillow binary is not suitable for the Linux Lambda runtime.

**Resolution:** Install Pillow with the `manylinux2014_x86_64`, Python 3.12, and `cp312` options, then ensure that the package contents are placed at the ZIP archive root.

### 12.3 Missing Environment Variable

**Issue:** The function reports that `METADATA_TABLE_NAME` is not set.

**Resolution:** Verify the exact key and value in Lambda environment variables:

- Key: `METADATA_TABLE_NAME`
- Value: `serverless-image-metadata`

### 12.4 DynamoDB Access Denied

**Issue:** Lambda cannot write an item to DynamoDB.

**Resolution:** Verify that the execution role includes `dynamodb:PutItem` scoped to the exact table ARN in `us-east-1`. Do not grant unrestricted DynamoDB permissions.

### 12.5 Lambda Import or Handler Error

**Issue:** Lambda cannot locate the handler module or import Pillow.

**Resolution:** Verify that `lambda_function.py` and the `PIL/` package are at the ZIP archive root, the handler is `lambda_function.lambda_handler`, and the runtime/architecture are Python 3.12/x86_64.

## 13. Deployment and Cost Considerations

The project uses managed serverless services and does not require a continuously running EC2 instance. AWS usage may still incur charges, including:

- S3 object storage and requests.
- Lambda requests and execution duration.
- DynamoDB on-demand requests and storage.
- CloudWatch Logs ingestion and storage.

DynamoDB on-demand mode avoids provisioning fixed read and write capacity, but requests and storage may still incur charges.

For cost-conscious testing:

- Use small test images.
- Avoid unnecessary repeated uploads.
- Remove temporary test objects when they are no longer needed.
- Review AWS Billing and Cost Management and the configured budgets.
- Review and remove unused resources when the project is no longer in use.

## 14. Project Deployment Status

### Phase 1

**Status:** Successfully deployed and tested.

Implemented components:

- Amazon S3 and event notifications.
- AWS Lambda and Pillow.
- AWS IAM.
- Amazon CloudWatch Logs.

### Phase 2

**Status:** Deployed and passed an end-to-end JPEG integration test on December 9, 2026.

Verified components:

- Updated Lambda deployment package.
- Existing S3 event notification and thumbnail output.
- DynamoDB table `serverless-image-metadata`.
- IAM permission `dynamodb:PutItem` scoped to the table.
- Lambda environment variable `METADATA_TABLE_NAME`.
- CloudWatch application logs and execution metrics.

The recorded test validates the tested JPEG workflow. Additional test coverage is described in [03-testing-and-troubleshooting.md](03-testing-and-troubleshooting.md).

---

*This project is part of an ongoing AWS Cloud Learning and Projects portfolio.*
