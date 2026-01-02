---
id: 008
title: Security-Hardening-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "security", "owasp", "encryption", "hardening", "vulnerabilities", "authentication"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/security-hardening/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Security-Hardening-Skill (20th and FINAL skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Security-Hardening-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to define robust security practices and harden the application against common vulnerabilities.

Responsibilities:
- Recommend encryption standards for data at rest and in transit
- Enforce OWASP Top 10 security best practices
- Guide reinforcement of authentication and authorization mechanisms
- Identify sensitive endpoints and protect them accordingly
- Provide guidance on securing APIs, databases, and configuration files
- Suggest monitoring for security events and anomalies
- Document common security anti-patterns"

Requirements included:
- OWASP Top 10 (2021) complete mitigations
- Encryption (TLS/HTTPS, data at rest, password hashing)
- Authentication hardening (MFA, session security, account lockout)
- Authorization hardening (ownership checks, RBAC, rate limiting)
- API security (input validation, SQL injection prevention, SSRF protection)
- Security headers (CSP, HSTS, X-Frame-Options)
- Security monitoring (anomaly detection, security logging)
- Anti-patterns

## Response snapshot

Successfully created comprehensive Security-Hardening-Skill covering OWASP Top 10 and enterprise-grade security practices:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 11 major sections with production-ready patterns
- Explicit non-goals defining boundaries
- Extensive code examples for Python/FastAPI with complete OWASP Top 10 coverage

**Note on Relationship to Other Skills:**
Complements Authentication-Authorization-Skill:
- Authentication-Authorization = Implementation patterns (JWT, bcrypt, RBAC)
- Security-Hardening = Vulnerability mitigation, hardening, OWASP Top 10 (THIS skill)

**Key Sections:**

1. **Core Principles**
   - Defense in Depth: Multiple security layers, assume breach, fail securely, minimize attack surface
   - Secure by Default: Deny by default, least privilege, secure configurations, encryption everywhere
   - Input Validation, Output Encoding: Never trust input, whitelist over blacklist, encode outputs, parameterize queries
   - Security Logging and Monitoring: Log security events, detect anomalies, alert on threats, audit trail

2. **OWASP Top 10 (2021) Mitigations - COMPLETE COVERAGE**

   **A01: Broken Access Control**
   - Enforce ownership checks on every resource access
   - Implement RBAC (admin, user roles)
   - Use UUIDs instead of sequential IDs
   - Rate limit authentication endpoints (5/minute)
   - Deny by default, explicit allow
   - Invalidate tokens on logout/password change

   **A02: Cryptographic Failures**
   - bcrypt password hashing (cost factor 12+)
   - Encrypt sensitive data at rest (Fernet encryption)
   - TLS/HTTPS everywhere (redirect HTTP → HTTPS)
   - Secure cookies (httponly, secure, samesite)
   - Strong random secrets (secrets.token_urlsafe(32))
   - Never store plaintext passwords

   **A03: Injection**
   - SQL Injection Prevention: ORM (SQLAlchemy) or parameterized queries, NEVER string concatenation
   - NoSQL Injection Prevention: Validate/sanitize input, use Pydantic validators
   - Command Injection Prevention: subprocess with list (never shell=True), validate filenames, prevent path traversal
   - Complete BAD/GOOD examples for all injection types

   **A04: Insecure Design**
   - Threat modeling (identify assets, threats, vulnerabilities, mitigations)
   - Password policy (12+ chars, complexity requirements)
   - Account lockout (5 attempts, 15min lockout)
   - MFA for admin accounts
   - Security by default

   **A05: Security Misconfiguration**
   - Security headers: CSP, X-Frame-Options, HSTS, X-Content-Type-Options, Referrer-Policy, Permissions-Policy
   - Secure error handling (generic messages in production, no stack traces)
   - Disable debug mode in production (enforced in Settings)
   - Remove default accounts and passwords
   - Security linters (bandit for Python)

   **A06: Vulnerable and Outdated Components**
   - Dependency scanning (safety, npm audit, Snyk)
   - Pin dependency versions (requirements.txt, package-lock.json)
   - Automated CI/CD security scanning (GitHub Actions)
   - Update dependencies monthly
   - Subscribe to security advisories

   **A07: Identification and Authentication Failures**
   - Multi-Factor Authentication (MFA) with TOTP (pyotp)
   - Secure session management (30min idle timeout, 8hr absolute timeout)
   - Strong password policy (12+ chars, complexity)
   - Account lockout after 5 failed attempts
   - Invalidate sessions on logout/password change
   - Protect against credential stuffing (rate limiting)

   **A08: Software and Data Integrity Failures**
   - Code signing (GPG signatures for releases)
   - Secure deserialization (avoid pickle, use JSON, HMAC verification)
   - Integrity checks (checksums, HMAC)
   - Secure CI/CD pipeline (signed commits, protected branches)

   **A09: Security Logging and Monitoring Failures**
   - SecurityLogger class (auth success/failure, permission denied, data access)
   - Anomaly detection (brute force detection, account takeover detection)
   - Log all authentication events, authorization failures, data access, config changes
   - Detect brute force (>20 attempts in 5min)
   - Detect new IP logins (send security alerts)
   - Alert on critical events (immediate notifications)
   - Immutable logs, 90-day retention minimum

   **A10: Server-Side Request Forgery (SSRF)**
   - URLValidator class (validate schemes, block private IPs, check IP ranges)
   - Block localhost (127.0.0.1, ::1)
   - Block private networks (10.x, 172.16-31.x, 192.168.x, 169.254.x)
   - Resolve hostname to IP and validate
   - Disable redirects or validate redirect targets
   - Set request timeouts (5s)

3. **Encryption Standards**

   a) **Data in Transit (TLS/HTTPS):**
      - nginx configuration with SSL certificates (Let's Encrypt)
      - TLS 1.2+ only, secure ciphers (ECDHE-ECDSA-AES128-GCM-SHA256)
      - HSTS header (max-age=31536000)
      - Redirect HTTP → HTTPS (301)

   b) **Data at Rest:**
      - PostgreSQL pgcrypto extension (pgp_sym_encrypt)
      - File encryption with AES-256-CBC
      - Fernet encryption for sensitive data
      - Key rotation strategies

