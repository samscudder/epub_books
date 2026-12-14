"""
EPUB 3 Converter - Main module.

Converts markdown files to EPUB 3 format ebooks.
"""

from __future__ import annotations

import argparse
import os
import re
import unicodedata
import uuid
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional, Tuple


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------

@dataclass
class ConversionConfig:
    """Configuration for the conversion process."""
    input_file: str
    output_file: str
    title: Optional[str] = None
    author: Optional[str] = None
    language: str = "en"


@dataclass
class EPUBMetadata:
    """EPUB metadata."""
    title: str
    language: str
    identifier: str  # UUID
    author: Optional[str] = None
    date: str = ""  # ISO 8601 format
    publisher: Optional[str] = None
    subject: Optional[str] = None
    description: Optional[str] = None
    cover: Optional[str] = None   # filename of cover image resource
    css: Optional[str] = None     # path to custom CSS file


@dataclass
class BookFrontmatter:
    """Parsed frontmatter metadata block from the top of a markdown file."""
    identifier: Optional[str] = None
    title: Optional[str] = None
    creator: Optional[str] = None
    cover: Optional[str] = None
    css: Optional[str] = None
    language: Optional[str] = None
    publisher: Optional[str] = None
    subject: Optional[str] = None
    description: Optional[str] = None


@dataclass
class Chapter:
    """Represents a single chapter."""
    title: str
    filename: str   # XHTML filename
    content: str    # Raw markdown content
    order: int      # Reading order
    body_style: Optional[str] = None  # Inline style for <body> (from ".body ..." directive)


@dataclass
class Resource:
    """Represents an external resource."""
    filename: str
    file_path: str
    media_type: str
    target_dir: str  # e.g. "images/", "fonts/"


# ---------------------------------------------------------------------------
# 1. CLI Interface
# ---------------------------------------------------------------------------

def parse_arguments(args: List[str]) -> ConversionConfig:
    """
    Parse and validate command-line arguments.

    Args:
        args: Raw command-line arguments

    Returns:
        ConversionConfig object with validated parameters

    Raises:
        SystemExit: If arguments are invalid (via argparse)
    """
    parser = argparse.ArgumentParser(
        description="Convert a Markdown file to EPUB 3 format."
    )
    parser.add_argument("input_file", help="Path to the input .md file")
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output .epub file path (default: <input_stem>.epub)",
    )
    parser.add_argument("--title", default=None, help="Book title")
    parser.add_argument("--author", default=None, help="Book author")
    parser.add_argument("--language", default="en", help="Book language (default: en)")

    parsed = parser.parse_args(args)

    # Validate input file exists
    if not os.path.isfile(parsed.input_file):
        parser.error(f"Input file not found: {parsed.input_file}")

    # Determine output path
    if parsed.output is None:
        stem = os.path.splitext(os.path.basename(parsed.input_file))[0]
        output_file = stem + ".epub"
    else:
        output_file = parsed.output
        # Validate output directory exists
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.isdir(output_dir):
            parser.error(f"Output directory does not exist: {output_dir}")

    return ConversionConfig(
        input_file=parsed.input_file,
        output_file=output_file,
        title=parsed.title,
        author=parsed.author,
        language=parsed.language,
    )


def main(args: List[str]) -> int:
    """
    Main entry point for the converter.

    Args:
        args: Command-line arguments

    Returns:
        Exit code (0 for success, non-zero for errors)
    """
    import sys

    try:
        # Stage: Argument Parsing
        try:
            config = parse_arguments(args)
        except SystemExit as exc:
            return exc.code if exc.code is not None else 1

        # Stage: File Reading
        try:
            content = read_markdown_file(config.input_file)
        except FileNotFoundError as exc:
            print(
                f"[File Reading] Error: File not found\nContext: {exc}",
                file=sys.stderr,
            )
            return 1
        except ValueError as exc:
            print(
                f"[File Reading] Error: Invalid file\nContext: {exc}",
                file=sys.stderr,
            )
            return 1
        except UnicodeDecodeError as exc:
            print(
                f"[File Reading] Error: Encoding error\nContext: {exc}",
                file=sys.stderr,
            )
            return 1

        # Stage: Frontmatter Parsing
        frontmatter, content = parse_frontmatter(content)

        # Stage: Chapter Detection
        try:
            chapters = detect_chapters(content)
        except Exception as exc:
            print(
                f"[Chapter Detection] Error: Failed to detect chapters\nContext: {exc}",
                file=sys.stderr,
            )
            return 1

        # Stage: Typography Processing
        try:
            processed_chapters = []
            for chapter in chapters:
                processed_content = apply_smart_quotes(chapter.content)
                processed_content = normalize_punctuation(processed_content)
                processed_chapters.append(Chapter(
                    title=chapter.title,
                    filename=chapter.filename,
                    content=processed_content,
                    order=chapter.order,
                    body_style=chapter.body_style,
                ))
            chapters = processed_chapters
        except Exception as exc:
            print(
                f"[Typography Processing] Error: Failed to process typography\nContext: {exc}",
                file=sys.stderr,
            )
            return 1

        # Stage: Resource Collection
        try:
            # Use chapter content (not raw text) so ".body" style directives such as
            # "background-color: #c0c0c0" aren't mistaken for #file references
            references = detect_file_references("\n".join(c.content for c in chapters))
            source_dir = os.path.dirname(os.path.abspath(config.input_file))
            resources, missing = collect_resources(references, source_dir)
            # Warnings for missing references are already printed by collect_resources

            # Collect inline image references from all chapter content
            existing_filenames = {r.filename for r in resources}
            # Scan the full content (before chapter split) for ![alt](file) references
            full_content_for_images = content
            for img_filename in detect_image_references(full_content_for_images):
                if img_filename in existing_filenames:
                    continue
                img_path = os.path.join(source_dir, img_filename)
                if os.path.isfile(img_path):
                    ext = os.path.splitext(img_filename)[1].lower()
                    resources.append(Resource(
                        filename=img_filename,
                        file_path=img_path,
                        media_type=get_media_type(ext),
                        target_dir="images/",
                    ))
                    existing_filenames.add(img_filename)
                else:
                    import sys as _sys
                    print(
                        f"Warning: Image '{img_filename}' not found in '{source_dir}'",
                        file=_sys.stderr,
                    )

            # Ensure the cover image is included as a resource (it comes from
            # frontmatter, not from an inline #reference, so add it explicitly)
            if frontmatter.cover:
                cover_filenames = {r.filename for r in resources}
                if frontmatter.cover not in cover_filenames:
                    import glob as _glob
                    cover_base = os.path.splitext(frontmatter.cover)[0]
                    cover_pattern = os.path.join(source_dir, frontmatter.cover)
                    cover_matches = _glob.glob(cover_pattern)
                    if not cover_matches:
                        cover_matches = _glob.glob(os.path.join(source_dir, cover_base + ".*"))
                    for cover_path in cover_matches:
                        cover_fname = os.path.basename(cover_path)
                        cover_ext = os.path.splitext(cover_fname)[1].lower()
                        cover_media = get_media_type(cover_ext)
                        resources.append(Resource(
                            filename=cover_fname,
                            file_path=cover_path,
                            media_type=cover_media,
                            target_dir="images/",
                        ))
        except Exception as exc:
            print(
                f"[Resource Collection] Error: Failed to collect resources\nContext: {exc}",
                file=sys.stderr,
            )
            return 1

        # Build metadata — CLI flags take precedence over frontmatter
        title = config.title or frontmatter.title
        if not title:
            title = os.path.splitext(os.path.basename(config.input_file))[0]

        author = config.author or frontmatter.creator
        language = config.language if config.language != "en" else (frontmatter.language or config.language)
        identifier = frontmatter.identifier or f"urn:uuid:{uuid.uuid4()}"

        # Resolve CSS path relative to the input file's directory
        css_path: Optional[str] = None
        if frontmatter.css:
            source_dir = os.path.dirname(os.path.abspath(config.input_file))
            css_path = os.path.join(source_dir, frontmatter.css)
            # Scan CSS for font url() references and add them as resources
            css_font_resources = collect_css_font_resources(css_path, source_dir)
            existing_filenames = {r.filename for r in resources}
            for r in css_font_resources:
                if r.filename not in existing_filenames:
                    resources.append(r)
                    existing_filenames.add(r.filename)

        metadata = EPUBMetadata(
            title=title,
            language=language,
            identifier=identifier,
            author=author,
            date=date.today().isoformat(),
            publisher=frontmatter.publisher,
            subject=frontmatter.subject,
            description=frontmatter.description,
            cover=frontmatter.cover,
            css=css_path,
        )

        # Stage: EPUB Packaging
        try:
            create_epub_package(config.output_file, chapters, resources, metadata)
        except IOError as exc:
            print(
                f"[EPUB Packaging] Error: Failed to create EPUB package\nContext: {exc}",
                file=sys.stderr,
            )
            return 1
        except Exception as exc:
            print(
                f"[EPUB Packaging] Error: Unexpected error during packaging\nContext: {exc}",
                file=sys.stderr,
            )
            return 1

        # Stage: Validation
        try:
            is_valid, errors = validate_epub_structure(config.output_file)
            if not is_valid:
                for error in errors:
                    print(
                        f"[Validation] Error: EPUB structure invalid\nContext: {error}",
                        file=sys.stderr,
                    )
                return 1
        except Exception as exc:
            print(
                f"[Validation] Error: Validation failed\nContext: {exc}",
                file=sys.stderr,
            )
            return 1

        print(f"Successfully created '{config.output_file}' with {len(chapters)} chapter(s).")
        return 0

    except Exception as exc:
        print(
            f"[Unknown] Error: Unexpected error\nContext: {exc}",
            file=sys.stderr,
        )
        return 1


# ---------------------------------------------------------------------------
# 2. Markdown Parser
# ---------------------------------------------------------------------------

def read_markdown_file(file_path: str) -> str:
    """
    Read markdown file content.

    Args:
        file_path: Path to markdown file

    Returns:
        File content as UTF-8 string

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file extension is not .md or file is empty
        UnicodeDecodeError: If file encoding is invalid
    """
    _, ext = os.path.splitext(file_path)
    if ext.lower() != ".md":
        raise ValueError("File must have .md extension")

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "rb") as fh:
        raw = fh.read()

    content = raw.decode("utf-8")  # raises UnicodeDecodeError on bad encoding

    if not content.strip():
        raise ValueError("Markdown file is empty")

    # Normalize line endings to LF
    content = content.replace("\r\n", "\n").replace("\r", "\n")

    return content


# ---------------------------------------------------------------------------
# 2b. Frontmatter Parser
# ---------------------------------------------------------------------------

