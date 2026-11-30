import re
import unittest
from pathlib import Path

from markdown import Markdown


class AcademicPublishingTests(unittest.TestCase):
    def setUp(self):
        self.markdown = Markdown(
            extensions=["academic", "attr_list", "tables", "toc", "pymdownx.arithmatex", "pymdownx.superfences"],
            extension_configs={"pymdownx.arithmatex": {"generic": True}},
        )

    def render(self, source):
        return self.markdown.reset().convert(source)

    def test_demo_blocks_and_equation_source(self):
        fixture = Path(__file__).with_name("fixtures") / "academic.md"
        html = self.render(fixture.read_text(encoding="utf-8"))
        for command in (r"\begin{equation}", r"\begin{equation*}", r"\begin{aligned}",
                        r"\begin{align}", r"\begin{gather}", r"\label{eq:sum}",
                        r"\eqref{eq:sum}", r"\ref{eq:gather}", r"\notag"):
            self.assertIn(command, html)
        self.assertIn(r'<span class="arithmatex">\eqref{eq:sum}</span>', html)
        for kind in ("Definition", "Theorem", "Lemma", "Corollary", "Proposition", "Remark", "Example"):
            self.assertRegex(html, rf'>{kind} 1[ .(<]')
        self.assertIn("Theorem 2.", html)
        self.assertIn('aria-label="End of proof"', html)
        self.assertIn('href="#thm:sum">Theorem 1</a>', html)
        self.assertIn('href="#proof:sum">Proof</a>', html)
        for tag, name, label, caption in (
            ("figcaption", "Figure", "fig:double", "An unnumbered diagram."),
            ("caption", "Table", "tab:more", "An unnumbered table."),
        ):
            with self.subTest(tag=tag):
                self.assertRegex(html, rf"<{tag}>(?:<span>)?<strong>{name} 1:</strong>")
                self.assertRegex(html, rf"<{tag}>(?:<span>)?{re.escape(caption)}(?:</span>)?</{tag}>")
                self.assertIn(f'href="#{label}">{name} 2</a>', html)
        self.assertNotIn("data-academic-", html)

    def test_citations_and_bibliography(self):
        html = self.render("""\
[@regev2005]. @cheon2017. [@lyubashevsky2010; @regev2005].
[@lyubashevsky2013toolkit; @lyubashevsky2013rings].
[@bonehshoup2023; @fan2012; @nist2024mlkem].
""")
        text = re.sub(r"<[^>]+>", "", html)
        for citation in ("[Reg05]", "[Che+17]", "[LPR10; Reg05]", "[LPR13a; LPR13b]"):
            self.assertIn(citation, text)
        self.assertIn('<h2 id="references">References</h2>', html)
        self.assertIn("Jung Hee Cheon et al.", text)
        self.assertIn("203", text)
        self.assertIn('href="https://doi.org/10.1007/978-3-319-70694-8_15"', html)
        self.assertIn('href="https://eprint.iacr.org/2016/421"', html)
        ids = re.findall(r'id="(ref-[^"]+)"', html)
        links = re.findall(r'href="#(ref-[^"]+)"', html)
        self.assertEqual(ids, [
            "ref-regev2005", "ref-lyubashevsky2010", "ref-fan2012",
            "ref-lyubashevsky2013toolkit", "ref-lyubashevsky2013rings", "ref-cheon2017",
            "ref-bonehshoup2023", "ref-nist2024mlkem",
        ])
        self.assertEqual(set(links), set(ids))
        single = self.render("[@lyubashevsky2013rings]")
        self.assertEqual(re.findall(r'id="(ref-[^"]+)"', single), ["ref-lyubashevsky2013rings"])
        self.assertIn('role="doc-biblioref">LPR13b</a>', single)
        self.assertNotIn("References", self.render("No citations."))

    def test_hardness_assumptions_uses_lab_citation_labels(self):
        source = Path(__file__).resolve().parents[1] / "docs" / "hardness-assumptions.md"
        html = self.render(source.read_text(encoding="utf-8"))
        entries = set(re.findall(r'id="(ref-[^"]+)"', html))
        links = set(re.findall(r'href="#(ref-[^"]+)" role="doc-biblioref"', html))
        self.assertEqual(links, entries)
        self.assertEqual(html.count('<h2 id="references">References</h2>'), 1)
        self.assertNotRegex(html, r"\[(?:[0-9]+[ ,–-]*)+\]")
        self.assertIn('role="doc-biblioref">Che+17</a>', html)
        self.assertIn('[Nat25]', html)
        self.assertLess(html.index('id="ref-nist2024mlkem"'), html.index('id="ref-nistpqc"'))
        self.assertTrue({"ref-regev2005", "ref-regev2009", "ref-lyubashevsky2010", "ref-lyubashevsky2013rings"} <= entries)

    def test_numbering_and_references_are_page_local(self):
        for kind, body in (
            ("Theorem", "A result."),
            ("Figure", "![Diagram](diagram.png)"),
            ("Table", "| Input | Output |\n| --- | --- |\n| 1 | 2 |"),
        ):
            with self.subTest(kind=kind):
                header = f"/// {kind.lower()} | Example\n"
                first = f"{header}\n{body}\n///\n\n"
                labeled = f"{header}    label: example\n\n{body}\n///\n"
                reference = "See [[example]].\n\n"
                for block, number in (("", 1), (first, 2), ("", 1)):
                    self.assertIn(
                        f'href="#example">{kind} {number}</a>',
                        self.render(reference + block + labeled),
                    )

    def test_bad_sources_fail_the_build(self):
        for source, error in (
            ("[@missing-key]", "citation missing-key not found"),
            ("[@]", "Invalid citation syntax"),
            ("[[thm:missing]]", "Unknown academic reference"),
            ("/// figure\n\nDiagram\n///", "requires a caption"),
            ("/// table | Caption\n\nParagraph\n///", "exactly one Markdown table"),
            ("/// lemma\n    label: bad label\n\nContent.\n///", "Invalid academic label"),
            ("/// lemma\n    label: repeated\n\nContent.\n///\n\n" * 2, "Duplicate academic label"),
        ):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, error):
                self.render(source)

    def test_code_math_and_markdown_links_keep_literal_at_signs(self):
        html = self.render(r"""\
`[@inline-code]` $@math$ <someone@example.org> \@literal
[@link-text](https://example.org/@path) ![@image-alt](image.png)

```text
[@fenced-code]
/// theorem
\ref{eq:literal}
```
""")
        self.assertIn("<code>[@inline-code]</code>", html)
        self.assertIn("[@fenced-code]", html)
        self.assertIn("/// theorem", html)
        self.assertIn("@literal", html)
        self.assertIn('href="https://example.org/@path">@link-text</a>', html)
        self.assertIn('alt="@image-alt"', html)
        self.assertNotIn('class="citation"', html)
