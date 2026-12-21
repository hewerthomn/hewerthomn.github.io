(() => {
  const initialNodes = Array.from(document.querySelectorAll("pre.mermaid"));
  if (initialNodes.length === 0) return;

  let mermaid;
  let renderQueue = Promise.resolve();
  let nodes = initialNodes;
  const sources = initialNodes.map((node) => node.textContent || "");

  const renderDiagrams = () => {
    if (!mermaid) return;

    renderQueue = renderQueue.catch(() => {}).then(async () => {
      nodes = nodes.map((node, index) => {
        const replacement = document.createElement("pre");
        replacement.className = "mermaid";
        replacement.textContent = sources[index];
        node.replaceWith(replacement);
        return replacement;
      });

      mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        theme: document.body.classList.contains("dark-theme") ? "dark" : "default",
      });

      try {
        await mermaid.run({ nodes });
      } catch (error) {
        console.error("Unable to render a Mermaid diagram.", error);
        nodes.forEach((node) => node.classList.add("mermaid-error"));
      }
    });
  };

  window.addEventListener("site-theme-change", renderDiagrams);

  import("https://cdn.jsdelivr.net/npm/mermaid@13.0.0/dist/mermaid.esm.min.mjs")
    .then((module) => {
      mermaid = module.default;
      renderDiagrams();
    })
    .catch((error) => {
      console.error("Unable to load Mermaid from jsDelivr.", error);
    });
})();
