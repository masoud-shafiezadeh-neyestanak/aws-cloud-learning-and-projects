# Initial Run – Implementation Evidence

This folder documents the initial hands-on implementation and validation of Amazon Elastic File System (Amazon EFS) with an existing Amazon EC2 instance.

The purpose of this run was to configure a network-accessible file system, mount it securely on an EC2 instance, and verify basic file operations and data persistence.

## Environment

| Component | Configuration |
|---|---|
| AWS Region | us-east-1 (N. Virginia) |
| Storage Service | Amazon EFS |
| File System Type | Regional |
| Performance Mode | General Purpose |
| Throughput Mode | Elastic |
| Encryption at Rest | Enabled |
| Operating System | Amazon Linux 2023 |
| EC2 Instance Type | t2.micro |
| EFS Utilities | amazon-efs-utils 4.0.1 |
| Mount Protocol | NFSv4 |
| Mount Encryption | TLS |
| Mount Directory | /mnt/efs |

## Initial EFS Configuration

- Regional EFS file system.
- Three available mount targets across us-east-1a, us-east-1b, and us-east-1c.
- EC2 client located in us-east-1c.
- Dedicated EFS security group.
- Inbound NFS access on TCP port 2049 from the EC2 security group.
- Automatic backups were enabled during this initial run.
- Lifecycle management was configured for transition to Infrequent Access after 30 days and Archive after 90 days without access.

## Implementation and Validation

The following operations were completed successfully:

1. Created the Amazon EFS file system.
2. Configured mount targets and network access.
3. Installed and verified amazon-efs-utils on Amazon Linux 2023.
4. Mounted EFS using TLS at `/mnt/efs`.
5. Verified the mounted file system using `df -hT`.
6. Created and read a test file.
7. Unmounted and remounted EFS.
8. Confirmed that the previously stored file remained accessible after remounting.

### Persistence Test

Test file:

`test-file.txt`

Expected content:

`Hello Amazon EFS - My First Lab`

The content was successfully retrieved after unmounting and mounting the file system again.

## Evidence Screenshots

| No. | Evidence | Description |
|---|---|---|
| 01 | [EFS Overview](./01-efs-overview.png) | File system configuration |
| 02 | [EFS Network](./02-efs-network.png) | Mount targets and Availability Zones |
| 03 | [Security Group](./03-efs-security-group.png) | NFS inbound rule |
| 04 | [EC2 Details](./04-ec2-instance-details.png) | EC2 instance configuration |
| 05 | [EFS Utilities](./05-efs-utilities-installed.png) | Installed package verification |
| 06 | [EFS Mount](./06-efs-mount-validation.png) | Mounted file system verification |
| 07 | [Read/Write & Persistence](./07-efs-read-write-persistence.png) | File operations and persistence validation |

## Cost Observation

Cost Explorer was reviewed for the period
December 1–30, 2026.

- Elastic File System: $0.00
- AWS Backup: $0.00

These values reflect the charges recorded during
the review period only. They do not imply that
Amazon EFS is permanently free of charge.
Actual costs depend on storage usage, storage
class, throughput, backups, and data transfer.

## Notes

This initial run was a hands-on learning exercise, not a production deployment.

The configuration and cost settings will be reviewed before the next implementation run. The initial configuration is preserved here as implementation evidence.
