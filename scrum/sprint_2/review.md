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
The "At review" column is the status shown at the 12/06 review, including the Sprint 1 work carried over. The "End of sprint" column is the status when Sprint 2 closed later on 12/06, after the optional US9, US10 and US11 were merged.

| ID | Description | At review | End of sprint |
| --- | --- | --- | --- |
| #1 | App skeleton, models, seed data, theme and test fixtures | Done | Done |
| US2 | Log in and out (from Sprint 1) | Done | Done |
| US3 | Create a project (from Sprint 1) | Done | Done |
| US1 | Register an account (from Sprint 1) | Done | Done |
| US4 | Manage project members (from Sprint 1) | Done | Done |
| US7 | Plan sprints (from Sprint 1) | Done | Done |
| US5 | Create and edit issues in the backlog | Done | Done |
| US6 | Board view with status changes | Done | Done |
| US8 | Comment on issues (optional, planned for Sprint 3) | Done | Done |
| US9 | Search issues (optional, planned for Sprint 3) | Not done | Done (#50) |
| US10 | My work page (optional) | Not done | Done (#48) |
| US11 | Light and dark mode toggle (optional) | Not done | Done (#49) |

Each story at "Done" is merged into `dev` and has pytest tests for every acceptance criterion. The test suite runs on GitHub Actions against PostgreSQL on every pull request, and a failing run blocks the merge.

### Summary of Working Increment
* Users can register, log in and out, and create a project with a unique key of 2-6 uppercase letters.
* Project owners can add and remove members by username; non-owners are denied.
* Members can create, edit and delete stories, bugs and tasks in the backlog, with keys like `WEB-3`, story points and an assignee from the project's members.
* Members can move issues across the To Do / In Progress / Done board, which shows only the active sprint's issues when a sprint is active.
* Project owners can plan a sprint from the backlog, start it (one active sprint per project) and complete it, which returns unfinished issues to the backlog.
* Optional: members can comment on issues and search a project's issues by type, priority, status and assignee; each user has a My Work page listing their open assigned issues across projects; every page has a light and dark mode toggle that remembers the choice.

---

## 4. Incomplete or Carried-Over Items
At the review: 30 of 36 points - every required story (US1-US7, 28 points) and the optional US8; the optional US9, US10 and US11 were still open. All three were finished and merged before the sprint closed, so at the end of Sprint 2 all 36 points are done and nothing is carried over.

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
  release v2; the optional US9, US10 and US11 were added after the review, before the sprint closed.
