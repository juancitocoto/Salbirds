"""
Claude-powered content generation engine.
Streams responses and saves outputs to the /output directory.
"""
import os
import re
import time
from datetime import datetime
from pathlib import Path

import anthropic
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.spinner import Spinner
from rich.text import Text

from agent.models import (
    BookFormatterConfig,
    BrandProfile,
    ContentType,
    GoogleAdsConfig,
    LandingPageConfig,
    PersonalBrandingConfig,
    SocialMediaConfig,
)
from agent.prompts import (
    book_formatter_analysis_prompt,
    google_ads_prompt,
    landing_page_prompt,
    personal_branding_prompt,
    social_media_ads_prompt,
)

console = Console()
OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 8096


def _get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        console.print(
            "[bold red]Error:[/bold red] ANTHROPIC_API_KEY environment variable not set.\n"
            "  Set it with: [bold]export ANTHROPIC_API_KEY=your-key-here[/bold]"
        )
        raise SystemExit(1)
    return anthropic.Anthropic(api_key=api_key)


def _save_output(content: str, content_type: ContentType, brand_name: str) -> Path:
    """Save generated content to the output directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = re.sub(r"[^\w\-]", "_", brand_name.lower())
    ext = "html" if content_type == ContentType.LANDING_PAGE else "md"
    filename = f"{content_type.value}_{safe_name}_{timestamp}.{ext}"
    filepath = OUTPUT_DIR / filename
    filepath.write_text(content, encoding="utf-8")
    return filepath


def _stream_response(client: anthropic.Anthropic, prompt: str, system: str) -> str:
    """Stream Claude's response and display it live, returning the full text."""
    full_response = []

    console.print()
    with Live(
        Spinner("dots", text=Text("Generating your content...", style="bold magenta")),
        console=console,
        refresh_per_second=10,
    ) as live:
        # Slight delay to show spinner before streaming starts
        time.sleep(0.5)
        live.stop()

    console.print(
        Panel(
            Text("Streaming response from Claude…", style="dim italic"),
            border_style="dim",
            padding=(0, 1),
        )
    )
    console.print()

    with client.messages.stream(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        buffer = ""
        for text in stream.text_stream:
            full_response.append(text)
            buffer += text
            # Print in chunks for clean rendering
            if "\n" in buffer:
                lines = buffer.split("\n")
                for line in lines[:-1]:
                    console.print(line, highlight=False, markup=False)
                buffer = lines[-1]
        if buffer:
            console.print(buffer, highlight=False, markup=False)

    return "".join(full_response)


SYSTEM_PROMPT = (
    "You are an elite marketing strategist, copywriter, and digital advertising expert "
    "with 15+ years of experience building seven-figure brands. "
    "You produce content that is original, specific, conversion-focused, and deeply aligned "
    "with the brand's voice and target audience. "
    "Never use generic filler. Every word must earn its place."
)


def generate_landing_page(brand: BrandProfile, config: LandingPageConfig) -> Path:
    client = _get_client()
    prompt = landing_page_prompt(brand, config)
    content = _stream_response(client, prompt, SYSTEM_PROMPT)
    filepath = _save_output(content, ContentType.LANDING_PAGE, brand.business_name)
    return filepath


def generate_google_ads(brand: BrandProfile, config: GoogleAdsConfig) -> Path:
    client = _get_client()
    prompt = google_ads_prompt(brand, config)
    content = _stream_response(client, prompt, SYSTEM_PROMPT)
    filepath = _save_output(content, ContentType.GOOGLE_ADS, brand.business_name)
    return filepath


def generate_social_media_ads(brand: BrandProfile, config: SocialMediaConfig) -> Path:
    client = _get_client()
    prompt = social_media_ads_prompt(brand, config)
    content = _stream_response(client, prompt, SYSTEM_PROMPT)
    filepath = _save_output(content, ContentType.SOCIAL_MEDIA_ADS, brand.business_name)
    return filepath


def generate_personal_branding(brand: BrandProfile, config: PersonalBrandingConfig) -> Path:
    client = _get_client()
    prompt = personal_branding_prompt(brand, config)
    content = _stream_response(client, prompt, SYSTEM_PROMPT)
    filepath = _save_output(content, ContentType.PERSONAL_BRANDING, brand.business_name)
    return filepath


def generate_book_format(config: BookFormatterConfig) -> Path:
    """Format a manuscript and optionally stream a Claude editorial analysis."""
    from agent.book_formatter import format_manuscript, read_manuscript

    console.print()
    with Live(
        Spinner("dots", text=Text("Reading and formatting your manuscript…", style="bold magenta")),
        console=console,
        refresh_per_second=10,
    ) as live:
        output_path = format_manuscript(config)
        live.stop()

    console.print(
        Panel(
            Text("Formatted .docx saved — generating editorial analysis…", style="dim italic"),
            border_style="dim",
            padding=(0, 1),
        )
    )

    # Build a short excerpt (first ~1,500 words) for Claude to analyse
    paragraphs = read_manuscript(config.manuscript_path)
    words_collected, excerpt_lines = 0, []
    for text, _ in paragraphs:
        excerpt_lines.append(text)
        words_collected += len(text.split())
        if words_collected >= 1500:
            break
    excerpt = "\n\n".join(excerpt_lines)

    client = _get_client()
    prompt = book_formatter_analysis_prompt(excerpt, config)
    system = (
        "You are an expert manuscript editor and book formatter with 20+ years of "
        "traditional publishing experience. Provide clear, direct, actionable feedback."
    )
    _stream_response(client, prompt, system)

    return output_path


GENERATORS = {
    ContentType.LANDING_PAGE: generate_landing_page,
    ContentType.GOOGLE_ADS: generate_google_ads,
    ContentType.SOCIAL_MEDIA_ADS: generate_social_media_ads,
    ContentType.PERSONAL_BRANDING: generate_personal_branding,
    ContentType.BOOK_FORMATTER: generate_book_format,
}
