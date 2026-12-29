# Internship Report — Cyber Security

**Name:** Mustofa Habibi Bafadhal  
**Student ID / Roll Number:** *(Fill in your UNSIA NIM)*  
**Course:** Bachelor of Information Technology (S1 PJJ Teknologi Informasi)  
**College:** Universitas Siber Asia (UNSIA)  
**Internship Field:** Cyber Security  
**Internship ID:** `TOR-2612-K38DDB`  
**Platform:** Torodo by Workora (Online)  
**Start Date:** 28 December 2026  
**Valid Until / End Date:** 25 February 2027  

---

## 1. Introduction

This report documents my online Cyber Security internship conducted through Torodo by Workora under Intern ID `TOR-2612-K38DDB` (28 December 2026 to 25 February 2027). Following platform onboarding and offer acceptance (Task 1), I completed **five progressive technical projects** set inside a fictional intercity bus operator, **Ghatpath Coach Lines Pvt Ltd**. Although the company, employees, suppliers, logs, and packages are synthetic and created for offline training, every dataset mirrors real-world enterprise security operations: HR rosters, VPN and DNS resolver logs, CycloneDX 1.5 SBOMs, OpenVEX statements, OSV-style advisory feeds, identity sign-in telemetry, and third-party vendor questionnaires.

Each project was assigned through a structured written brief with strict acceptance criteria, automated format checkers, and public GitHub repository submissions. Rather than relying on manual spreadsheets, I built reproducible Python tools, automated unit tests, CI pipelines, quantitative risk simulations, and executive-ready governance documents spanning identity governance, threat hunting, vulnerability triage, MFA rollout, and supplier risk management.

---

## 2. Project 1: Quarterly User Access Review (Task 2)

**Objective & Business Impact:**  
Ghatpath Coach Lines needed a Q3 2026–27 User Access Review as of 30 November 2026 across four core systems: Active Directory (`directory`), `booking_console`, `finance`, and `vpn`. Unrevoked leaver accounts, expired contractors, and Segregation of Duties (SoD) conflicts expose an operator handling passenger bookings and supplier payouts to data theft and financial fraud.

**Methodology & Tools:**  
Using Python 3 (standard library only), I wrote modular scripts (`step1_people.py` to `step4_summary.py`) to normalise inconsistent HR dates (`YYYY-MM-DD` and `DD-MM-YYYY`), resolve a re-hired employee (`GCL-0060`), convert UTC VPN timestamps to IST (`UTC+05:30`), and map all 261 system accounts to 210 employees and 14 contractors in `identity_map.csv`. I then evaluated rules `AR-1` through `AR-8` and `SOD-1` through `SOD-4` to produce `findings.csv`, `ESCALATION.md`, and `ACCESS-REVIEW-REPORT.md`.

**Results:**  
The audit raised **57 findings** (3 Critical, 22 High, 12 Medium, 20 Low) and passed validation with **17 PASS, 0 FAIL**. Most urgently, I uncovered **3 Critical `POST_EXIT_ACTIVITY` findings** across two former employees: `GCL-0138` logged into `booking_console` two days post-exit, while `GCL-0181` (Aarti Deshpande) conducted two late-night post-exit VPN sessions from a new IP (`192.0.2.201`), transferring **~1.00 GB (`1,002,455,545` bytes)** outbound versus her ~2.33 MB pre-exit baseline. I also identified **6 SoD conflicts**, three of which were structurally built into `policy/role_matrix.csv`.

**What Went Wrong & Fix:**  
Initially, comparing raw UTC VPN timestamps against IST exit cutoffs risked missing a post-exit session that started at `19:05:33Z` on 14 November (`00:35:33 IST` on 15 November). Converting every timestamp to timezone-aware IST before applying the `23:59:59 IST` cutoff resolved this error.

**Repository Link:** `https://github.com/shadowroot32/ghatpath-access-review`

---

## 3. Project 2: DNS Threat Hunt (Task 3)

**Objective & Business Impact:**  
Following two weak signals—a Belagavi counter PC (`BGM-CTR-02`) running slowly since Tuesday and an ISP notice that head office contacted a threat-listed domain on 19 November—I was tasked with hunting across one week of DNS logs (16–22 November 2026) without endpoint security telemetry, testing four hypotheses: Beaconing (H1), DGA (H2), DNS Tunnelling (H3), and Rare/Look-alike Domains (H4).

