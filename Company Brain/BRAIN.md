# How the company brain works

Owner: `brain-ops` · Last verified: {{DATE}}

`COMPANY.md` says where to look. This file says how facts are stored, found and kept correct.

Set up from the Company Brain Template, created by Deep Variance.

## 1. Layers
|Layer|What|Where|
|---|---|---|
|0. Live systems|Bank, payroll, sales, email|The systems themselves, one row each in `SYSTEMS.md`|
|1. Operating layer|Where to look and what is true now|`COMPANY.md`, `SYSTEMS.md`, `BRAIN.md` and the 8 department READMEs|
|2. Fact sheet|Identity facts with their source|`Legal & Corporate/Company Fact Sheet.md`|
|3. Records|Signed papers, invoices, drafts, research|Department folders|
|4. History|What happened, never rewritten|Update logs, `Archive/`|

## 2. Storing a fact
**One home per fact.** Each fact lives in one file. Other files point to it.

|Kind of fact|Home|
|---|---|
|Entity, officers, cap table, investors' papers, EIN|Fact sheet, with a summary in `COMPANY.md`|
|A tool or account|`SYSTEMS.md`, one row|
|How a department works and what is open|That department's `README.md`|
|Company-wide dates|`COMPANY.md`, section 5|
|A person|`People & HR/README.md`, roster row, and a folder once there are papers|

**Writing rules**
1. Paths stand in backticks and start from the brain root: `People & HR/README.md`.
2. Dates are `YYYY-MM-DD`, in the owner's local date.
3. File names: `<Subject> - <Document>.ext`. Drafts carry `(DRAFT YYYY-MM-DD)`. Signed copies end in `_Signed`. Only a copy that all sides signed gets that ending.
4. Status words say where a document stands: draft, not sent, sent, partly signed, signed, filed, paid. Change them the same day.
5. Every fact has a source. An agent's conclusion is marked [INFERENCE]. A missing fact is "not on file".
6. Owner decisions are quoted in the owner's words with the date.
7. Secrets and private data stay out of the operating layer (`COMPANY.md`, rule 5).

**Every change, in this order**
1. Edit the home file.
2. Edit `COMPANY.md` if its summary, calendar or open items change.
3. Add a dated log row in each README or `COMPANY.md` you changed. Changes to `SYSTEMS.md` and `BRAIN.md` are logged in `Operations/README.md`, changes to the fact sheet in `Legal & Corporate/README.md`.
4. Set "Last verified" in each file you checked.
5. Run the checker.

**Moves and deletions.** Every move is a row in `Archive/moves.csv`. Nothing is deleted without the owner's word.

## 3. Google files
- A Google Doc, Sheet or Slides file in the folder is **only a link**. An agent cannot read it there, and the checker warns about it.
- Text the brain depends on is a `.md` file. Finished documents are `.pdf`, `.docx` or `.xlsx`. In Google Docs use File > Download, and save the copy in the department folder with the date.
- A Google file that must stay live gets a row in `SYSTEMS.md` with its web address and owner.
- Two people editing the same `.md` file at once can create a second copy with "(1)" in its name. Merge it the same day.

## 4. Finding a fact
1. `COMPANY.md`, to see which department owns it.
2. That department's `README.md`.
3. `SYSTEMS.md`, for the live system.
4. The fact sheet, for identity facts.
5. The document itself.

When sources disagree, the live system wins over the brain. Fix the wrong side in the same task. A wrong record is not edited: add a corrected copy with the date and move the old one to `Archive/`.

## 5. Keeping it correct
|When|What|
|---|---|
|Every change|Section 2, "Every change"|
|Weekly|`brain-ops` runs "Weekly health check" in `Operations/README.md`|
|Monthly|Each department agent compares its README with the documents and the live systems, and closes finished items|

## 6. Rubric
|Code|Rule|Checked by|
|---|---|---|
|B1|The same fact agrees everywhere|Reader|
|B2|Every path written in the operating layer exists|Checker|
|B3|Status words are current|Reader|
|B4|Every change has a dated log row|Checker|
|B5|No secrets|Checker, reader|
|B6|A file does not contradict itself|Reader|
|B7|"Last verified" is under 30 days old (FAIL after 90)|Checker|
|B8|Owner decisions are in the owner's words, with a date|Reader|
|B9|Guesses are marked [INFERENCE]|Checker, reader|
|B10|No junk files, every folder is in its folder map|Checker|
|B11|READMEs have all their sections, no blank placeholders|Checker|
|B12|Files can be read, tables are well formed|Checker|
