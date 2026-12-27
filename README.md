# Zero Trust Architecture for Enterprise Security
**Minor Project – 2 | Cyber Security Internship | Naviotech Solution Pvt. Ltd.**

- **Author:** Adheena Antony (Group E)
- **Group Members:** Saloni Mehta, Dave Tulsi M, Samarth Ajay Ganjekar, Adheena Antony
- **Submission Date:** December 2026

---

## 1. Project Overview
Traditional perimeter-based ("Castle-and-Moat") enterprise networks implicitly trust users and services once they are inside the corporate firewall. This project designs, implements, and validates a **Zero Trust Architecture (ZTA)** built on the principle of **"Never Trust, Always Verify"** (aligned with NIST SP 800-207).

### Key Security Controls Implemented
- **Identity Verification (MFA):** Centralized authentication via Keycloak with mandatory Time-based One-Time Password (TOTP) Multi-Factor Authentication.
- **Role-Based Access Control (RBAC):** Strict least-privilege separation between `Guest`, `Employee`, and `IT Admin` roles validated via signed OIDC/JWT claims.
- **Network Micro-Segmentation:** Three isolated Docker bridge networks (`edge_net`, `app_net`, `db_net`) preventing lateral movement from compromised web applications to the enterprise database.
- **Encryption in Transit:** TLS/HTTPS termination enforced at the Nginx Policy Enforcement Point (PEP) on port `8443`.

---

## 2. Repository Structure
```text
zero-trust-enterprise-security/
├── README.md                  # Project documentation & setup guide
├── docker-compose.yml         # Multi-tier virtualized Zero Trust lab (5 containers, 3 networks)
├── nginx/
│   └── nginx.conf             # HTTPS Policy Enforcement Point (reverse proxy config)
├── apps/
│   ├── Dockerfile             # Container build spec for enterprise web apps
│   ├── requirements.txt       # Python dependencies (Flask, PyJWT, Requests)
│   └── app.py                 # RBAC-enforced Flask application + DB isolation check
└── simulator/
    └── index.html             # Standalone browser-based Interactive Zero Trust Simulator
```

---

## 3. Enterprise RBAC Access Matrix

| Identity Role | Public Portal | Employee Portal (`/employee`) | Admin Panel (`/admin`) | Enterprise DB (`db_net`) |
| :--- | :---: | :---: | :---: | :---: |
| **External / Guest** | ALLOW | DENY | DENY | DENY |
| **Standard Employee** | ALLOW | ALLOW (MFA Required) | DENY (`403 Forbidden`) | DENY (Micro-Segmented) |
| **IT Administrator** | ALLOW | ALLOW (MFA Required) | ALLOW (MFA Required) | ALLOW (Via Admin Service) |

---

## 4. How to Run

### Option A: Browser-Based Interactive Simulator (Zero Install)
Open `simulator/index.html` directly in any web browser to test MFA login flows, RBAC enforcement, and one-click external/insider attack simulations.

### Option B: Full Virtualized Docker Lab
1. Generate a self-signed TLS certificate:
   ```bash
   mkdir -p nginx/certs
   openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
     -keyout nginx/certs/selfsigned.key \
     -out nginx/certs/selfsigned.crt \
     -subj "/CN=localhost"
   ```
2. Launch all 5 containers and 3 micro-segmented networks:
   ```bash
   docker compose up -d --build
   ```
3. Configure the `enterprise` realm, `zero-trust-portal` OIDC client, `employee`/`admin` roles, and TOTP MFA in Keycloak at `http://localhost:8080` (`admin` / `admin`).
4. Access the HTTPS-protected portals at `https://localhost:8443/employee` and `https://localhost:8443/admin`.

---

## 5. Threat Simulation Results

| Test ID | Threat Vector | Simulated Attack | Security Control Triggered | Outcome |
| :--- | :--- | :--- | :--- | :---: |
| **T-01** | External Threat | Direct access to backend apps/DB bypassing Nginx | Micro-Segmentation (`internal: true` bridges) | **BLOCKED** |
| **T-02** | External Threat | Stolen employee password login without MFA token | Keycloak TOTP MFA Enforcement | **BLOCKED** |
| **T-03** | Insider Threat | Authenticated employee attempting to open `/admin` | JWT RBAC Policy Check (`403 Forbidden`) | **BLOCKED** |
| **T-04** | Insider Threat | Lateral movement probe from Employee App to PostgreSQL | Zone Isolation (`db_net` unreachable) | **BLOCKED** |

---

## 6. Future Enterprise Improvements
- **Mutual TLS (mTLS):** Enforce certificate-based service-to-service authentication via a Service Mesh (e.g., Istio).
- **SIEM Integration:** Forward Nginx and Keycloak audit logs to Wazuh or ELK Stack for real-time anomaly detection.
- **Device Posture Verification:** Evaluate endpoint compliance (OS patch level, disk encryption) prior to token issuance.
