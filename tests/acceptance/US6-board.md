# US6 acceptance test cases - board view with status changes

Sprint 0 acceptance test cases for [issue #7](https://github.com/AdenPotato/CS3250-project-3/issues/7). They define the observable behaviour the automated tests will assert once the board is implemented. Each case runs against the Docker Compose deployment at http://localhost:5000.

Status: written, not yet run - the board is not implemented.

## Shared setup

- signed in as a project member; US6 does not require the owner role
- the project under test is visible on the dashboard
- test data is created by the seed or by the test fixture, not through another story's pages
- each issue used in a case has a key, title, assignee and story points

Note for case 2: if US7 is not available yet, the fixture sets the sprint's status to Active directly. The case must not depend on the Start Sprint route.

## Case US6.1 - issues appear in their status column with card details

**Setup**
- project `WEB` has three issues:
  - `WEB-1` "Fix login redirect", status To Do, assigned to the project member, 3 story points
  - `WEB-2` "Add board columns", status In Progress, assigned to the project member, 5 story points
  - `WEB-3` "Write release notes", status Done, assigned to the owner, 1 story point

**Action**
- open the Board page for project `WEB`

**Expected**
- `WEB-1` appears in the To Do column and nowhere else
- `WEB-2` appears in the In Progress column and nowhere else
- `WEB-3` appears in the Done column and nowhere else
- each card shows its key, title, assignee and story points exactly as set in the setup

## Case US6.2 - an active sprint filters the board and sets the heading

**Setup**
- project `WEB` has an active sprint named `Sprint 1`
- `Sprint 1` contains `WEB-4` in To Do and `WEB-5` in In Progress
- the same project also has `WEB-6` in the backlog and `WEB-7` in a planned sprint named `Sprint 2`

**Action**
- open the Board page for project `WEB`

**Expected**
- the board heading is `Sprint 1`, the active sprint's name
- only `WEB-4` and `WEB-5` appear, in their correct To Do and In Progress columns
- `WEB-6` and `WEB-7` do not appear anywhere on the board

## Case US6.3 - a status change moves the card and survives a refresh

**Setup**
- the Board shows `WEB-8` "Update board styles" in the To Do column
- `WEB-8` has an assignee and 2 story points

**Action**
- change `WEB-8`'s status to In Progress and submit the form
- refresh the Board page in the browser

**Expected**
- after the submit, `WEB-8` appears in the In Progress column and is gone from To Do
- after the refresh, `WEB-8` is still in the In Progress column
- the card still shows the same key, title, assignee and story points, and there is no duplicate card

## Case US6.4 - an empty board shows the empty message

**Setup**
- project `EMPTY` has no issues

**Action**
- open the Board page for project `EMPTY`

**Expected**
- the page shows the exact text `No issues to show`
- no issue cards are shown
- the page loads normally, not as an error page

## Traceability

| Criterion | Case | Planned pytest test |
| --- | --- | --- |
| US6.1 | Case US6.1 | `test_us6_1_board_groups_issues_by_status_with_card_details` |
| US6.2 | Case US6.2 | `test_us6_2_active_sprint_filters_board_and_sets_heading` |
| US6.3 | Case US6.3 | `test_us6_3_status_change_moves_card_and_persists` |
| US6.4 | Case US6.4 | `test_us6_4_empty_board_shows_message` |
