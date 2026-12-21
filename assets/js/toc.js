// Site override: keep translated heading, and only observe headings linked by the desktop TOC.
window.addEventListener("DOMContentLoaded", () => {
    const toc = document.getElementById("TableOfContents");
    if (!toc || !("IntersectionObserver" in window)) return;
    const links = [...toc.querySelectorAll("a[href^='#']")];
    const targets = new Map();
    for (const link of links) {
        let id = link.getAttribute("href").slice(1);
        try { id = decodeURIComponent(id); } catch (_) {}
        const heading = document.getElementById(id);
        if (heading) targets.set(heading, link);
    }
    const observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
            if (!entry.isIntersecting) continue;
            for (const link of links) link.parentElement.classList.remove("active");
            targets.get(entry.target)?.parentElement.classList.add("active");
        }
    });
    for (const heading of targets.keys()) observer.observe(heading);
});
