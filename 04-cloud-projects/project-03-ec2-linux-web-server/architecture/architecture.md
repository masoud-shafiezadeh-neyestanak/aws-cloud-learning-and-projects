# Architecture — EC2 Linux Web Server

## 1. Architecture Overview

This document describes the EC2-based web server architecture that was deployed and tested during Project 03 on November 14, 2026.

An Amazon Linux 2023 instance ran Nginx and served a custom static HTML page to website visitors over HTTP. The instance was deployed in a public subnet within the default Amazon VPC.

**Lifecycle status:** This is a historical architecture diagram of the lab environment. The EC2 instance was subsequently terminated, and project-specific resources were cleaned up. The diagram does not represent currently running infrastructure.

## 2. Architecture Diagram — During the Lab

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

The diagram represents the conceptual request path during the deployment. The Internet Gateway is attached to the VPC, while the route table determines the route to the gateway.

## 3. Network Architecture During the Lab

| Component | Configuration |
|---|---|
| AWS Region | `us-east-1` |
| VPC | Default VPC |
| VPC CIDR | `172.31.0.0/16` |
| Subnet | Default public subnet |
| Subnet CIDR | `172.31.16.0/20` |
| Availability Zone | `us-east-1c` |
| Internet Gateway | Attached to VPC |
| Public IPv4 | Automatically assigned to the EC2 instance |
| Route | `0.0.0.0/0` → Internet Gateway |
| Local Route | `172.31.0.0/16` → local |

These are the network settings recorded during the lab. The associated EC2 instance and project-specific resources have since been cleaned up.

## 4. Security Architecture During the Lab

The EC2 instance was protected by a dedicated Security Group.

### Inbound Rules

| Type | Protocol | Port | Source |
|---|---|---:|---|
| SSH | TCP | 22 | Administrator's IP (`/32`) |
| HTTP | TCP | 80 | `0.0.0.0/0` |

### Outbound Rules

All outbound traffic was allowed during the lab.

### Additional Security Settings

- EBS root volume encryption was enabled.
- The AWS managed KMS key (`aws/ebs`) was used.
- SSH access was restricted to a trusted public IP.
- IMDSv2 was required.
- The private SSH key was stored locally and was not included in the repository.

## 5. Compute and Storage Configuration During the Lab

### EC2 Configuration

| Setting | Value |
|---|---|
| Instance Type | `t3.micro` |
| Operating System | Amazon Linux 2023 |
| Architecture | x86_64 |
| vCPU | 2 |
| Memory | 1 GiB |
| Purchasing Model | On-Demand |
| CPU Credit Mode | Standard |

### EBS Configuration

| Setting | Value |
|---|---|
| Volume Type | gp3 |
| Volume Size | 8 GiB |
| Encryption | Enabled |
| KMS Key | `aws/ebs` |
| Delete on Termination | Yes |

## 6. Application Layer

Nginx was installed on the Amazon Linux instance and served the website files.

| Component | Configuration |
|---|---|
| Web Server | Nginx 1.30.6 |
| HTTP Port | 80 |
| Document Root | `/usr/share/nginx/html/` |
| Main Page | `index.html` |
| Application Type | Static HTML |

The custom website was stored in the Nginx document root and was returned when visitors accessed the EC2 public IPv4 address during the lab.

## 7. Request Flow During the Lab

1. A visitor opened the website using the EC2 public IPv4 address.
2. The request reached the VPC through the Internet Gateway.
3. The VPC route table provided the route to the Internet Gateway.
4. The Security Group permitted inbound HTTP traffic on TCP port 80.
5. The EC2 instance received the request.
6. Nginx processed the request and read `index.html`.
7. The HTML response was returned to the visitor.

## 8. Validation Results

The deployment was verified using two methods.

**Browser Test**

The custom website was successfully accessed through the EC2 instance's public IPv4 address.

**Local HTTP Test**

```bash
curl -I http://localhost
```

Observed response:

```text
HTTP/1.1 200 OK
Server: nginx/1.30.6
Content-Type: text/html
```

The HTTP `200 OK` response confirmed that Nginx successfully served the page during the test.

## 9. Architecture Scope and Limitations

This project demonstrated a basic single-instance web hosting architecture.

The following components were intentionally outside the project scope:

- Application Load Balancer
- Auto Scaling Group
- Multi-AZ deployment
- NAT Gateway
- Amazon RDS
- HTTPS certificate configuration

The architecture was designed for learning and demonstration, not production-grade high availability.

## 10. Cost and Resource Lifecycle

The On-Demand EC2 instance, EBS storage, and public IPv4 allocation could incur charges while allocated or running.

After implementation and evidence collection, the EC2 instance was terminated. Project-specific EBS volume and public IPv4 cleanup were checked, the project-specific Security Group was removed, and the account was checked for remaining project-specific snapshots.

A USD 0.00 cost estimate was reported during the cleanup review. This estimate is not a final invoice. Final verification of the November 2026 invoice remains pending.

---

**Project:** Project 03 — EC2 Linux Web Server on AWS  
**Implementation Date:** 14 November 2026  
**Lifecycle:** Deployment and testing completed; project-specific AWS cleanup completed; final invoice verification pending.
