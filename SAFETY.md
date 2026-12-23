# Safety, legal and ethical rules

## The one rule

**Only test systems you own, or systems you have written permission to test.**

That includes connecting with `openssl s_client`, running `nmap` or `testssl.sh`, and trying SSH connections. Scanning or probing systems without permission can break the law in many countries, for example the US Computer Fraud and Abuse Act and the UK Computer Misuse Act. It can also break your employer's policies or a provider's terms of service.

## What's safe in these labs

| Activity | Safe? |
|---|---|
| Anything against the practice targets (`tls-pq`, `tls-legacy`, `tls-good`, `ssh-pq`, `ssh-legacy`) |  Yes, they run on your own computer |
| Visiting a website normally and reading your browser's security panel (Lab 1) |  Yes, it's ordinary browsing |
| Looking at public blockchain data in a block explorer (Lab 12) |  Yes, it's public, read-only data |
| Checking the certificate chain or TLS settings of **your own** website (Labs 5, 9) |  Yes, if you own it or have permission |
| Scanning your employer's systems |  Only with **written** permission from the system owner, and following your security team's process |
| Scanning, probing or brute-forcing anyone else's systems |  No |
| Building a risk register (Lab 13) | Yes, using fictional data or information you are authorised to use |
| Documenting governance and risk decisions (Lab 14) | Yes, as an exercise; real approvals and exceptions must follow your organisation's process |
| Assessing vendors and obligations (Lab 15) | Yes, using authorised information; check applicability with your legal or compliance team |
| Planning a migration roadmap (Lab 16) | Yes, as a plan; do not make production changes without approval |
| Creating a dashboard and briefing (Lab 17) | Yes, using fictional data or authorised information handled and shared securely |

## Risk and governance labs (13–17)

- **Prefer fictional data.** The [Larkspur Health example](capstone/example/) is provided for these labs. Docker and scanning are not required.
- **Protect real information.** Obtain permission before using organisational data. Store workbooks, risk registers, vendor assessments, budgets and briefing materials only in approved locations with appropriate access controls. Never enter private keys or passwords.
- **Treat findings as decisions to review, not proof.** Risk ratings, scenarios and dashboard metrics reflect assumptions and available data. They do not prove compliance, compromise or safety; record unknowns and evidence.
- **Use the proper approval process.** An exercise does not authorise accepting a real risk, contacting a vendor on behalf of an organisation, or implementing a migration.
- **Optional PQC-Calc exercise (Lab 17):** use fictional data unless your organisation approves the tool and the data use. Review its privacy behaviour and licence before use or commercial distribution; the course does not bundle or independently verify it.

## Getting permission at work

Before you run Labs 5, 8 or 9 against work systems:

1. Get written approval from the system owner and your security team. An email is fine; a formal scan authorisation is better.
2. Agree the scope (hostnames and IP addresses), the time window and the tools you'll use.
3. Tell your security operations team, so your scan isn't mistaken for an attack.
4. Keep the results confidential. Treat them like any other vulnerability information.

## Keys and certificates in these labs

- All lab keys and certificates are **test-only**, created fresh in a Docker volume when the environment starts. Their names include "TEST ONLY".
- Never use them, or the relaxed SSH settings in `environment/toolbox/ssh_config_lab.conf`, on real systems.
- Never paste real private keys, passwords or production certificates into the lab environment or into a public capstone.

## Sharing your capstone

Before sharing your Quantum Readiness Pack publicly, remove hostnames, IP addresses, internal system names, personal information, vendor contract details, real risk findings and real budget figures. Review all workbook sheets, hidden rows and columns, comments, metadata and exported files as well as the visible dashboard. If you cannot safely sanitise it, share the fictional example instead.

## Not advice

These labs are educational. Nothing here is legal advice or investment advice. In particular, Lab 12 discusses Bitcoin only as an example of exposed public keys.
