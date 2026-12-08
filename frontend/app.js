// Application front-end : CRUD des taches via l'API (URLs relatives, proxy Nginx).
const API = "/api/tasks";

const listEl = document.getElementById("task-list");
const formEl = document.getElementById("task-form");
const statusEl = document.getElementById("api-status");

// Recupere et affiche toutes les taches
async function chargerTaches() {
    try {
        const res = await fetch(API);
        if (!res.ok) throw new Error("HTTP " + res.status);
        const tasks = await res.json();
        listEl.innerHTML = "";
        tasks.forEach(afficherTache);
        statusEl.textContent = "API connectee - " + tasks.length + " tache(s)";
    } catch (err) {
        statusEl.textContent = "API injoignable : " + err.message;
    }
}

// Affiche une tache dans la liste
function afficherTache(task) {
    const li = document.createElement("li");
    li.dataset.id = task.id;
    if (task.done) li.classList.add("done");

    // Case a cocher : bascule fait / pas fait
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = task.done;
    checkbox.addEventListener("change", () =>
        majTache(task.id, { done: checkbox.checked }));

    const title = document.createElement("span");
    title.className = "task-title";
    title.textContent = task.title;

    const desc = document.createElement("span");
    desc.className = "task-desc";
    desc.textContent = task.description || "";

    // Edition en ligne
    const btnEdit = document.createElement("button");
    btnEdit.textContent = "Modifier";
    btnEdit.className = "btn-edit";
    btnEdit.addEventListener("click", () => activerEdition(li, task));

    // Suppression
    const btnDelete = document.createElement("button");
    btnDelete.textContent = "Supprimer";
    btnDelete.className = "btn-delete";
    btnDelete.addEventListener("click", () => supprimerTache(task.id));

    li.append(checkbox, title, desc, btnEdit, btnDelete);
    listEl.appendChild(li);
}

// Remplace la ligne par des champs d'edition inline
function activerEdition(li, task) {
    li.innerHTML = "";
    const titleInput = document.createElement("input");
    titleInput.className = "edit-field";
    titleInput.value = task.title;
    const descInput = document.createElement("input");
    descInput.className = "edit-field";
    descInput.value = task.description || "";
    const btnSave = document.createElement("button");
    btnSave.textContent = "Enregistrer";
    btnSave.className = "btn-save";
    const btnCancel = document.createElement("button");
    btnCancel.textContent = "Annuler";
    btnCancel.className = "btn-cancel";

    btnSave.addEventListener("click", () =>
        majTache(task.id, { title: titleInput.value, description: descInput.value }));
    btnCancel.addEventListener("click", chargerTaches);

    li.append(titleInput, descInput, btnSave, btnCancel);
    titleInput.focus();
}

// Ajout d'une tache via le formulaire
formEl.addEventListener("submit", async (e) => {
    e.preventDefault();
    const title = document.getElementById("title").value.trim();
    const description = document.getElementById("description").value.trim();
    if (!title) return;
    await fetch(API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, description }),
    });
    formEl.reset();
    chargerTaches();
});

// Mise a jour (PUT)
async function majTache(id, data) {
    await fetch(API + "/" + id, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
    });
    chargerTaches();
}

// Suppression (DELETE)
async function supprimerTache(id) {
    await fetch(API + "/" + id, { method: "DELETE" });
    chargerTaches();
}

chargerTaches();
