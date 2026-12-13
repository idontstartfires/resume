const source = new EventSource(new URL("../events", document.currentScript.src));
let connected = false;

source.addEventListener("open", () => {
  if (connected) location.reload();
  connected = true;
});

source.addEventListener("reload", () => location.reload());
