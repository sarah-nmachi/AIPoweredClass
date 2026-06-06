const state = {
  tasks: [],
  filter: "all",
};

const refs = {
  form: document.getElementById("task-form"),
  titleInput: document.getElementById("title"),
  formMessage: document.getElementById("form-message"),
  listMessage: document.getElementById("list-message"),
  list: document.getElementById("task-list"),
  filterButtons: Array.from(document.querySelectorAll(".filter-btn")),
};

function setMessage(element, text, isError = false) {
  element.textContent = text;
  element.classList.toggle("error", isError);
}

function getVisibleTasks() {
  if (state.filter === "open") {
    return state.tasks.filter((task) => !task.done);
  }

  if (state.filter === "done") {
    return state.tasks.filter((task) => task.done);
  }

  return state.tasks;
}

function renderTasks() {
  const visibleTasks = getVisibleTasks();
  refs.list.innerHTML = "";

  if (!visibleTasks.length) {
    const empty = document.createElement("li");
    empty.className = "empty";
    empty.textContent = "No tasks found for this view.";
    refs.list.appendChild(empty);
    return;
  }

  for (const task of visibleTasks) {
    const item = document.createElement("li");
    item.className = `task-card${task.done ? " done" : ""}`;

    const checkWrap = document.createElement("label");
    checkWrap.className = "check-wrap";
    checkWrap.setAttribute("aria-label", `Mark task ${task.title} as done`);

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = Boolean(task.done);
    checkbox.addEventListener("change", () => {
      toggleDone(task.id, checkbox.checked);
    });

    checkWrap.appendChild(checkbox);

    const body = document.createElement("div");
    body.className = "task-body";

    const title = document.createElement("p");
    title.className = "task-title";
    title.textContent = task.title;

    const meta = document.createElement("p");
    meta.className = "task-meta";
    meta.textContent = task.done ? "Completed" : "Open";

    body.appendChild(title);
    body.appendChild(meta);

    item.appendChild(checkWrap);
    item.appendChild(body);

    refs.list.appendChild(item);
  }
}

function setActiveFilter(nextFilter) {
  state.filter = nextFilter;

  for (const button of refs.filterButtons) {
    const active = button.dataset.filter === nextFilter;
    button.classList.toggle("active", active);
    button.setAttribute("aria-selected", String(active));
  }

  renderTasks();
}

async function loadTasks() {
  setMessage(refs.listMessage, "Loading tasks...");

  try {
    const response = await fetch("/tasks");
    if (!response.ok) {
      throw new Error("Could not load tasks");
    }

    const data = await response.json();
    state.tasks = Array.isArray(data.tasks) ? data.tasks : [];
    setMessage(refs.listMessage, `${state.tasks.length} task(s) loaded.`);
    renderTasks();
  } catch (error) {
    setMessage(refs.listMessage, "Failed to load tasks.", true);
  }
}

async function createTask(title) {
  const response = await fetch("/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Could not create task");
  }

  state.tasks.push(data);
}

async function toggleDone(taskId, doneValue) {
  setMessage(refs.listMessage, "Saving task update...");

  try {
    const response = await fetch(`/tasks/${taskId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ done: doneValue }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not update task");
    }

    state.tasks = state.tasks.map((task) => (task.id === taskId ? data : task));
    setMessage(refs.listMessage, "Task updated.");
    renderTasks();
  } catch (error) {
    setMessage(refs.listMessage, "Failed to update task. Please try again.", true);
    await loadTasks();
  }
}

function wireEvents() {
  refs.form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const title = refs.titleInput.value.trim();
    if (!title) {
      setMessage(refs.formMessage, "Task title is required.", true);
      refs.titleInput.focus();
      return;
    }

    setMessage(refs.formMessage, "Creating task...");

    try {
      await createTask(title);
      refs.titleInput.value = "";
      setMessage(refs.formMessage, "Task added.");
      setMessage(refs.listMessage, `${state.tasks.length} task(s) loaded.`);
      renderTasks();
    } catch (error) {
      setMessage(refs.formMessage, error.message, true);
    }
  });

  for (const button of refs.filterButtons) {
    button.addEventListener("click", () => {
      setActiveFilter(button.dataset.filter || "all");
    });
  }
}

wireEvents();
loadTasks();