**Methodology & Tools:**  
I completed three helper functions in `starter/dnshunt.py` (`parse_depot_line`, `normalise_qname`, and `Leases.host_at` for DHCP lease attribution) until all 8 starter unit tests passed. Using custom Python scripts (`hunt_step1_explore.py` to `hunt_step4_generate.py`), I cleaned **120,605 DNS records** (removing 57 exact duplicates in depot logs, skipping 5 damaged lines, and noting one 25.7-minute HQ logging gap) and profiled normal traffic against `known_services.csv` and `change_log.csv`.

**Results:**  
All four hypotheses were confirmed across **three compromised hosts**, validated at **18 PASS, 0 FAIL** by `tools/check_hunt.py`:
- **`BGM-CTR-02` (H4 -> H1):** Visited typosquatted `ghatpaht-refunds.example` and `quickfile-share.example` on 17 Nov, then beaconed 1,562 times to `cdn-mirror-sync.example` every ~297 seconds (CV `0.091`), persisting across a Friday reboot (`CHG-2026-121`).
- **`HQ-LT-ACC07` (H4 -> H2):** Visited `invoice-viewer-pro.example` on 19 Nov, then generated 1,634 DGA `NXDOMAIN` queries over three days, resolving one C2 domain per day (`bzd4oepvbncride.example`, `vxecauqwrzert.example`, `ijskfrgluefp.example`).
- **`HQ-SRV-RPT01` (H3):** Sent 1,062 Base32-encoded `TXT` queries to `cloudsync-backup.example` on 21 Nov (`01:11–02:35 IST`), exfiltrating **`bookings_nov2026.csv`** (**72,590 bytes**, 1,200 rows of passenger bookings).

I also ruled out 5 benign look-alikes (kiosk heartbeats, CCTV NVR checks, printer `wpad.gcl.internal` NXDOMAINs, antivirus TXT lookups, and the new `sahyapay.example` partner) and wrote three daily detection rules in `detections.md` with zero false alarms.

**What Went Wrong & Fix:**  
Decoding the Base32 DNS tunnel initially failed with `binascii.Error: Incorrect padding` when decoding chunk-by-chunk. Inspecting the sequence boundaries revealed `seq 0` was the filename (`bookings_nov2026.csv`) and `seq 1038` was an `'end'` marker. Concatenating `seq 1..1037` before decoding cleanly recovered the full 72,590-byte dataset.

**Repository Link:** `https://github.com/shadowroot32/ghatpath-dns-hunt`

---

## 4. Project 3: SBOM Vulnerability Triage Tool (Task 4 — Capstone)

**Objective & Business Impact:**  
Ghatpath's security team previously triaged monthly SBOMs manually in spreadsheets, missing nested dependencies and leaving stale tickets open. I was asked to finish and verify an offline Python package (`vulntriage`) that ingests 6 CycloneDX 1.5 SBOMs, OPA/SEC advisory feeds, exploitation lists, OpenVEX statements, last-quarter tickets, and a release registry to produce an automated, CI-verified remediation plan for 1 December 2026.

**Methodology & Tools:**  
Using Python 3.10+ standard library only, I implemented `jsreg` (SemVer), `pyreg` (PEP 440), and `osdeb` (Debian dpkg) version comparators passing all 63 test vectors, built `feeds.py` (`load_sec`, graph-based `alias_groups`) and `pipeline.py`, wrote 20 new unit tests (`tests/test_policy_and_bugs.py`, bringing the suite to **36 passing tests**), and enabled GitHub Actions CI (`.github/workflows/ci.yml`).

**Results:**  
The pipeline audited **315 unique components** across 6 apps, loaded **189 advisory groups** (skipping 13 withdrawn), and generated **105 findings** (**103 actionable**: 7 P1, 30 P2, 49 P3, 17 P4; 2 `NOT_AFFECTED` via VEX; 1 invalid VEX statement; 7 overdue tickets; 4 tickets to close) and **93 package upgrades**, passing `tools/check_outputs.py` with **17 PASS, 0 FAIL**. I also found and fixed all **four planted starter bugs**: standard `round()` instead of CVSS 3.1 `Roundup` in `cvss.py`, unstripped `?qualifiers` and undecoded `%3A` in `purl.py`, lexicographical pre-release number comparison in `versions.py`, and missing recursive traversal of nested SBOM components in `sbom.py`.

**What Went Wrong & Fix:**  
After pushing to GitHub, the CI job failed on the final `"Committed outputs are up to date"` check even though all 36 tests passed locally. The cause was Windows CRLF (`\r\n`) line endings generated by Python's default `csv.DictWriter` clashing with Linux LF (`\n`) in GitHub Actions. Setting `lineterminator="\n"` and `newline="\n"` in `pipeline.py` resolved the mismatch and turned the CI pipeline green.

