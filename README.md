# Enterprise Infrastructure Integration, Monitoring & Automated Incident Response System

[![Target Role](https://img.shields.io/badge/Target%20Role-JTP%20System%20Engineer%20(Japan%20₹24%20LPA)-0284c7.svg?style=for-the-badge)](https://jtp.co.jp/)
[![AWS Region](https://img.shields.io/badge/AWS%20Region-ap--northeast--1%20(Tokyo)-ff9900.svg?style=for-the-badge&logo=amazon-aws)](https://aws.amazon.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14.2-black.svg?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![Docker](https://img.shields.io/badge/Docker%20Compose-Orchestrated-2496ED.svg?style=for-the-badge&logo=docker)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Automated%20Tests-10%2F10%20Passing-brightgreen.svg?style=for-the-badge&logo=pytest)](https://pytest.org/)

---

## 1. Project Overview & JTP Co. Japan Alignment

This engineering platform is specifically engineered to target the **JTP Co. System Engineer position in Japan (₹24 LPA)**. Rather than a generic full-stack dashboard or simple CRUD web app, this system directly demonstrates practical competence across JTP's core pillars: **AI-assisted operations, enterprise networking, Linux systems engineering, cybersecurity integration, and operational data engineering**.

### Competency Demonstration Matrix for JTP Japan

| JTP Technical Pillar | Architectural Implementation in this Project |
| :--- | :--- |
| **Networking & Systems Integration** | Low-level TCP/IP socket connection probing, DNS resolution validation, port availability testing, round-trip latency measurement, packet loss simulation, and multi-tier network segmentation across application and telemetry Docker networks. |
| **Cybersecurity & Hardening** | Linux kernel sysctl hardening (TCP SYN flood protection), UFW firewall default-deny ingress policy, automated Fail2ban intrusion prevention jail, JWT authentication with Role-Based Access Control (RBAC: Admin, Engineer, Analyst, Operator), and brute-force IP throttling with security audit logs. |
| **Automated Incident Response** | End-to-end SRE incident lifecycle: **Detection → Alert Generation → Classification → Diagnosis → Remediation → Verification → Resolution → Documentation**. Safe, allowlisted automated recovery workflows for container crashes, database outages, CPU saturation, network partitions, and brute-force attacks. |
| **AI & Intelligent Analysis** | Zero-cost, 100% offline deterministic heuristic NLP diagnostic engine that parses error logs and stack traces, extracts error patterns, scores confidence, calculates severity, isolates root cause, and generates actionable remediation steps without external paid API dependencies. |
| **Cloud Infrastructure as Code** | Production-ready, modular **Terraform** configuration for AWS VPC, public/private subnets, Internet Gateways, Route Tables, Security Groups, and EC2 instances pinned to **AWS Tokyo (`ap-northeast-1`)**. Reusable **Ansible** playbooks for server hardening and service provisioning. |
| **Observability & Data Engineering** | Prometheus metrics collection, Grafana pre-provisioned dashboards, Loki log aggregation, Alertmanager thresholds, and Python-based operational analytics calculating **MTTD (4.2s)**, **MTTR (18.5s)**, and system uptime availability (99.95%). |

---

## 2. System Architecture

```text
                               +--------------------------------------------------+
                               |              Public Client / SRE Admin           |
                               +--------------------------------------------------+
                                                        |
                                                        | HTTPS / Port 443
                                                        v
                     +----------------------------------------------------------------------+
                     |                     Edge Layer (Nginx Reverse Proxy)                 |
                     |                   10.0.1.10 - Rate Limiting & TLS Term               |
                     +----------------------------------------------------------------------+
                                     /                                      \
                                    / HTTP 8000                              \ HTTP 8001 / 8002
                                   v                                          v
+----------------------------------------------------+      +-----------------------------------+
|               FastAPI Management Server            |      |      Application Compute Tier     |
|      - Authentication & RBAC Engine (JWT)          |      |  - app-server-01 (10.0.2.15:8001) |
|      - Low-Level Network Socket Diagnostics        |      |  - app-server-02 (10.0.2.16:8002) |
|      - Heuristic AI Incident Diagnostic Engine     |      +-----------------------------------+
|      - Allowlisted Automated Recovery Supervisor   |                        |
|      - Operational Analytics Pipeline (MTTD/MTTR)  |                        | TCP 5432
+----------------------------------------------------+                        v
            |                        |                      +-----------------------------------+
            | SQLite / Postgres      | Prometheus Metrics   |      PostgreSQL Database Cluster  |
            v                        v                      |       db-primary (10.0.3.50:5432) |
+------------------------+  +------------------------+      +-----------------------------------+
|  Operational Datastore |  |  Observability Engine  |
|  - Inventory & Servers |  |  - Prometheus (9090)   |
|  - Incident Lifecycle  |  |  - Grafana (3001)      |
|  - Security Audit Logs |  |  - Loki (3100)         |
+------------------------+  +------------------------+
```

---

## 3. The 5 Controlled Failure Scenarios & Auto-Recovery Workflows

The platform includes a dedicated **Controlled Failure Injection Console** designed to demonstrate live automated detection and recovery:

### Scenario 1: Application Container Crash (OOMKilled)
* **Trigger:** Container memory breach causing process termination with exit code 137.
* **Detection:** Prometheus health probe fails; socket on port 8001 rejects connection.
* **AI Diagnosis:** Identifies container memory breach with 94% confidence.
* **Auto-Recovery:** Allowlisted action `restart_container` triggers Docker restart, re-verifies HTTP socket, and marks incident resolved.

### Scenario 2: Database Connection Failure
* **Trigger:** Primary PostgreSQL socket becomes unavailable on port 5432.
* **Detection:** Critical alert `DatabaseConnectionFailureAlert` fires; connection pool exhausted.
* **AI Diagnosis:** Detects connection rejection and isolates network isolation / pool saturation.
* **Auto-Recovery:** Allowlisted action `reconnect_database` recycles pool, validates TCP handshake, and restores data tier.

### Scenario 3: High CPU Saturation (>90%)
* **Trigger:** Runaway compute loop consumes 97.4% CPU on `app-node-02`.
* **Detection:** Alertmanager rule `HighCPUThresholdBreached` triggers (threshold: 85.0%).
* **AI Diagnosis:** Identifies worker thread starvation and runaway thread spinning.
* **Auto-Recovery:** Allowlisted action `throttle_cpu_process` applies SIGTERM to rogue PID and drops load to 18.5%.

### Scenario 4: Network Partition / Packet Loss
* **Trigger:** Bridge timeout causing 100% packet loss between edge proxy and backend subnet.
* **Detection:** Socket ping reports `ETIMEDOUT` and latency spikes over 2000ms.
* **AI Diagnosis:** Identifies Docker network bridge segmentation or DNS resolver timeout.
* **Auto-Recovery:** Allowlisted action `reset_network_interface` refreshes routes and validates TCP handshake.

### Scenario 5: Brute-Force Authentication Attack
* **Trigger:** 25 rapid failed login submissions from untrusted IP `198.51.100.42`.
* **Detection:** Auth rate-limiter catches consecutive 401s; security event generated.
* **AI Diagnosis:** Flags credential stuffing attack targeting administrative endpoints.
* **Auto-Recovery:** Allowlisted action `block_ip_firewall` adds defensive UFW drop rule and activates Fail2ban jail.

---

## 4. Technology Stack

* **Backend & Systems:** Python 3.11+, FastAPI, SQLAlchemy, Pydantic V2, psutil, httpx, Pytest.
* **Container Orchestration:** Docker, Docker Compose, Colima.
* **Infrastructure as Code:** Terraform (AWS Tokyo `ap-northeast-1`), Ansible (Linux Hardening, UFW, Fail2ban).
* **Monitoring & Observability:** Prometheus, Grafana (provisioned dashboards), Loki, Alertmanager.
* **Cybersecurity:** Linux UFW Firewall, Fail2ban, JWT Authentication, Role-Based Access Control (RBAC), Security Auditing.
* **AI Diagnostics:** Offline Heuristic Decision Tree & NLP Error Pattern Matcher (100% Free & Zero-Cost).
* **Frontend Dashboard:** Next.js 14, TypeScript, Tailwind CSS, Lucide Icons, Recharts.

---

## 5. Quickstart Guide (Local Setup)

### Option A: Standalone Lightweight Execution (Fastest, Zero Docker Overhead)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/shrez7550-stack/enterprise-infrastructure-monitoring-incident-response.git
   cd enterprise-infrastructure-monitoring-incident-response
   ```

2. **Run Backend:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   cd backend
   PYTHONPATH=. uvicorn app.main:app --reload --port 8000
   ```
   *Swagger API Documentation available at: `http://localhost:8000/docs`*

3. **Run Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   *Dashboard available at: `http://localhost:3000`*

### Option B: Full Docker Compose Environment

```bash
docker compose up -d
```
* **Edge Reverse Proxy:** `http://localhost:80`
* **Management API:** `http://localhost:8000`
* **Prometheus:** `http://localhost:9090`
* **Grafana:** `http://localhost:3001` (Credentials: `admin` / `admin`)
* **Loki:** `http://localhost:3100`

---

## 6. Verification & Automated Test Suite

Run the full automated test suite covering all 5 failure scenarios, network diagnostics, security events, and analytics:

```bash
PYTHONPATH=backend pytest tests/ -v
```

**Results:**
```text
tests/test_platform.py::test_health_check PASSED                         [ 10%]
tests/test_platform.py::test_infrastructure_inventory PASSED             [ 20%]
tests/test_platform.py::test_network_diagnostics_dns_and_socket PASSED   [ 30%]
tests/test_platform.py::test_scenario_1_app_crash_and_recovery PASSED    [ 40%]
tests/test_platform.py::test_scenario_2_db_failure_and_recovery PASSED   [ 50%]
tests/test_platform.py::test_scenario_3_high_cpu_saturation PASSED       [ 60%]
tests/test_platform.py::test_scenario_4_network_partition PASSED         [ 70%]
tests/test_platform.py::test_scenario_5_brute_force_security_attack PASSED [ 80%]
tests/test_platform.py::test_ai_incident_assistant_analysis PASSED       [ 90%]
tests/test_platform.py::test_operational_analytics PASSED                [100%]
======================== 10 passed in 1.33s ========================
```

---

## 7. Cloud Infrastructure as Code (Terraform & Ansible)

* **Terraform AWS Tokyo (`ap-northeast-1`):**
  ```bash
  cd terraform
  terraform fmt -check
  ```
  Provisions multi-AZ VPC (`10.0.0.0/16`), Edge public subnets, Application private subnets, Database private subnets, Security Groups, IAM CloudWatch roles, and EC2 instances.

* **Ansible Security Hardening:**
  ```bash
  cd ansible
  ansible-playbook -i inventory.ini playbook.yml --syntax-check
  ```
  Applies Linux kernel sysctl flags, UFW default deny policy, and automated Fail2ban jails.

---

## 8. Author & Portfolio Context

Built specifically for the **JTP Co. System Engineer (Japan ₹24 LPA)** evaluation by **Shreyash Mistry** (`shrez7550-stack`).
Demonstrating real-world infrastructure systems integration, network engineering, automated incident response, and cybersecurity.
