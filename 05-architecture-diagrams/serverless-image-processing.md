# Serverless Image Processing — Target Architecture (Phase 2)

## Status

**Status: Planned enhancement — Amazon DynamoDB has not yet been implemented in the deployed Phase 1 project.**

The current deployed implementation consists of Amazon S3, AWS Lambda, IAM, CloudWatch Logs, and the Pillow image-processing library. This document describes the proposed target architecture after the planned DynamoDB integration is completed and tested.

## Target Workflow

1. A user uploads an image to the `originals/` prefix in Amazon S3.
2. Amazon S3 stores the original image and sends an ObjectCreated event to AWS Lambda.
3. Lambda retrieves the original image and processes it using Pillow.
4. Lambda uploads the processed image to the `thumbnails/` prefix in Amazon S3.
5. After successful processing and thumbnail upload, Lambda writes the image metadata to Amazon DynamoDB.
6. Amazon CloudWatch Logs records Lambda execution information.

## Proposed AWS Services

- Amazon S3 — original and processed image storage.
- Amazon S3 Event Notifications — event-driven invocation.
- AWS Lambda — image processing and metadata persistence.
- Amazon DynamoDB — image metadata storage.
- AWS IAM — least-privilege permissions for service access.
- Amazon CloudWatch Logs — execution logs and troubleshooting.

## Target Architecture Flow

```text
User
  |
  v
Amazon S3 (originals/)
  |
  v
S3 ObjectCreated Event
  |
  v
AWS Lambda (Pillow Image Processing)
  |
  +------> Amazon S3 (thumbnails/)
  |
  +------> Amazon DynamoDB (Image Metadata)
  |
  v
Amazon CloudWatch Logs
```

## Implementation Boundary

DynamoDB is a planned Phase 2 enhancement. It must not be described as a deployed or tested component until the table, IAM permissions, Lambda integration, and end-to-end tests have been completed.
