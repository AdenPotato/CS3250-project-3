"""
business rules for the my work page: a user's unfinished assigned issues (US10).

Authors: Aden Lytle
"""

from ..repositories.my_work_repo import MyWorkRepository

DONE = "Done"
NOTHING_ASSIGNED = "Nothing assigned to you"


class MyWorkService:
    """lists the work assigned to one signed-in user."""

    def __init__(self, user_id: int):
        self.user_id = user_id

    def open_issues(self):
        """return every issue assigned to the user that is not done (US10.1, US10.2).

        only projects the user is still a member of are included, so the page never
        shows an issue from a project the user can no longer open.
        """
        return MyWorkRepository.list_assigned(self.user_id, exclude_status=DONE)
