// Mobile menu: the ☰ button opens it, tapping elsewhere closes it.
document.addEventListener("click", (event) => {
  if (event.target.closest("[data-menu]")) document.body.classList.toggle("menu-open");
  else if (!event.target.closest(".sidebar")) document.body.classList.remove("menu-open");
});

// Ask before submitting forms that have data-confirm.
document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!confirm(form.dataset.confirm)) event.preventDefault();
  });
});

// Drag a task card to another column (the "Move" button works on phones).
let dragged = null;
document.querySelectorAll(".task").forEach((card) => {
  card.addEventListener("dragstart", (event) => {
    dragged = card;
    event.dataTransfer.setData("text/plain", card.dataset.url);
  });
  card.addEventListener("dragend", () => { dragged = null; });
});
document.querySelectorAll(".column").forEach((column) => {
  column.addEventListener("dragover", (event) => {
    if (!dragged) return;
    event.preventDefault();
    column.classList.add("over");
  });
  column.addEventListener("dragleave", () => column.classList.remove("over"));
  column.addEventListener("drop", async (event) => {
    event.preventDefault();
    column.classList.remove("over");
    if (!dragged || dragged.closest(".column") === column) return;
    const token = document.querySelector("[name=csrfmiddlewaretoken]").value;
    try {
      const response = await fetch(dragged.dataset.url, {
        method: "POST",
        headers: { "X-CSRFToken": token, "X-Requested-With": "fetch" },
        body: new URLSearchParams({ status: column.dataset.status }),
      });
      if (!response.ok) throw new Error(response.status);
      location.reload();
    } catch (error) {
      alert("Could not move the task. Please refresh the page and try again.");
    }
  });
});
