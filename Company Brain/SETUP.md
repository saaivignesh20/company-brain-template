# Setup: instructions for the agent

You set up this company brain with the owner. Work in this order. Ask few questions at a time, in plain words. Never invent a fact: write "not on file".

## 1. Check the folder
1. Run `pwd` and list the folder. It must contain `COMPANY.md`, `SYSTEMS.md`, `BRAIN.md` and 8 files in `.claude/agents/` (a hidden folder). If those 8 are missing, ask the owner to copy the template folder again.
2. Run `python3 --version`. It must be 3.9 or newer. If macOS offers to install the command line tools, ask the owner to accept.
3. Read `COMPANY.md` ("Rules for agents") and `BRAIN.md`. They apply from now on.

## 2. Fill in the names
1. Ask for the company's legal name and who owns the brain.
2. Replace `{{COMPANY}}`, `{{OWNER}}` and `{{DATE}}` (today, `YYYY-MM-DD`) in every `.md` file of this folder. Leave this file as it is.

## 3. Collect the papers
1. Ask the owner where these are: incorporation papers, bylaws, consents, cap table, investor agreements, agreements with staff and contractors, insurance, last tax filings.
2. **Copy** them into the department folders, with names as in `BRAIN.md` section 2. Never move or delete the owner's originals. Copies need no row in `Archive/moves.csv`.
3. Google Docs, Sheets and Slides are only links in this folder. Ask the owner to download them as `.docx`, `.xlsx` or `.pdf` first (`BRAIN.md` section 3). If a download is not possible now, put the link in `_Owner Review/` and add an open item.
4. Put unclear or personal files in `_Owner Review/` and list them in its README.

## 4. Write the first facts
1. Read every paper. Fill the fact sheet first, each fact with its file and page or section.
2. Then fill `COMPANY.md`: snapshot, people, ownership, investors, calendar. Read notice periods, pro rata, reporting duties and deadlines in the signed papers, not in summaries.
3. Then each department `README.md`: current state, roster, open items.
4. When two papers disagree, show both values in the table, explain the conflict in the fact sheet, section 7, and ask the owner. Do not choose.
5. A paper that only one side signed is "partly signed". It is not signed. Add an open item that names who still has to sign.
6. A duty whose date has passed, with no proof that it was done, is an open item marked "possibly overdue".
7. Legal dates that follow from public rules and not from the papers, such as a state annual report, may go in the calendar. Mark them [INFERENCE], name the rule, and add "confirm with the accountant or lawyer".
8. Questions in the READMEs that stay unanswered remain open items.

## 5. List the systems
1. Go through these with the owner: bank, cards, payroll, accounting, email, domains, website, code, hosting, AI tools, sales, support, signing, insurance, social accounts.
2. Add one row each to `SYSTEMS.md`. Ask where passwords are kept. Never ask for a password.
3. Kinds of systems the owner did not name go in the "Gaps" list.

## 6. Check it
1. Run `python3 "Operations/Brain Maintenance/brain_check.py"`. Fix every FAIL.
2. Answer these three questions only from the brain, with sources, and show the owner: Who owns the company, and how much? What must we do in the next 90 days? Which agreements are missing or unsigned?
3. Let the owner correct you. Write the corrections down with the owner's words and the date. If the owner is away, add this as an open item.

## 7. Finish
1. Move this file to `Archive/SETUP.md`, add the row to `Archive/moves.csv`, and remove the line about `SETUP.md` from `CLAUDE.md`.
2. Close "Finish the setup" in `COMPANY.md` section 6 and add a log row.
3. Run the checker again. It must print 0 FAIL.
4. Tell the owner: start Claude Code in this folder, ask questions in plain words, and ask for the "weekly health check" once a week.
