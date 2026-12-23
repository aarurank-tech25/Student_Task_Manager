// Handles dashboard interactions: load, add, edit, toggle status, delete, filter, logout

let currentFilter = "All";
let currentTasks = [];

function showDashboardMessage(message, isError = true) {
    const box = document.getElementById("dashboardMessage");
    if (!box) return;
    box.textContent = message;
    box.className = `alert ${isError ? "alert-error" : "alert-success"}`;
    setTimeout(() => {
        box.classList.add("hidden");
    }, 3500);
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text || "";
    return div.innerHTML;
}

async function loadTasks() {
    const query = currentFilter === "All" ? "" : `?status=${encodeURIComponent(currentFilter)}`;
    try {
        const response = await fetch(`/api/tasks${query}`);
        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }
        const data = await response.json();
        if (!response.ok) {
            showDashboardMessage(data.error || "Failed to load tasks.");
            return;
        }

        currentTasks = data.tasks || [];
        updateCounts(data.counts || { total: 0, pending: 0, completed: 0 });
        renderTasks(currentTasks);
    } catch (err) {
        showDashboardMessage("Network error while loading tasks.");
    }
}

function updateCounts(counts) {
    document.getElementById("totalCount").textContent = counts.total;
    document.getElementById("pendingCount").textContent = counts.pending;
    document.getElementById("completedCount").textContent = counts.completed;
}

function renderTasks(tasks) {
    const container = document.getElementById("tasksList");
    if (!tasks.length) {
        container.innerHTML = `<div class="empty-state">No tasks found. Add a task above to get started!</div>`;
        return;
    }

    container.innerHTML = tasks
        .map((task) => {
            const isCompleted = task.status === "Completed";
            const nextStatus = isCompleted ? "Pending" : "Completed";
            const toggleLabel = isCompleted ? "Mark Pending" : "Mark Completed";
            const toggleClass = isCompleted ? "btn-warning" : "btn-success";
            const badgeClass = isCompleted ? "badge-completed" : "badge-pending";

            return `
                <article class="task-card ${isCompleted ? "completed" : ""}">
                    <div>
                        <div class="task-card-top">
                            <h3 class="task-title">${escapeHtml(task.title)}</h3>
                            <span class="badge ${badgeClass}">${escapeHtml(task.status)}</span>
                        </div>
                        ${task.description ? `<p class="task-desc">${escapeHtml(task.description)}</p>` : ""}
                        <p class="task-meta">Created: ${escapeHtml(task.created_at)}</p>
                    </div>
                    <div class="task-actions">
                        <button class="btn btn-sm ${toggleClass}" onclick="toggleTaskStatus(${task.id}, '${nextStatus}')">
                            ${toggleLabel}
                        </button>
                        <button class="btn btn-sm btn-outline" onclick="openEditModal(${task.id})">Edit</button>
                        <button class="btn btn-sm btn-danger" onclick="deleteTask(${task.id})">Delete</button>
                    </div>
                </article>
            `;
        })
        .join("");
}

// Add Task
document.getElementById("addTaskForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const titleInput = document.getElementById("taskTitle");
    const descInput = document.getElementById("taskDescription");
    const title = titleInput.value.trim();
    const description = descInput.value.trim();

    if (!title) {
        showDashboardMessage("Please enter a task title.");
        return;
    }

    try {
        const response = await fetch("/api/tasks", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description }),
        });
        const data = await response.json();
        if (!response.ok) {
            showDashboardMessage(data.error || "Could not add task.");
            return;
        }

        titleInput.value = "";
        descInput.value = "";
        showDashboardMessage("Task added successfully.", false);
        loadTasks();
    } catch (err) {
        showDashboardMessage("Network error while adding task.");
    }
});

// Toggle Status
async function toggleTaskStatus(taskId, newStatus) {
    try {
        const response = await fetch(`/api/tasks/${taskId}/status`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: newStatus }),
        });
        const data = await response.json();
        if (!response.ok) {
            showDashboardMessage(data.error || "Could not update status.");
            return;
        }
        loadTasks();
    } catch (err) {
        showDashboardMessage("Network error while updating status.");
    }
}

// Delete Task
async function deleteTask(taskId) {
    if (!confirm("Are you sure you want to delete this task?")) return;
    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: "DELETE",
        });
        const data = await response.json();
        if (!response.ok) {
            showDashboardMessage(data.error || "Could not delete task.");
            return;
        }
        showDashboardMessage("Task deleted.", false);
        loadTasks();
    } catch (err) {
        showDashboardMessage("Network error while deleting task.");
    }
}

// Edit Modal
function openEditModal(taskId) {
    const task = currentTasks.find((t) => t.id === taskId);
    if (!task) return;

    document.getElementById("editTaskId").value = task.id;
    document.getElementById("editTaskTitle").value = task.title;
    document.getElementById("editTaskDescription").value = task.description || "";
    document.getElementById("editTaskStatus").value = task.status;
    document.getElementById("editModal").classList.remove("hidden");
}

function closeEditModal() {
    document.getElementById("editModal").classList.add("hidden");
}

document.getElementById("closeEditModal").addEventListener("click", closeEditModal);
document.getElementById("cancelEditBtn").addEventListener("click", closeEditModal);
document.getElementById("editModalBackdrop").addEventListener("click", closeEditModal);

document.getElementById("editTaskForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const taskId = document.getElementById("editTaskId").value;
    const title = document.getElementById("editTaskTitle").value.trim();
    const description = document.getElementById("editTaskDescription").value.trim();
    const status = document.getElementById("editTaskStatus").value;

    if (!title) {
        alert("Task title cannot be empty.");
        return;
    }

    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description, status }),
        });
        const data = await response.json();
        if (!response.ok) {
            showDashboardMessage(data.error || "Could not update task.");
            return;
        }

        closeEditModal();
        showDashboardMessage("Task updated successfully.", false);
        loadTasks();
    } catch (err) {
        showDashboardMessage("Network error while updating task.");
    }
});

// Filter Buttons
document.querySelectorAll(".filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        currentFilter = btn.dataset.filter;
        loadTasks();
    });
});

// Logout
document.getElementById("logoutBtn").addEventListener("click", async () => {
    try {
        await fetch("/api/logout", { method: "POST" });
    } finally {
        window.location.href = "/login";
    }
});

// Initial load
loadTasks();
