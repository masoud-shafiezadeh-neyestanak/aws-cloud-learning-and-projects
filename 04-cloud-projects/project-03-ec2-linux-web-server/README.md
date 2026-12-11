# Project 03 — EC2 Linux Web Server on AWS

**Project Type:** Hands-on AWS Implementation  
**Status:** Deployment, testing, documentation, and project-specific AWS resource cleanup completed; final November 2026 invoice verification pending.  
**Implementation Date:** 14 November 2026  
**AWS Region:** US East (N. Virginia) — `us-east-1`

## 1. Project Overview

This project documents the deployment and operation of a Linux-based web server using Amazon EC2.

An Amazon Linux 2023 instance was provisioned in a public subnet, secured with an EC2 Security Group, and configured to run Nginx. A custom static HTML page was deployed and successfully accessed through the instance's public IPv4 address.

The instance and project-specific billable resources were subsequently cleaned up after testing and evidence collection. The architecture and screenshots in this repository describe the environment as it existed during the implementation; they do not represent currently running infrastructure.

The project provides practical experience with EC2 provisioning, networking, security, EBS storage, SSH connectivity, Linux administration, and basic web server deployment.

## 2. Project Objectives

- Provision an Amazon EC2 Linux instance.
- Configure networking and Security Group rules.
- Deploy an encrypted EBS root volume.
- Establish restricted SSH connectivity.
- Install and configure Nginx.
- Deploy a custom HTML web page.
- Test HTTP connectivity and server responses.
- Document the architecture and implementation.
- Review AWS costs and clean up project-specific resources.

## 3. AWS Services and Technologies

| Service / Technology | Purpose |
|---|---|
| Amazon EC2 | Hosted the Linux web server during the lab |
| Amazon VPC | Virtual networking |
| VPC Subnet | Network placement |
| Internet Gateway | Internet connectivity |
| Route Table | Network traffic routing |
| Security Group | Instance-level firewall |
| Amazon EBS | Persistent root storage |
| AWS KMS | EBS volume encryption using an AWS managed key |
| Amazon Linux 2023 | Operating system |
| SSH | Remote server access |
| Nginx | Web server |
| HTML | Static website content |
| `curl` | HTTP response testing |

## 4. Architecture During Implementation

The project used a single Amazon EC2 instance in a public subnet within the default Amazon VPC. Nginx ran on Amazon Linux 2023 and served a custom static HTML page over HTTP.

**Lifecycle note:** The architecture below represents the deployed lab environment during testing. The EC2 instance and project-specific resources were subsequently terminated or removed during cleanup.

### Architecture Diagram

```mermaid
flowchart TD
    U[Website Visitor / Browser]
    NET[Internet]
    IGW[Internet Gateway]

    subgraph VPC["Default Amazon VPC — 172.31.0.0/16"]
        RT["Main Route Table"]
        subgraph SUBNET["Public Subnet — 172.31.16.0/20"]
            SG["Security Group"]
            EC2["Amazon EC2 — t3.micro"]
            NGINX["Nginx Web Server"]
            HTML["Custom index.html"]
        end
    end

    U -->|HTTP Request :80| NET
    NET --> IGW
    IGW --> RT
    RT --> SG
    SG --> EC2
    EC2 --> NGINX
    NGINX --> HTML
    HTML -->|HTTP Response| U
```

### Network Configuration During the Lab

| Component | Configuration |
|---|---|
| VPC | Default VPC |
| VPC CIDR | `172.31.0.0/16` |
| Subnet | Default public subnet |
| Subnet CIDR | `172.31.16.0/20` |
| Availability Zone | `us-east-1c` |
| Internet Gateway | Attached to VPC during the lab |
| Public IPv4 | Automatically assigned to the EC2 instance during the lab |
| Internet Route | `0.0.0.0/0` → Internet Gateway |
| Local Route | `172.31.0.0/16` → local |

### Security Group Rules During the Lab

| Type | Protocol | Port | Source |
|---|---|---:|---|
| SSH | TCP | 22 | Administrator's IP (`/32`) |
| HTTP | TCP | 80 | `0.0.0.0/0` |
| Outbound | All | All | `0.0.0.0/0` |

SSH access was restricted to a specific administrator IP address rather than exposed to the entire internet.

**Detailed documentation:**
- [Architecture Documentation](./architecture/architecture.md)
- [Deployment and Testing Record](./documentation/deployment-and-testing.md)

## 5. EC2 Instance Configuration During the Lab

