"""Academic Markdown blocks and a bridge to Pandoc's citation processor."""

import re
import subprocess
import xml.etree.ElementTree as etree
from collections import Counter
from pathlib import Path

import pypandoc
from markdown.inlinepatterns import InlineProcessor
from markdown.treeprocessors import Treeprocessor
from markdown.util import AtomicString
from pymdownx.blocks import BlocksExtension
from pymdownx.blocks.block import Block, type_boolean, type_string
from pymdownx.util import escape_chars

ROOT = Path(__file__).resolve().parent
KINDS = (
    "definition", "theorem", "lemma", "corollary", "proposition",
    "remark", "example", "proof", "figure", "table",
)
LABEL = r"[A-Za-z][A-Za-z0-9_.:-]*"
KEY = r"[\w](?:[\w.:/+~-]*[\w])?"
CITATION = (
    r"(?<!!)\[[^\[\]\n]*?(?<![\w@\\])@[^\[\]\n]*\]"
    rf"|(?<![\w@])[-]?@{KEY}(?:[ \t]+\[[^@\[\]\n]+\])?"
)


class AcademicBlock(Block):
    """Parse the contents with the site's existing PyMdown block parser."""

    ARGUMENT = None
    OPTIONS = {
        "label": ("", type_string),
        "numbered": (True, type_boolean),
    }

    def on_create(self, parent):
        label = self.options["label"]
        if label and not re.fullmatch(LABEL, label):
            raise ValueError(f"Invalid academic label {label!r}")

        element = etree.SubElement(parent, "figure" if self.NAME == "figure" else "div", {
            "class": f"academic-block academic-{self.NAME}",
            "data-academic-kind": self.NAME,
            "data-academic-title": self.argument or "",
            "data-academic-numbered": str(self.options["numbered"] and self.NAME != "proof"),
        })
        if label:
            element.set("id", label)
        return element


class AcademicInline(InlineProcessor):
    ANCESTOR_EXCLUDES = ("a", "code", "pre")

    def __init__(self, pattern, md, kind):
        super().__init__(pattern, md)
        self.kind = kind

    def handleMatch(self, match, data):
        attributes = {"class": "arithmatex"} if self.kind == "math" else {"data-academic-inline": self.kind}
        element = etree.Element("span", attributes)
        element.text = AtomicString(match[1] if self.kind == "reference" else match[0])
        return element, match.start(), match.end()


