Using the Playwright MCP tools, do the following step by step
in a headed browser so we can watch everything happen live:

1. Open kanban.html and take a screenshot: screenshots/01-initial.png

2. Add a task called "Build login page" to the To Do column,
   take a screenshot: screenshots/02-task-added.png

3. Add two more tasks to To Do: "Write unit tests" and "Deploy to staging"

4. Take a screenshot showing all 3 tasks: screenshots/03-three-tasks.png

5. Drag "Build login page" from To Do to In Progress,
   take a screenshot: screenshots/04-drag-inprogress.png

6. Drag "Deploy to staging" from To Do to Done,
   take a screenshot: screenshots/05-drag-done.png

7. Confirm the column counts:
   - To Do: 1 task
   - In Progress: 1 task  
   - Done: 1 task

8. Refresh the page and confirm all tasks are still there
   (localStorage persistence), take a screenshot: screenshots/06-after-refresh.png

9. Delete the task in Done, take a screenshot: screenshots/07-after-delete.png

10. Report a full summary of what passed and what failed
