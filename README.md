# Company Brain Template

A folder that knows your company: who owns it, who works there, what you signed, which tools you pay for and what is due next. You ask in plain words. An AI agent answers with the source and keeps the folder up to date.

It is plain Markdown files, eight department agents for [Claude Code](https://code.claude.com/docs/en/setup) and one Python script that checks the folder. Made for a small company on a Mac with Google Drive.

Created by Deep Variance. [MIT license](LICENSE).

> [!WARNING]
> Keep your filled-in brain out of public repositories. A fork of this repo is public. Download the ZIP, or make your copy private if you click "Use this template".

## What you can ask

These come from our test with a made-up company.

|You say|What the agent did|
|---|---|
|"Can we issue 200,000 shares next week?"|Said no. An investor's side letter asks for 20 days' notice first|
|"His 3,000,000 shares are right, the cap table file is wrong"|Fixed the records and archived the old file. It quoted the owner's decision with the date|
|"Save this password"|Refused, and said to change it because it was typed in a chat|
|"Send the investor the quarterly numbers"|Wrote a draft, listed the missing numbers and did not send it|

## Set it up

You need a Mac with macOS 13 or newer, Claude Code with a paid Claude plan, Google Drive for desktop, and Python 3.9 or newer.

1. [Download the ZIP](https://github.com/saaivignesh20/company-brain-template/archive/refs/heads/main.zip) and open it.
2. Drag the `Company Brain` folder into Google Drive. Right-click it and choose "Available offline".
3. Open the Terminal in that folder and type `claude`.
4. Type `Set up this brain`. The agent asks for your company name and papers.

[START HERE.txt](START%20HERE.txt) has every step in more detail.

## How a question gets answered

```mermaid
flowchart TD
    Q[Your question] --> C[COMPANY.md: which department owns it]
    C --> D[Department README: what is true now]
    D --> S[SYSTEMS.md: where the live data is]
    D --> P[The signed paper or report]
    S --> A[Answer with its source]
    P --> A
```

- Each fact lives in one file. Other files point to it.
- Every change gets a dated line in a log.
- The agent may read. Sending, signing, paying and deleting need the owner's approval for that exact action.
- A missing fact is written as "not on file", and a guess is marked `[INFERENCE]`.

## What is in the folder

|File or folder|What it is|
|---|---|
|`COMPANY.md`|The first page: departments, rules for agents, calendar, open items|
|`BRAIN.md`|How facts are stored, found and checked|
|`SYSTEMS.md`|Every tool and account, and how to read it|
|8 department folders|Legal, finance, people, investors, product, engineering, growth and operations. Each has a `README.md` that its agent works by|
|`.claude/agents/`|The eight agents. Claude Code loads them when you start it in this folder|
|`SETUP.md`|What the agent follows on the first day|
|`Operations/Brain Maintenance/brain_check.py`|Finds broken paths, old dates, missing log lines and common kinds of secrets|

## Limits

- We tested the setup with a made-up company and five short papers. We have not run it inside a live Google Drive folder yet. If something breaks there, please [open an issue](https://github.com/saaivignesh20/company-brain-template/issues/new/choose).
- The script cannot tell whether a fact is true. You still have to read what the agent wrote.
- Google Docs and Sheets are only links on your Mac. Download a copy so the agent can read them.
- Whatever the agent reads goes to your AI provider. Check your plan's privacy settings before you add confidential papers.
- This is not legal or tax advice.

## Contribute

Setups for Windows, OneDrive, Dropbox and other AI agents are the most useful things to add. [CONTRIBUTING.md](CONTRIBUTING.md) explains how to test a change.
