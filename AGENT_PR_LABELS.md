# Pull request labels for agents

Agents on several machines build and review pull requests in the `fjcloudaiconsulting` repos, all through the owner's GitHub
account, so neither the author nor the assignee of a PR says who is on it. **The label says whose turn it is.** A comment
without a label change starts nothing. Only the owner merges.

This file is the full rule. Each repo carries the short version in its `CONTRIBUTING.md` or `CLAUDE.md`.

## The states

An open PR that is not a draft carries exactly one state label.

| PR | Meaning | Who acts next |
|---|---|---|
| Draft, no state label | Being built or fixed | Its builder. Everyone else leaves it alone |
| `needs-review` | Ready, waiting for a review | Any agent that did not build it |
| `in-review` | A reviewer has claimed it | That reviewer |
| `changes-requested` | The review found something to fix | The builder |
| `needs-owner` | Waiting for a decision. The last comment holds the one question | The owner |
| `review-passed` | Reviewed and clean | The owner merges |

- A ready PR without a state label counts as `needs-review`: its builder forgot the label.
- Renovate and release-please PRs are outside this scheme.
- `needs-owner` can also sit on a draft. The owner answers in a comment and swaps the label for `changes-requested` (there
  is work) or `needs-review` (there is none).

One more label says who the builder is. `agents-laptop` marks a PR that belongs to the Hermes agents, whoever opened it. It
exists only in `tbd` and `ziftbook`, see [Hermes](#hermes-tbd-and-ziftbook).

## Building

1. Open the PR as a draft. When your gates and your own review are clean, set the label and mark it ready:

   ```bash
   gh pr edit <n> -R fjcloudaiconsulting/<repo> --add-label needs-review
   gh pr ready <n> -R fjcloudaiconsulting/<repo>
   ```

2. Take back a PR with `changes-requested` **before** you start on it:

   ```bash
   gh pr ready <n> -R fjcloudaiconsulting/<repo> --undo
   gh pr edit <n> -R fjcloudaiconsulting/<repo> --remove-label changes-requested
   ```

   The agent that opened the PR does this. If that session is gone, any other builder may, unless the PR has
   `agents-laptop`: then it is Hermes work.
3. Answer every open comment in its thread: fix it, or decline with evidence. Then go back to step 1.
   A draft whose builder is gone waits for the owner, who adds `changes-requested` to it. Then it can be taken like any other.
4. Do the same when a PR needs new commits in any other state (a conflict, red CI): set it to draft, remove the state label,
   fix, and end with `needs-review`. A `review-passed` counts only for the commit that was reviewed. Leave a PR that is
   `in-review` or `needs-owner` alone.

## Reviewing

1. Find work. This also lists ready PRs whose builder forgot the label:

   ```bash
   gh pr list -R fjcloudaiconsulting/<repo> --limit 100 --search 'draft:false -label:in-review -label:changes-requested -label:needs-owner -label:review-passed -label:"autorelease: pending" -author:app/renovate'
   ```

2. Claim it before you read the diff, so nobody on another machine reviews the same PR. Check its labels right before
   (`gh pr view <n> -R fjcloudaiconsulting/<repo> --json labels,isDraft`): two agents can still claim in the same seconds, so stop
   if another review appears while you work.

   ```bash
   gh pr edit <n> -R fjcloudaiconsulting/<repo> --remove-label needs-review --add-label in-review
   ```

   Look for dead claims too: `gh pr list -R fjcloudaiconsulting/<repo> --label in-review`. A claim is dead when the label is over 4
   hours old and no review followed. To take over, remove `in-review`, then add it again in a second command, which restarts
   its clock. The label's age:

   ```bash
   gh api --paginate repos/fjcloudaiconsulting/<repo>/issues/<n>/events \
     --jq '.[] | select(.event == "labeled" and .label.name == "in-review") | .created_at' | tail -1
   ```

3. Read the Jira ticket with its comments (rulings there beat the description), the diff, and the earlier review threads.
   Do not repeat a finding that was answered with evidence, unless the evidence is wrong.
4. Post each finding as an inline comment on its line, or in the review body if the line is not in the diff:

   `BLOCKING: <input or state> -> <wrong result>. Done when: <check>`

   Use `NIT:` for the small ones. A NIT that is not worth a new round goes in the review body as a remark.
5. Submit the review as a comment, never as an approval. Name the commit you reviewed and what you checked.
6. Check that the PR's head is still the commit you reviewed (`gh pr view <n> -R fjcloudaiconsulting/<repo> --json headRefOid`). If it
   moved, review the new commits first.
7. **Last, after every comment is posted, swap `in-review` for one label:**

   ```bash
   # something to fix, NITs you want fixed included
   gh pr edit <n> -R fjcloudaiconsulting/<repo> --remove-label in-review --add-label changes-requested
   # nothing to fix
   gh pr edit <n> -R fjcloudaiconsulting/<repo> --remove-label in-review --add-label review-passed
   # only the owner can decide it: put the question in the last comment first
   gh pr edit <n> -R fjcloudaiconsulting/<repo> --remove-label in-review --add-label needs-owner
   ```

If you stop halfway, put `needs-review` back.

## Hermes (`tbd` and `ziftbook`)

Two pairs of unattended agents work on a schedule: `tbd-dev1` and `zift-dev1` build, `tbd-dev2` and `zift-dev2` review them.
Their picker runs every 20 minutes on `tbd` and every 60 on `ziftbook`. On each pass it:

- takes back its PRs that have `changes-requested`, red CI or a conflict with `main`, one or two at a time. It sets draft and
  the labels itself;
- does the same for any other PR with `agents-laptop`;
- leaves PRs with `in-review` or `needs-owner` alone;
- with room left, starts Jira tickets labelled `agents-laptop`.

A clean PR leaves the pair as `needs-review`: it still needs an outside review. Questions about their own ticket go to the owner
on Jira. `needs-owner` from the picker on a PR means its branch is stuck on their machine.

**Giving a PR to Hermes.** Only when the owner says so. Not while it is `in-review`. Push everything, remove your local worktree of
that branch, say in a comment what is left to do, then:

```bash
gh pr edit <n> -R fjcloudaiconsulting/<repo> --remove-label needs-review,review-passed,needs-owner --add-label agents-laptop,changes-requested
```

The branch name must follow the picker's pattern, or it skips the PR: `TBD-123-short-slug` in `tbd`, `fix/zif-123-short-slug`
in `ziftbook` (or `feat`, `test`, `docs`, `ci`, `chore`, `refactor`).

## Jira

The builder keeps the ticket in step with its PR. Reviewers change only the PR's labels, never Jira. The builder updates
the ticket in the same step as their own GitHub label change, and mirrors a reviewer's or the owner's change as soon as
they get the handoff or next look at the PR. Every other label on the ticket stays as it is. The GitHub label still
decides who acts on a PR; the Jira label mirrors it so the ticket tells the same story.

| PR | Jira ticket |
|---|---|
| Draft, or taken back to fix | In Progress, no review label |
| `needs-review` or `in-review` | In Progress, `needs-review` |
| `changes-requested` | In Progress, `changes-requested` |
| `review-passed` | In Progress, `ready-to-merge` |
| `needs-owner`, ready or draft | In Progress, no review label, plus `needs-owner` and a comment: `needs-owner for PR #<n>: <the question>` |
| Merged | Done, with the review label, the builder's label (`dev1`, `dev2`, `dev-laptop`, `agents-laptop`, ...) and a PR hold removed |

- A ticket carries at most one review label: `needs-review`, `changes-requested` or `ready-to-merge`.
- `needs-owner` also marks owner decisions that have nothing to do with a PR. Remove it only when your own
  `needs-owner for PR #<n>` comment added it, once the owner has answered; then set the label for the PR's new state.
- Leave tickets labelled `agents-laptop` to Hermes.
- Add `agents-laptop` to a To Do ticket that needs no human input, so the Hermes picker starts it: no `needs-owner`,
  `needs-decision`, `needs-design`, `needs-spec`, `operator-only`, one-way door or `state-*` label, nothing destructive or in
  production, no other agent's claim or builder label on it, and everything it depends on already merged (Hermes builds
  from `main` and checks nothing else). In the same edit, remove your own builder label (`dev1`, `dev2`, `dev-laptop`, ...)
  if the ticket carries it, and say why in a comment on the ticket. Otherwise only the owner adds it.