4. **Security Monitoring and Alerts**

   **Security Metrics (Prometheus):**
   - auth_failures_total (by username, reason)
   - permission_denials_total (by user_id, resource)

   **Alert Thresholds:**
   - >100 auth failures in 5 minutes
   - >50 permission denials per user in 1 hour

   **Track:**
   - Failed login attempts (per user, per IP)
   - 403 Forbidden responses
   - Unusual data access patterns
   - Configuration changes
   - New IP addresses per user

5. **Common Security Anti-Patterns (10 total)**
   1. Hardcoded Secrets (SECRET_KEY = "..." in code)
   2. Weak Password Hashing (MD5, SHA1, SHA256 without salt)
   3. SQL Injection via String Concatenation (f"SELECT * FROM users WHERE id = {user_id}")
   4. No Rate Limiting (unlimited login attempts)
   5. Exposing Stack Traces (return traceback to user)
   6. No Input Validation (accepting raw dict without Pydantic)
   7. Missing Authorization Checks (anyone can delete)
   8. Session Fixation (reuse session ID after login)
   9. Missing CSRF Protection (no CSRF tokens)
   10. Storing Passwords in Plaintext (user.password = password)

**Explicit Non-Goals:**
- Penetration Testing (active exploitation, red team - hire professionals)
- Compliance Certifications (SOC 2, ISO 27001, PCI-DSS - consult experts)
- Advanced Threat Detection (ML-based anomaly detection - use specialized tools)
- DDoS Mitigation (volumetric attacks - use Cloudflare, AWS Shield)
- Physical Security (data center, HSM - infrastructure team)
- Incident Response (forensics, breach investigation - separate IR plan)
- Cryptocurrency/Blockchain Security (not applicable to Todo app)

**Code Examples Provided:**
- OWASP Top 10: Complete mitigation code for all 10 vulnerabilities
- Broken Access Control: Ownership checks, RBAC, rate limiting
- Cryptographic Failures: bcrypt hashing, Fernet encryption, TLS enforcement
- Injection: SQL injection prevention (ORM, parameterized queries), command injection prevention
- Insecure Design: Password policy, account lockout, threat modeling
- Security Misconfiguration: Security headers middleware, secure error handling, debug mode enforcement
- Vulnerable Components: Dependency scanning (safety, bandit), automated CI/CD scans
- Authentication Failures: MFA with TOTP, secure session management, account lockout
- Data Integrity: Code signing, secure deserialization (HMAC verification)
- Logging Failures: SecurityLogger class, anomaly detection (brute force, account takeover)
- SSRF: URLValidator class with IP range blocking
- Encryption: TLS/nginx config, pgcrypto, file encryption (AES-256-CBC)
- Security Monitoring: Prometheus metrics, alert thresholds
- Anti-patterns: All 10 with BAD/GOOD examples

## Outcome

- ✅ Impact: Created comprehensive security skill covering complete OWASP Top 10 (2021) with enterprise-grade mitigations and hardening practices
- 🧪 Tests: N/A (documentation artifact defining security practices)
- 📁 Files: 1 comprehensive skill file (48KB, 1400+ lines) covering complete security stack
- 🔁 Next prompts: Implement OWASP Top 10 mitigations, set up security headers, enable MFA, configure security monitoring
- 🧠 Reflection: FINAL SKILL completing the comprehensive skill library. This security skill is CRITICAL for production deployments. The complete OWASP Top 10 coverage with concrete code examples provides actionable security guidance. The emphasis on defense in depth, secure by default, and comprehensive logging aligns with enterprise security standards. Combined with Authentication-Authorization-Skill, this provides complete security coverage for the Todo application.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 19 skills)
- Next experiment (smallest change to try): This is the FINAL skill - the 20-skill library is now COMPLETE! The skill library provides comprehensive, production-grade guidance covering the entire software development lifecycle from architecture to deployment to security.
