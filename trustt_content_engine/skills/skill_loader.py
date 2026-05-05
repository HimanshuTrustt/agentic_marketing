from __future__ import annotations
import re
from pathlib import Path


def _strip_frontmatter(content: str) -> str:
    """Remove YAML frontmatter (between --- delimiters) from a skill file."""
    stripped = re.sub(r'^---\s*\n.*?\n---\s*\n', '', content, count=1, flags=re.DOTALL)
    return stripped.strip()


def _extract_sections(content: str, section_names: list[str]) -> str:
    """Extract specific H2/H3 sections from markdown content by name."""
    lines = content.split('\n')
    extracted = []
    current_section: list[str] = []
    capturing = False
    capture_depth = 0

    for line in lines:
        heading_match = re.match(r'^(#{1,4})\s+(.+)$', line)
        if heading_match:
            depth = len(heading_match.group(1))
            title = heading_match.group(2).strip()

            if capturing:
                # Stop if we hit same-level or higher heading
                if depth <= capture_depth:
                    extracted.append('\n'.join(current_section))
                    current_section = []
                    capturing = False

            # Check if this heading matches any requested section
            if any(name.lower() in title.lower() for name in section_names):
                capturing = True
                capture_depth = depth
                current_section = [line]
                continue

        if capturing:
            current_section.append(line)

    if capturing and current_section:
        extracted.append('\n'.join(current_section))

    return '\n\n'.join(extracted).strip()


def load_skill(skill_name: str, skills_dir: Path,
               sections: list[str] | None = None) -> str:
    """
    Load a skill markdown file, strip frontmatter, and optionally extract sections.
    Returns empty string if skill not found.
    """
    skill_path = skills_dir / skill_name / 'SKILL.md'
    if not skill_path.exists():
        return f"[Skill '{skill_name}' not found at {skill_path}]"

    raw = skill_path.read_text(encoding='utf-8')
    content = _strip_frontmatter(raw)

    if sections:
        extracted = _extract_sections(content, sections)
        return extracted if extracted else content[:3000]  # fallback to first 3000 chars

    return content


SKILL_CONFIGS: dict[str, list[str]] = {
    "copywriting": [
        "Copywriting Principles",
        "Clarity Over Cleverness",
        "Benefits Over Features",
        "Specificity Over Vagueness",
        "Customer Language",
        "Voice",
        "Tone",
    ],
    "ai-seo": [
        "Structure",
        "Authority",
        "Pillar 1",
        "Pillar 2",
        "Formatting",
        "Definition",
        "Paragraph",
    ],
    "cold-email": [
        "Writing Principles",
        "Voice",
        "Tone",
        "Structure",
        "Subject Line",
        "What to Avoid",
        "Opening",
        "CTA",
        "C-suite",
    ],
    "social-content": [
        "Hook",
        "LinkedIn",
        "Thought Leadership",
        "Format",
        "What Not",
        "Avoid",
    ],
}


def load_skills_for_article(skills_dir: Path) -> str:
    """Load copywriting + ai-seo guidance for article writing."""
    copywriting = load_skill("copywriting", skills_dir, SKILL_CONFIGS["copywriting"])
    ai_seo = load_skill("ai-seo", skills_dir, SKILL_CONFIGS["ai-seo"])

    parts = []
    if copywriting:
        parts.append("## Copywriting Standards\n\n" + copywriting)
    if ai_seo:
        parts.append("## AI-Optimized Content Structure\n\n" + ai_seo)
    return "\n\n---\n\n".join(parts)


def load_skills_for_email(skills_dir: Path) -> str:
    """Load cold-email guidance for email writing."""
    return load_skill("cold-email", skills_dir, SKILL_CONFIGS["cold-email"])


def load_skills_for_linkedin(skills_dir: Path) -> str:
    """Load social-content guidance for LinkedIn post writing."""
    return load_skill("social-content", skills_dir, SKILL_CONFIGS["social-content"])
