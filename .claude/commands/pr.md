Create a pull request.

User intent: $ARGUMENTS

## Workflow
Solo project: there is no `development` branch in the flow. A branch is worked and tested
on its own, then merged straight into `main`.
- Head branch: current checked-out branch
- Base branch: `main` (unless the user explicitly names another base)

## Target Rules
- Never open a PR from `main` or `master`; if currently on one of these, ask for one concise clarification before proceeding.

## PR Execution Rules
1. Run `git status --short --branch` and confirm there are no merge conflicts.
2. Run `git fetch origin` so the comparison with `origin/main` is current.
3. Verify head branch is pushed to origin; if not, push with upstream first.
4. Compare head against `origin/main` (`git log origin/main..HEAD`, `git diff --stat origin/main...HEAD`) and summarize changes (commits/files) for PR context.
5. Propose up to 3 PR titles if intent is ambiguous; otherwise use the best clear title.
6. Build a concise PR body with:
   - Summary
   - What changed
   - Validation performed (list only validation type + status: Passed/Failed — no logs or stack traces)
   - Risks/notes
   - Out-of-scope changes explained if any
7. Create the PR against `main`:
   - Default: ready PR
   - If user intent includes `draft`: create as draft

## Safety Rules
- If there are uncommitted changes that would affect PR accuracy, ask one concise clarification question.
- If `main` does not exist on remote, ask before proceeding.
- Never merge the PR unless the user asks.

## Output
- Base and head branches
- Final title
- PR URL
- Whether draft or ready
- Any follow-up actions
