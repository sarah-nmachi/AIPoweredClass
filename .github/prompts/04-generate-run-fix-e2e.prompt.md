Using the Playwright MCP tools, do the following:

1. Write a Playwright E2E test file called kanban.spec.js that tests:

   Test 1 - Add tasks:
   - Open kanban.html
   - Add "Build login page" to To Do
   - Assert the task appears in data-testid="column-todo"
   - Screenshot: screenshots/test1-add-task.png

   Test 2 - Drag and drop:
   - Add a task to To Do
   - Drag it to In Progress
   - Assert it now appears in data-testid="column-inprogress"
   - Assert To Do column is empty
   - Screenshot: screenshots/test2-drag-drop.png

   Test 3 - LocalStorage persistence:
   - Add 2 tasks to different columns
   - Refresh the page
   - Assert both tasks are still in their correct columns
   - Screenshot: screenshots/test3-persistence.png

   Test 4 - Delete task:
   - Add a task
   - Delete it
   - Assert it no longer exists in the DOM
   - Screenshot: screenshots/test4-delete.png

2. Run the tests

3. If any test fails:
   - Show me the screenshot of the failure
   - Identify the bug in kanban.html
   - Fix it
   - Re-run until all tests are green

4. Take a final screenshot of the green test results: screenshots/final-green.png
