# Academic authoring

## Build and preview

Run the commands below from the repository root with Python 3.11 or later. If you need a virtual environment, create one with `python -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m zensical build --clean --strict
python -m zensical serve
```

Open `http://localhost:8000/crypto-notes/` for the live preview. Use `python -m zensical` so Python can import the repository's Markdown extension. The requirements install Zensical and a wheel containing Pandoc and citeproc. Production uses the same clean build and publishes `site/` to GitHub Pages. MathJax still loads from jsDelivr in the browser. Zensical uses the canonical `site_url` to populate the sitemap for instant navigation. [Zensical navigation](https://zensical.org/docs/setup/navigation/#instant-navigation)

The fixture at `tests/fixtures/academic.md` is outside the website source directory. To preview it alongside the existing pages, build a temporary copy of the site under `tmp/`.

```sh
python -c "from pathlib import Path; from shutil import copy, copytree; p = Path('tmp/academic-preview'); copytree('docs', p/'docs', dirs_exist_ok=True); copy('zensical.toml', p); copy('tests/fixtures/academic.md', p/'docs/academic-fixture.md')"
python -m zensical serve -f tmp/academic-preview/zensical.toml
```

Open `http://localhost:8000/crypto-notes/academic-fixture/`. Follow **Home**, then use browser history to return and check that the numbering resets on each page. After editing the bibliography, citation style, label file, or Markdown extension, stop the preview, run a clean build, and restart it. Zensical watches site sources for live preview, and these files are outside `docs/`.

## Equations

Use a blank line before and after a display. Start a top-level AMS environment directly in Markdown. Put `aligned` inside a display or an `equation` when a multiline expression should have one number.

```markdown
By eqref{eq:sum}, the sum is 3. The number alone is ef{eq:sum}.

\begin{equation}
\label{eq:sum}
\begin{aligned}
  1+2 &= 3 \\
  3+4 &= 7
\end{aligned}
\end{equation}

\begin{align}
  2+2 &= 4 \label{eq:four} \\
  2+3 &= 5 \notag
\end{align}

\begin{gather}
  2^2=4 \\
  3^2=9
\end{gather}

\begin{equation*}
1+1=2
\end{equation*}

$$
4+4=8
$$
```

Numbering starts at 1 on each page. `$$…$$`, `\[…\]`, and `equation` get one number per display. `align` and `gather` number each row by default. Use `\notag` or `\nonumber` to skip a display or row, or use `equation*`, `align*`, or `gather*` for an unnumbered environment. Put a unique `\label{eq:name}` on any numbered equation or row that needs a link. `\eqref` includes parentheses and `\ref` returns the bare number. Both work directly in prose and inside math delimiters, including references that precede their targets. MathJax resolves same-page labels in the browser. Use an ordinary Markdown page link with the rendered fragment, such as `other-page.md#mjx-eqn:eq:name`, to link from another page with custom link text. [MathJax TeX options](https://docs.mathjax.org/en/v3.2/options/input/tex.html)

## Citations and bibliography

Add each verified work to the root `references.bib`. Use one stable key per publication version and reuse it across pages. Preserve the original author list, venue, year, DOI, and relevant URL when those fields are available. A conference publication and its journal version can have separate keys and publication identifiers.

```bibtex
@inproceedings{cheon2017,
  author    = {Cheon, Jung Hee and Kim, Andrey and Kim, Miran and Song, Yongsoo},
  title     = {Homomorphic Encryption for Arithmetic of Approximate Numbers},
  booktitle = {Advances in Cryptology -- {ASIACRYPT} 2017},
  year      = {2017},
  pages     = {409--437},
  doi       = {10.1007/978-3-319-70694-8_15},
  eprint    = {2016/421},
  url       = {https://eprint.iacr.org/2016/421}
}
```

The database contains examples of `@article`, `@inproceedings`, `@book`, `@misc`, and `@techreport`. Put an IACR preprint link in `url` even if `eprint` is present, since citeproc renders the URL field. Use the separate `doi` field for the published version. The style prints both as links when supplied. Braces around an organization name preserve it as a single author, and braces around acronyms preserve their capitalization. [Springer publication](https://link.springer.com/chapter/10.1007/978-3-319-70694-8_15) · [IACR ePrint](https://eprint.iacr.org/2016/421)

Give each cited work a unique display label in `academic-labels.yml`. For the example above, add `cheon2017: Che+17` under `academic-labels`. The BibTeX key stays the same in Markdown. Reuse labels from the lab report where applicable and assign new works a label in the same pattern. Preserve existing suffixes such as `LPR13a` and `LPR13b` across pages.

```markdown
A single citation [@regev2005].

When the prose already names the author, write Cheon et al. [@cheon2017].

Several sources [@lyubashevsky2010; @regev2005].

An optional locator [@regev2005, pp. 84–85].
```

The citations display as `[Reg05]`, `[Che+17]`, `[LPR10; Reg05]`, and `[Reg05, pp. 84–85]`. Bare `@key` also renders a bracketed label. Each label links to its page's bibliography entry. The References list uses the lab report's year–name–title order, with undated entries last. If the last level-one or level-two heading is already `References`, the list is appended there. [Pandoc citation syntax](https://pandoc.org/MANUAL.html#citation-syntax)

Use plain-text citation clusters and keys that start and end with a letter, digit, or underscore. Internal `.`, `:`, `/`, `+`, `~`, and `-` are also allowed. Escape a literal `@` in prose as `\@`. Put citation examples in code spans or fences. Missing keys, missing or duplicate display labels, and invalid recognized citation syntax fail the build. Equation reference errors are detected when checking the browser render.

## Definitions, theorems, and proofs

Start a block with `///` and the environment name. An optional plain-text title follows `|`. Put options on four-space-indented lines before the first blank line. Write the body in Markdown and close with `///` on its own line.

```markdown
See [[def:even]], [[lem:zero]], and [[thm:sum]].

/// definition | Even integer
    label: def:even

An integer $n$ is even if $n=2k$ for an integer $k$.
///

/// lemma
    label: lem:zero

Zero is even.
///

/// theorem | Closure under addition
    label: thm:sum

The sum of two even integers is even.
///

/// proof

If $x=2a$ and $y=2b$, then $x+y=2(a+b)$.
///
```

The supported names are `definition`, `theorem`, `lemma`, `corollary`, `proposition`, `remark`, `example`, and `proof`. Each numbered kind has its own counter starting at 1 per page. `numbered: false` skips the counter. Proofs are unnumbered and end with ∎. Labels are optional and should be unique on the page. Use `[[label]]` for an automatic same-page link or `[custom text](other-page.md#label)` for a cross-page link. Missing and duplicate academic labels used by these blocks fail the build.

## Figures and tables

Use the same block syntax with the caption after `|`. A figure accepts Markdown content such as an image with alt text. A table block contains one Markdown table. Captions appear below figures and above tables.

```markdown
See [[fig:flow]] and [[tab:examples]].

/// figure | Addition flow.
    label: fig:flow

![An input passes through an addition operation.](images/addition-flow.png)
///

/// table | Examples of adding two.
    label: tab:examples

| Input | Output |
| ---: | ---: |
| 2 | 4 |
| 8 | 10 |
///

/// figure | An unnumbered diagram.
    numbered: false

**Input** → **Output**
///
```

Figures and tables use separate counters that restart at 1 on each page. `numbered: false` applies to either kind and displays the caption without a prefix. A labeled unnumbered block can still be linked using `[[label]]`, which displays the kind alone. Use a normal Markdown link if you need specific link text.