def parse_frontmatter(content: str) -> Tuple["BookFrontmatter", str]:
    """
    Parse optional YAML front matter block from markdown content.

    YAML front matter is delimited by "---" on its own line at the very
    start of the file (opening) and another "---" line (closing):

        ---
        title: My Book
        creator: Jane Doe
        ---

    If the file does not start with "---" the function returns an empty
    BookFrontmatter and the original content unchanged.

    Args:
        content: Full markdown file content (LF-normalised)

    Returns:
        Tuple of (BookFrontmatter, remaining_content_after_frontmatter)
    """
    _KNOWN_KEYS = {
        "identifier", "title", "creator", "cover", "css",
        "language", "publisher", "subject", "description",
    }

    lines = content.split("\n")

    # Must open with "---" (optionally preceded by blank lines)
    start_idx: Optional[int] = None
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped == "---":
            start_idx = i
            break
        elif stripped == "":
            continue
        else:
            # Non-blank line before opening "---" → no front matter
            return BookFrontmatter(), content

    if start_idx is None:
        return BookFrontmatter(), content

    # Find the closing "---"
    close_idx: Optional[int] = None
    for i in range(start_idx + 1, len(lines)):
        if lines[i].strip() == "---":
            close_idx = i
            break

    if close_idx is None:
        # No closing delimiter — not valid YAML front matter
        return BookFrontmatter(), content

    frontmatter_lines = lines[start_idx + 1:close_idx]

    # Parse key: value pairs
    kwargs: dict = {}
    for line in frontmatter_lines:
        stripped = line.strip()
        if not stripped:
            continue
        match = re.match(r'^([\w-]+)\s*:\s*(.*)', stripped)
        if match:
            key = match.group(1).lower().strip()
            value = match.group(2).strip()
            if key in _KNOWN_KEYS and value:
                kwargs[key] = value

    fm = BookFrontmatter(**kwargs)
    remaining = "\n".join(lines[close_idx + 1:])
    return fm, remaining


# ---------------------------------------------------------------------------
# 3. Chapter Detector
# ---------------------------------------------------------------------------

def detect_chapters(markdown_content: str) -> List[Chapter]:
    """
    Detect chapters using horizontal line markers (---).

    Args:
        markdown_content: Full markdown file content

    Returns:
        List of Chapter objects in reading order

    Notes:
        - Horizontal lines (---) mark chapter boundaries
        - First line after marker becomes XHTML filename
        - First H1 after marker becomes chapter title
        - If no markers found, treats entire content as single chapter
    """
    # Normalize line endings
    content = markdown_content.replace("\r\n", "\n").replace("\r", "\n")

    # Split on lines that are exactly "---"
    lines = content.split("\n")
    sections: List[str] = []
    current: List[str] = []

    for line in lines:
        if line.rstrip() == "---":
            sections.append("\n".join(current))
            current = []
        elif line.startswith("---!"):
            # Chapter separator immediately followed by content (e.g. ---![img](file))
            sections.append("\n".join(current))
            current = [line[3:]]  # strip the leading ---
        else:
            current.append(line)
    sections.append("\n".join(current))

    # If no markers found, treat entire content as single chapter
    if len(sections) == 1:
        section_content = sections[0]
        title = _extract_h1_title(section_content) or "Chapter 1"
        return [Chapter(title=title, filename="chapter1.xhtml", content=section_content, order=1)]

    chapters: List[Chapter] = []
    order = 1

    for section in sections:
        # Skip empty sections before the first marker
        if not section.strip():
            continue

        section_lines = section.split("\n")

        # First non-empty line is the filename (strip and append .xhtml)
        filename_base = ""
        remaining_lines = section_lines
        for i, ln in enumerate(section_lines):
            stripped = ln.strip()
            if stripped:
                # If the first non-empty line is an image, keep it as content
                if stripped.startswith("!["):
                    filename_base = ""
                    remaining_lines = section_lines[i:]  # image stays in content
                else:
                    filename_base = stripped
                    remaining_lines = section_lines[i + 1:]  # skip the filename line
                break

        filename = (filename_base.replace(" ", "_") + ".xhtml") if filename_base else f"chapter{order}.xhtml"

        # Optional ".body <style>" directive: first non-blank line after the filename.
        # Everything after ".body" becomes inline styling on the <body> tag.
        body_style: Optional[str] = None
        if filename_base:
            for i, ln in enumerate(remaining_lines):
                stripped = ln.strip()
                if not stripped:
                    continue
                body_match = re.match(r'^\.body\s+(.+)$', stripped)
                if body_match:
                    body_style = body_match.group(1).strip()
                    remaining_lines = remaining_lines[i + 1:]
                break

        # First H1 in the remaining content is the chapter title
        content = "\n".join(remaining_lines)
        if filename_base.lower() == "contents":
            title = "CONTENTS"
        else:
            title = _extract_h1_title(content) or filename_base.replace("_", " ").upper()

        chapters.append(Chapter(
            title=title,
            filename=filename,
            content=content,
            order=order,
            body_style=body_style,
        ))
        order += 1

    return chapters


def _extract_h1_title(text: str) -> Optional[str]:
    """Extract the first H1 heading text from markdown content, stripped of markup."""
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("## "):
            title = stripped[2:].strip()
            # Collapse <br />, <br/>, <br> to a single space
            title = re.sub(r'\s*<br\s*/?>\s*', ' ', title)
            # Strip all remaining HTML tags
            title = re.sub(r'<[^>]+>', '', title)
            # Strip markdown footnote refs [^1], bold/italic markers (**, *, __, _)
            title = re.sub(r'\[\^[^\]]+\]', '', title)
            title = re.sub(r'\*\*|__|\*|_', '', title)
            return title.strip()
    return None


# ---------------------------------------------------------------------------
# 4. Markdown-to-XHTML Converter
# ---------------------------------------------------------------------------

def escape_xml_chars(text: str) -> str:
    """
    Escape XML special characters.

    Args:
        text: Raw text

    Returns:
        Text with &, <, >, ", ' escaped
    """
    # Escape & first to avoid double-escaping
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    text = text.replace('"', "&quot;")
    text = text.replace("'", "&apos;")
    return text


def _extract_footnotes(markdown: str) -> Tuple[str, dict]:
    """
    Extract footnote definitions from markdown content.

    Supports single-line and multi-paragraph footnotes (Pandoc style).
    Continuation lines are indented with 4 spaces (or a tab); blank lines
    between indented blocks are part of the same footnote.

    Footnote definitions have the form:
        [^label]: First paragraph text.

            Second paragraph (indented 4 spaces).

            Third paragraph.

    Args:
        markdown: Raw markdown content

    Returns:
        Tuple of (markdown_without_definitions, {label: [para1, para2, ...]})
        Values are lists of paragraph strings (each paragraph is one string).
    """
    footnotes: dict = {}       # label → list of paragraph strings
    clean_lines: List[str] = []
    fn_pattern = re.compile(r'^\[\^([^\]]+)\]:\s*(.*)')

    lines = markdown.split("\n")
    i = 0
    current_label: Optional[str] = None
    current_paras: List[str] = []   # paragraphs for current footnote
    current_para_lines: List[str] = []  # lines of the paragraph being built

    def _flush_para():
        text = " ".join(current_para_lines).strip()
        if text:
            current_paras.append(text)
        current_para_lines.clear()

    def _flush_footnote():
        if current_label is not None:
            _flush_para()
            footnotes[current_label] = current_paras[:]

    while i < len(lines):
        line = lines[i]
        m = fn_pattern.match(line)
        if m:
            # Save any previous footnote
            _flush_footnote()
            current_label = m.group(1)
            current_paras = []
            current_para_lines = []
            first_text = m.group(2).strip()
            if first_text:
                current_para_lines.append(first_text)
            i += 1
            continue

        if current_label is not None:
            # Inside a footnote block: accept indented lines and blank lines
            if line.startswith("    ") or line.startswith("\t"):
                stripped = line[4:] if line.startswith("    ") else line[1:]
                if stripped.strip() == "":
                    # Blank indented line → paragraph break
                    _flush_para()
                else:
                    current_para_lines.append(stripped.rstrip())
                i += 1
                continue
            elif line.strip() == "":
                # Bare blank line — peek ahead to see if next non-blank is indented
                j = i + 1
                while j < len(lines) and lines[j].strip() == "":
                    j += 1
                if j < len(lines) and (lines[j].startswith("    ") or lines[j].startswith("\t")):
                    # Continuation after blank line — treat blank as paragraph separator
                    _flush_para()
                    i += 1
                    continue
                else:
                    # End of footnote block
                    _flush_footnote()
                    current_label = None
                    current_paras = []
                    current_para_lines = []
                    clean_lines.append(line)
                    i += 1
                    continue
            else:
                # Non-indented, non-blank line ends the footnote
                _flush_footnote()
                current_label = None
                current_paras = []
                current_para_lines = []
                clean_lines.append(line)
                i += 1
                continue

        clean_lines.append(line)
        i += 1

    # Flush any trailing footnote
    _flush_footnote()

    return "\n".join(clean_lines), footnotes


def _render_footnote_section(footnotes: dict, label_order: List[str], css_path: str = "") -> str:
    """
    Render footnote definitions as EPUB 3 <aside epub:type="footnote"> elements.

    Each footnote value is a list of paragraph strings. Single-paragraph
    footnotes render as one <p class="footnote">; multi-paragraph footnotes
    render multiple <p> elements inside the aside.

    Format:
        <aside id="fn001" epub:type="footnote">
          <p class="footnote"><a href="#fn-001"><sup>1</sup></a> text</p>
        </aside>

    Args:
        footnotes: Dict of label → list of paragraph strings
        label_order: Labels in the order they were first referenced

    Returns:
        XHTML string for the footnotes block, or "" if no footnotes
    """
    if not label_order:
        return ""
    parts = []
    for n, label in enumerate(label_order, start=1):
        paras = footnotes.get(label, [])
        if not paras:
            paras = [""]
        fn_id = f"fn{n:03d}"
        ref_href = f"#fn-{n:03d}"
        back = f'<a href="{ref_href}"><sup>{n}</sup></a>'
        parts.append(f'<aside id="{fn_id}" epub:type="footnote">')
        for k, para in enumerate(paras):
            # Run full inline conversion so *italic*, **bold**, <span> etc. render correctly
            text = _convert_inline(para)
            if k == 0:
                parts.append(f'  <p class="footnote">{back} {text}</p>')
            else:
                parts.append(f'  <p class="footnote">{text}</p>')
        parts.append('</aside>')
    return "\n".join(parts)


