(() => {
  const cards = Array.from(document.querySelectorAll("[data-github-repo]"));
  if (cards.length === 0) return;

  const isEnglish = document.documentElement.lang.toLowerCase().startsWith("en");
  const locale = isEnglish ? "en-US" : "pt-BR";
  const dateFormatter = new Intl.DateTimeFormat(locale, { dateStyle: "medium" });

  fetch("https://api.github.com/users/hewerthomn/repos?type=owner&sort=updated&per_page=100", {
    headers: { Accept: "application/vnd.github+json" },
  })
    .then((response) => {
      if (!response.ok) throw new Error("GitHub repository metadata is unavailable.");
      return response.json();
    })
    .then((repositories) => {
      if (!Array.isArray(repositories)) return;

      const publicRepositories = new Map(
        repositories
          .filter((repository) => !repository.private && !repository.fork && !repository.archived)
          .map((repository) => [repository.name.toLowerCase(), repository]),
      );

      cards.forEach((card) => {
        const repository = publicRepositories.get(card.dataset.githubRepo.toLowerCase());
        const metadata = card.querySelector("[data-github-meta]");
        if (!repository || !metadata) return;

        const values = [];
        if (Number.isFinite(repository.stargazers_count)) {
          const stars = new Intl.NumberFormat(locale).format(repository.stargazers_count);
          values.push(isEnglish ? `${stars} stars` : `${stars} estrelas`);
        }
        if (repository.language) values.push(repository.language);
        if (repository.pushed_at) {
          const updated = dateFormatter.format(new Date(repository.pushed_at));
          values.push(isEnglish ? `Updated ${updated}` : `Atualizado em ${updated}`);
        }

        metadata.textContent = values.join(" · ");
        metadata.hidden = values.length === 0;
      });
    })
    .catch(() => {
      // The static portfolio remains complete when GitHub is unavailable.
    });
})();
