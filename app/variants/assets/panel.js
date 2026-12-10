const form = document.querySelector("[data-variants]");

if (form) {
  const root = document.documentElement;

  form.addEventListener("change", (event) => {
    const input = event.target;
    if (input.name === "round") {
      location.search = new URLSearchParams({ round: input.value });
      return;
    }
    root.setAttribute(`data-${input.name}`, input.value);
    const query = new URLSearchParams(new FormData(form));
    history.replaceState(null, "", `?${query}`);
  });

  new ResizeObserver(() => {
    root.style.setProperty("--variants-height", `${form.offsetHeight}px`);
  }).observe(form);
}