def convert_markdown_to_xhtml(markdown: str) -> str:
    """
    Convert markdown content to XHTML.

    Args:
        markdown: Markdown content

    Returns:
        Valid XHTML body content (without wrapping document structure)

    Conversions:
        - # Heading → <h1>Heading</h1>
        - ## Heading → <h2>Heading</h2>
        - **bold** → <b>bold</b>
        - *italic* → <i>italic</i>
        - Paragraphs → <p>...</p>
        - [^1] → superscript footnote reference
        - [^1]: text → footnote section at end of chapter
        - All-caps opening paragraphs → <p class="fl"><span class="dropcaps3/dropcaps">X</span>...
        - Escapes XML special characters
    """
    # Normalize line endings
    markdown = markdown.replace("\r\n", "\n").replace("\r", "\n")

    # Extract footnote definitions before block processing
    markdown, footnotes = _extract_footnotes(markdown)

    lines = markdown.split("\n")

    # Split into blocks separated by blank lines
    blocks: List[List[str]] = []
    current_block: List[str] = []
    for line in lines:
        if line.strip() == "":
            if current_block:
                blocks.append(current_block)
                current_block = []
        else:
            current_block.append(line)
    if current_block:
        blocks.append(current_block)

    output_parts: List[str] = []
    dropcap_count = 0  # tracks how many dropcap paragraphs have been emitted
    all_label_order: List[str] = []  # footnote labels in order of first reference

    _CLASS_HINT_RE = re.compile(r'^(\.[a-zA-Z][a-zA-Z0-9_-]*)+$')

    for block in blocks:
        first_line = block[0]

        if first_line.strip() == "---":
            continue

        # CSS class hint: first line of block matches ".classname" (dot + CSS identifier)
        # Strip it from the block and apply as class to the paragraph or heading
        extra_class: Optional[str] = None
        class_hint_match = _CLASS_HINT_RE.match(first_line.strip())
        if class_hint_match:
            extra_class = " ".join(c for c in first_line.strip().split(".") if c)
            block = block[1:]
            if not block:
                continue  # hint with no following content — skip
            first_line = block[0]

        heading_match = re.match(r'^(#{1,6})\s+(.*)', first_line)
        if heading_match and len(block) == 1:
            level = len(heading_match.group(1))
            heading_text = heading_match.group(2)
            heading_text = _convert_inline(heading_text)
            if extra_class:
                output_parts.append(f'<h{level} class="{extra_class}">{heading_text}</h{level}>')
            else:
                output_parts.append(f"<h{level}>{heading_text}</h{level}>")
            continue

        # Blockquote block
        if _is_blockquote_block(block):
            output_parts.append(_convert_blockquote_block(block, footnotes, all_label_order, extra_class))
            continue

        # Table block
        if _is_table_block(block):
            output_parts.append(_convert_table_block(block))
            continue

        # List block (ordered or unordered)
        if _is_list_block(block):
            output_parts.append(_convert_list_block(block, footnotes, all_label_order))
            continue

        # A leading space on the first line opts the paragraph out of dropcap
        suppress_dropcap = block[0].startswith(" ")

        para_lines: List[str] = []
        for line in block:
            processed = _convert_inline_with_footnotes(line.lstrip(" ") if suppress_dropcap else line, footnotes, all_label_order)
            para_lines.append(processed)

        # Multiple lines in a block (no blank line between) → soft line breaks
        if len(para_lines) > 1:
            para_text = "<br />\n".join(para_lines)
        else:
            para_text = para_lines[0] if para_lines else ""

        if extra_class:
            p_element = f'<p class="{extra_class}">{para_text}</p>'
        elif suppress_dropcap:
            p_element = f"<p>{para_text}</p>"
        else:
            p_element = apply_dropcap(para_text, dropcap_count)
        if 'class="fl"' in p_element:
            dropcap_count += 1
            output_parts.append("")  # blank line before dropcap paragraph
        output_parts.append(p_element)

    # Append footnote section at end of chapter if any were referenced
    fn_section = _render_footnote_section(footnotes, all_label_order)
    if fn_section:
        output_parts.append('<p class="hr"></p>')
        output_parts.append(fn_section)

    return "\n".join(output_parts)


def _is_blockquote_block(block: List[str]) -> bool:
    """Return True if the block is a blockquote.

    A block is a blockquote if the first line starts with '>' and all
    subsequent lines either also start with '>' or are "lazy" continuation
    lines (no prefix, allowed by standard markdown).  In practice, since
    blocks are already split on blank lines, we require that every line
    starts with '>'.
    """
    if not block:
        return False
    return all(line.lstrip().startswith(">") for line in block)


def _convert_blockquote_block(
    block: List[str],
    footnotes: dict,
    label_order: List[str],
    extra_class: Optional[str] = None,
) -> str:
    """Convert a blockquote block into <blockquote> HTML.

    Supports:
      - Nested blockquotes (>>, >>>, etc.)
      - Multiple inner paragraphs separated by a bare '>' line
      - Inline formatting (**bold**, *italic*, footnotes, links, etc.)
      - Headings inside blockquotes
      - CSS class hint passed from the caller (e.g. .epigraph)
    """
    # Strip one level of '>' from each line
    inner_lines: List[str] = []
    for line in block:
        stripped = line.lstrip()
        # Remove leading '>' and optional single space after it
        if stripped.startswith(">"):
            content = stripped[1:]
            if content.startswith(" "):
                content = content[1:]
            inner_lines.append(content)
        else:
            # Lazy continuation (shouldn't happen with current block splitting,
            # but handle gracefully)
            inner_lines.append(line)

    # Split inner content into sub-blocks.
    # A sub-block boundary occurs at blank/empty lines OR when lines switch
    # between being a nested blockquote (starts with '>') and regular text.
    inner_blocks: List[List[str]] = []
    current: List[str] = []
    for line in inner_lines:
        if line.strip() == "":
            if current:
                inner_blocks.append(current)
                current = []
        else:
            is_quote = line.lstrip().startswith(">")
            if current and (is_quote != current[0].lstrip().startswith(">")):
                # Nesting level changed — start a new sub-block
                inner_blocks.append(current)
                current = []
            current.append(line)
    if current:
        inner_blocks.append(current)

    parts: List[str] = []
    for sub_block in inner_blocks:
        # Nested blockquote
        if _is_blockquote_block(sub_block):
            parts.append(_convert_blockquote_block(sub_block, footnotes, label_order))
            continue

        first = sub_block[0]

        # Heading inside blockquote
        heading_match = re.match(r'^(#{1,6})\s+(.*)', first)
        if heading_match and len(sub_block) == 1:
            level = len(heading_match.group(1))
            heading_text = _convert_inline(heading_match.group(2))
            parts.append(f"<h{level}>{heading_text}</h{level}>")
            continue

        # Regular paragraph
        converted_lines = [
            _convert_inline_with_footnotes(l, footnotes, label_order)
            for l in sub_block
        ]
        if len(converted_lines) > 1:
            para_text = "<br />\n".join(converted_lines)
        else:
            para_text = converted_lines[0]
        parts.append(f"<p>{para_text}</p>")

    inner_html = "\n".join(parts)

    if extra_class:
        return f'<blockquote class="{extra_class}">\n{inner_html}\n</blockquote>'
    return f"<blockquote>\n{inner_html}\n</blockquote>"


def _is_list_block(block: List[str]) -> bool:
    """Return True if the block is an ordered or unordered list."""
    if not block:
        return False
    first = block[0].strip()
    # Escaped markers (e.g. \- or \+ or \1.) are NOT list items
    if first.startswith("\\"):
        return False
    return bool(re.match(r'^(\d+[.)]\s|-\s|\*\s|\+\s)', first))


def _convert_list_block(block: List[str], footnotes: dict, label_order: List[str]) -> str:
    """
    Convert a markdown list block to XHTML <ol> or <ul>.

    Supports:
        - Ordered:   1. item  or  1) item
        - Unordered: - item  or  * item  or  + item
    """
    first = block[0].strip()
    ordered = bool(re.match(r'^\d+[.)]', first))
    tag = "ol" if ordered else "ul"

    item_re = re.compile(r'^(\d+[.)]\s+|-\s+|\*\s+|\+\s+)(.*)')
    items: List[str] = []
    current: List[str] = []

    for line in block:
        m = item_re.match(line.strip())
        if m:
            if current:
                items.append(" ".join(current))
            current = [m.group(2).strip()]
        else:
            current.append(line.strip())
    if current:
        items.append(" ".join(current))

    li_parts = []
    for item_text in items:
        converted = _convert_inline_with_footnotes(item_text, footnotes, label_order)
        li_parts.append(f"  <li>{converted}</li>")

    return f"<{tag}>\n" + "\n".join(li_parts) + f"\n</{tag}>"


def _is_table_block(block: List[str]) -> bool:
    """Return True if the block looks like a Markdown table (pipe-delimited rows)."""
    return any(line.strip().startswith("|") for line in block)


def _convert_table_block(block: List[str]) -> str:
    """
    Convert a Markdown pipe-table block to an XHTML <table>.

    The separator row (cells containing only dashes/colons/spaces) is used to
    distinguish header rows from body rows and to determine column alignment:
        ---   → no class (left by default)
        ---:  → class="right"
        :---: → class="center"

    Args:
        block: Lines of the table block

    Returns:
        XHTML <table> string
    """
    def _parse_row(line: str) -> List[str]:
        line = line.strip()
        if line.startswith("|"):
            line = line[1:]
        if line.endswith("|"):
            line = line[:-1]
        return [cell.strip() for cell in line.split("|")]

    def _is_separator_row(line: str) -> bool:
        return bool(re.match(r'^\|?[\s\-|:]+\|?$', line.strip()))

    def _col_align(sep_cell: str) -> Optional[str]:
        s = sep_cell.strip()
        if s.startswith(":") and s.endswith(":"):
            return "center"
        if s.endswith(":"):
            return "right"
        if s.startswith(":"):
            return "left"
        return None

    # Find separator row index
    sep_idx: Optional[int] = None
    for i, line in enumerate(block):
        if _is_separator_row(line):
            sep_idx = i
            break

    # Parse alignments from separator row
    alignments: List[Optional[str]] = []
    if sep_idx is not None:
        alignments = [_col_align(c) for c in _parse_row(block[sep_idx])]

    def _cell_class(col_idx: int) -> str:
        align = alignments[col_idx] if col_idx < len(alignments) else None
        return f' class="{align}"' if align else ""

    header_lines = block[:sep_idx] if sep_idx is not None else []
    body_lines = block[sep_idx + 1:] if sep_idx is not None else block

    # All rows (header and body) use <td> — no <th> or <thead>
    all_lines = header_lines + body_lines
    parts = ['<table>', '  <tbody>']
    for line in all_lines:
        if not line.strip():
            continue
        cells = _parse_row(line)
        parts.append('    <tr>')
        for i, cell in enumerate(cells):
            parts.append(f'      <td{_cell_class(i)}>{_convert_inline(cell)}</td>')
        parts.append('    </tr>')
    parts.append('  </tbody>')

    parts.append('</table>')
    return "\n".join(parts)


def _apply_bold_italic(text: str) -> str:
    """
    Apply bold and italic markdown conversions in the correct order.

    Handles:
        ***text*** / ___text___ → <b><i>text</i></b>
        **text**   / __text__   → <b>text</b>
        *text*     / _text_     → <i>text</i>

    Also fixes incorrectly nested closing tags produced when bold spans
    contain italic spans that end at the same point (e.g. **...*x***).
    """
    # Bold+italic combined: ***text*** or ___text___ → <b><i>text</i></b>
    text = re.sub(r'\*\*\*(.+?)\*\*\*', r'<b><i>\1</i></b>', text, flags=re.DOTALL)
    text = re.sub(r'___(.+?)___', r'<b><i>\1</i></b>', text, flags=re.DOTALL)
    # Bold: **text** or __text__ → <b>text</b>
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text, flags=re.DOTALL)
    text = re.sub(r'__(.+?)__', r'<b>\1</b>', text, flags=re.DOTALL)
    # Italic: *text* or _text_ → <i>text</i>
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text, flags=re.DOTALL)
    text = re.sub(r'_(.+?)_', r'<i>\1</i>', text, flags=re.DOTALL)
    # Fix inverted nesting: </b></i> → </i></b> when <b> contains <i>
    # This corrects **...*x*** which regex produces as <b>...<i>x</i></b>→<b>...<i>x</b></i>
    text = re.sub(r'</b></i>', '</i></b>', text)
    return text


