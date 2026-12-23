# Contributing

Thank you for helping. Small pull requests are easiest to review: one change, one reason.

## Never share real company data

Use a made-up company in issues, tests and screenshots. That covers names of people and investors, contracts, amounts, account numbers and signing links. If you posted something by mistake, delete it and change any password or key that was in it.

## Good things to work on

- Setup steps for Windows or Linux
- Setup steps for OneDrive, Dropbox or a plain folder
- Support for AI agents other than Claude Code
- Checks for kinds of secrets that `brain_check.py` misses
- Places where `SETUP.md` made your agent guess

For anything bigger, such as a new department or a new root file, open an issue first.

## Make a change

1. Fork the repo and create a branch.
2. Edit the template in `Company Brain/`. Leave `{{COMPANY}}`, `{{OWNER}}` and `{{DATE}}` as they are. The agent fills them in during setup.
3. Run the tests:

   ```sh
   python3 tests/test_template.py
   ```

4. If you changed `SETUP.md`, `COMPANY.md`, `BRAIN.md` or an agent, try it for real. Copy `Company Brain/` somewhere else, add two or three made-up papers, start your agent there and type `Set up this brain`. Tell us in the pull request what the agent did.
5. Open the pull request.

## House rules for the template

- Each fact or rule has one home. Link to it from other files.
- Write short sentences in plain English. A founder without a technical background should understand them.
- `brain_check.py` only reads files. It runs on Python 3.9 with the standard library.
- A new check needs a test that plants the mistake and sees it caught.
- New rules must not let an agent send, sign, pay or delete without the owner's approval.

Be kind to each other. Maintainers may close or remove anything hostile.

Your contribution is released under the [MIT license](LICENSE).
