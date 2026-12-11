# IAM Permissions and Security Documentation

## 1. Overview

This document describes the AWS Identity and Access Management (IAM) configuration used by the Serverless Image Processing project.

The deployed AWS Lambda function uses a dedicated IAM execution role to access Amazon S3, Amazon DynamoDB, and Amazon CloudWatch Logs.

The permissions follow the Principle of Least Privilege: the function receives only the actions and resource access required by the current image-processing and metadata-storage workflow.

**Implementation status:** The S3 and DynamoDB permissions documented here are configured on the existing Lambda execution role and were used successfully during the Phase 2 end-to-end JPEG test on December 9, 2026.

## 2. Lambda Execution Role

**Role Name:** `image-resizer-function-role-wyyezp51`

**Role ARN pattern:**

`arn:aws:iam::<AWS_ACCOUNT_ID>:role/service-role/image-resizer-function-role-wyyezp51`

The account ID is represented by a placeholder to avoid publishing the full account identifier in public documentation. The actual ARN can be checked in the IAM console.

This execution role provides the permissions required by the Lambda function to access the project's AWS resources.

## 3. Attached and Inline Policies

The execution role contains the following policies:

| Policy | Type | Purpose |
|---|---|---|
| `AWSLambdaBasicExecutionRole-5080d4dc-d51e-4488-afb4-77e9898031d4` | Customer managed | CloudWatch Logs permissions |
| `ImageResizerS3Access` | Customer inline | S3 object read/write permissions and DynamoDB metadata write permission |

The policy names and permissions above reflect the role configuration checked in the AWS IAM console during Phase 2 deployment validation.

## 4. CloudWatch Logs Permissions

**Policy:** `AWSLambdaBasicExecutionRole-5080d4dc-d51e-4488-afb4-77e9898031d4`

This policy provides the Lambda function with permissions to create log groups, create log streams, and publish log events.

| IAM Action | Purpose |
|---|---|
| `logs:CreateLogGroup` | Creates a CloudWatch log group |
| `logs:CreateLogStream` | Creates a log stream |
| `logs:PutLogEvents` | Writes execution logs |

These permissions allow Lambda execution information to be recorded in Amazon CloudWatch Logs for monitoring and troubleshooting.

## 5. Amazon S3 and DynamoDB Permissions

**Policy:** `ImageResizerS3Access`

This inline policy defines the Lambda function's permissions for accessing the project's S3 bucket and storing image metadata in the designated DynamoDB table.

### 5.1 Read Original Images

The following statement allows Lambda to retrieve original images from the `originals/` prefix:

```json
{
  "Sid": "ReadOriginalImages",
  "Effect": "Allow",
  "Action": [
    "s3:GetObject"
  ],
  "Resource": "arn:aws:s3:::masoud-serverless-image-project-2026/originals/*"
}
```

### 5.2 Write Processed Images

The following statement allows Lambda to upload processed thumbnails into the `thumbnails/` prefix:

```json
{
  "Sid": "WriteThumbnails",
  "Effect": "Allow",
  "Action": [
    "s3:PutObject"
  ],
  "Resource": "arn:aws:s3:::masoud-serverless-image-project-2026/thumbnails/*"
}
```

### 5.3 Write Image Metadata to DynamoDB

The deployed Phase 2 implementation writes image metadata to the `serverless-image-metadata` DynamoDB table using `dynamodb:PutItem`.

The following statement is included in the `ImageResizerS3Access` inline policy:

```json
{
  "Sid": "WriteImageMetadata",
  "Effect": "Allow",
  "Action": [
    "dynamodb:PutItem"
  ],
  "Resource": "arn:aws:dynamodb:us-east-1:<AWS_ACCOUNT_ID>:table/serverless-image-metadata"
}
```

The account ID is intentionally represented by a placeholder in this public document. In the deployed IAM policy, the resource ARN is scoped to the actual `serverless-image-metadata` table in `us-east-1`.

This permission allows Lambda to create or replace a metadata item in the specified table. The current implementation does not require `Scan`, `GetItem`, or `DeleteItem` permissions.

## 6. Principle of Least Privilege

The IAM configuration follows the Principle of Least Privilege by granting only the permissions required by the current function implementation.

Key security decisions include:

- Lambda can read objects only from the S3 `originals/` prefix.
- Lambda can write objects only to the S3 `thumbnails/` prefix.
- Lambda does not have `s3:DeleteObject` permission.
- Lambda does not have unrestricted S3 access.
- DynamoDB write access is restricted to the `serverless-image-metadata` table.
- Lambda has only `dynamodb:PutItem` permission for the current metadata workflow.
- No DynamoDB read, scan, or delete permissions are granted.
- CloudWatch Logs permissions are provided through the Lambda execution role.
- No long-term AWS credentials are embedded in the application code.

## 7. Lambda Invocation Permission

In addition to its execution role, the Lambda function has a resource-based policy that allows Amazon S3 to invoke it.

The verified permission specifies:

- **Principal:** `s3.amazonaws.com`
- **Action:** `lambda:InvokeFunction`
- **Source account:** The project's AWS account
- **Source ARN:** `arn:aws:s3:::masoud-serverless-image-project-2026`

This allows the designated S3 bucket to invoke the function when matching object-creation events occur.

The S3 event notification is configured with the `s3:ObjectCreated:*` event type and the `originals/` prefix filter. The Lambda handler also checks the object key and skips objects outside that prefix.

## 8. Security Architecture Summary

| Security Component | Implementation |
|---|---|
| Lambda execution identity | Dedicated IAM execution role |
| S3 read access | `s3:GetObject` on `originals/*` |
| S3 write access | `s3:PutObject` on `thumbnails/*` |
| DynamoDB access | `dynamodb:PutItem` on `serverless-image-metadata` |
| Logging access | CloudWatch Logs permissions |
| Lambda invocation | S3 resource-based permission scoped to the source bucket and account |
| Public access | S3 Block Public Access enabled |
| Encryption | Default SSE-S3 encryption |

## 9. Phase 2 Validation

The IAM configuration was checked in the AWS console before the Phase 2 end-to-end test.

During the December 9, 2026 JPEG test:

- Lambda successfully read the original object from the S3 `originals/` prefix.
- Lambda successfully wrote the thumbnail to the `thumbnails/` prefix.
- Lambda successfully wrote the metadata item to the `serverless-image-metadata` table.
- CloudWatch recorded the successful metadata write and the completion message `Processed: 1; skipped: 0`.

This test confirms that the configured permissions supported the tested S3-to-Lambda-to-DynamoDB workflow. It does not replace broader security testing or a production security review.

## 10. Conclusion

The deployed project uses an IAM execution role and an S3 resource-based invocation permission to control access between AWS services.

By separating S3 read and write permissions, restricting DynamoDB access to a specific table, and limiting granted actions to the requirements of the application, the implementation demonstrates practical use of AWS IAM security principles and least-privilege access control.

The Phase 2 test on December 9, 2026 confirmed that the configured S3 and DynamoDB permissions allowed the tested image-processing workflow to complete successfully.
