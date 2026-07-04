let isEditMode = false;
const API_URL = 'http://localhost:8000/api/v1/todos';
document.addEventListener("DOMContentLoaded", () => {

    loadTodos();

    document
        .getElementById("todoForm")
        .addEventListener("submit", saveTodo);

});

async function loadTodos() {

    const response =
        await fetch(API_URL);

    const todos =
        await response.json();

    const table =
        document.getElementById("todoTableBody");

    table.innerHTML = "";

    if (todos.length === 0) {

        table.innerHTML = `
            <tr>
                <td colspan="4" class="text-center">
                    No todos found
                </td>
            </tr>
        `;

        return;
    }

    todos.forEach(todo => {

        table.innerHTML += `
            <tr>

                <td>${todo.id}</td>
                <td>${todo.title}</td>
                <td>${todo.description ?? ""}</td>

                <td>

                    <button
                        class="btn btn-warning btn-sm"
                        onclick="openEditModal(
                            ${todo.id},
                            '${escapeQuotes(todo.title)}',
                            '${escapeQuotes(todo.description || "")}'
                        )">

                        Edit
                    </button>

                    <button
                        class="btn btn-danger btn-sm"
                        onclick="deleteTodo(${todo.id})">

                        Delete
                    </button>

                </td>

            </tr>
        `;
    });
}

function openCreateModal() {

    isEditMode = false;

    document.getElementById("todoId").value = "";
    document.getElementById("todoTitle").value = "";
    document.getElementById("todoDescription").value = "";

    document.getElementById("modalTitle").innerText =
        "Add Todo";
}

function openEditModal(id, title, description) {

    isEditMode = true;

    document.getElementById("todoId").value = id;
    document.getElementById("todoTitle").value = title;
    document.getElementById("todoDescription").value = description;

    document.getElementById("modalTitle").innerText =
        "Edit Todo";

    const modal =
        new bootstrap.Modal(
            document.getElementById("todoModal")
        );

    modal.show();
}

async function saveTodo(event) {

    event.preventDefault();

    const id =
        document.getElementById("todoId").value;

    const title =
        document.getElementById("todoTitle").value;

    const description =
        document.getElementById("todoDescription").value;

    const payload = {
        title,
        description
    };

    if (isEditMode) {

        await fetch(`${API_URL}/${id}`, {

            method: "PUT",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(payload)
        });

    } else {

        await fetch(API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(payload)
        });
    }

    bootstrap.Modal
        .getInstance(document.getElementById("todoModal"))
        .hide();

    loadTodos();
}

async function deleteTodo(id) {

    const confirmed =
        confirm("Delete this todo?");

    if (!confirmed) {
        return;
    }

    await fetch(`${API_URL}/${id}`, {

        method: "DELETE"
    });

    loadTodos();
}

function escapeQuotes(text) {

    return text
        .replaceAll("'", "\\'")
        .replaceAll('"', '\\"');
}