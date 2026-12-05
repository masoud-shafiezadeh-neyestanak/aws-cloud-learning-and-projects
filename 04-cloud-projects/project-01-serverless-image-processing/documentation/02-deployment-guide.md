# Deployment Guide — Serverless Image Processing

## 1. Overview

This document describes the deployment and configuration of the Serverless Image Processing project using Amazon S3, AWS Lambda, AWS Identity and Access Management (IAM), Amazon DynamoDB, and the Python Pillow library.

The project is implemented in two phases:

- **Phase 1:** Event-driven image processing using Amazon S3, AWS Lambda, IAM, and Amazon CloudWatch Logs.
- **Phase 2:** Extension of the existing workflow to store image-processing metadata in Amazon DynamoDB.

Phase 1 was successfully deployed and validated through an end-to-end test. The Phase 2 source code and supporting AWS configuration have been prepared. The Phase 2 Lambda deployment and end-to-end validation remain pending.

The deployment was performed using the AWS Management Console and a local Windows development environment.

## 2. Prerequisites

The following components and tools are required:

- An AWS account with access to Amazon S3, AWS Lambda, IAM, Amazon DynamoDB, and CloudWatch.
- Python 3.12.
- A Windows development environment.
- The Pillow Python library, version 12.2.0.
- Basic knowledge of AWS Lambda, S3 buckets, IAM execution roles, and DynamoDB tables.

The project uses the `us-east-1` AWS Region (N. Virginia).

## 3. Amazon S3 Configuration

### 3.1 Create the S3 Bucket

Create a general-purpose S3 bucket with the following configuration:

| Setting | Value |
|---|---|
| Bucket name | `masoud-serverless-image-project-2026` |
| AWS Region | `us-east-1` |
| Bucket type | General purpose |
| Block Public Access | Enabled |
| Default encryption | SSE-S3 |

### 3.2 Create the S3 Prefixes

Create the following prefixes inside the bucket:

- `originals/`
- `thumbnails/`

The `originals/` prefix stores uploaded source images, while the `thumbnails/` prefix stores the processed images.

Keeping input and output objects in separate prefixes helps prevent recursive Lambda invocations.

## 4. AWS Lambda Configuration

### 4.1 Create the Lambda Function

Create a Lambda function from scratch using the following configuration:

| Setting | Value |
|---|---|
| Function name | `image-resizer-function` |
| Runtime | Python 3.12 |
| Architecture | x86_64 |
| AWS Region | `us-east-1` |
| Handler | `lambda_function.lambda_handler` |
| Execution role | `image-resizer-function-role-wyyezp51` |

The Lambda execution role provides the permissions required to access S3, DynamoDB, and CloudWatch Logs.

### 4.2 General Configuration

The Phase 2 configuration uses the following Lambda settings:

| Setting | Value |
|---|---|
| Memory | 256 MB |
| Timeout | 10 seconds |
| Ephemeral storage | 512 MB |
| SnapStart | Not enabled |

These settings were selected as initial configuration values for the extended workflow. Their suitability should be evaluated using actual execution metrics after deployment.

## 5. Prepare the Lambda Deployment Package

### 5.1 Project Dependencies

The Lambda function uses Pillow to process images.

The repository includes the following dependency declaration in `lambda/requirements.txt`:

```text
Pillow==12.2.0
```

The application also uses `boto3` to interact with Amazon S3 and Amazon DynamoDB. The current deployment approach relies on the AWS SDK included in the Python Lambda runtime.

### 5.2 Install Pillow for the Lambda Environment

Because the local development environment uses Windows while Lambda executes in a Linux environment, Pillow must be installed with compatible Linux binary dependencies.

From the local project directory, create an empty `lambda-package` directory and run:

```cmd
python -m pip install --platform manylinux2014_x86_64 --target lambda-package --implementation cp --python-version 3.12 --abi cp312 --only-binary=:all: Pillow==12.2.0
```

This installs Pillow and its dependencies for the Python 3.12 x86_64 Lambda environment.

### 5.3 Add the Lambda Handler

Copy the current deployment entry point:

`lambda/lambda_function.py`

into the root of the `lambda-package` directory.

The directory structure should resemble:

```text
lambda-package/
│
├── lambda_function.py
├── PIL/
├── Pillow.libs/
└── Other dependency files
```

The exact dependency files may vary depending on the installed Pillow wheel.

### 5.4 Create the ZIP Archive

Create a ZIP archive named:

`function.zip`

The archive must contain `lambda_function.py` and the Pillow dependency files at its root.

Do not place the entire `lambda-package` directory as an additional parent folder inside the ZIP archive.

The resulting package is uploaded directly to AWS Lambda.