def _convert_inline(text: str) -> str:
    """Apply inline markdown conversions (bold, italic, links, images) and XML escaping."""
    # Protect raw HTML tags (e.g. <span class="...">, </span>) before XML escaping
    html_store: List[str] = []

    def _protect_html(m: re.Match) -> str:
        idx = len(html_store)
        html_store.append(m.group(0))
        return f'\x00HTML{idx}\x00'

    text = re.sub(r'</?[a-zA-Z][^>]*/?>', _protect_html, text)

    # Protect escaped brackets before link matching so they survive the link
    # text regex (which stops at a bare ]).  General backslash stripping follows.
    text = text.replace(r'\[', '\x00LBRAC\x00').replace(r'\]', '\x00RBRAC\x00')

    # Strip markdown backslash escapes: \X → X (for escapable chars)
    text = re.sub(r'\\([\\`*_{}\[\]()#+\-.!|0-9])', r'\1', text)

    # Images must be matched before links (![...] vs [...])
    img_store: List[tuple] = []

    def _replace_img(m: re.Match) -> str:
        alt = m.group(1)
        src = m.group(2)
        idx = len(img_store)
        img_store.append((alt, src))
        return f'\x00IMG{idx}\x00'

    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', _replace_img, text)

    # Collect links before XML escaping; store by index to avoid escaping the target
    link_store: List[tuple] = []

    def _replace_link(m: re.Match) -> str:
        link_text = m.group(1)
        target = m.group(2)
        if '.' not in os.path.basename(target):
            target = target + '.xhtml'
        idx = len(link_store)
        link_store.append((link_text, target))
        return f'\x00LINK{idx}\x00'

    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', _replace_link, text)

    # Restore any escaped-bracket placeholders that were not consumed by a link
    text = text.replace('\x00LBRAC\x00', '[').replace('\x00RBRAC\x00', ']')

    # Escape XML chars
    text = escape_xml_chars(text)
    text = _apply_bold_italic(text)

    # Restore image placeholders
    def _restore_img(m: re.Match) -> str:
        idx = int(m.group(1))
        alt, src = img_store[idx]
        safe_alt = escape_xml_chars(alt)
        ext = os.path.splitext(src)[1].lower()
        media = get_media_type(ext)
        img_src = f"images/{src}" if media.startswith("image/") else src
        return f'<img src="{img_src}" alt="{safe_alt}"/>'

    text = re.sub(r'\x00IMG(\d+)\x00', _restore_img, text)

    # Restore link placeholders
    def _restore_link(m: re.Match) -> str:
        idx = int(m.group(1))
        link_text, target = link_store[idx]
        safe_target = target.replace("&", "&amp;").replace('"', "&quot;")
        safe_text = escape_xml_chars(link_text)
        safe_text = safe_text.replace('\x00LBRAC\x00', '[').replace('\x00RBRAC\x00', ']')
        safe_text = _apply_bold_italic(safe_text)
        return f'<a href="{safe_target}">{safe_text}</a>'

    text = re.sub(r'\x00LINK(\d+)\x00', _restore_link, text)

    # Restore raw HTML tag placeholders
    def _restore_html(m: re.Match) -> str:
        return html_store[int(m.group(1))]

    text = re.sub(r'\x00HTML(\d+)\x00', _restore_html, text)

    return text



def _convert_inline_with_footnotes(text: str, footnotes: dict, label_order: List[str]) -> str:
    """
    Apply inline markdown conversions including footnote reference and link substitution.

    Footnote refs [^label] and links [text](url) are replaced before XML escaping.
    label_order is mutated in-place to track reference order.
    """
    # Replace footnote refs BEFORE XML escaping so brackets are still raw
    # Protect raw HTML tags before escaping (so attribute quotes aren't smart-quoted)
    html_store: List[str] = []

    def _protect_html(m: re.Match) -> str:
        idx = len(html_store)
        html_store.append(m.group(0))
        return f'\x00HTML{idx}\x00'

    text = re.sub(r'</?[a-zA-Z][^>]*/?>', _protect_html, text)

    # Protect escaped brackets before link matching so they survive the link
    # text regex (which stops at a bare ]).  General backslash stripping follows.
    text = text.replace(r'\[', '\x00LBRAC\x00').replace(r'\]', '\x00RBRAC\x00')

    # Strip markdown backslash escapes: \X → X (for escapable chars)
    text = re.sub(r'\\([\\`*_{}\[\]()#+\-.!|0-9])', r'\1', text)

    def _replace_ref(m: re.Match) -> str:
        label = m.group(1)
        if label not in label_order:
            label_order.append(label)
        n = label_order.index(label) + 1
        return f'\x00FNREF{n}\x00'

    text = re.sub(r'\[\^([^\]]+)\](?!:)', _replace_ref, text)

    # Replace images BEFORE links (![...] vs [...])
    img_store: List[tuple] = []

    def _replace_img(m: re.Match) -> str:
        alt = m.group(1)
        src = m.group(2)
        idx = len(img_store)
        img_store.append((alt, src))
        return f'\x00IMG{idx}\x00'

    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', _replace_img, text)

    # Replace links BEFORE XML escaping; store by index to protect target from escaping
    link_store: List[tuple] = []

    def _replace_link(m: re.Match) -> str:
        link_text = m.group(1)
        target = m.group(2)
        if '.' not in os.path.basename(target):
            target = target + '.xhtml'
        idx = len(link_store)
        link_store.append((link_text, target))
        return f'\x00LINK{idx}\x00'

    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', _replace_link, text)

    # Restore any escaped-bracket placeholders that were not consumed by a link
    text = text.replace('\x00LBRAC\x00', '[').replace('\x00RBRAC\x00', ']')

    # Now do normal inline processing (XML escape + bold/italic)
    text = escape_xml_chars(text)
    text = _apply_bold_italic(text)

    # Restore footnote ref placeholders
    def _restore_ref(m: re.Match) -> str:
        n = int(m.group(1))
        return f'<a id="fn-{n:03d}" href="#fn{n:03d}"><sup>{n}</sup></a>'

    text = re.sub(r'\x00FNREF(\d+)\x00', _restore_ref, text)

    # Restore image placeholders
    def _restore_img(m: re.Match) -> str:
        idx = int(m.group(1))
        alt, src = img_store[idx]
        safe_alt = escape_xml_chars(alt)
        ext = os.path.splitext(src)[1].lower()
        media = get_media_type(ext)
        img_src = f"images/{src}" if media.startswith("image/") else src
        return f'<img src="{img_src}" alt="{safe_alt}"/>'

    text = re.sub(r'\x00IMG(\d+)\x00', _restore_img, text)

    # Restore link placeholders
    def _restore_link(m: re.Match) -> str:
        idx = int(m.group(1))
        link_text, target = link_store[idx]
        safe_target = target.replace("&", "&amp;").replace('"', "&quot;")
        safe_text = escape_xml_chars(link_text)
        safe_text = safe_text.replace('\x00LBRAC\x00', '[').replace('\x00RBRAC\x00', ']')
        safe_text = _apply_bold_italic(safe_text)
        return f'<a href="{safe_target}">{safe_text}</a>'

    text = re.sub(r'\x00LINK(\d+)\x00', _restore_link, text)

    # Restore raw HTML tag placeholders
    def _restore_html(m: re.Match) -> str:
        return html_store[int(m.group(1))]

    text = re.sub(r'\x00HTML(\d+)\x00', _restore_html, text)

    return text


def _strip_dropcap_prefix(text: str) -> tuple:
    """
    Strip leading page-anchor spans, italic tags, and dash characters before
    all-caps detection.

    Returns (prefix, remaining_text) where prefix is the stripped characters
    that should be included before the dropcap span in the output.
    """
    prefix = ""
    rest = text

    # Strip leading EPUB 3 pagebreak spans: <span id="pageN" epub:type="pagebreak"...></span>
    # These are injected by _convert_page_anchor_tags and must not block dropcap detection.
    while True:
        m = re.match(r'^(<span\b[^>]*epub:type=["\']pagebreak["\'][^>]*>\s*</span>)', rest)
        if m:
            prefix += m.group(1)
            rest = rest[m.end():]
        else:
            break

    # Strip leading italic/emphasis open tag: <i> or <em>
    m = re.match(r'^(<(?:i|em)>)', rest)
    if m:
        prefix += m.group(1)
        rest = rest[m.end():]

    # Strip leading dash: em-dash, en-dash, or hyphen
    if rest and rest[0] in ('\u2014', '\u2013', '-'):
        prefix += rest[0]
        rest = rest[1:]

    return prefix, rest


def _is_smallcaps_word(word: str) -> bool:
    """
    Return True if word matches the smallcaps pattern:
    starts with an uppercase letter, contains at least one lowercase letter,
    and ends with 3 or more consecutive uppercase letters.
    Examples: MacLEAN, McDONALD, O'BRIEN (after stripping apostrophe)
    """
    bare = word.replace('\u2019', '').replace("'", '')
    if not bare:
        return False
    if not bare[0].isupper():
        return False
    if not any(c.islower() for c in bare):
        return False
    return bool(re.search(r'[A-Z]{3,}$', bare))


def _apply_smallcaps_to_word(word: str) -> str:
    """
    Convert a smallcaps word like MacLEAN into:
        Mac<span class="smallcaps">LEAN</span>  — wait, uppercase stays plain
    Actually: lowercase runs get <span class="smallcaps">, uppercase runs stay plain.
    So MacLEAN → M + <span class="smallcaps">ac</span> + LEAN
    The first character is handled separately by apply_dropcap (goes into dropcap span).
    This function returns the word with lowercase runs wrapped, EXCLUDING the first char.
    """
    # Split into runs of uppercase and lowercase
    rest = word[1:]  # first char goes into dropcap span
    result = []
    for is_lower, run in _char_runs(rest):
        if is_lower:
            result.append(f'<span class="smallcaps">{run}</span>')
        else:
            result.append(run)
    return word[0], "".join(result)


def _char_runs(text: str):
    """Yield (is_lowercase, run_string) for consecutive runs of lower/upper chars."""
    if not text:
        return
    current_lower = text[0].islower()
    run = text[0]
    for ch in text[1:]:
        if ch.islower() == current_lower:
            run += ch
        else:
            yield current_lower, run
            current_lower = ch.islower()
            run = ch
    yield current_lower, run


