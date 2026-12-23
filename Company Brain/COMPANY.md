# {{COMPANY}}: Company Brain

Read this first for any question about the company. Last verified: {{DATE}}. Owner: {{OWNER}}.

## How the brain works
- **Root files:** `COMPANY.md` (this file: where to look, what is true now, rules for agents), `SYSTEMS.md` (every tool and account the company uses) and `BRAIN.md` (how facts are stored, found and checked).
- **Departments:** eight folders, each with a `README.md` that is its agent's manual.
- **Fact sheet:** `Legal & Corporate/Company Fact Sheet.md` holds every identity fact with its source document. It is the only file that holds the EIN.
- **Live data stays in its system.** The brain says where the bank, payroll or sales data is and how to read it. It does not copy it.

## Departments
|Department|Folder|Agent|Owns|
|---|---|---|---|
|Legal & Corporate|`Legal & Corporate/`|`brain-legal`|The company entity, board and officers, cap table and share records, state filings, good standing, contracts and legal deadlines|
|Finance & Tax|`Finance & Tax/`|`brain-finance`|The bank, revenue, vendor bills, receipts, taxes, budgets and the numbers in investor reports|
|People & HR|`People & HR/`|`brain-people`|Who works here (founders, employees, contractors, interns, advisors), their agreements, payroll, hiring, onboarding and offboarding|
|Fundraising & Investor Relations|`Fundraising & Investor Relations/`|`brain-investors`|SAFEs and investor terms, reporting duties, the current raise, the investor pipeline, pitch decks and data rooms|
|Product & Design|`Product & Design/`|`brain-product`|The products, features, plans and pricing, users and traction, customer accounts and brand assets|
|Engineering & Research|`Engineering & Research/`|`brain-engineering`|Code repositories, hosting and infrastructure, deploy status, technical vendors and research reports|
|Sales & Marketing|`Sales & Marketing/`|`brain-growth`|Positioning, market research, prospects and leads, the website, social accounts and marketing domains|
|Operations & IT|`Operations/`|`brain-ops`|`SYSTEMS.md`, Google Workspace, domains and DNS, the office and mailing address, insurance, meetings and the upkeep of this brain|
|Archive|`Archive/`|`brain-ops`|Old versions and past work. History, never rewritten|
|Owner review|`_Owner Review/`|`brain-ops` (the owner decides)|Files that look personal or unclear. Nothing is deleted without the owner's word|

## Rules for agents
1. Read this file, then your department `README.md`, then the `SYSTEMS.md` rows you need. Store, find and check facts the way `BRAIN.md` says.
2. Prefer live systems over files. Cite every fact: file and page or section, or system and date. Mark your own conclusions [INFERENCE]. Say "not on file" instead of guessing.
3. Reading is always allowed.
4. Change nothing outside the brain unless the owner approved that exact action. This covers moving money, payroll, tax or state filings, signing, sending email or messages, posting, account or plan changes, live customer data, DNS, deploys and deletions. Otherwise propose the exact steps. Agents write drafts: in the mailbox if they can reach it, else as a `(DRAFT YYYY-MM-DD)` file in the folder it belongs to. The owner presses Send.
5. Never write a secret in the brain: passwords, keys, full account numbers, Social Security or ID numbers, signing links. Name where a secret is kept. The EIN is only in the fact sheet. If someone types a password in the chat, do not save it. Tell them to change it.
6. Keep the brain current. Every change goes in its home file with a dated log row. Then run `python3 "Operations/Brain Maintenance/brain_check.py"` and leave no new FAIL.
7. If a request belongs to another department, name the agent that owns it. If it touches several departments, the one that owns the main document leads and checks with the others.
8. If a file does not open, check that Google Drive is running and that the folder is available offline. Then try once more.

## 1. Snapshot
Not on file yet: entity, address, products, funding, team, public contacts. Written during setup.

## 2. People and authority
|Person|Role|Signs what|
|---|---|---|

## 3. Ownership
Not on file yet. Summary of the fact sheet, section 4.

## 4. Investors
|Investor|Instrument|Amount|Rights to remember|Papers|
|---|---|---|---|---|

## 5. Calendar
The only company-wide list of dates.

|Date|What|Department|
|---|---|---|

## 6. Open items
1. Finish the setup.

## 7. Update log
|Date|Change|
|---|---|
|{{DATE}}|Brain created from the Company Brain Template.|
