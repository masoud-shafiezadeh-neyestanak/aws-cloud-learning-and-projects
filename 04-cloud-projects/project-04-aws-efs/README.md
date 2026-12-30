
# Project 04 — Amazon EFS Regional File System with EC2

**Project Type:** Hands-on AWS Cloud Project  
**Implementation Period:** December 2026  
**AWS Region:** US East (N. Virginia) — `us-east-1`  
**Status:** Implementation and validation completed; project-specific EFS resources cleaned up after testing.

## 1. Project Overview

This project demonstrates the configuration and use of Amazon Elastic File System (Amazon EFS) with an Amazon EC2 Linux instance.

The objective was to create a Regional EFS file system, configure secure network access, mount it on an EC2 client, and validate basic file operations and data persistence.

The file system was mounted on an Amazon Linux 2023 EC2 instance using the EFS mount helper with TLS encryption. File creation, reading, unmounting, and remounting were performed to verify that stored data remained accessible.

This project provided practical experience with AWS storage, networking, Linux administration, NFS, encryption, and infrastructure lifecycle management.

## 2. Project Objectives

- Create and configure a Regional Amazon EFS file system.
- Configure mount targets across multiple Availability Zones.
- Apply network access controls using dedicated Security Groups.
- Install and configure Amazon EFS utilities on EC2.
- Mount EFS securely using TLS and NFSv4.
- Verify file creation, reading, and persistence.
- Document the configuration, validation process, and cleanup activities.

## 3. Architecture During Implementation

The architecture consisted of a Regional Amazon EFS file system and an Amazon EC2 Linux client.

The EFS file system had three mount targets across three Availability Zones. The EC2 instance was located in `us-east-1c` and connected through the mount target in the same Availability Zone.

### Architecture Flow

```text
Amazon EC2 Instance
Amazon Linux 2023 — us-east-1c
          |
          | EFS Mount Helper
          | TLS / NFSv4
          | TCP Port 2049
          |
          v
EFS Mount Target — us-east-1c
          |
          v
Regional Amazon EFS
          |
          +--- Mount Target — us-east-1a
          |
          +--- Mount Target — us-east-1b
          |
          +--- Mount Target — us-east-1c
```

**Validation scope:** The implementation and mount test were performed using one EC2 client. Concurrent access from multiple EC2 instances and cross-AZ failover testing were outside the scope of this lab.

## 4. AWS Services and Technologies

| Service / Technology | Purpose |
|---|---|
| Amazon EFS | Managed shared file storage |
| Amazon EC2 | Linux client used to access EFS |
| Amazon VPC | Network environment |
| Security Groups | Controlled NFS network access |
| Amazon Linux 2023 | EC2 operating system |
| amazon-efs-utils | EFS mounting utility |
| NFSv4 | File system access protocol |
| TLS | Encryption in transit |
| AWS Backup | EFS automatic backup integration |
| Cost Explorer | Cost observation |

## 5. EFS Configuration

| Setting | Configuration |
|---|---|
| AWS Region | `us-east-1` |
| File System Type | Regional |
| Performance Mode | General Purpose |
| Throughput Mode | Elastic |
| Encryption at Rest | Enabled |
| Mount Targets | 3 |
| Availability Zones | `us-east-1a`, `us-east-1b`, `us-east-1c` |
| Lifecycle Management | Infrequent Access after 30 days |
| Archive Lifecycle | After 90 days without access |
| Automatic Backups | Initially enabled; subsequently disabled during cleanup |

### EC2 Client Configuration

| Setting | Configuration |
|---|---|
| Instance Type | `t2.micro` |
| Operating System | Amazon Linux 2023 |
| Architecture | x86_64 |
| Availability Zone | `us-east-1c` |
| EFS Utilities | `amazon-efs-utils 4.0.1` |
| Mount Protocol | NFSv4 |
| Mount Encryption | TLS |
| Mount Directory | `/mnt/efs` |