def _is_allcaps_opening(text: str) -> bool:
    """
    Return True if the paragraph text opens with an all-caps or smallcaps word.

    All-caps word: sequence of uppercase ASCII letters (+ optional apostrophes).
    Smallcaps word: starts uppercase, has some lowercase, ends with 3+ uppercase
                    (e.g. MacLEAN, McDONALD). Lowercase-only or title-case words
                    (e.g. Hello, McDonald) do NOT qualify.

    Special rule: if the first bare word is a single letter, the second word
    must also be all-caps (e.g. "I HAVE" → True, "A World" → False).
    """
    _, text = _strip_dropcap_prefix(text)
    stripped = text.lstrip('\u201c"')

    # Extract the first word (letters + apostrophes only)
    m = re.match(r"^([A-Za-z][\u2019'A-Za-z]*)(?=[^a-zA-Z]|$)", stripped)
    if not m:
        return False
    first_word = m.group(1)
    bare = first_word.replace('\u2019', '').replace("'", '')

    # Smallcaps pattern: uppercase start, some lowercase, ends with 3+ uppercase
    if _is_smallcaps_word(first_word):
        return True

    # All-caps pattern: every letter is uppercase
    if not bare.isupper():
        return False

    # Single bare letter: check second word is also all-caps
    if len(bare) == 1:
        rest = stripped[m.end():].lstrip(' \t')
        if not rest or not rest[0].isalpha():
            return False
        m2 = re.match(r'^([A-Z]{2,})(?=[^a-zA-Z]|$)', rest)
        return bool(m2)

    return True


def apply_dropcap(para_text: str, dropcap_count: int) -> str:
    """
    Wrap a paragraph with drop-cap markup if it opens with an all-caps or smallcaps word.

    For all-caps words: first char (+ optional leading quote) goes into dropcap span.
    For smallcaps words (e.g. MacLEAN): first char in dropcap span, lowercase runs
    in <span class="smallcaps">, uppercase runs plain.

    Args:
        para_text: Already-converted inline XHTML paragraph content
        dropcap_count: Number of dropcap paragraphs already emitted in this chapter

    Returns:
        Full <p> element string, either plain or with dropcap markup
    """
    if not _is_allcaps_opening(para_text):
        return f"<p>{para_text}</p>"

    span_class = "dropcaps3" if dropcap_count == 0 else "dropcaps"

    prefix, after_prefix = _strip_dropcap_prefix(para_text)

    # Separate leading EPUB pagebreak spans (must appear before the dropcap span,
    # not inside it) from any italic/dash inline prefix.
    page_prefix = ""
    inline_prefix = prefix
    pb_m = re.match(r'^((?:<span\b[^>]*epub:type=["\']pagebreak["\'][^>]*>\s*</span>)+)', prefix)
    if pb_m:
        page_prefix = pb_m.group(1)
        inline_prefix = prefix[len(page_prefix):]

    italic_tag = ""
    italic_close = ""
    italic_match = re.match(r'^(<(?:i|em)>)', inline_prefix)
    if italic_match:
        italic_tag = italic_match.group(1)
        tag_name = "i" if italic_tag == "<i>" else "em"
        italic_close = f"</{tag_name}>"

    # Determine leading quote
    leading_quote = ""
    word_start = after_prefix
    if after_prefix and after_prefix[0] in ('"', '\u201c'):
        leading_quote = after_prefix[0]
        word_start = after_prefix[1:]

    # Extract the first word to check for smallcaps pattern
    word_m = re.match(r"^([A-Za-z][\u2019'A-Za-z]*)(?=[^a-zA-Z]|$)", word_start)
    first_word = word_m.group(1) if word_m else ""
    after_word = word_start[len(first_word):]

    if first_word and _is_smallcaps_word(first_word):
        # Smallcaps word: dropcap = leading_quote + first letter
        # remaining letters of word: lowercase runs → <span class="smallcaps">
        dropcap_char = leading_quote + first_word[0]
        word_rest_parts = []
        for is_lower, run in _char_runs(first_word[1:]):
            if is_lower:
                word_rest_parts.append(f'<span class="smallcaps">{run}</span>')
            else:
                word_rest_parts.append(run)
        word_rest = "".join(word_rest_parts)
        dropcap_span = f'<span class="{span_class}">{inline_prefix}{dropcap_char}</span>'
        return f'<p class="fl">{page_prefix}{dropcap_span}{word_rest}{after_word}</p>'

    # Standard all-caps path
    if after_prefix and after_prefix[0] in ('"', '\u201c'):
        dropcap_chars = inline_prefix + after_prefix[:2]
        rest = after_prefix[2:]
    else:
        dropcap_chars = inline_prefix + (after_prefix[0] if after_prefix else "")
        rest = after_prefix[1:] if after_prefix else ""

    if italic_tag and rest:
        dropcap_chars = dropcap_chars + italic_close
        if not rest.startswith(italic_close):
            rest = italic_tag + rest

    return f'<p class="fl">{page_prefix}<span class="{span_class}">{dropcap_chars}</span>{rest}</p>'


# ---------------------------------------------------------------------------
# 5. Typography Processor
# ---------------------------------------------------------------------------

def apply_smart_quotes(text: str) -> str:
    """
    Convert straight quotes to smart quotes.

    Quotes inside HTML tags (e.g. class="foo") are left untouched.

    Rules:
        - " at word start / after whitespace → \u201c (opening double)
        - " at word end / before whitespace or punctuation → \u201d (closing double)
        - ' at word start / after whitespace → \u2018 (opening single)
        - ' at word end or in contractions → \u2019 (closing single)
    """
    # Protect HTML tags so their attribute quotes are not converted
    html_store: List[str] = []

    def _protect(m: re.Match) -> str:
        idx = len(html_store)
        html_store.append(m.group(0))
        return f'\x00HT{idx}\x00'

    text = re.sub(r'</?[a-zA-Z][^>]*/?>', _protect, text)

    # Opening double quote: " after whitespace or at start of string
    text = re.sub(r'((?<=\s)|(?<=^))"', '\u201c', text, flags=re.MULTILINE)
    # Closing double quote: " before whitespace, punctuation, or end of string
    text = re.sub(r'"((?=[\s.,;:!?])|(?=$))', '\u201d', text, flags=re.MULTILINE)
    # Any remaining straight double quotes: if preceded by a non-space char → closing,
    # otherwise → opening
    text = re.sub(r'(?<=\S)"', '\u201d', text)
    text = re.sub(r'"', '\u201c', text)

    # Opening single quote: ' after whitespace or at start of string
    text = re.sub(r'((?<=\s)|(?<=^))\'', '\u2018', text, flags=re.MULTILINE)
    # All remaining single quotes → closing (handles contractions, end-of-word, etc.)
    text = re.sub(r"'", '\u2019', text)

    # Restore HTML tags
    for i, tag in enumerate(html_store):
        text = text.replace(f'\x00HT{i}\x00', tag)

    return text


def normalize_punctuation(text: str) -> str:
    """
    Normalize punctuation spacing.

    Args:
        text: Text with potentially irregular punctuation

    Returns:
        Text with normalized punctuation
    """
    return text


# ---------------------------------------------------------------------------
# 6. Resource Collector
# ---------------------------------------------------------------------------

def detect_file_references(text: str) -> List[str]:
    """
    Detect file references using #<filename> pattern (no extension).

    Args:
        text: Text content

    Returns:
        List of unique referenced base filenames (without extensions)

    Notes:
        - Pattern: # followed by word characters (letters, digits, underscores, hyphens)
          NOT followed by a dot and extension
        - Returns unique references preserving first-occurrence order
        - Fragment anchors inside link targets (e.g. file.xhtml#anchor) are ignored
    """
    # Remove fragment anchors from link targets so that (file.xhtml#anchor) doesn't
    # cause #anchor to be mistaken for a file reference. Only the #fragment portion
    # is stripped; the file part (if any) is kept so it can still be detected.
    text_no_links = re.sub(r'(\]\([^)#]*)#[^)]*\)', r'\1)', text)

    # Match #<name> optionally followed by .<ext>, then filter out those with extensions.
    # This avoids regex backtracking issues with negative lookaheads.
    full_pattern = re.compile(r'#([a-zA-Z][\w-]*(?:\.\w+)?)')
    seen: set = set()
    result: List[str] = []
    for m in full_pattern.finditer(text_no_links):
        token = m.group(1)
        # Skip tokens that contain a dot (they have an extension)
        if '.' in token:
            continue
        if token not in seen:
            seen.add(token)
            result.append(token)
    return result


def detect_image_references(text: str) -> List[str]:
    """
    Detect inline image references using ![alt](filename) Markdown syntax.

    Args:
        text: Markdown content

    Returns:
        List of unique image filenames (with extensions), preserving first-occurrence order
    """
    seen: set = set()
    result: List[str] = []
    for m in re.finditer(r'!\[[^\]]*\]\(([^)]+)\)', text):
        filename = m.group(1).strip()
        if filename not in seen:
            seen.add(filename)
            result.append(filename)
    return result


def collect_css_font_resources(css_path: str, source_dir: str) -> List[Resource]:
    """
    Parse a CSS file for url() font references and return them as Resource objects.

    Scans @font-face src: url("filename") declarations. Resolves filenames
    relative to the CSS file's directory (falling back to source_dir).

    Args:
        css_path: Absolute path to the CSS file
        source_dir: Directory of the source markdown file (fallback search path)

    Returns:
        List of Resource objects for found font files
    """
    import sys as _sys
    resources: List[Resource] = []
    try:
        with open(css_path, "r", encoding="utf-8") as fh:
            css_content = fh.read()
    except Exception:
        return resources

    css_dir = os.path.dirname(css_path)
    seen: set = set()

    for m in re.finditer(r'url\(["\']?([^"\')\s]+)["\']?\)', css_content):
        ref = m.group(1).strip()
        # Only process font file references
        ext = os.path.splitext(ref)[1].lower()
        if ext not in ('.ttf', '.otf', '.woff', '.woff2'):
            continue
        filename = os.path.basename(ref)
        if filename in seen:
            continue
        seen.add(filename)
        # Resolve path: relative to CSS dir, then source dir, then basename in source dir
        search_paths = [
            os.path.join(css_dir, ref),
            os.path.join(source_dir, ref),
            os.path.join(css_dir, filename),
            os.path.join(source_dir, filename),
        ]
        found = False
        for candidate in search_paths:
            if os.path.isfile(candidate):
                resources.append(Resource(
                    filename=filename,
                    file_path=candidate,
                    media_type=get_media_type(ext),
                    target_dir="fonts/",
                ))
                found = True
                break
        if not found:
            print(
                f"Warning: Font '{ref}' referenced in CSS not found",
                file=_sys.stderr,
            )
    return resources



