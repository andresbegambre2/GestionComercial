document.addEventListener("DOMContentLoaded", () => {
  const allowedTypes = ["application/pdf", "image/jpeg", "image/png"];

  document.querySelectorAll("[data-document-input]").forEach((input) => {
    const feedback = document.querySelector(input.dataset.documentInput);
    const maxBytes = Number(input.dataset.documentMaxBytes) || 5 * 1024 * 1024;
    const maxMegabytes = (maxBytes / (1024 * 1024)).toFixed(1).replace(".0", "");
    input.addEventListener("change", () => {
      const file = input.files?.[0];
      let error = "";
      if (file && !allowedTypes.includes(file.type)) error = "Selecciona un archivo PDF, JPG o PNG.";
      else if (file && file.size > maxBytes) error = `El archivo supera el límite de ${maxMegabytes} MB.`;
      input.setCustomValidity(error);
      input.classList.toggle("is-invalid", Boolean(error));
      if (!feedback) return;
      feedback.classList.toggle("text-danger", Boolean(error));
      feedback.textContent = error || (file ? `Archivo seleccionado: ${file.name}` : "Documento no adjuntado");
    });
  });
});
