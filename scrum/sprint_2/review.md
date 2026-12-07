Date/Time: 12/06/2026 remote (Microsoft Teams)

Participants: AL, JDG, IE, EDO, HY (all members)

# Sprint 2 Review

## 1. Sprint Overview
* **Project Name:** TaskBoard
* **Sprint Duration:** 11/30/2026 – 12/06/2026
* **Scrum Master:** Aden L.
* **Development Team:** Isabella E., Johnny G., Elijah D.O, Hilb Y, Aden L.

---

## 2. Sprint Goal
> Complete the remaining required stories US5 and US6, then the optional US10 and US11 - every acceptance criterion passing in Docker Compose - and release v2.

---

## 3. Completed Deliverables (Product Increment)
The following Product Backlog Items (PBIs) met the Definition of Done (DoD) and were demonstrated during the review, including the Sprint 1 work carried over:

| ID | Description | Story | Status |
| --- | --- | --- | --- |
| #1 | App skeleton, models, seed data, theme and test fixtures | Foundation | Done |
| US2 | Log in and out (from Sprint 1) | US2 | Done |
| US3 | Create a project (from Sprint 1) | US3 | Done |
| US1 | Register an account (from Sprint 1) | US1 | Done |
| US4 | Manage project members (from Sprint 1) | US4 | Done |
| US7 | Plan sprints (from Sprint 1) | US7 | Done |
| US5 | Create and edit issues in the backlog | US5 | Done |
| US6 | Board view with status changes | US6 | Done |
| US8 | Comment on issues (optional, planned for Sprint 3) | US8 | Done |
| US10 | My work page (optional) | US10 | Not done |
| US11 | Light and dark mode toggle (optional) | US11 | Not done |

Each story at "Done" is merged into `dev` and has pytest tests for every acceptance criterion. The test suite runs on GitHub Actions against PostgreSQL on every pull request, and a failing run blocks the merge.

### Summary of Working Increment
* Users can register, log in and out, and create a project with a unique key of 2-6 uppercase letters.
* Project owners can add and remove members by username; non-owners are denied.
* Members can create, edit and delete stories, bugs and tasks in the backlog, with keys like `WEB-3`, story points and an assignee from the project's members.
* Members can move issues across the To Do / In Progress / Done board, which shows only the active sprint's issues when a sprint is active.
* Project owners can plan a sprint from the backlog, start it (one active sprint per project) and complete it, which returns unfinished issues to the backlog.
* Optional: members can comment on issues.

---

## 4. Incomplete or Carried-Over Items
Points completed: 30 of 36 - every required story (US1-US7, 28 points) and the optional US8. Not done: US9 (search, 3), US10 (my work page, 2) and US11 (light and dark mode toggle, 1). All three are optional bonus stories, so no required work is left; they stay in the backlog.

---

## 5. Stakeholder Feedback & Demo Notes
* **What went well / Positive feedback:**
  the project is close to finished and good for release; all required stories are done.
* **Requested changes or concerns:**
  none

---

## 6. Backlog Updates & Next Steps
* **Priority Adjustments:**
  none - every required story is done.
* **Key Focus:**
  release v2; the optional US9, US10 and US11 can be added if there is time.
