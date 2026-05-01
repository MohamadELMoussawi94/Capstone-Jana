from docx import Document
from langchain_core.tools import tool

from logger import get_logger

log = get_logger("tools")

DOC_PATH = r"Jana Hajj Omar - MSBA Capstone Report - 201903888 - Spring2026.docx"
HEADING_STYLES = {"Heading 1", "Heading 2", "Thesis-Heading"}


def _load_sections() -> dict[str, str]:
    """Parse the Word document into a {section_title: content} dict."""
    log.info("Loading Word document: %s", DOC_PATH)
    doc = Document(DOC_PATH)
    sections: dict[str, str] = {}
    current_section: str | None = None

    for p in doc.paragraphs:
        if p.style.name in HEADING_STYLES and p.text.strip():
            current_section = p.text.strip()
            sections[current_section] = ""
        elif current_section and p.text.strip():
            sections[current_section] += p.text.strip() + "\n"

    log.info("Parsed %d sections from document", len(sections))
    for title in sections:
        log.debug("  Section: %s (%d chars)", title, len(sections[title]))
    return sections


# Load once at import time so both tools share the same parsed data
_SECTIONS: dict[str, str] = _load_sections()


# Expose TOC as a plain string for system prompt injection (saves an API call)
def get_table_of_contents_text() -> str:
    """Return the TOC as a numbered string — NOT a tool, used in the system prompt."""
    toc = list(_SECTIONS.keys())
    return "\n".join(f"{i + 1}. {title}" for i, title in enumerate(toc))


@tool
def read_section(section_title: str) -> str:
    """
    Returns the full text content of a specific section from the capstone report.

    Args:
        section_title: The exact section title as it appears in the table of contents.
                       Use get_table_of_contents first to get the exact titles.
    """
    log.info("Tool called: read_section('%s')", section_title)

    # Exact match first
    if section_title in _SECTIONS:
        content = _SECTIONS[section_title]
        log.debug("Exact match found — %d chars", len(content))
        return f"=== {section_title} ===\n{content}" if content else f"Section '{section_title}' exists but has no text content."

    # Case-insensitive fallback
    lower_map = {k.lower(): k for k in _SECTIONS}
    canonical = lower_map.get(section_title.lower())
    if canonical:
        content = _SECTIONS[canonical]
        log.warning("Case-insensitive fallback: '%s' → '%s'", section_title, canonical)
        return f"=== {canonical} ===\n{content}" if content else f"Section '{canonical}' exists but has no text content."

    log.error("Section NOT FOUND: '%s'", section_title)
    available = ", ".join(f'"{t}"' for t in _SECTIONS)
    return f"Section '{section_title}' not found. Available sections: {available}"
