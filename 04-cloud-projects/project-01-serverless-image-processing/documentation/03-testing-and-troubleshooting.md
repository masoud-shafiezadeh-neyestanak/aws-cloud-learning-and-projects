# Testing and Troubleshooting — Serverless Image Processing

## 1. Overview

This document records the testing process, observed results, and troubleshooting activities for the Serverless Image Processing project.

The project uses Amazon S3, AWS Lambda, the Python Pillow library, Amazon DynamoDB, IAM, and Amazon CloudWatch. Phase 1 validated image resizing and storage. Phase 2 extended the workflow to persist image metadata in DynamoDB.

On December 9, 2026, the deployed Phase 2 workflow passed an end-to-end test using a JPEG image. The test verified S3 event invocation, image processing, thumbnail storage, metadata persistence, and successful Lambda execution logs.

## 2. Testing Environment

| Component | Configuration |
|---|---|
| AWS Region | `us-east-1` |
| S3 Bucket | `masoud-serverless-image-project-2026` |
| Input Prefix | `originals/` |
| Output Prefix | `thumbnails/` |
| S3 Event Notification | `process-original-images` |
| Event Type | `s3:ObjectCreated:*` |
| Lambda Function | `image-resizer-function` |
| Runtime | Python 3.12 |
| Handler | `lambda_function.lambda_handler` |
| Architecture | x86_64 |
| Memory | 256 MB |
| Timeout | 10 seconds |
| Image Processing Library | Pillow 12.2.0 |
| DynamoDB Table | `serverless-image-metadata` |
| DynamoDB Partition Key | `image_id` (String) |

## 3. Test Cases and Results

### Test 1: Lambda Handler Validation

**Objective:** Verify that the Lambda handler can execute without processing an S3 record.

**Test method:** A basic test event containing an empty `Records` array was submitted:

```json
{
  "Records": []
}
```

**Expected result:** The handler should complete without attempting to retrieve an S3 object.

**Observed result:** The test completed successfully during the earlier handler validation.

**Status:** Passed.

**Scope note:** This test validates basic handler execution only; it does not validate the S3 image-processing workflow.

### Test 2: S3 Event Notification and Lambda Invocation

**Objective:** Verify that uploading an image under `originals/` invokes the Lambda function.

**Test method:** The Phase 2 test image was uploaded to:

`originals/phase2-test-20261209.jpg`

**Expected result:** The `process-original-images` notification should deliver an `s3:ObjectCreated:*` event to `image-resizer-function`.

**Observed result:** CloudWatch recorded one invocation for the selected test window. The application log contained the expected `Processing image` message for the uploaded object.

**Status:** Passed.

### Test 3: Image Format Detection and Processing

**Objective:** Verify that Lambda retrieves the original image and processes it using Pillow.

**Test method:** The JPEG image was processed by the deployed Lambda function.

**Expected result:** The function should identify the image format, apply EXIF orientation handling, resize the image while maintaining its aspect ratio, and optimize the output.

**Observed result:** CloudWatch recorded `Original image format: JPEG`. The original dimensions were 800 × 583 pixels. The generated thumbnail dimensions were 300 × 219 pixels.

**Status:** Passed for the tested JPEG image.

### Test 4: Thumbnail Storage in S3

**Objective:** Verify that the generated thumbnail is stored under the correct S3 prefix.

**Expected result:** The thumbnail should be written to:

`thumbnails/phase2-test-20261209.jpg`

**Observed result:** The object was present in the `thumbnails/` prefix. CloudWatch recorded:

```text
Thumbnail successfully created: s3://masoud-serverless-image-project-2026/thumbnails/phase2-test-20261209.jpg
```

**Status:** Passed.

### Test 5: Metadata Persistence in DynamoDB

**Objective:** Verify that Lambda writes metadata after the thumbnail upload succeeds.

**Expected result:** A new item should appear in the `serverless-image-metadata` table with a populated `image_id`, the source and thumbnail keys, image dimensions, file sizes, content type, timestamp, and `COMPLETED` status.

**Observed result:** The item was found in DynamoDB with the following values:

| Attribute | Observed value |
|---|---|
| `source_bucket` | `masoud-serverless-image-project-2026` |
| `original_key` | `originals/phase2-test-20261209.jpg` |
| `thumbnail_key` | `thumbnails/phase2-test-20261209.jpg` |
| `original_size_bytes` | `110985` |
| `thumbnail_size_bytes` | `17730` |
| `image_format` | `JPEG` |
| `content_type` | `image/jpeg` |
| `original_width` | `800` |
| `original_height` | `583` |
| `thumbnail_width` | `300` |
| `thumbnail_height` | `219` |
| `status` | `COMPLETED` |
| `processed_at` | `2026-12-09T17:48:23+00:00` |

The item also contained a deterministic SHA-256 `image_id`.

CloudWatch recorded:

```text
Image metadata saved to DynamoDB table serverless-image-metadata for image_id 4e449234bdc425972bc9d4f8576a7fa0aa726d231ab7f11ddfa73add1c26461a
```

**Status:** Passed.

### Test 6: CloudWatch Application Logs and Lambda Metrics

**Objective:** Verify that the invocation completed without errors and that the application emitted the expected processing messages.

**Observed application log messages:**