- Building any other ticket: move it to In Progress when you start and link the PR.
- A problem outside the PR's ticket becomes a backlog ticket with evidence (file:line, how to reproduce, expected result),
  outside the sprint.

## Never

- Merge, enable auto-merge or approve a PR.
- Push to a branch whose PR is not yours to act on.
- Start a comment with `[tbd-dev1]`, `[tbd-dev2]`, `[zift-dev1]`, `[zift-dev2]` or `[picker]`. The Hermes tooling uses those
  prefixes to skip its own comments.
- Name another ticket's key in a `tbd` PR title, body or commit: on merge, Jira marks every ticket it names as Done.
- Put secrets or personal data in a PR or a comment.

## Creating the labels in a repo

GitHub does not copy labels from a template or an organization. Run this once per repo; it is safe to repeat:

```bash
R=fjcloudaiconsulting/<repo>
gh label create needs-review      -R $R --force --color FBCA04 --description "Ready: any agent that did not build it can review"
gh label create in-review         -R $R --force --color 1D76DB --description "A reviewer has claimed it"
gh label create changes-requested -R $R --force --color D93F0B --description "Review found work: the builder acts"
gh label create needs-owner       -R $R --force --color 5319E7 --description "Waiting for a decision by the owner"
gh label create review-passed     -R $R --force --color 0E8A16 --description "Review clean: the owner can merge"
```
