window.MathJax = {
  startup: {
    pageReady() {
      let currentArticle;
      let pending = Promise.resolve();

      // The stream replays the initial page and emits after each article swap.
      // Serialize typesetting because MathJax shares its TeX labels and counters.
      document$.subscribe(() => {
        const article = document.querySelector(".md-content__inner");
        if (article === currentArticle) return;
        currentArticle = article;

        pending = pending.then(async () => {
          if (!article?.isConnected || article !== currentArticle) return;

          MathJax.typesetClear();
          MathJax.texReset();
          // The adaptive CommonHTML sheet must be rebuilt for the incoming article.
          MathJax.startup.document.outputJax.clearCache();
          await MathJax.typesetPromise([article]);

          // Equation anchors become available only after MathJax renders them.
          const hash = location.hash.slice(1);
          if (article === currentArticle && hash.startsWith("mjx-eqn")) {
            let id;
            try {
              id = decodeURIComponent(hash);
            } catch {
              return;
            }
            document.getElementById(id)?.scrollIntoView();
          }
        }).catch((error) => console.error("Math typesetting failed:", error));
      });

      return pending;
    }
  },
  tex: {
    inlineMath: [["\\(", "\\)"]],
    displayMath: [["\\[", "\\]"]],
    processEscapes: true,
    processEnvironments: true,
    processRefs: true,
    tags: "all"
  },
  options: {
    ignoreHtmlClass: ".*|",
    processHtmlClass: "arithmatex"
  }
};