def get_media_type(file_extension: str) -> str:
    """
    Determine MIME type from file extension.

    Args:
        file_extension: File extension including leading dot (e.g., '.jpg')

    Returns:
        MIME type (e.g., 'image/jpeg'), or 'application/octet-stream' for unknown types
    """
    _MEDIA_TYPES = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".svg": "image/svg+xml",
        ".ttf": "font/ttf",
        ".otf": "font/otf",
        ".woff": "font/woff",
        ".woff2": "font/woff2",
    }
    return _MEDIA_TYPES.get(file_extension.lower(), "application/octet-stream")


def collect_resources(
    references: List[str],
    source_dir: str,
) -> Tuple[List[Resource], List[str]]:
    """
    Collect referenced files from source directory.

    Args:
        references: List of filename base references (without extensions)
        source_dir: Directory to search for files

    Returns:
        Tuple of (found resources, missing references)

    Notes:
        - Searches for all files matching <reference>.* in source_dir
        - Emits a warning to stderr for missing references (not an error)
        - Assigns target_dir as "images/" for image types, "fonts/" for font types,
          "misc/" for others
        - Preserves original filename and extension
    """
    import sys
    import glob

    resources: List[Resource] = []
    missing: List[str] = []

    for ref in references:
        pattern = os.path.join(source_dir, ref + ".*")
        matches = glob.glob(pattern)

        if not matches:
            print(
                f"Warning: Referenced file '#{ref}' not found in source directory '{source_dir}'",
                file=sys.stderr,
            )
            missing.append(ref)
            continue

        for file_path in matches:
            filename = os.path.basename(file_path)
            ext = os.path.splitext(filename)[1].lower()
            media_type = get_media_type(ext)

            if media_type.startswith("image/"):
                target_dir = "images/"
            elif media_type.startswith("font/"):
                target_dir = "fonts/"
            else:
                target_dir = "misc/"

            resources.append(Resource(
                filename=filename,
                file_path=file_path,
                media_type=media_type,
                target_dir=target_dir,
            ))

    return resources, missing


# ---------------------------------------------------------------------------
# 7. EPUB Generator
# ---------------------------------------------------------------------------

def _heading_anchor(text: str, seen: dict) -> str:
    """
    Generate a unique URL-safe anchor id from heading text.
    Accented characters are decomposed and stripped to their ASCII base.
    Deduplicates by appending -2, -3 etc if the same base appears more than once.
    """
    # Decompose accented chars (NFD) then drop combining diacritical marks
    normalized = unicodedata.normalize('NFD', text.strip().lower())
    ascii_text = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    base = re.sub(r'[^a-zA-Z0-9]+', '-', ascii_text).strip('-')
    if not base:
        base = 'heading'
    count = seen.get(base, 0) + 1
    seen[base] = count
    return base if count == 1 else f"{base}-{count}"


def extract_headings(markdown: str) -> List[dict]:
    """
    Extract H2-H4 headings from markdown content, in order.

    Returns list of dicts: {level: int, text: str, anchor: str}
    """
    # Strip footnote definitions first
    md, _ = _extract_footnotes(markdown)
    seen: dict = {}
    result: List[dict] = []
    for line in md.split("\n"):
        m = re.match(r'^(#{2,4})\s+(.*)', line.strip())
        if m:
            level = len(m.group(1))
            raw_text = m.group(2).strip()
            # Strip inline markdown and HTML for display text
            clean = re.sub(r'\[\^[^\]]+\]', '', raw_text)   # footnote refs [^1]
            clean = re.sub(r'\*\*(.+?)\*\*', r'\1', clean)
            clean = re.sub(r'\*(.+?)\*', r'\1', clean)
            clean = re.sub(r'<[^>]+>', '', clean)
            clean = re.sub(r'\s*<br\s*/?>\s*', ' ', clean).strip()
            anchor = _heading_anchor(clean, seen)
            result.append({"level": level, "text": clean, "anchor": anchor})
    return result


def _roman_to_int(s: str) -> int:
    """Convert a lowercase Roman numeral string to an integer (e.g. 'xiv' → 14)."""
    vals = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}
    result, prev = 0, 0
    for ch in reversed(s.lower()):
        val = vals.get(ch, 0)
        result += val if val >= prev else -val
        prev = val
    return result


def _int_to_roman(n: int) -> str:
    """Convert a positive integer to a lowercase Roman numeral string (e.g. 14 → 'xiv')."""
    table = [
        (1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'),
        (100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'),
        (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i'),
    ]
    result = ''
    for value, numeral in table:
        while n >= value:
            result += numeral
            n -= value
    return result


_ROMAN_LABEL_RE = re.compile(r'^[ivxlcdm]+$')
_ARABIC_LABEL_RE = re.compile(r'^\d+$')


def _is_roman_label(s: str) -> bool:
    """Return True if *s* looks like a lowercase Roman numeral page label."""
    return bool(_ROMAN_LABEL_RE.match(s))


def _page_sort_key(label: str) -> tuple:
    """Sort key that places Roman numeral pages before Arabic pages."""
    if _ARABIC_LABEL_RE.match(label):
        return (1, int(label))
    return (0, _roman_to_int(label))


def _warn_missing_pages(page_list: List[Tuple[str, str]]) -> None:
    """
    Print a warning for any gaps in the page number sequences.

    Checks the Roman numeral sequence and the Arabic numeral sequence
    independently and reports missing labels on stderr.
    """
    import sys
    if not page_list:
        return

    roman_ints = sorted({_roman_to_int(label) for label, _ in page_list
                         if _is_roman_label(label)})
    arabic_ints = sorted({int(label) for label, _ in page_list
                          if _ARABIC_LABEL_RE.match(label)})

    if roman_ints:
        present = set(roman_ints)
        missing = [_int_to_roman(n)
                   for n in range(roman_ints[0], roman_ints[-1] + 1)
                   if n not in present]
        if missing:
            print(f"Warning: {len(missing)} missing page anchor(s): {missing}", file=sys.stderr)

    if arabic_ints:
        present = set(arabic_ints)
        missing_a = [n for n in range(arabic_ints[0], arabic_ints[-1] + 1)
                     if n not in present]
        if missing_a:
            print(f"Warning: {len(missing_a)} missing page anchor(s): {missing_a}", file=sys.stderr)


def _collect_page_anchors(markdown: str, chapter_filename: str) -> List[Tuple[str, str]]:
    """
    Scan markdown for ``<a id="pageN"></a>`` page-break markers and return a
    sorted list of ``(page_label, chapter_filename)`` pairs.

    *page_label* is a string — either an Arabic numeral (``"42"``) or a
    lowercase Roman numeral (``"xiv"``).  Accepts both double- and
    single-quoted id attributes and optional whitespace around ``></a>``.
    """
    pattern = re.compile(
        r'<a\s+id=["\']page(\d+|[ivxlcdm]+)["\']\s*>\s*</a>', re.IGNORECASE
    )
    return sorted(
        {(m.group(1).lower(), chapter_filename) for m in pattern.finditer(markdown)},
        key=lambda t: _page_sort_key(t[0]),
    )


def _convert_page_anchor_tags(markdown: str) -> str:
    """
    Replace ``<a id="pageN"></a>`` markers with proper EPUB 3 pagebreak spans.

        <span id="pageN" epub:type="pagebreak" role="doc-pagebreak" aria-label="N"></span>

    Handles both Arabic numerals (``page42``) and lowercase Roman numerals
    (``pagexiv``).
    """
    def _replace(m: re.Match) -> str:
        n = m.group(1).lower()
        return (
            f'<span id="page{n}" epub:type="pagebreak"'
            f' role="doc-pagebreak" aria-label="{n}"></span>'
        )

    return re.sub(
        r'<a\s+id=["\']page(\d+|[ivxlcdm]+)["\']\s*>\s*</a>',
        _replace,
        markdown,
        flags=re.IGNORECASE,
    )


def _convert_markdown_to_xhtml_with_anchors(markdown: str) -> str:
    """
    Same as convert_markdown_to_xhtml but adds id attributes to H2-H4 headings
    and converts ``<a id="pageN"></a>`` markers to EPUB 3 pagebreak spans.
    """
    # Normalize line endings
    markdown = markdown.replace("\r\n", "\n").replace("\r", "\n")

    # Convert page-break anchor shorthand before block processing so the spans
    # are protected by _protect_html and pass through inline conversion intact.
    markdown = _convert_page_anchor_tags(markdown)
    markdown, footnotes = _extract_footnotes(markdown)
    lines = markdown.split("\n")

    blocks: List[List[str]] = []
    current_block: List[str] = []
    for line in lines:
        if line.strip() == "":
            if current_block:
                blocks.append(current_block)
                current_block = []
        else:
            current_block.append(line)
    if current_block:
        blocks.append(current_block)

    output_parts: List[str] = []
    dropcap_count = 0
    all_label_order: List[str] = []
    seen_anchors: dict = {}
    _CLASS_HINT_RE = re.compile(r'^(\.[a-zA-Z][a-zA-Z0-9_-]*)+$')

    for block in blocks:
        first_line = block[0]
        if first_line.strip() == "---":
            continue

        extra_class: Optional[str] = None
        class_hint_match = _CLASS_HINT_RE.match(first_line.strip())
        if class_hint_match:
            extra_class = " ".join(c for c in first_line.strip().split(".") if c)
            block = block[1:]
            if not block:
                continue
            first_line = block[0]

        heading_match = re.match(r'^(#{1,6})\s+(.*)', first_line)
        if heading_match and len(block) == 1:
            level = len(heading_match.group(1))
            heading_text = heading_match.group(2)
            heading_html = _convert_inline(heading_text)
            if extra_class:
                cls_attr = f' class="{extra_class}"'
            else:
                cls_attr = ""
            # Add id anchor to H2-H4 for TOC linking
            if 2 <= level <= 4:
                # Strip footnote refs from the raw text first (before inline conversion),
                # matching what extract_headings() does, so anchors stay in sync with TOC.
                anchor_text = re.sub(r'\[\^[^\]]+\]', '', heading_text)
                anchor_html = _convert_inline(anchor_text)
                clean = re.sub(r'<[^>]+>', '', anchor_html)
                clean = re.sub(r'\s*<br\s*/?>\s*', ' ', clean).strip()
                anchor = _heading_anchor(clean, seen_anchors)
                output_parts.append(f'<h{level}{cls_attr} id="{anchor}">{heading_html}</h{level}>')
            else:
                output_parts.append(f'<h{level}{cls_attr}>{heading_html}</h{level}>')
            continue

        if _is_blockquote_block(block):
            output_parts.append(_convert_blockquote_block(block, footnotes, all_label_order, extra_class))
            continue

        if _is_table_block(block):
            output_parts.append(_convert_table_block(block))
            continue

        if _is_list_block(block):
            output_parts.append(_convert_list_block(block, footnotes, all_label_order))
            continue

        suppress_dropcap = block[0].startswith(" ")
        para_lines: List[str] = []
        for line in block:
            processed = _convert_inline_with_footnotes(
                line.lstrip(" ") if suppress_dropcap else line, footnotes, all_label_order)
            para_lines.append(processed)

        if len(para_lines) > 1:
            para_text = "<br />\n".join(para_lines)
        else:
            para_text = para_lines[0] if para_lines else ""

        if extra_class:
            p_element = f'<p class="{extra_class}">{para_text}</p>'
        elif suppress_dropcap:
            p_element = f"<p>{para_text}</p>"
        else:
            p_element = apply_dropcap(para_text, dropcap_count)
        if 'class="fl"' in p_element:
            dropcap_count += 1
            output_parts.append("")
        output_parts.append(p_element)

    fn_section = _render_footnote_section(footnotes, all_label_order)
    if fn_section:
        output_parts.append('<p class="hr"></p>')
        output_parts.append(fn_section)

    return "\n".join(output_parts)


def generate_book_css() -> str:
    """
    Generate book.css stylesheet.

    Returns:
        CSS content for ebook styling
    """
    return """\
body {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1em;
    line-height: 1.6;
    margin: 1em 2em;
}

h1 {
    font-size: 2em;
    margin-top: 1.5em;
    margin-bottom: 0.5em;
}

h2 {
    font-size: 1.6em;
    margin-top: 1.2em;
    margin-bottom: 0.4em;
}

h3 {
    font-size: 1.3em;
    margin-top: 1em;
    margin-bottom: 0.3em;
}

h4 {
    font-size: 1.1em;
    margin-top: 0.8em;
    margin-bottom: 0.3em;
}

h5 {
    font-size: 1em;
    margin-top: 0.8em;
    margin-bottom: 0.3em;
}

h6 {
    font-size: 0.9em;
    margin-top: 0.8em;
    margin-bottom: 0.3em;
}

p {
    text-indent: 1.5em;
    margin-top: 0;
    margin-bottom: 0.5em;
}

nav ol {
    list-style-type: none;
    padding-left: 0;
}

nav ol li {
    margin: 0.4em 0;
}

nav ol li a {
    text-decoration: none;
}

img {
    max-width: 100%;
    height: auto;
}
"""


def generate_cover_xhtml(cover_image_filename: str, css_path: str) -> str:
    """
    Generate cover.xhtml — a simple page displaying the cover image.

    Args:
        cover_image_filename: Filename of the cover image (e.g. "cover.jpg")
        css_path: Relative path to the CSS file

    Returns:
        Valid XHTML 1.1 document with a centred cover image
    """
    ext = os.path.splitext(cover_image_filename)[1].lower()
    media_type = get_media_type(ext)
    if media_type.startswith("image/"):
        target_dir = "images/"
    else:
        target_dir = "misc/"
    img_src = escape_xml_chars(target_dir + cover_image_filename)
    alt = escape_xml_chars(cover_image_filename)
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">\n'
        '<head>\n'
        '  <title>Cover</title>\n'
        '  <meta charset="utf-8"/>\n'
        f'  <link rel="stylesheet" href="{css_path}" type="text/css"/>\n'
        '</head>\n'
        '<body>\n'
        f'  <div style="text-align:center;">'
        f'<img src="{img_src}" alt="{alt}" style="max-width:100%;"/>'
        f'</div>\n'
        '</body>\n'
        '</html>'
    )


def generate_xhtml_file(chapter: Chapter, css_path: str) -> str:
    """
    Generate XHTML file content for a chapter.

    Args:
        chapter: Chapter object with raw markdown content
        css_path: Relative path to CSS file

    Returns:
        Valid XHTML 1.1 document
    """
    body_content = _convert_markdown_to_xhtml_with_anchors(chapter.content)
    title = escape_xml_chars(chapter.title)

    # Wrap contents page in a dedicated div for CSS targeting
    stem = os.path.splitext(chapter.filename)[0]
    if stem == "contents":
        body_content = f'<div class="contents">\n{body_content}\n</div>'

    style_attr = ""
    if chapter.body_style:
        style_attr = f' style="{escape_xml_chars(chapter.body_style)}"'

    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">\n'
        '<head>\n'
        f'  <title>{title}</title>\n'
        '  <meta charset="utf-8"/>\n'
        f'  <link rel="stylesheet" href="{css_path}" type="text/css"/>\n'
        '</head>\n'
        f'<body class="{stem}"{style_attr}>\n'
        f'{body_content}\n'
        '</body>\n'
        '</html>'
    )


def generate_container_xml() -> str:
    """
    Generate META-INF/container.xml.

    Returns:
        Valid container XML pointing to content.opf
    """
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0"'
        ' xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '  <rootfiles>\n'
        '    <rootfile full-path="OEBPS/content.opf"'
        ' media-type="application/oebps-package+xml"/>\n'
        '  </rootfiles>\n'
        '</container>'
    )


