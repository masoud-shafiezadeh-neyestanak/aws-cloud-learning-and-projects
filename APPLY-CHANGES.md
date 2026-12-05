# Project 01 — Phase 1 Repository Corrections

This package contains prepared file additions and replacements for:

`04-cloud-projects/project-01-serverless-image-processing/`

It does not deploy or change any AWS resources. Apply the files manually in GitHub so the commits remain authored by the repository owner.

## Files to add

- `04-cloud-projects/project-01-serverless-image-processing/lambda/lambda_function.py`
- `04-cloud-projects/project-01-serverless-image-processing/lambda/requirements.txt`
- `04-cloud-projects/project-01-serverless-image-processing/screenshots/README.md`

## Files to replace

- `04-cloud-projects/project-01-serverless-image-processing/documentation/01-iam-permissions.md`
- `04-cloud-projects/project-01-serverless-image-processing/documentation/02-deployment-guide.md`
- `05-architecture-diagrams/serverless-image-processing.md`

## Existing screenshot relocation

The repository currently stores the existing PNG under a directory whose name contains two leading spaces:

`04-cloud-projects/project-01-serverless-image-processing/documentation/  screenshots/01-s3-originals-and-thumbnails.png`

Move or re-upload that same image to:

`04-cloud-projects/project-01-serverless-image-processing/screenshots/01-s3-originals-and-thumbnails.png`

Then remove the old PNG and the old `documentation/  screenshots/README.md`. The new `screenshots/README.md` in this package has the correct relative image link.

## README.md small edit

In the Project Structure section of the project README, ensure the lambda section reads:

```text
├── lambda/
│   ├── lambda_function.py
│   └── requirements.txt
```

The README already refers to the root `screenshots/` directory. Once the image has been moved, that link will resolve correctly.

## Deployment Guide link correction

The IAM document link in `02-deployment-guide.md` is corrected to `01-iam-permissions.md`.

## Public documentation hygiene

The IAM role ARN in the replacement IAM document uses `<AWS_ACCOUNT_ID>` as a placeholder rather than displaying the actual account identifier. The role name and permissions are retained.

## Suggested commit message

`docs: restore Lambda source and fix Project 01 documentation`
