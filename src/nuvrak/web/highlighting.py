"""Syntax highlighting, snippet header stripping, and Markdown rendering."""

from __future__ import annotations

import ast
import html
import re
from functools import lru_cache

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

SUFFIX_LANGUAGE_MAP = {
    ".py": "python",
    ".sql": "sql",
    ".md": "markdown",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".sh": "bash",
}

PYGMENTS_STYLE = "github-dark"


class _LineSpanHtmlFormatter(HtmlFormatter):
    """Pygments HTML formatter that wraps each line in a class-based span."""

    def _wrap_linespans(self, inner):
        for is_code, line in inner:
            if is_code:
                yield 1, f'<span class="code-line">{line}</span>'
            else:
                yield 0, line


def get_language_for_suffix(suffix: str) -> str:
    """Map a file extension to a Pygments lexer name."""

    return SUFFIX_LANGUAGE_MAP.get(suffix.lower(), "text")


def strip_snippet_header(content: str, suffix: str) -> str:
    """Remove the Nuvrak metadata docstring or block comment from a snippet."""

    normalized_suffix = suffix.lower()

    if normalized_suffix == ".py":
        try:
            module = ast.parse(content)
        except SyntaxError:
            return content

        if (
            module.body
            and isinstance(module.body[0], ast.Expr)
            and isinstance(module.body[0].value, ast.Constant)
            and isinstance(module.body[0].value.value, str)
            and module.body[0].end_lineno is not None
        ):
            lines = content.splitlines()
            body = "\n".join(lines[module.body[0].end_lineno :]).lstrip("\r\n").rstrip()
            return f"{body}\n" if body else ""

        return content

    if normalized_suffix == ".sql":
        match = re.match(r"\s*/\*.*?\*/", content, re.DOTALL)
        if match:
            body = content[match.end() :].lstrip("\r\n").rstrip()
            return f"{body}\n" if body else ""

    return content


def _resolve_lexer(language: str):
    if not language or language == "text":
        return TextLexer()
    try:
        return get_lexer_by_name(language, stripall=False)
    except ClassNotFound:
        return TextLexer()


def highlight_code(
    code: str,
    language: str = "text",
    *,
    line_numbers: bool = True,
) -> str:
    """Render code as syntax-highlighted HTML inside semantic pre/code tags."""

    lexer = _resolve_lexer(language)
    css_class = "codehilite with-line-numbers" if line_numbers else "codehilite"
    formatter = _LineSpanHtmlFormatter(
        style=PYGMENTS_STYLE,
        cssclass=css_class,
        linespans="line",
        wrapcode=True,
    )
    return highlight(code, lexer, formatter)


@lru_cache(maxsize=1)
def get_pygments_css() -> str:
    """Generate the Pygments token CSS rules for the configured dark theme."""

    formatter = HtmlFormatter(style=PYGMENTS_STYLE, cssclass="codehilite")
    return formatter.get_style_defs(".codehilite")


def _render_md_fence(renderer, tokens, idx, options, env) -> str:
    token = tokens[idx]
    info = token.info.strip()
    language = info.split()[0] if info else "text"
    raw_code = token.content
    highlighted = highlight_code(raw_code, language, line_numbers=False)
    escaped_lang = html.escape(language)
    escaped_raw = html.escape(raw_code, quote=True)
    return (
        '<div class="md-code-block">'
        '<div class="md-code-toolbar">'
        f'<span class="md-code-lang">{escaped_lang}</span>'
        f'<button type="button" class="btn-copy md-copy-btn" data-copy-text="{escaped_raw}">'
        '<span class="copy-label">Copy</span>'
        "</button>"
        "</div>"
        f"{highlighted}"
        "</div>\n"
    )


@lru_cache(maxsize=1)
def _build_markdown_renderer() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": False, "linkify": False}).enable("table")
    md.add_render_rule("fence", _render_md_fence)
    return md


def render_markdown(content: str) -> str:
    """Render Markdown cheatsheet content with syntax-highlighted copyable code blocks."""

    return _build_markdown_renderer().render(content)