def generate_content_opf(
    metadata: EPUBMetadata,
    chapters: List[Chapter],
    resources: List[Resource],
) -> str:
    """
    Generate content.opf package document.

    Args:
        metadata: EPUB metadata (title, author, etc.)
        chapters: List of chapters
        resources: List of external resources

    Returns:
        Valid OPF 3.0 XML document
    """
    lines: List[str] = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append(
        '<package version="3.0" xmlns="http://www.idpf.org/2007/opf"'
        f' unique-identifier="BookId">'
    )

    # --- metadata ---
    lines.append('  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/"'
                 ' xmlns:opf="http://www.idpf.org/2007/opf">')
    lines.append(f'    <dc:title>{escape_xml_chars(metadata.title)}</dc:title>')
    lines.append(f'    <dc:language>{escape_xml_chars(metadata.language)}</dc:language>')
    lines.append(f'    <dc:identifier id="BookId">{escape_xml_chars(metadata.identifier)}</dc:identifier>')
    if metadata.author:
        lines.append(f'    <dc:creator>{escape_xml_chars(metadata.author)}</dc:creator>')
    if metadata.date:
        lines.append(f'    <dc:date>{escape_xml_chars(metadata.date)}</dc:date>')
    lines.append(f'    <meta property="dcterms:modified">{escape_xml_chars(metadata.date)}T00:00:00Z</meta>')
    if metadata.publisher:
        lines.append(f'    <dc:publisher>{escape_xml_chars(metadata.publisher)}</dc:publisher>')
    if metadata.subject:
        lines.append(f'    <dc:subject>{escape_xml_chars(metadata.subject)}</dc:subject>')
    if metadata.description:
        lines.append(f'    <dc:description>{escape_xml_chars(metadata.description)}</dc:description>')
    if metadata.cover:
        safe_cover_id = re.sub(r'[^a-zA-Z0-9_-]', '-', metadata.cover)
        lines.append(f'    <meta name="cover" content="res-{safe_cover_id}"/>')
    lines.append('  </metadata>')

    # --- manifest ---
    lines.append('  <manifest>')
    # cover.xhtml — first entry, linear="no" (only when cover image is set)
    if metadata.cover:
        lines.append('    <item id="cover-page" href="cover.xhtml" media-type="application/xhtml+xml"/>')
    # book.css (or custom css)
    css_filename = os.path.basename(metadata.css) if metadata.css else "book.css"
    lines.append(f'    <item id="book-css" href="{css_filename}" media-type="text/css"/>')
    # toc.ncx
    lines.append('    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>')
    # toc.xhtml
    lines.append('    <item id="toc" href="toc.xhtml" media-type="application/xhtml+xml" properties="nav"/>')
    # chapters
    for chapter in chapters:
        item_id = f"chapter-{chapter.order}"
        lines.append(
            f'    <item id="{item_id}" href="{escape_xml_chars(chapter.filename)}"'
            f' media-type="application/xhtml+xml"/>'
        )
    # resources
    for resource in resources:
        # Build a safe unique ID from the filename
        safe_id = re.sub(r'[^a-zA-Z0-9_-]', '-', resource.filename)
        href = escape_xml_chars(resource.target_dir + resource.filename)
        cover_attr = ""
        if metadata.cover and resource.filename == metadata.cover:
            cover_attr = ' properties="cover-image"'
        lines.append(
            f'    <item id="res-{safe_id}" href="{href}"'
            f' media-type="{resource.media_type}"{cover_attr}/>'
        )
    lines.append('  </manifest>')

    # --- spine ---
    lines.append('  <spine toc="ncx">')
    if metadata.cover:
        lines.append('    <itemref idref="cover-page" linear="no"/>')
    for chapter in chapters:
        lines.append(f'    <itemref idref="chapter-{chapter.order}"/>')
    lines.append('  </spine>')

    # --- guide ---
    lines.append('  <guide>')
    lines.append('    <reference type="toc" title="Table of Contents" href="toc.xhtml"/>')
    lines.append('  </guide>')

    lines.append('</package>')
    return "\n".join(lines)


def generate_toc_ncx(
    metadata: EPUBMetadata,
    chapters: List[Chapter],
) -> str:
    """
    Generate toc.ncx navigation file with nested navPoints for H2-H4 headings.
    """
    def _nav_points(headings: List[dict], filename: str, play_order_ref: List[int], indent: str) -> List[str]:
        parts = []
        i = 0
        while i < len(headings):
            h = headings[i]
            n = play_order_ref[0]
            play_order_ref[0] += 1
            src = f"{escape_xml_chars(filename)}#{h['anchor']}"
            label = escape_xml_chars(h['text'])
            children = []
            j = i + 1
            while j < len(headings) and headings[j]["level"] > h["level"]:
                children.append(headings[j])
                j += 1
            parts.append(f'{indent}<navPoint id="navpoint-h{n}" playOrder="{n}">')
            parts.append(f'{indent}  <navLabel><text>{label}</text></navLabel>')
            parts.append(f'{indent}  <content src="{src}"/>')
            if children:
                parts.extend(_nav_points(children, filename, play_order_ref, indent + "  "))
            parts.append(f'{indent}</navPoint>')
            i = j
        return parts

    lines: List[str] = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append(
        '<!DOCTYPE ncx PUBLIC "-//NISO//DTD ncx 2005-1//EN"'
        ' "http://www.daisy.org/z3986/2005/ncx-2005-1.dtd">'
    )
    lines.append('<ncx version="2005-1" xmlns="http://www.daisy.org/z3986/2005/ncx/">')
    lines.append('  <head>')
    lines.append(f'    <meta name="dtb:uid" content="{escape_xml_chars(metadata.identifier)}"/>')
    # Compute actual depth: 1 (chapters only) + levels of H2/H3/H4 actually used
    max_heading_level = 1  # chapters are level 1
    for chapter in chapters:
        for h in extract_headings(chapter.content):
            # H2 → depth 2, H3 → depth 3, H4 → depth 4
            depth = h["level"]  # already 2-4
            if depth > max_heading_level:
                max_heading_level = depth
    lines.append(f'    <meta name="dtb:depth" content="{max_heading_level}"/>')
    lines.append('    <meta name="dtb:totalPageCount" content="0"/>')
    lines.append('    <meta name="dtb:maxPageNumber" content="0"/>')
    lines.append('  </head>')
    lines.append(f'  <docTitle><text>{escape_xml_chars(metadata.title)}</text></docTitle>')
    lines.append('  <navMap>')
    play_order = [1]
    if metadata.cover:
        n = play_order[0]; play_order[0] += 1
        lines.append(f'    <navPoint id="navpoint-cover" playOrder="{n}">')
        lines.append('      <navLabel><text>COVER</text></navLabel>')
        lines.append('      <content src="cover.xhtml"/>')
        lines.append('    </navPoint>')
    for chapter in chapters:
        n = play_order[0]; play_order[0] += 1
        lines.append(f'    <navPoint id="navpoint-c{chapter.order}" playOrder="{n}">')
        lines.append(f'      <navLabel><text>{escape_xml_chars(chapter.title.upper())}</text></navLabel>')
        lines.append(f'      <content src="{escape_xml_chars(chapter.filename)}"/>')
        headings = extract_headings(chapter.content)
        if headings:
            lines.extend(_nav_points(headings, chapter.filename, play_order, "      "))
        lines.append('    </navPoint>')
    lines.append('  </navMap>')
    lines.append('</ncx>')
    return "\n".join(lines)


