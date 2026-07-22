# RepoFix Agent - Production Deployment Guide

**Version 1.0** | **Date:** July 16, 2026

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Workflow Overview](#workflow-overview)
3. [System Architecture](#system-architecture)
4. [1-10 Users Tier](#1-10-users-tier)
5. [1-100 Users Tier](#1-100-users-tier)
6. [1-1000 Users Tier](#1-1000-users-tier)
7. [Risk Analysis](#risk-analysis)
8. [Implementation Roadmap](#implementation-roadmap)

---

## Executive Summary

RepoFix Agent is an automated AI-powered tool that:
- Analyzes GitHub issues
- Generates code patches using Claude/GPT-4
- Validates patches with tests
- Creates pull requests automatically

This guide covers infrastructure, costs, and risks for three deployment tiers.

---

## Workflow Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER INPUTS GITHUB ISSUE                     │
│                   (URL + Issue Number)                          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 1: ANALYZE ISSUE                              │
│  • Fetch issue details from GitHub API                          │
│  • Combine title, description, comments                         │
│  • Extract problem context                                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 2: CLONE REPOSITORY                           │
│  • Clone target repo to /runs/{id}/                             │
│  • Find all code files (.py, .js, .go, etc)                    │
│  • Calculate file sizes and structure                           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│          STEP 3: SEMANTIC FILE RELEVANCE                        │
│  • Convert issue to embedding (sentence-transformers)           │
│  • Convert each file to embedding                               │
│  • Calculate cosine similarity                                  │
│  • Return top 5 most relevant files                             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│            STEP 4: GENERATE REPAIR PLAN                         │
│  • Create step-by-step fix strategy                             │
│  • List relevant files to inspect                               │
│  • Define success criteria                                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│         STEP 5: GENERATE PATCH WITH LLM                         │
│  • Send issue + files to Claude/GPT-4                           │
│  • Generate unified diff patch                                  │
│  • Validate patch format                                        │
│  • Check for security issues                                    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│          STEP 6: APPLY PATCH TO CLONED REPO                     │
│  • Write patch to temp file                                     │
│  • Run: git apply --check (validate)                            │
│  • Run: git apply (apply patch)                                 │
│  • Verify files changed correctly                               │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│            STEP 7: RUN TESTS IN DOCKER                          │
│  • Detect language (Python, Go, JS, etc)                        │
│  • Install dependencies                                         │
│  • Run language-specific tests                                  │
│  • Capture test output & exit code                              │
└──────────────────────────┬──────────────────────────────────────┘
                           │
            ┌──────────────┴──────────────┐
            │                             │
            ▼                             ▼
     ✅ TESTS PASS             ❌ TESTS FAIL
            │                             │
            │                    ┌────────┴────────┐
            │                    │                 │
            │                    ▼                 ▼
            │            RETRY < 3 TIMES?   MAX RETRIES REACHED
            │                    │                 │
            │                    ▼                 ▼
            │            REGENERATE PATCH   STOP & NOTIFY USER
            │                    │
            │                    └─────────────────┐
            │                                      │
            │                                      │
            └──────────────────┬───────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│           STEP 8: CREATE PULL REQUEST                           │
│  • Create feature branch (fix/issue-{id})                       │
│  • Commit patch with meaningful message                         │
│  • Push to GitHub                                               │
│  • Open PR via GitHub API                                       │
│  • Add labels & description                                     │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
                    ✅ PR CREATED & READY
```

---

## System Architecture

### Core Components

```
┌───────────────────────────────────────────────────────────────────┐
│                         USER LAYER                                │
│  (Web UI / Streamlit / CLI)                                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    API GATEWAY LAYER                             │
│  • Authentication (OAuth2)                                       │
│  • Rate Limiting                                                 │
│  • Request Validation                                            │
│  • Load Balancing                                                │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                   APPLICATION LAYER                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Issue Analyzer    │ Repo Manager    │ File Indexer      │   │
│  │ • GitHub API      │ • Clone         │ • Find files      │   │
│  │ • Parse issues    │ • Storage       │ • Language detect │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Semantic Search   │ Repair Planner  │ Patch Generator   │   │
│  │ • Embeddings      │ • Strategy      │ • LLM integration │   │
│  │ • Ranking         │ • Steps         │ • Validation      │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    WORKER QUEUE LAYER                            │
│  (Redis Queue / Celery / Bull)                                   │
│  • Job queueing                                                  │
│  • Async processing                                              │
│  • Retry logic                                                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
    ┌────────────┐   ┌─────────────┐   ┌──────────────┐
    │ Patch      │   │ Test        │   │ PR Creator   │
    │ Worker     │   │ Worker      │   │ Worker       │
    │ (Docker)   │   │ (Docker)    │   │ (GitHub API) │
    └────────────┘   └─────────────┘   └──────────────┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
    ┌────────────┐   ┌─────────────┐   ┌──────────────┐
    │ Database   │   │ Cache       │   │ Storage      │
    │ (SQL/Mongo)│   │ (Redis)     │   │ (S3/Local)   │
    └────────────┘   └─────────────┘   └──────────────┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
    Monitoring        Logging              Alerting
   (Datadog/        (CloudWatch/        (PagerDuty/
    Prometheus)       ELK)               Slack)
```

---

## 1-10 Users Tier

### Overview
**Target:** Small team, internal use, testing phase

### Infrastructure Requirements

| Component | Specification | Rationale |
|-----------|---|---|
| **Server** | AWS t3.medium (1 instance) | Single server handles all |
| **CPU** | 2 vCPU, 4GB RAM | Sufficient for serialized jobs |
| **Storage** | 50GB EBS | Cloned repos stored temporarily |
| **Database** | SQLite (local) | No concurrency needed |
| **Cache** | In-memory (no Redis) | Data volume small |
| **LLM API** | Claude/GPT-4 | Best quality, reasonable cost |
| **Docker** | Local (2 instances) | Sequential test execution |
| **Monitoring** | Basic logging to file | Not critical at this scale |

### Architecture Diagram

```
┌─────────────┐
│  1-10 Users │
└──────┬──────┘
       │
       ▼
┌──────────────────────────┐
│   Single Server          │
│  (t3.medium)             │
│                          │
│ ┌────────────────────┐   │
│ │ API Server         │   │
│ │ (Flask/FastAPI)    │   │
│ └────────────────────┘   │
│ ┌────────────────────┐   │
│ │ SQLite Database    │   │
│ │ (local file)       │   │
│ └────────────────────┘   │
│ ┌────────────────────┐   │
│ │ Job Queue          │   │
│ │ (in-memory)        │   │
│ └────────────────────┘   │
│ ┌────────────────────┐   │
│ │ Docker            │   │
│ │ (2 instances)     │   │
│ └────────────────────┘   │
│ ┌────────────────────┐   │
│ │ File Storage       │   │
│ │ (local disk)       │   │
│ └────────────────────┘   │
└──────────────────────────┘
```

### Implementation Checklist

- [ ] Set up t3.medium EC2 instance
- [ ] Install Docker & Python 3.11
- [ ] Initialize SQLite database
- [ ] Set up Flask/FastAPI server
- [ ] Configure GitHub OAuth
- [ ] Add basic logging (file-based)
- [ ] Set up GitHub token management
- [ ] Create deployment script
- [ ] Test with 3-5 users

### Cost Breakdown

| Item | Cost/Month | Notes |
|------|-----------|-------|
| AWS EC2 (t3.medium) | $30 | Always running |
| Data Transfer | $5 | GitHub API, model downloads |
| Storage (EBS 50GB) | $5 | Cloned repos |
| **LLM API** | **$50-100** | ~200 requests @ $0.25-0.50 each |
| **TOTAL** | **$90-140** | |

### Risk Factors

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Single point of failure | 🔴 HIGH | Daily backups to S3 |
| No authentication | 🔴 HIGH | Add GitHub OAuth |
| LLM API costs overrun | 🟡 MEDIUM | Set strict rate limits (10 req/hr per user) |
| Disk space exhausted | 🟡 MEDIUM | Auto-cleanup old repos after 7 days |
| Slow response times | 🟡 MEDIUM | Queue jobs, show progress UI |
| Secret exposure | 🟡 MEDIUM | Use environment variables, rotate tokens |

### Deployment Steps

```bash
# 1. Launch EC2 instance
aws ec2 run-instances --image-id ami-xxxx --instance-type t3.medium

# 2. SSH into instance
ssh -i key.pem ec2-user@instance-ip

# 3. Install dependencies
sudo yum install python3.11 docker git
python -m pip install flask anthropic

# 4. Clone RepoFix
git clone https://github.com/Krithika-Hegde/REPOFIX-AGENT.git
cd REPOFIX-AGENT

# 5. Set up environment
cat > .env << EOF
GITHUB_TOKEN=ghp_xxxxx
CLAUDE_API_KEY=sk-ant-xxxxx
EOF

# 6. Run application
python app.py

# 7. Access via: http://instance-ip:8501
```

---

## 1-100 Users Tier

### Overview
**Target:** Growing team, production use, scaling phase

### Infrastructure Requirements

| Component | Specification | Rationale |
|-----------|---|---|
| **Servers** | 2-3 t3.large EC2 instances | Load distribution |
| **Load Balancer** | AWS ALB | Distribute traffic |
| **Database** | PostgreSQL RDS (db.t3.small) | Multi-user support |
| **Cache** | Redis (t3.micro) | Session cache + job queue |
| **LLM API** | Claude/GPT-4 | Volume discounts |
| **Docker** | Kubernetes (EKS) 3-5 nodes | Concurrent test execution |
| **Storage** | S3 (100GB) | Scalable repo storage |
| **CDN** | CloudFront | Faster model downloads |
| **Monitoring** | Datadog | Full observability |

### Architecture Diagram

```
┌──────────────────────────────────────────────────────┐
│                  1-100 Users                         │
└────────────────────┬─────────────────────────────────┘
                     │
        ┌────────────▼─────────────┐
        │    AWS Route 53 (DNS)    │
        └────────────┬─────────────┘
                     │
        ┌────────────▼──────────────────┐
        │   AWS ALB (Load Balancer)     │
        └────────────┬──────────────────┘
                     │
     ┌───────────────┼───────────────┐
     │               │               │
     ▼               ▼               ▼
  ┌─────────┐   ┌─────────┐   ┌─────────┐
  │ API #1  │   │ API #2  │   │ API #3  │
  │ t3.large│   │ t3.large│   │ t3.large│
  └────┬────┘   └────┬────┘   └────┬────┘
       │             │             │
       └─────────────┼─────────────┘
                     │
         ┌───────────┼───────────┐
         │           │           │
         ▼           ▼           ▼
      ┌──────┐  ┌──────────┐  ┌──────┐
      │ Auth │  │ API Logic│  │Cache │
      │OAuth2│  │Validation│  │Redis │
      └──────┘  └──────────┘  └──────┘
         │           │           │
         └───────────┼───────────┘
                     │
      ┌──────────────┼──────────────┐
      │              │              │
      ▼              ▼              ▼
  ┌─────────┐  ┌──────────┐  ┌────────┐
  │PostgreSQL│ │Job Queue │  │ S3     │
  │RDS       │  │ (Redis)  │  │Storage │
  │          │  │          │  │        │
  └──────────┘  └──────────┘  └────────┘
      │
      └──────────────┬──────────────┐
                     │              │
                     ▼              ▼
                  ┌───────────┐  ┌──────────┐
                  │ EKS Cluster
                  │ (5 nodes)  │  │ Datadog  │
                  │ Docker     │  │Monitoring│
                  └───────────┘  └──────────┘
```

### Implementation Checklist

- [ ] Set up VPC & subnets
- [ ] Configure ALB with SSL/TLS
- [ ] Deploy 2-3 API servers (auto-scaling group)
- [ ] Set up PostgreSQL RDS with Multi-AZ
- [ ] Configure Redis for caching
- [ ] Set up EKS cluster with 5 nodes
- [ ] Configure Datadog monitoring
- [ ] Set up CloudFront CDN
- [ ] Implement rate limiting (100 req/hr per user)
- [ ] Add request authentication
- [ ] Set up backup strategy (daily)
- [ ] Create disaster recovery plan
- [ ] Load test with 100 concurrent users

### Cost Breakdown

| Item | Cost/Month | Notes |
|------|-----------|-------|
| **Compute** | | |
| EC2 (3x t3.large) | $120 | API servers |
| ALB | $20 | Load balancer |
| EKS | $73 | Kubernetes control plane |
| EC2 (5x t3.large in EKS) | $200 | Kubernetes workers |
| **Database & Cache** | | |
| PostgreSQL RDS (db.t3.small) | $40 | Multi-user DB |
| Redis (t3.micro) | $20 | Caching |
| **Storage & CDN** | | |
| S3 (100GB) | $2 | Repository storage |
| CloudFront | $30 | CDN traffic |
| **Monitoring** | | |
| Datadog | $200 | Full monitoring |
| **LLM API** | **$500-800** | ~4000 requests |
| **TOTAL** | **$1,275-1,575** | |

### Risk Factors

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Database bottleneck | 🔴 HIGH | Add read replicas, implement caching |
| Rate limit exhaustion | 🔴 HIGH | Queue jobs, implement backoff |
| DDoS attack | 🔴 HIGH | CloudFlare DDoS protection |
| Cost overruns | 🟡 MEDIUM | Set budget alerts, quota per user |
| Data loss | 🟡 MEDIUM | Multi-AZ RDS, daily S3 backups |
| Kubernetes cluster crash | 🟡 MEDIUM | Auto-recovery, multiple nodes |
| API rate limit (GitHub) | 🟡 MEDIUM | Cache responses, batch requests |
| Timeout on large repos | 🟠 LOW | Increase timeout to 15 min, async jobs |

### Deployment Steps

```bash
# 1. Create VPC & Subnets
aws ec2 create-vpc --cidr-block 10.0.0.0/16

# 2. Set up ALB
aws elbv2 create-load-balancer \
  --name repofix-alb \
  --subnets subnet-xxxx subnet-yyyy

# 3. Launch RDS PostgreSQL
aws rds create-db-instance \
  --db-instance-identifier repofix-db \
  --engine postgres \
  --db-instance-class db.t3.small

# 4. Set up Redis
aws elasticache create-cache-cluster \
  --cache-cluster-id repofix-cache \
  --engine redis

# 5. Create EKS cluster
eksctl create cluster --name repofix --nodes 5

# 6. Deploy application
kubectl apply -f k8s-deployment.yaml

# 7. Set up monitoring
datadog-agent install
```

---

## 1-1000 Users Tier

### Overview
**Target:** Enterprise, multi-region, high-availability

### Infrastructure Requirements

| Component | Specification | Rationale |
|-----------|---|---|
| **Global Setup** | Multi-region (US, EU, APAC) | Low latency globally |
| **API Servers** | 20-30 instances (auto-scaling) | Handle 1000s concurrent |
| **Load Balancing** | Global ALB + Route 53 | Geo-routing |
| **Database** | PostgreSQL Aurora (Global DB) | Multi-region replication |
| **Cache** | Redis Cluster (6 nodes) | High throughput |
| **Message Queue** | Kafka/SQS | Reliable job processing |
| **Container Orchestration** | EKS Multi-region | Container workload mgmt |
| **Storage** | S3 Multi-region | Geographically distributed |
| **CDN** | CloudFront Multi-origin | Global content delivery |
| **Monitoring** | Datadog Enterprise | 360° observability |
| **Security** | WAF, VPN, KMS | Enterprise grade |

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│              GLOBAL MULTI-REGION SETUP                       │
│                 (1000+ Users)                                │
└──────────────────────────────────────────────────────────────┘

                    ┌─────────────────┐
                    │ Route 53 (DNS)  │
                    │ Geo-routing     │
                    └────────┬────────┘
                             │
            ┌────────────────┼────────────────┐
            │                │                │
            ▼                ▼                ▼
      ┌──────────┐     ┌──────────┐     ┌──────────┐
      │ US REGION│     │EU REGION │     │AP REGION │
      └────┬─────┘     └────┬─────┘     └────┬─────┘
           │                │                │
           ▼                ▼                ▼
       ┌────────────────┐
       │ ALB + WAF      │
       │ (10-15 inst)   │
       └────┬───────────┘
            │
  ┌─────────┼─────────┐
  │         │         │
  ▼         ▼         ▼
API     Cache     Message
Tier    Layer     Queue
          │
          ▼
      ┌─────────────┐
      │Aurora Global│
      │Database     │
      │(Multi-region)
      └─────────────┘
            │
            ▼
       ┌──────────┐
       │ EKS      │
       │(30 nodes)│
       │per region│
       └──────────┘
            │
            ▼
       ┌──────────┐
       │ S3       │
       │(Global)  │
       └──────────┘
```

### Implementation Checklist

- [ ] Set up multi-region infrastructure
- [ ] Deploy to 3 regions with failover
- [ ] Set up Aurora Global Database
- [ ] Configure Kafka for reliable job processing
- [ ] Implement auto-scaling policies
- [ ] Set up CloudFront multi-origin
- [ ] Deploy WAF rules
- [ ] Implement rate limiting (1000 req/hr per user)
- [ ] Set up comprehensive monitoring
- [ ] Create disaster recovery procedures
- [ ] Load test with 1000 concurrent users
- [ ] Implement canary deployments
- [ ] Set up incident management

### Cost Breakdown

| Item | Cost/Month | Notes |
|------|-----------|-------|
| **Compute** | | |
| EC2 (30x t3.xlarge across 3 regions) | $2,160 | Multi-region API |
| ALB (3x) | $60 | Regional load balancers |
| EKS (3x 10 nodes) | $219 | Multi-region Kubernetes |
| EC2 for EKS (30x t3.xlarge) | $2,160 | Container workers |
| **Database & Cache** | | |
| Aurora Global DB | $800 | Multi-region replication |
| Redis Cluster | $200 | High availability |
| **Storage & CDN** | | |
| S3 (1TB) | $23 | Repository storage |
| CloudFront | $500 | Global CDN |
| **Messaging** | | |
| Kafka (6 brokers) | $600 | Job queue |
| **Monitoring** | | |
| Datadog Enterprise | $1,000 | Full observability |
| PagerDuty | $200 | Incident management |
| **Security** | | |
| WAF, VPN, KMS | $300 | Enterprise security |
| **LLM API** | **$5,000-8,000** | ~40,000 requests |
| **TOTAL** | **$13,722-16,722** | |

### Risk Factors

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Regional outage | 🔴 HIGH | Multi-region failover, 99.99% SLA |
| Database split-brain | 🔴 HIGH | Aurora Global DB auto-failover |
| Cost explosion | 🔴 HIGH | Budget alerts, quota enforcement |
| LLM API rate limits | 🟡 MEDIUM | Multiple API keys, queue mgmt |
| Kafka broker failure | 🟡 MEDIUM | 3-way replication, monitoring |
| Cache stampede | 🟡 MEDIUM | Distributed locking |
| Security breach | 🟡 MEDIUM | WAF, encryption, audit logs |
| Data consistency | 🟠 LOW | Eventual consistency model |

### Deployment Steps

```bash
# 1. Create multi-region setup
for region in us-east-1 eu-west-1 ap-southeast-1; do
  aws ec2 create-vpc \
    --cidr-block 10.0.0.0/16 \
    --region $region
done

# 2. Set up Aurora Global Database
aws rds create-db-cluster \
  --db-cluster-identifier repofix-global \
  --engine aurora-postgresql

# 3. Create Kafka cluster
confluent kafka cluster create

# 4. Deploy to all regions
for region in us-east-1 eu-west-1 ap-southeast-1; do
  eksctl create cluster \
    --name repofix-$region \
    --region $region \
    --nodes 10
done

# 5. Set up Route 53 geo-routing
aws route53 create-geolocation-resource-record-set \
  --location-continent-code NA \
  --set-identifier us-endpoint
```

---

## Risk Analysis

### Security Risks Summary

| Risk | 1-10 | 1-100 | 1-1000 | Mitigation |
|------|------|-------|--------|-----------|
| Token exposure | 🔴 | 🟠 | 🟢 | Secrets manager, rotation |
| Unauthorized access | 🔴 | 🟠 | 🟢 | OAuth2, JWT tokens |
| DDoS attack | 🟢 | 🟠 | 🟠 | CloudFlare, WAF, rate limit |
| Code injection | 🟡 | 🟡 | 🟡 | Input validation, sandboxing |
| Data breach | 🟠 | 🟡 | 🟡 | Encryption, access control |

### Cost Risks Summary

| Scenario | 1-10 | 1-100 | 1-1000 |
|----------|------|-------|--------|
| Normal usage | $90-140 | $1,275-1,575 | $13,722-16,722 |
| 2x usage | $180-280 | $2,550-3,150 | $27,444-33,444 |
| 10x usage (spike) | $900-1,400 | $12,750-15,750 | $137,220-167,220 |
| Mitigation | Rate limit | Quota + alerts | Budget caps |

### Reliability Targets

| Metric | 1-10 | 1-100 | 1-1000 |
|--------|------|-------|--------|
| Uptime SLA | 95% | 99% | 99.99% |
| Response time (p95) | <5s | <2s | <1s |
| Success rate | 80% | 85% | 90% |
| Recovery time | 30min | 5min | <1min |

---

## Implementation Roadmap

### Phase 1: Foundation (Weeks 1-4)
- ✅ Set up 1-10 users infrastructure
- ✅ Deploy on single server
- ✅ Add basic monitoring
- ✅ Onboard 3-5 test users

### Phase 2: Scaling (Weeks 5-12)
- ✅ Upgrade to 1-100 users
- ✅ Add load balancer & multiple servers
- ✅ Migrate to PostgreSQL
- ✅ Set up Redis caching
- ✅ Add Datadog monitoring
- ✅ Scale to 50 users

### Phase 3: Enterprise (Weeks 13-24)
- ✅ Multi-region setup
- ✅ Aurora Global Database
- ✅ Kafka message queue
- ✅ EKS auto-scaling
- ✅ Enterprise monitoring
- ✅ Scale to 1000 users

### Phase 4: Optimization (Ongoing)
- ✅ Performance tuning
- ✅ Cost optimization
- ✅ Security hardening
- ✅ Disaster recovery drills

---

## Appendix: Quick Reference

### Environment Variables Required

```env
# GitHub
GITHUB_TOKEN=ghp_xxxxx
GITHUB_OAUTH_ID=xxxxx
GITHUB_OAUTH_SECRET=xxxxx

# LLM
CLAUDE_API_KEY=sk-ant-xxxxx
OPENAI_API_KEY=sk-xxxxx

# Database
DATABASE_URL=postgresql://user:pass@host/db

# Cache
REDIS_URL=redis://host:6379

# AWS
AWS_ACCESS_KEY_ID=xxxxx
AWS_SECRET_ACCESS_KEY=xxxxx
AWS_REGION=us-east-1

# Monitoring
DATADOG_API_KEY=xxxxx
```

### Key Metrics to Monitor

```
- API Response Time (p50, p95, p99)
- LLM API Cost per Request
- Test Success Rate (%)
- PR Creation Success Rate (%)
- Database Query Time
- Cache Hit Rate (%)
- Active Concurrent Users
- Error Rate (%)
- Docker Container Utilization
- Cost per User per Month
```

### Support Contacts

- **Technical Issues:** github.com/Krithika-Hegde/REPOFIX-AGENT/issues
- **Security:** security@repofix.dev
- **Billing:** billing@repofix.dev

---

**Document Version:** 1.0
**Last Updated:** July 16, 2026
**Author:** RepoFix Team
