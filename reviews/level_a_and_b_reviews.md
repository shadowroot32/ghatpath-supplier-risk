# Supplier Security Reviews (Level A & Level B)

**Review Date:** 30 November 2026 · **Reviewer:** Mustofa Habibi Bafadhal  
*(Level C suppliers `TyreSathi` and `PrintWala` hold no personal data and have no system access; no full review required per `review_rules.md`.)*

---

## 1. CloudKuteer — Level A (Hosting, Full Access, 1.25M Records)
- **What is good:** Confirmed encryption in transit/at rest claims and provides core hosting infrastructure with documented backup routines.
- **What is wrong:** Answered "yes" to Q4 (tested backup restore), contradicted by **E06** (never tested a restore). **E09** also shows stale administrator accounts remain active. Because Ghatpath cannot operate for a single day without CloudKuteer, an untested backup is an existential risk.
- **What we ask for & by when:** (1) Conduct a live backup restore test to a staging environment and share the timestamped restore log + RTO/RPO report by **20 December 2026**; (2) Remove all stale admin accounts and provide an updated access roster by **10 December 2026**.

## 2. Payrekha — Level A (Card/UPI Payments, 780k Records)
- **What is good:** Confirmed current independent security audit (**E08**, valid within 12 months) and strong payment-processing controls.
- **What is wrong:** Several questionnaire answers (Q1, Q2, Q4, Q5, Q6, Q7, Q8) remain *claimed* without direct evidence on file. High business dependency (cannot operate a day without Payrekha).
- **What we ask for & by when:** Provide the latest PCI-DSS Attestation of Compliance (AoC) and written confirmation of 6-hour incident notification SLA (aligned with CERT-In) by **31 December 2026**.

## 3. Sandesh SMS — Level A (Ticket SMS, 910k Records)
- **What is good:** Reliable high-volume SMS delivery for passenger tickets and OTPs.
- **What is wrong:** Answered "yes" to Q6 (delete data within 30 days), contradicted by **E02** and contract clause **7.3** (retains message records for **24 months** post-contract). Contract clause **4.2** also allows 7 working days for breach notice, contradicting Q5 (24 hours).
- **What we ask for & by when:** Sign the updated data-protection addendum reducing retention to 30 days, shortening breach notice to 24 hours, and providing a written deletion certificate by **15 January 2027**.

## 4. CamVaani — Level B (Depot CCTV, Remote Access)
- **What is good:** Provides remote depot camera monitoring across sites.
- **What is wrong:** Answered "yes" to Q7 (named individual logins), contradicted by **E04** (generic `installer` account logged in from 4 different cities in one week). Remote access to depot recorders without named accounts creates high lateral-movement risk.
- **What we ask for & by when:** Disable the shared `installer` account, issue named MFA-protected accounts per technician, and submit the access log showing zero generic logins by **20 December 2026**.

## 5. RosterMitra — Level B (Driver Rosters, 310 Drivers)
- **What is good:** Dedicated web portal for driver scheduling with basic role separation.
- **What is wrong:** Answered "yes" to Q2 (encryption of sensitive data), contradicted by **E05** (driver medical/leave reasons stored in plain text). Unnecessary health details are also being collected.
- **What we ask for & by when:** Remove free-text medical leave reasons (replace with simple leave codes), encrypt stored HR fields, and provide a screenshot/schema verification by **15 January 2027**.

## 6. Ghar Helpdesk — Level B (Night Call Centre, 86k Records)
- **What is good:** Covers overnight passenger support and booking queries.
- **What is wrong:** Answered "yes" to Q1 (MFA) and Q7 (no shared logins), both contradicted by **E01** (6 night agents share a single login `ghar.night` with no MFA).
- **What we ask for & by when:** Immediately disable `ghar.night`, provision 6 individual named accounts with MFA enabled, and submit an export of active user accounts + MFA status by **10 December 2026**.

## 7. MailPatrika — Level B (Marketing Email, 240k Records)
- **What is good:** Segregated API access for promotional campaigns.
- **What is wrong:** Answered "yes" to Q3 (independent audit within 12 months), contradicted by **E03** (certificate expired **31 March 2025**, over 12 months old). Also lacks MFA on its admin portal.
- **What we ask for & by when:** Share a renewed independent security audit/certificate and enable MFA on all Ghatpath-linked admin accounts by **31 January 2027**.

## 8. AuditKosh — Level B (Annual Audit, 640 Staff/Finance Records)
- **What is good:** Small, time-bounded access window during annual financial audits.
- **What is wrong:** **E07** shows sensitive salary and finance spreadsheets are sent by email with the archive password sent in the immediately following email, defeating encryption.
- **What we ask for & by when:** Switch to a password-protected secure file portal (or out-of-band password delivery via SMS/phone) before the next audit cycle, confirmed in writing by **31 December 2026**.