## 6. IAM Execution Role and Permissions

The Lambda function uses a dedicated IAM execution role:

`image-resizer-function-role-wyyezp51`

The inline policy `ImageResizerS3Access` provides the application-specific S3 and DynamoDB permissions.

### 6.1 Amazon S3 Permissions

The function requires:

| IAM Action | Resource |
|---|---|
| `s3:GetObject` | `arn:aws:s3:::masoud-serverless-image-project-2026/originals/*` |
| `s3:PutObject` | `arn:aws:s3:::masoud-serverless-image-project-2026/thumbnails/*` |

These permissions allow the function to retrieve original images and upload processed thumbnails.

### 6.2 DynamoDB Permission — Phase 2

The Phase 2 implementation requires one additional IAM permission:

| IAM Action | Resource |
|---|---|
| `dynamodb:PutItem` | The `serverless-image-metadata` table ARN in `us-east-1` |

The permission is restricted to the designated table.

The current implementation does not require DynamoDB read, scan, or delete permissions.

### 6.3 CloudWatch Logs Permissions

The execution role also includes the required CloudWatch Logs permissions:

- `logs:CreateLogGroup`
- `logs:CreateLogStream`
- `logs:PutLogEvents`

These permissions allow Lambda execution logs to be recorded for monitoring and troubleshooting.

For the detailed IAM configuration, see:

[IAM Permissions and Security Documentation](01-iam-permissions.md)

## 7. Amazon DynamoDB Configuration — Phase 2

### 7.1 Create the Metadata Table

Create a DynamoDB table with the following configuration:

| Setting | Value |
|---|---|
| Table name | `serverless-image-metadata` |
| Partition key | `image_id` |
| Partition key type | String |
| Sort key | None |
| Capacity mode | On-demand |
| Table class | Standard |
| Secondary indexes | None |
| Deletion protection | Disabled |

The table stores metadata associated with each processed image.

### 7.2 Metadata Structure

The Phase 2 Lambda function writes the following attributes:

| Attribute | Description |
|---|---|
| `image_id` | Deterministic identifier for the source bucket and object key |
| `source_bucket` | Name of the source S3 bucket |
| `original_key` | Original image object key |
| `thumbnail_key` | Processed image object key |
| `original_size_bytes` | Original image size in bytes |
| `thumbnail_size_bytes` | Processed image size in bytes |
| `content_type` | MIME type of the processed image |
| `image_format` | Original image format |
| `original_width` | Original image width |
| `original_height` | Original image height |
| `thumbnail_width` | Processed image width |
| `thumbnail_height` | Processed image height |
| `processed_at` | UTC timestamp of processing |
| `status` | Processing status |

The `image_id` is generated using SHA-256 from the source bucket name and object key. Reprocessing the same source key therefore updates the existing item rather than creating another item with a different identifier.

## 8. Configure Lambda Environment Variables — Phase 2

The Phase 2 Lambda function reads the DynamoDB table name from an environment variable.

Configure the following variable under the Lambda function's environment variables:

| Key | Value |
|---|---|
| `METADATA_TABLE_NAME` | `serverless-image-metadata` |

The application retrieves this value using:

```python
os.environ.get("METADATA_TABLE_NAME")
```

The function raises an error if the variable is missing.

## 9. Upload the Lambda Deployment Package

After preparing the Phase 2 ZIP archive:

1. Open the AWS Lambda console.
2. Select `image-resizer-function`.
3. Navigate to the Code section.
4. Choose the option to upload a `.zip` file.
5. Select `function.zip`.
6. Upload the package.
7. Confirm that the handler remains:

   `lambda_function.lambda_handler`

The Phase 2 deployment must use the updated `lambda_function.py` from the repository.

After uploading, verify that the Lambda function has the expected runtime, architecture, memory, timeout, and environment variable configuration.

## 10. Configure the S3 Event Notification

The S3 bucket uses an event notification to invoke Lambda when an original image is uploaded.

Configuration:

| Setting | Value |
|---|---|
| Event name | `process-original-images` |
| Event type | `s3:ObjectCreated:*` |
| Prefix | `originals/` |
| Suffix | Not configured |
| Destination | `image-resizer-function` |

The Lambda resource-based policy allows the designated S3 bucket to invoke the function.

The event notification filters uploads using the `originals/` prefix. Processed images are stored under `thumbnails/`, preventing output objects from triggering another processing cycle.

## 11. End-to-End Testing and Validation

### 11.1 Phase 1 Validation

Phase 1 was successfully tested by uploading an image to the `originals/` prefix.

The following workflow was validated:

