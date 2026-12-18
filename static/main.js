// main.js : the only JavaScript in the project.
// Any form with the class "confirm-delete" asks "Are you sure?" before sending (FR-7).
document.querySelectorAll("form.confirm-delete").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!confirm("Are you sure you want to delete this task? It cannot be recovered.")) {
      event.preventDefault();   // user pressed Cancel: stop the deletion
    }
  });
});