def generate_toc_xhtml(
    chapters: List[Chapter],
    css_path: str,
    metadata: "EPUBMetadata" = None,
    page_list: Optional[List[Tuple[str, str]]] = None,
) -> str:
    """
    Generate toc.xhtml table of contents with nested headings.

    Top level = chapters; H2 = second level; H3 = third; H4 = fourth.
    When *page_list* is supplied (a sorted list of ``(page_label,
    chapter_filename)`` pairs, where *page_label* is an Arabic or lowercase
    Roman numeral string), a ``<nav epub:type="page-list">`` element
    is appended so Kindle and other readers can display print page numbers.
    H2-H4 headings link to id anchors inside the chapter XHTML file.
    """
    def _build_nested_ol(headings: List[dict], filename: str, indent: int) -> List[str]:
        """Recursively build nested <ol> for a list of heading dicts."""
        pad = "  " * indent
        parts = [f"{pad}<ol>"]
        i = 0
        while i < len(headings):
            h = headings[i]
            href = f"{escape_xml_chars(filename)}#{h['anchor']}"
            title = escape_xml_chars(h['text'])
            # Collect direct children: next headings of strictly higher level
            children = []
            j = i + 1
            while j < len(headings) and headings[j]["level"] > h["level"]:
                children.append(headings[j])
                j += 1
            if children:
                parts.append(f"{pad}  <li>")
                parts.append(f'{pad}    <a href="{href}">{title}</a>')
                parts.extend(_build_nested_ol(children, filename, indent + 2))
                parts.append(f"{pad}  </li>")
                i = j
            else:
                parts.append(f'{pad}  <li><a href="{href}">{title}</a></li>')
                i += 1
        parts.append(f"{pad}</ol>")
        return parts

    lines: List[str] = []
    lines.append('<?xml version="1.0" encoding="utf-8"?>')
    lines.append('<!DOCTYPE html>')
    lines.append('<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">')
    lines.append('<head>')
    lines.append('  <title>Table of Contents</title>')
    lines.append('  <meta charset="utf-8"/>')
    lines.append(f'  <link rel="stylesheet" href="{css_path}" type="text/css"/>')
    lines.append('</head>')
    lines.append('<body>')
    lines.append('  <nav epub:type="toc" xmlns:epub="http://www.idpf.org/2007/ops">')
    lines.append('    <ol>')
    if metadata and metadata.cover:
        lines.append('      <li><a href="cover.xhtml">COVER</a></li>')
    for chapter in chapters:
        href = escape_xml_chars(chapter.filename)
        title = escape_xml_chars(chapter.title.upper())
        headings = extract_headings(chapter.content)
        if headings:
            lines.append('      <li>')
            lines.append(f'        <a href="{href}">{title}</a>')
            lines.extend(_build_nested_ol(headings, chapter.filename, 4))
            lines.append('      </li>')
        else:
            lines.append(f'      <li><a href="{href}">{title}</a></li>')
    lines.append('    </ol>')
    lines.append('  </nav>')

    # Optional page-list nav for Kindle Real Page Numbers
    if page_list:
        lines.append('  <nav epub:type="page-list" hidden="" xmlns:epub="http://www.idpf.org/2007/ops">')
        lines.append('    <ol>')
        for label, chapter_filename in sorted(page_list, key=lambda t: _page_sort_key(t[0])):
            safe_href = escape_xml_chars(f"{chapter_filename}#page{label}")
            lines.append(f'      <li><a href="{safe_href}">{label}</a></li>')
        lines.append('    </ol>')
        lines.append('  </nav>')

    lines.append('</body>')
    lines.append('</html>')
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 8. Package Builder
# ---------------------------------------------------------------------------

def create_epub_package(
    output_path: str,
    chapters: List[Chapter],
    resources: List[Resource],
    metadata: EPUBMetadata,
) -> None:
    """
    Create EPUB 3 ZIP archive.

    Args:
        output_path: Path for output .epub file
        chapters: List of chapters
        resources: List of external resources
        metadata: EPUB metadata

    Raises:
        IOError: If package creation fails

    Structure:
        mimetype (uncompressed, first file)
        META-INF/
            container.xml
        OEBPS/
            content.opf
            toc.ncx
            toc.xhtml
            book.css
            chapter1.xhtml
            ...
            images/
            fonts/
    """
    try:
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            # mimetype MUST be first and UNCOMPRESSED
            zf.writestr(
                zipfile.ZipInfo("mimetype"),
                "application/epub+zip",
                compress_type=zipfile.ZIP_STORED,
            )

            # META-INF/container.xml
            zf.writestr("META-INF/container.xml", generate_container_xml())

            # OEBPS content files
            zf.writestr("OEBPS/content.opf", generate_content_opf(metadata, chapters, resources))
            zf.writestr("OEBPS/toc.ncx", generate_toc_ncx(metadata, chapters))

            # Determine CSS filename and content
            if metadata.css:
                css_filename = os.path.basename(metadata.css)
                try:
                    with open(metadata.css, "r", encoding="utf-8") as css_fh:
                        css_content = css_fh.read()
                    # Rewrite bare font url() references to include the fonts/ prefix
                    # e.g. url("flash.ttf") → url("fonts/flash.ttf")
                    def _fix_font_url(m: re.Match) -> str:
                        ref = m.group(1).strip('\'"')
                        ext = os.path.splitext(ref)[1].lower()
                        if ext in ('.ttf', '.otf', '.woff', '.woff2'):
                            basename = os.path.basename(ref)
                            if not ref.startswith('fonts/'):
                                return m.group(0).replace(ref, f'fonts/{basename}')
                        return m.group(0)
                    css_content = re.sub(r'url\(([^)]+)\)', _fix_font_url, css_content)
                except Exception:
                    css_content = generate_book_css()
                    css_filename = "book.css"
            else:
                css_filename = "book.css"
                css_content = generate_book_css()

            # Collect page anchors from all chapters for the page-list nav
            page_list: List[Tuple[str, str]] = []
            for chapter in chapters:
                page_list.extend(_collect_page_anchors(chapter.content, chapter.filename))
            page_list.sort(key=lambda t: _page_sort_key(t[0]))

            if page_list:
                _warn_missing_pages(page_list)

            zf.writestr(f"OEBPS/toc.xhtml", generate_toc_xhtml(chapters, css_filename, metadata, page_list or None))
            zf.writestr(f"OEBPS/{css_filename}", css_content)
            # Cover page XHTML (only when a cover image is specified)
            if metadata.cover:
                zf.writestr("OEBPS/cover.xhtml", generate_cover_xhtml(metadata.cover, css_filename))

            # Chapter XHTML files
            for chapter in chapters:
                zf.writestr(f"OEBPS/{chapter.filename}", generate_xhtml_file(chapter, css_filename))

            # Resource files
            for resource in resources:
                arc_path = f"OEBPS/{resource.target_dir}{resource.filename}"
                zf.write(resource.file_path, arc_path)

    except Exception as exc:
        raise IOError(f"Failed to create EPUB package at '{output_path}': {exc}") from exc


# ---------------------------------------------------------------------------
# 9. Validator
# ---------------------------------------------------------------------------

def validate_xml(xml_content: str) -> Tuple[bool, Optional[str]]:
    """
    Validate XML well-formedness.

    Args:
        xml_content: XML document content

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Strip DOCTYPE lines that ElementTree cannot handle
    lines = [ln for ln in xml_content.splitlines() if not ln.strip().startswith("<!DOCTYPE")]
    cleaned = "\n".join(lines)
    try:
        ET.fromstring(cleaned)
        return (True, None)
    except ET.ParseError as exc:
        return (False, str(exc))


def validate_epub_structure(epub_path: str) -> Tuple[bool, List[str]]:
    """
    Validate EPUB package structure.

    Args:
        epub_path: Path to .epub file

    Returns:
        Tuple of (is_valid, list of validation errors)

    Checks:
        - mimetype file exists and is first
        - mimetype content is exactly "application/epub+zip"
        - container.xml exists and is valid XML
        - content.opf exists and is valid XML
        - All manifest items exist in the ZIP
    """
    errors: List[str] = []

    try:
        with zipfile.ZipFile(epub_path, "r") as zf:
            names = zf.namelist()

            # 1. mimetype must exist and be the first file
            if not names or names[0] != "mimetype":
                errors.append("mimetype file is missing or is not the first file in the archive")
            else:
                # 2. mimetype content must be exactly "application/epub+zip"
                content = zf.read("mimetype").decode("utf-8")
                if content != "application/epub+zip":
                    errors.append(
                        f"mimetype content is '{content}', expected 'application/epub+zip'"
                    )

            # 3. META-INF/container.xml must exist and be valid XML
            if "META-INF/container.xml" not in names:
                errors.append("META-INF/container.xml is missing")
            else:
                container_xml = zf.read("META-INF/container.xml").decode("utf-8")
                valid, err = validate_xml(container_xml)
                if not valid:
                    errors.append(f"META-INF/container.xml is not valid XML: {err}")

            # 4. OEBPS/content.opf must exist and be valid XML
            if "OEBPS/content.opf" not in names:
                errors.append("OEBPS/content.opf is missing")
            else:
                opf_xml = zf.read("OEBPS/content.opf").decode("utf-8")
                valid, err = validate_xml(opf_xml)
                if not valid:
                    errors.append(f"OEBPS/content.opf is not valid XML: {err}")
                else:
                    # 5. All manifest items referenced in content.opf must exist in the ZIP
                    try:
                        root = ET.fromstring(opf_xml)
                        ns = {"opf": "http://www.idpf.org/2007/opf"}
                        for item in root.findall(".//opf:item", ns):
                            href = item.get("href")
                            if href:
                                arc_path = f"OEBPS/{href}"
                                if arc_path not in names:
                                    errors.append(
                                        f"Manifest item '{href}' referenced in content.opf"
                                        f" does not exist in the archive"
                                    )
                    except ET.ParseError:
                        pass  # already reported above

    except zipfile.BadZipFile as exc:
        errors.append(f"Not a valid ZIP/EPUB file: {exc}")
    except Exception as exc:
        errors.append(f"Unexpected error validating EPUB: {exc}")

    return (len(errors) == 0, errors)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]) or 0)