class AcademicPublishing(Treeprocessor):
    """Assign page-local counters and resolve links after inline parsing."""

    def run(self, root):
        counters = Counter()
        references = {}
        ids = Counter(element.get("id") for element in root.iter() if "id" in element.attrib)
        for block in root.iterfind(".//*[@data-academic-kind]"):
            kind = block.attrib.pop("data-academic-kind")
            title = block.attrib.pop("data-academic-title")
            name = kind.capitalize()
            numbered = block.attrib.pop("data-academic-numbered") == "True"
            if numbered:
                counters[kind] += 1
                name = f"{name} {counters[kind]}"
            label = block.get("id")
            if label:
                if ids[label] > 1:
                    raise ValueError(f"Duplicate academic label {label!r}")
                references[label] = name
            self.format_block(block, kind, name, title, numbered)

        citations = []
        for inline in root.iterfind(".//*[@data-academic-inline]"):
            if inline.attrib.pop("data-academic-inline") == "citation":
                citations.append(inline)
                continue
            label = inline.text
            if label not in references:
                raise ValueError(f"Unknown academic reference {label!r}")
            inline.tag = "a"
            inline.set("href", f"#{label}")
            inline.text = references[label]

        if citations:
            self.render_citations(root, citations)

    @staticmethod
    def format_block(block, kind, name, title, numbered):
        if kind in {"figure", "table"}:
            if not title.strip():
                raise ValueError(f"The {kind} block requires a caption after '|'")
            if kind == "table":
                tables = block.findall("table")
                if len(tables) != 1 or len(block) != 1:
                    raise ValueError("A table block must contain exactly one Markdown table")
                caption = etree.Element("caption")
                tables[0].insert(0, caption)
                caption = etree.SubElement(caption, "span")
            else:
                caption = etree.SubElement(block, "figcaption")
            if numbered:
                prefix = etree.SubElement(caption, "strong")
                prefix.text = f"{name}:"
                prefix.tail = f" {title}"
            else:
                caption.text = title
            return

        if len(block) and block[0].tag == "p":
            paragraph = block[0]
        else:
            paragraph = etree.Element("p")
            block.insert(0, paragraph)
        heading = etree.Element("strong", {"class": "academic-heading"})
        heading.text = f"{name} ({title})." if title else f"{name}."
        if paragraph.text or len(paragraph):
            heading.tail = " " + (paragraph.text or "")
        paragraph.text = None
        paragraph.insert(0, heading)

        if kind == "proof":
            last = block[-1]
            if last.tag != "p":
                last = etree.SubElement(block, "p")
            mark = etree.SubElement(last, "span", {"class": "academic-qed", "aria-label": "End of proof"})
            mark.text = "∎"

    def render_citations(self, root, citations):
        # Give citeproc all the page's citations at once for sorting and
        # disambiguation. Pandoc never parses the surrounding site Markdown.
        source = "\n\n".join(
            f"::: {{#academic-citation-{index}}}\n\n{citation.text}\n\n:::"
            for index, citation in enumerate(citations)
        )
        result = subprocess.run([
            pypandoc.get_pandoc_path(), "--from=markdown-raw_html-raw_tex",
            "--to=html", "--fail-if-warnings", "--wrap=none",
            f"--bibliography={ROOT / 'references.bib'}",
            f"--metadata-file={ROOT / 'academic-labels.yml'}",
            f"--lua-filter={ROOT / 'academic-labels.lua'}", "--citeproc",
            f"--csl={ROOT / 'academic-alphabetic.csl'}",
            "--metadata=link-citations:true", "--metadata=link-bibliography:true",
        ], input=source, capture_output=True, encoding="utf-8")
        if result.returncode:
            location = ""
            if "rendering_context" in self.md.preprocessors:
                context = self.md.preprocessors["rendering_context"]
                location = f" in {context.page.path}"
            raise ValueError(f"Pandoc citation error{location}: {result.stderr.strip()}")

        rendered = etree.fromstring(f"<div>{result.stdout}</div>")
        for index, citation in enumerate(citations):
            group = rendered.find(f"./div[@id='academic-citation-{index}']/p")
            if (group is None or group.text or len(group) != 1
                    or group[0].get("class") != "citation" or group[0].tail):
                raise ValueError(f"Invalid citation syntax {citation.text!r}")
            citation.attrib.update(group[0].attrib)
            citation.text = group[0].text
            citation.extend(group[0])

        bibliography = rendered.find("./div[@id='refs']")
        if bibliography is None:
            raise ValueError("Pandoc did not return a bibliography for this page")
        occupied_ids = {element.get("id") for element in root.iter() if "id" in element.attrib}
        for entry in bibliography.iter("div"):
            if entry.get("id") in occupied_ids:
                raise ValueError(f"Bibliography anchor conflicts with an existing ID {entry.get('id')!r}")
        headings = [item for item in root if item.tag in {"h1", "h2"}]
        if not headings or "".join(headings[-1].itertext()).strip() != "References":
            etree.SubElement(root, "h2").text = "References"
        root.append(bibliography)


class AcademicExtension(BlocksExtension):
    def extendMarkdown(self, md):
        super().extendMarkdown(md)
        escape_chars(md, ["@"])
        md.inlinePatterns.register(AcademicInline(
            rf"(?<!\\)\\(?:eqref|ref)\{{{LABEL}\}}", md, "math",
        ), "academic-equation-reference", 181)
        md.inlinePatterns.register(AcademicInline(
            rf"\[\[({LABEL})\]\]", md, "reference",
        ), "academic-reference", 76)
        md.inlinePatterns.register(AcademicInline(CITATION, md, "citation"), "academic-citation", 75)
        # Run before the table of contents and after inline Markdown/attributes.
        md.treeprocessors.register(AcademicPublishing(md), "academic-publishing", 7)

    def extendMarkdownBlocks(self, md, block_mgr):
        for kind in KINDS:
            block_mgr.register(type(kind.capitalize(), (AcademicBlock,), {"NAME": kind}), {})


def makeExtension(**kwargs):
    return AcademicExtension(**kwargs)