1. S3 received the original image.
2. The S3 ObjectCreated event invoked Lambda.
3. Lambda retrieved the original image.
4. Pillow resized and optimized the image.
5. Lambda uploaded the processed image to `thumbnails/`.
6. CloudWatch Logs recorded execution information.

An example test produced the following result:

| Measurement | Original | Thumbnail |
|---|---:|---:|
| File size | 85.8 KB | 14.3 KB |
| File name | `beach.jpg` | `beach.jpg` |

The resulting file size reduction was approximately 83.3%.

### 11.2 Phase 2 Validation

After deploying the Phase 2 Lambda package, perform a new end-to-end test using a new JPEG or PNG image uploaded to the `originals/` prefix.

Verify the following:

**Amazon S3**

- The original image appears under `originals/`.
- The processed image appears under `thumbnails/`.
- The processed image has the expected dimensions and content type.

**Amazon DynamoDB**

- Open the `serverless-image-metadata` table.
- Explore the table items.
- Confirm that a new item exists.
- Verify that `image_id` is populated.
- Verify the original and thumbnail object keys.
- Verify file sizes, image dimensions, timestamp, and `COMPLETED` status.

**Amazon CloudWatch Logs**

- Open the Lambda function's log group.
- Inspect the latest invocation.
- Confirm that image processing completed.
- Confirm that the metadata write succeeded.
- Review execution duration and maximum memory usage.

Use a new object key for the first Phase 2 test to make the new invocation easy to identify.

### 11.3 Execution Metrics

After testing, record the following metrics from the Lambda execution report:

- Duration
- Billed Duration
- Memory Size
- Max Memory Used
- Init Duration, when reported

These metrics help evaluate the selected memory and timeout configuration.

## 12. Troubleshooting

### 12.1 Unsupported Image Format: None

**Issue:**

The Lambda function initially returned:

`ValueError: Unsupported image format: None`

**Cause:**

The image format was being accessed after applying the EXIF orientation transformation.

**Resolution:**

The original image format was captured before applying `ImageOps.exif_transpose()`.

### 12.2 Pillow Deployment Package Compatibility

**Issue:**

Pillow requires dependencies compatible with the Lambda Linux environment.

**Resolution:**

The package was prepared using the `manylinux2014_x86_64` platform option for Python 3.12 and x86_64 architecture.

### 12.3 Missing Environment Variable

**Issue:**

The Phase 2 function cannot find the DynamoDB table name.

**Resolution:**

Verify that the Lambda environment variable is configured exactly as follows:

- Key: `METADATA_TABLE_NAME`
- Value: `serverless-image-metadata`

### 12.4 DynamoDB Access Denied

**Issue:**

The Lambda function receives an authorization error while writing metadata.

**Resolution:**

Verify that the execution role includes `dynamodb:PutItem` permission for the exact `serverless-image-metadata` table ARN in `us-east-1`.

Do not resolve this issue by granting unrestricted DynamoDB permissions.

### 12.5 Lambda Import or Module Error

**Issue:**

Lambda cannot locate the handler module.

**Resolution:**

Verify that:

- The ZIP archive contains `lambda_function.py` at its root.
- The configured handler is `lambda_function.lambda_handler`.
- The deployed package contains the required Pillow dependencies.

## 13. Deployment and Cost Considerations

The project uses managed, serverless AWS services and does not require a continuously running EC2 instance.

However, AWS usage may still incur charges, including:

- S3 object storage and requests.
- Lambda requests and execution duration.
- DynamoDB on-demand requests and storage.
- CloudWatch Logs ingestion and storage.

On-demand DynamoDB capacity avoids provisioning fixed read and write capacity, but it does not mean that requests are free.

Before conducting additional tests:

- Review the AWS Billing and Cost Management dashboard.
- Use small test images.
- Avoid unnecessary repeated uploads.
- Remove temporary test objects when no longer needed.
- Review and remove unused resources when the project is no longer in use.

## 14. Project Deployment Status

### Phase 1

**Status:** Successfully deployed and end-to-end tested.

Implemented services:

- Amazon S3
- AWS Lambda
- AWS IAM
- Amazon CloudWatch Logs
- Python 3.12
- Pillow

### Phase 2

**Status:** Source code and supporting AWS configuration prepared; Lambda deployment and end-to-end validation pending.

Prepared components:

- DynamoDB table `serverless-image-metadata`
- IAM permission `dynamodb:PutItem`
- Lambda environment variable `METADATA_TABLE_NAME`
- Updated Lambda memory and timeout configuration
- Phase 2 Lambda source code

The Phase 2 implementation should be marked as completed only after the updated deployment package has been uploaded and the S3-to-Lambda-to-DynamoDB workflow has been successfully tested.

---

*This project is part of an ongoing AWS Cloud Learning and Projects portfolio.*