```text
Processing image: s3://masoud-serverless-image-project-2026/originals/phase2-test-20261209.jpg
Original image format: JPEG
Thumbnail successfully created: s3://masoud-serverless-image-project-2026/thumbnails/phase2-test-20261209.jpg
Image metadata saved to DynamoDB table serverless-image-metadata for image_id 4e449234bdc425972bc9d4f8576a7fa0aa726d231ab7f11ddfa73add1c26461a
Invocation completed. Processed: 1; skipped: 0
```

**Observed Lambda metrics for the selected invocation:**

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

**Status:** Passed.

These are observations from one test invocation. They should not be treated as a benchmark for other image sizes or production workloads.

### Test 7: Event Loop Prevention

**Objective:** Prevent generated thumbnails from triggering another image-processing invocation.

**Implementation:**

- The S3 event notification filters object creation events using the `originals/` prefix.
- The Lambda handler independently skips keys that do not begin with `originals/`.
- Generated images are stored under `thumbnails/`.

**Observed result:** The S3 trigger configuration showed the `originals/` prefix. The Phase 2 test produced one invocation in the selected CloudWatch test window, and the function reported `Processed: 1; skipped: 0`.

**Status:** Configuration and application-level safeguards verified. The test did not include a separate stress test of repeated or concurrent uploads.

## 4. Image Size Result

The Phase 2 JPEG test produced the following result:

| Measurement | Original | Thumbnail |
|---|---:|---:|
| File size | 110,985 bytes | 17,730 bytes |
| Dimensions | 800 × 583 pixels | 300 × 219 pixels |
| Format | JPEG | JPEG |

The observed file-size reduction was approximately **84.0%**.

The result applies to this test image. Actual output size depends on image dimensions, format, and content.

## 5. Troubleshooting

### Issue 1: Pillow Deployment Package Compatibility

**Problem:**

The development environment used Windows, while the Lambda runtime executes in a Linux environment. Installing the Windows Pillow wheel would not provide the compatible binary dependencies required by the Lambda runtime.

**Resolution:**

Pillow was installed for Python 3.12, x86_64, and the manylinux2014 platform using:

```cmd
python -m pip install --platform manylinux2014_x86_64 --target lambda-package --implementation cp --python-version 3.12 --abi cp312 --only-binary=:all: Pillow==12.2.0
```

The deployment ZIP was assembled with `lambda_function.py` and the Pillow package contents at the archive root. The ZIP was checked to confirm that `lambda_function.py` and `PIL/__init__.py` were present at the root.

**Observed package verification:**

- `lambda_function.py at root: True`
- `Pillow package present: True`
- Total files: 239
- ZIP size: 8,517,424 bytes

### Issue 2: Unsupported Image Format: None

**Problem:**

An earlier Lambda execution reported:

```text
ValueError: Unsupported image format: None
```

**Cause:**

The original image format was being read after the EXIF orientation transformation. The transformed image object did not retain the original format attribute in the expected way.

**Resolution:**

The implementation now captures the format before applying EXIF orientation correction:

```python
image_format = source_image.format
image = ImageOps.exif_transpose(source_image)
```

The function then uses the saved `image_format` value when selecting the output format and content type.

**Result:** The JPEG test completed successfully.

### Issue 3: DynamoDB Access Denied

**Potential symptom:**

Lambda logs an authorization error when writing image metadata.

**Resolution:**

Verify that the Lambda execution role has `dynamodb:PutItem` permission scoped to the exact `serverless-image-metadata` table ARN in `us-east-1`. Do not resolve the problem by granting unrestricted DynamoDB permissions.

### Issue 4: Missing Environment Variable

**Potential symptom:**

The function raises an error stating that `METADATA_TABLE_NAME` is not set.

**Resolution:**

Verify the Lambda environment variable:

| Key | Value |
|---|---|
| `METADATA_TABLE_NAME` | `serverless-image-metadata` |

### Issue 5: Lambda Import or Module Error

**Potential symptom:**

Lambda cannot locate the handler module or import Pillow.

**Resolution:**

Verify that:

- `lambda_function.py` is at the ZIP archive root.
- The handler is `lambda_function.lambda_handler`.
- The ZIP contains the Linux-compatible Pillow dependencies at the archive root.
- The runtime is Python 3.12 and the architecture is x86_64.

## 6. Limitations and Further Testing

The December 9, 2026 end-to-end test validated one JPEG image. The following cases have not yet been verified as part of this test record:

- PNG image processing.
- Images containing EXIF orientation metadata.
- Unsupported image formats and corrupted files.
- Very large images or unusually high pixel counts.
- Duplicate or repeated S3 event delivery.
- Reprocessing the same object key and confirming the expected DynamoDB item update.
- Failure and retry behavior when S3 or DynamoDB operations fail.
- Performance under concurrent uploads.

The current application writes a metadata item only after the thumbnail upload succeeds. It uses a deterministic ID based on the source bucket and key; therefore, processing the same key again addresses the same DynamoDB item. The design does not retain a history of overwritten S3 object versions.

Further hardening before production use may include input-size limits, safeguards against decompression-heavy images, structured exception handling, retry and failure-destination design, CloudWatch alarms, and automated tests.

## 7. Conclusion

The Phase 2 end-to-end test passed for the tested JPEG image. S3 invoked Lambda, Pillow generated a thumbnail, the thumbnail was stored in S3, metadata was written to DynamoDB, and CloudWatch recorded successful completion with no reported errors.

The project is a validated learning implementation. Additional test coverage and operational safeguards would be required before treating it as a production-ready image-processing service.
