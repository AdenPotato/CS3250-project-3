# TaskBoard - Final Progress Report

CS3250 Project 3 - Team: Aden Lytle (Scrum Master), Johnny De La Garza, Isabella Eaton, Elijah Damian-Ortiz, Hilb Yeromin

TaskBoard is a small Jira-style project management web app: users register and log in, create projects, add members, keep stories, bugs and tasks in a backlog, plan them into sprints and move them across a To Do / In Progress / Done board. It is a Flask app on PostgreSQL with presentation, business logic and data access layers, deployed with Docker Compose (`db` and `web` containers).

The team worked in Scrum: a planning Sprint 0, then two one-week sprints. The records behind this report are in [scrum/](scrum/), the backlog and sprint plan in the [README](README.md), and the work items on the [project board](https://github.com/users/AdenPotato/projects/7).

## Sprint summaries

### Sprint 1 - 11/23/26 to 11/29/26

- **Goal:** build the shared foundation (app skeleton, all models, seed data, login wiring, base layout and test fixtures) and complete US2, US3, US1, US4 and US7, then release v1.
- **Planned:** 18 story points against a capacity of 18.
- **What happened:** the repository, the README (mission statement, all eleven user stories with acceptance criteria, the product backlog) and the use case diagram source were set up, and issues were opened for the foundation and every story on 11/25. The daily scrums (11/23, 11/25, 11/27) record the project concept, early prototypes and work starting on US1; by 11/27 finals preparation was already delaying some issues.
- **Result:** 0 of 18 points completed. The foundation and all five stories were in progress but not merged, so they carried into Sprint 2 and v1 was not released. See [sprint_1/review.md](scrum/sprint_1/review.md) and [sprint_1/retrospective.md](scrum/sprint_1/retrospective.md).

### Sprint 2 - 11/30/26 to 12/06/26

- **Goal:** complete the remaining required stories US5 and US6, then the optional US10 and US11, and release v2.
- **Planned:** 13 story points, plus the 18 carried over from Sprint 1.
- **What happened:** the foundation was built first (12/01-12/03). The daily scrums record that the foundational work was done by 12/01, that issues were "in good states" on 12/03 despite finals, and that on 12/06 every required issue was finished and work moved to the optional stories. The stories were merged on 12/05 and 12/06. A GitHub Actions workflow now runs flake8 and the full test suite against PostgreSQL on every pull request, and a failing run blocks the merge.
- **Result:** at the review all required stories (US1-US7) and the optional US8 were done - 30 of 36 points. The optional US9, US10 and US11 were merged before the sprint closed, so Sprint 2 ended with all 36 points done and nothing carried over. The release of `dev` into `main`, tagged v2, is the final step after the sprint. See [sprint_2/review.md](scrum/sprint_2/review.md) and [sprint_2/retrospective.md](scrum/sprint_2/retrospective.md).

The optional Sprint 3 in the original plan was not needed: its stories (US8, US9) were finished in Sprint 2.

## Completed and incomplete user stories

All eleven user stories are complete - the seven required and all four optional - for 36 of 36 story points. Each one is merged into `dev` with a pytest test for every acceptance criterion.

| Story | Type | Points | Planned | Done | Owner | Pull request |
| --- | --- | --- | --- | --- | --- | --- |
| US1 Register an account | Required | 3 | Sprint 1 | Sprint 2 (12/06) | ellaevelynn | #34 |
| US2 Log in and out | Required | 2 | Sprint 1 | Sprint 2 (12/05) | AdenPotato | #22 |
| US3 Create a project | Required | 2 | Sprint 1 | Sprint 2 (12/05) | AdenPotato | #23 |
| US4 Manage project members | Required | 3 | Sprint 1 | Sprint 2 (12/06) | AdenPotato, bessarabian | #35 |
| US5 Create and edit issues in the backlog | Required | 5 | Sprint 2 | Sprint 2 (12/06) | AdenPotato | #36 |
| US6 Board view with status changes | Required | 5 | Sprint 2 | Sprint 2 (12/06) | jdelagar | #33 |
| US7 Plan sprints | Required | 8 | Sprint 1 | Sprint 2 (12/05) | jdelagar | #21 |
| US8 Comment on issues | Optional | 2 | Sprint 3 | Sprint 2 (12/06) | damian-ortiz-elijah | #40 |
| US9 Search issues | Optional | 3 | Sprint 3 | Sprint 2 (12/06) | AdenPotato | #50 |
| US10 My work page | Optional | 2 | Sprint 2 | Sprint 2 (12/06) | AdenPotato | #48 |
| US11 Light and dark mode toggle | Optional | 1 | Sprint 2 | Sprint 2 (12/06) | ellaevelynn | #49 |

**Incomplete stories:** none.

Supporting work completed alongside the stories: the foundation (#1, #13-#15), the class, sequence and use case diagrams, the white-box and black-box tests and the coverage report, the burndown chart, the project navigation fix and the frozen `requirements.txt`.

## Quality and testing

- 192 pytest tests pass against PostgreSQL; coverage is 94% of `src/app` (1210 statements, 176 branches), published in [htmlcov/](htmlcov/index.html).
- The white-box test (`test_white_box_us7_4_complete_returns_unfinished_issues`) and the black-box test (`test_black_box_us7_3_second_active_sprint_refused`) are on US7, not registration or login; both are described in the README Testing section.
- `flake8 src tests` is clean, and every Python file opens with a header comment giving its purpose and authors.

## Burndown chart

![Burndown chart](burndown.png)

The chart covers both sprints (data in [burndown.xlsx](burndown.xlsx)). A story counts as done on the day its pull request merged into `dev`; the ideal line burns the 36 points evenly over the 14 days. The actual line stays at 36 until 12/04, falls to 24 on 12/05 and reaches 0 on 12/06.

## Lessons learned

From the two retrospectives (held on Microsoft Teams with the whole team):

- **Timing was the hardest part of both sprints.** Everyone was preparing for finals, working or dealing with life, which made it hard to find time for the project.
- **Working together still went well.** Even with little time and with communication not as good as it could have been, the team completed the project and every story.

What the project records add:

- **Work was merged late.** No story was merged before 12/05, which is why the actual burndown stays flat for twelve days and then drops in two. Merging each story as soon as it passed its tests would have shown progress earlier, let Sprint 1 end with a v1 release, and spread out the reviewing.
- **Reviews were thin.** Of the 24 pull requests merged into `dev`, 3 were approved by a teammate other than the author. The `dev` branch rule asked for one approval from 11/25, but it let repository admins bypass it, and under time pressure most pull requests were merged that way. Holding every pull request to a teammate's review would have shared knowledge of each story across the team and caught problems earlier; the CI check, added late in Sprint 2, now at least blocks a failing merge.
- **Building the foundation first paid off.** Because every story depended only on the foundation, the stories could be built in parallel and finished in the same few days without blocking each other.
- **Shared pieces need an owner.** The navigation and the base form styles were nobody's story; the navigation linked only to the seeded project until the final check caught it. A shared layout task with an owner would have avoided that.
