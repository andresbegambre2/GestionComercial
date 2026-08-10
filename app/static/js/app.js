document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    const input = document.getElementById(button.dataset.passwordToggle);
    if (!input) return;
    button.addEventListener("click", () => {
      const visible = input.type === "text";
      input.type = visible ? "password" : "text";
      button.setAttribute("aria-pressed", String(!visible));
      button.setAttribute("aria-label", visible ? "Mostrar contraseña" : "Ocultar contraseña");
      button.querySelector("i")?.classList.toggle("bi-eye", visible);
      button.querySelector("i")?.classList.toggle("bi-eye-slash", !visible);
    });
  });

  document.querySelectorAll("form[data-submit-feedback]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (event.defaultPrevented) return;
      if (!form.checkValidity()) return;
      form.querySelectorAll('button[type="submit"], input[type="submit"]').forEach((button) => {
        if (button.dataset.noLoading !== undefined) return;
        button.disabled = true;
        if (button.tagName === "BUTTON") {
          button.dataset.originalLabel = button.innerHTML;
          button.innerHTML = '<span class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>Guardando…';
        } else button.value = "Guardando…";
      });
    });
  });
});