| Setting | Value |
|---|---|
| Instance Name | `project-03-ec2-linux-web-server` |
| Instance Type | `t3.micro` |
| vCPU | 2 |
| Memory | 1 GiB |
| AMI | Amazon Linux 2023 |
| Architecture | x86_64 |
| Region | `us-east-1` |
| VPC | Default VPC |
| Subnet | Default public subnet |
| Root Volume | 8 GiB |
| Volume Type | gp3 |
| Encryption | Enabled |
| KMS Key | AWS managed key (`aws/ebs`) |
| Delete on Termination | Enabled |
| Purchasing Model | On-Demand |
| CPU Credit Mode | Standard |
| Instance Metadata | IMDSv2 required |

These values describe the instance configuration at the time of the lab. The instance is no longer running.

## 6. Implementation Steps

1. Selected the AWS Region.
2. Launched an EC2 instance using Amazon Linux 2023.
3. Created a dedicated Security Group.
4. Configured restricted SSH and public HTTP access.
5. Configured an encrypted 8 GiB gp3 EBS root volume.
6. Created an EC2 Key Pair.
7. Connected to the instance through SSH using Windows PowerShell.
8. Verified the operating system and instance hostname.
9. Installed Nginx using the DNF package manager.
10. Started and enabled the Nginx service.
11. Created a custom `index.html` page.
12. Verified the website through the instance's public IPv4 address.
13. Tested the local HTTP response using `curl`.

## 7. Testing and Results

### Web Server Status

Nginx was successfully installed and configured as a system service. The service was enabled to start automatically after an instance reboot.

### HTTP Response Test

Command:

```bash
curl -I http://localhost
```

Observed response:

```text
HTTP/1.1 200 OK
Server: nginx/1.30.6
Content-Type: text/html
```

### Deployment Result

The custom website was successfully displayed through the EC2 instance's public IPv4 address. Both local HTTP testing and external browser access were successful during the lab.

## 8. Screenshot Evidence

The screenshots are historical evidence captured while the EC2 instance and related resources were active. The instance was subsequently terminated and project-specific resources were cleaned up.

- [01 — Web Server Running](./screenshots/01-ec2-web-server-running.png)
- [02 — EC2 Instance Details](./screenshots/02-ec2-instance-details.png)
- [03 — Security Group Rules](./screenshots/03-security-group-rules.png)
- [04 — HTTP Response Test](./screenshots/04-http-response-test.png)

See the [screenshot evidence index](./screenshots/) for descriptions.

## 9. Cost, Security, and Cleanup

The On-Demand EC2 instance and associated resources could incur charges while allocated or running. Potential charges during the lab included:

- EC2 instance runtime.
- EBS volume storage.
- Public IPv4 address allocation.
- Applicable data transfer.

Security practices implemented during the lab:

- SSH access was restricted to a trusted IP address.
- The EBS root volume was encrypted.
- IMDSv2 was required.
- The private SSH key was kept locally and excluded from the repository.
- HTTP was used for this basic learning project; HTTPS configuration was outside the project scope.

### Cleanup Completed

After testing and collecting the evidence:

- The EC2 instance was terminated.
- Project-specific EBS volume and public IPv4 cleanup was checked.
- The project-specific Security Group was removed.
- The account was checked for remaining project-specific snapshots.
- A USD 0.00 cost estimate was reported during the cleanup review.

**Billing qualification:** The USD 0.00 estimate is not a final invoice and does not prove that no charges were incurred during the billing period. Final verification of the November 2026 invoice remains pending.

## 10. Completion Checklist

- [x] EC2 instance deployed.
- [x] Security Group configured.
- [x] EBS encryption enabled.
- [x] SSH connection established.
- [x] Operating system verified.
- [x] Nginx installed and running.
- [x] Custom HTML page deployed.
- [x] HTTP response verified.
- [x] External browser access verified.
- [x] Four implementation screenshots uploaded.
- [x] Architecture documentation completed.
- [x] Deployment and testing documentation completed.
- [x] Current cost estimate reviewed (USD 0.00 reported).
- [x] EC2 instance terminated.
- [x] EBS volume and public IPv4 cleanup checked.
- [x] Project-specific Security Group removed.
- [x] No remaining project-specific snapshots identified during cleanup review.
- [ ] Final November 2026 invoice verified.

## 11. Project Status

**Implementation and testing:** Completed successfully on 14 November 2026.

**AWS resource cleanup:** Project-specific resources were cleaned up after the lab.

**Billing:** A USD 0.00 estimate was reported during cleanup review. Final November 2026 invoice verification remains pending.

This project is a completed learning implementation and historical architecture record. It is not a currently running web service and is not intended to represent a production-grade, highly available architecture.

---

**Project:** Project 03 — EC2 Linux Web Server on AWS  
**Implementation Date:** 14 November 2026  
**Documentation:** Architecture, Deployment, Testing, and Cleanup Records