## 6. Network and Security Configuration

A dedicated Security Group named `efs-demo` was created for the EFS mount targets.

The inbound rule allowed:

| Type | Protocol | Port | Source |
|---|---|---:|---|
| NFS | TCP | 2049 | EC2 Security Group |

This configuration restricted NFS access to the intended EC2 client Security Group instead of exposing the file system to unrestricted network access.

Encryption at rest was enabled for the EFS file system, and TLS was used for the client mount connection.

## 7. Implementation and Validation

The following operations were completed:

1. Created a Regional EFS file system.
2. Configured three mount targets across Availability Zones.
3. Created a dedicated EFS Security Group.
4. Allowed NFS traffic from the EC2 Security Group on TCP port 2049.
5. Installed `amazon-efs-utils` on Amazon Linux 2023.
6. Created the `/mnt/efs` mount directory.
7. Mounted EFS using TLS.
8. Verified the mount using `df -hT`.
9. Created and read a test file.
10. Unmounted and remounted the file system.
11. Verified that the previously stored file remained accessible.

### Persistence Test

Test file:

`test-file.txt`

Test content:

`Hello Amazon EFS - My First Lab`

The content was successfully retrieved after unmounting and remounting EFS.

This confirmed that the file remained stored on EFS rather than only on the local EC2 filesystem.

## 8. Results

The implementation successfully demonstrated:

- Regional EFS configuration.
- Mount target deployment across three Availability Zones.
- Restricted NFS network access.
- Secure EFS mounting using TLS.
- NFSv4 connectivity from an EC2 Linux client.
- Successful file creation and read operations.
- Data persistence after unmounting and remounting.

The test validated basic connectivity and persistence. It was not a production deployment or a performance, concurrency, or failover benchmark.

## 9. Cost Observation and Resource Cleanup

Cost Explorer was reviewed for December 1–30, 2026.

The console displayed:

| AWS Service | Reported Cost |
|---|---:|
| Elastic File System | $0.00 |
| AWS Backup | $0.00 |

These values represent the charges displayed in Cost Explorer at the time of review. They do not imply that EFS or AWS Backup is permanently free of charge. Billing data may also be subject to reporting delays.

### Cleanup Activities

After implementation and evidence collection:

- The EFS file system was deleted.
- Its associated mount targets were removed with the file system.
- The dedicated `efs-demo` Security Group was deleted.
- EFS automatic backups were disabled.
- Seven existing AWS Backup recovery points remained under their configured 35-day retention period.
- The EC2 instance was retained for future learning projects, and a stop request was initiated rather than terminating it.

The EC2 instance was retained as a reusable lab environment and is not required for the completed EFS implementation.

## 10. Evidence and Documentation

The implementation evidence is preserved in the following directory:

[`screenshots/`](./screenshots/)

The Initial Run documentation includes seven screenshots covering:

- EFS configuration
- Network and mount targets
- Security Group configuration
- EC2 instance details
- EFS utilities installation
- Mount validation
- Read/write and persistence testing

See the [Initial Run Documentation](./screenshots/initial-run/README.md) for the detailed implementation record.

## 11. Project Limitations

This was a hands-on learning project, not a production deployment.

The following areas were not tested:

- Concurrent access from multiple EC2 instances.
- Application-level shared storage workloads.
- Performance benchmarking under load.
- Cross-AZ client failover.
- Production backup and recovery procedures.

These areas can be explored in future implementations.

## 12. Project Outcome

The initial Amazon EFS implementation was completed and successfully validated.

The project demonstrated the practical integration of Amazon EFS with an EC2 Linux client, secure NFS connectivity, basic file operations, and data persistence.

After testing, the project-specific EFS resources were cleaned up, while the implementation evidence and documentation were preserved in GitHub.

**Project:** Project 04 — Amazon EFS Regional File System with EC2  
**Implementation Period:** December 2026  
**Project Type:** Hands-on AWS Cloud Learning Project

