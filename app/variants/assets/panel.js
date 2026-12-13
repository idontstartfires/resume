const form = document.querySelector("[data-variants]");

if (form) {
  const root = document.documentElement;

  form.addEventListener("change", (event) => {
    const input = event.target;
    const query = new URLSearchParams(new FormData(form));
    if (input.name === "round") {
      for (const name of [...query.keys()]) {
        if (name !== "round" && name !== "preview") query.delete(name);
      }
    }
    if (input.name === "round" || input.name === "preview" || input.hasAttribute("data-reload") || query.has("preview")) {
      location.search = query;
      return;
    }
    root.setAttribute(`data-${input.name}`, input.value);
    history.replaceState(null, "", `?${query}`);
  });

  new ResizeObserver(() => {
    root.style.setProperty("--variants-height", `${form.offsetHeight}px`);
  }).observe(form);
}