**Repository Link:** `https://github.com/shadowroot32/ghatpath-vuln-triage`

---

## 5. Project 4: Multi-Factor Sign-In Policy & Rollout (Task 5 — Capstone)

**Objective & Business Impact:**  
Most Ghatpath staff still signed in with passwords alone. On 24 November 2026, an external attacker spent over two hours testing passwords across 40 accounts and compromised one. The security lead drafted a 7-rule sign-in policy (`Draft 3`), but switching it on blindly risked locking out the night-shift call centre, Finance team, and Kolhapur copier. I was asked to turn the policy into tested code, replay 4 weeks of real sign-ins, build an RFC 6238 TOTP verifier, and design a fair, phased MFA rollout for 204 diverse staff.

**Methodology & Tools:**  
Using Python 3 and `pandas`, I implemented `policy.py` (strict top-to-bottom evaluation of Rules 1–7), `replay.py` (10-minute sliding-window failure tracking across 10,362 sign-ins from 2–29 November), `totp_check.py` (RFC 6238 SHA-1/256/512 generator/verifier with $\pm 1$-step clock-skew tolerance, replay refusal, and lockout), and 14 unit tests in `test_all.py`. I also produced `night_of_24_november.md`, `policy_changes.md`, `second_step_plan.csv`, `rollout_plan.md`, `help_desk_script.md`, `staff_guide.pdf`, and `decision_paper.pdf`.

**Results:**  
Replaying Draft 3 produced **3,351 `allow`**, **5,617 `ask`**, and **1,394 `block`** decisions. Investigation uncovered:
- **24 November Attack:** 961 attempts from 12 external IPs (`192.0.2.100`–`192.0.2.111`) against 40 accounts on `Mail` (336 brute-force tries on `GCL140`); **`GCL183`** was compromised at `03:15:04` from `192.0.2.107` (`Other`).
- **Hidden Operational Risks:** **42 real staff (621 sign-ins)** would have been wrongly blocked on Day 1 (mostly Rule 6 on High Apps); `svc-backup` logged in from an unknown IP (**`203.0.113.200`**) on 19 Nov; and two written exceptions (`GCL088` and `svc-scanner`) had expired.
- **Revised Policy & Rollout:** Three targeted changes (adding an IP-based `>= 5` failure limit to Rule 5, plus temporary managed-device step-up for VPN and SMS) raised 24 Nov attack blocking from **79.4% to 98.6%** while cutting wrongly blocked staff by **64%** (down to 15 staff / 219 sign-ins). All 204 staff received usable second steps for a total budget of **₹15,668**, with Finance and IT 100% phishing-resistant (Passkeys + USB Security Keys). All 14 unit tests—including official RFC 6238 Appendix B vectors—passed.

**What Went Wrong & Fix:**  
Draft 3's per-account failure threshold (`>= 10`) missed the slow password spray across 39 accounts during the 24 November attack. Adding a per-IP sliding window in `replay.py` and `policy.py` caught the distributed spray immediately without blocking legitimate managed-device users.

**Repository Link:** `https://github.com/shadowroot32/ghatpath-mfa-rollout`

---

## 6. Project 5: Supplier Risk Review & Tabletop Exercise (Task 6 — Capstone)

**Objective & Business Impact:**  
Ghatpath Coach Lines shares passenger and staff data with 10 external suppliers. Although almost every supplier answered "yes" on security questionnaires, internal evidence revealed untested backups, shared logins without MFA, and 24-month data hoarding. The owner allocated **₹12,00,000** for Year-1 security improvements and needed a quantitative investment plan plus a tested response for a Friday-evening media leak.

**Methodology & Tools:**  
Using Python 3 (`numpy`, `pandas`, `unittest`), I classified all 10 suppliers into Levels A, B, and C (`supplier_levels.csv`), mapped data flows (`data_map.png`), cross-checked 80 questionnaire answers against internal evidence (`answers_checked.csv`), and built `simulate_loss.py`—a 100,000-year Monte Carlo simulation using lognormal 5%–95% loss curves and multiplicative risk reduction—verified by `test_simulation.py` (3/3 unit tests passing, including a hand-worked analytical case). I also wrote 8 Level A & B supplier reviews, 2 formal remediation emails, 5 contract redlines for Sandesh SMS, a 2-hour tabletop exercise with 4 role-players, a 2-page incident plan citing DPDP Act 2023 and CERT-In 2022 Directions, a 12-month roadmap, and a 5-slide owner briefing.

