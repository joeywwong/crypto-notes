window.MathJax = {
  tex: {
    inlineMath: [["\\(", "\\)"]],
    displayMath: [["\\[", "\\]"]],
    processEscapes: true,
    processEnvironments: true
  },
  options: {
    ignoreHtmlClass: ".*|",
    processHtmlClass: "arithmatex"
  }
};

// Zensical replaces the article during instant navigation. Queue typesetting
// after startup so a quick navigation cannot race the MathJax download.
document$.subscribe(() => {
  if (typeof window.MathJax.typesetPromise !== "function") return;
  window.MathJax.startup.promise = window.MathJax.startup.promise
    .then(() => {
      window.MathJax.typesetClear();
      window.MathJax.texReset();
      return window.MathJax.typesetPromise();
    })
    .catch((error) => console.error("Math typesetting failed:", error));
});