**Results:**  
- **Supplier Audit:** Identified **3 Level A** (`CloudKuteer`, `Payrekha`, `Sandesh SMS`), **5 Level B**, and **2 Level C** suppliers, uncovering **7 contradicted "yes" answers** (including `CloudKuteer` untested backups, `Ghar Helpdesk` 6-way shared login `ghar.night`, and `Sandesh SMS` 24-month retention).
- **Loss Simulation & Budget Optimization:** Baseline average yearly loss (EAL) was **₹13,19,674** with a 1-in-20 bad-year loss (P95) of **₹64,09,232**. The optimal portfolio within budget—**`F2 + F3 + F4 + F5 + F6`** costing **₹11,60,000** (₹40,000 under cap)—cut EAL by **61.9%** (to ₹5,02,291) and P95 by **58.2%** (to ₹26,81,727). The most expensive product (`F7`, ₹24,00,000) was excluded due to costing 2× the budget with the lowest ROI (0.05×).
- **Tabletop Exercise:** Simulating a Friday 16:40 newspaper leak call exposed 5 operational gaps (no 24×7 supplier security contacts, no pre-approved press/call-centre scripts, unclear CERT-In 6-hour filing steps, weak 7-day contract notice, and unclear sign-off authority), all converted into concrete fixes in `incident_plan.pdf`.

**What Went Wrong & Fix:**  
While drafting `simulate_loss.py`, a multiline string literal inside `print()` caused a syntax error before execution, and initially treating `F1` and `F6` as additive rather than multiplicative would have overstated R2 risk reduction. Fixing the string literal and enforcing multiplicative combination (`(1 - r1) * (1 - r2)`) verified by `test_simulation.py` ensured exact, reproducible financial numbers.

**Repository Link:** `https://github.com/shadowroot32/ghatpath-supplier-risk`

---

## 7. What I Learned

Completing five progressive projects transformed how I approach cybersecurity engineering:
1. **Data Hygiene & Forensic Precision:** Normalising mixed UTC/IST timestamps (Tasks 2–3) and validating raw schemas before analysis prevented missed exfiltration and false positives.
2. **Specification-Driven Engineering:** Implementing CVSS 3.1 `Roundup`, Debian `~` sorting, OpenVEX rules (Task 4), RFC 6238 TOTP replay protection (Task 5), and multiplicative Monte Carlo risk models (Task 6) showed how exact mathematical and protocol rules drive real security decisions.
3. **Human-Centred & Legal Governance:** Designing a ₹15,668 MFA rollout for shared depot computers (Task 5) and running a Friday-evening tabletop aligned with CERT-In 6-hour and DPDP Act 2023 duties (Task 6) proved that technical controls only succeed when paired with clear people processes and contracts.

*Transparency Note:* I used Gemini AI as a collaborative learning partner to discuss debugging errors (such as Base32 padding, CI CRLF mismatches, and simulation edge cases) and refine English documentation, while executing, testing, and verifying every script, unit test, and output locally on my own machine.

---

## 8. How It Connects to My Course

This internship directly reinforces my Bachelor of Information Technology (S1 PJJ Teknologi Informasi) studies at Universitas Siber Asia:
- **Algorithms & Programming (Python):** Applied recursion (nested CycloneDX SBOM traversal), graph BFS (advisory alias chains), sliding-window rate limiting, Monte Carlo simulation, and automated `unittest` suites.
- **Computer Networks & Cryptography:** Applied DNS record analysis (`A`, `TXT`, `NXDOMAIN`), DHCP lease attribution, and HMAC-SHA1/256/512 (RFC 6238 TOTP).
- **Information Security, Risk & Governance:** Translated SoD matrices, CVSS 3.1, OpenVEX, vendor risk tiers, DPDP Act 2023, and CERT-In 2022 Directions into measurable controls.

---

## 9. Conclusion

Across all five projects, I learned that effective cybersecurity is equal parts clean engineering, financial realism, and operational empathy. If I repeated this internship, I would write edge-case unit tests *before* building parsers and run policy/risk simulations earlier in the design cycle. Next, I aim to deepen my practical skills in SIEM detection engineering, cloud IAM hardening, and automated DevSecOps pipelines.

---

## 10. Attachments

- Torodo Cyber Security Intern ID: `TOR-2612-K38DDB` (28 December 2026 – 25 February 2027)
- Internship Completion Certificate & Torodo College Report *(to be attached upon issuance)*