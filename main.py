#!/usr/bin/env python3
"""
AI Marketing Content Generator
================================
An interactive agent that generates high-converting marketing content
through a guided multiple-choice questionnaire.

Supported content types:
  - Landing Pages (full HTML)
  - Personal Branding (bio, content pillars, 30-day calendar)
  - Google Ads (headlines, descriptions, extensions)
  - Social Media Ads (platform-specific copy for Instagram, Facebook, LinkedIn, TikTok, Twitter/X)

Usage:
    python main.py
"""
import sys

import questionary
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from agent.content_generator import GENERATORS
from agent.models import ContentType
from agent.questionnaire import (
    ask_book_formatter_config,
    ask_brand_profile,
    ask_content_type,
    ask_google_ads_config,
    ask_landing_page_config,
    ask_personal_branding_config,
    ask_social_media_config,
    STYLE,
)

console = Console()

BANNER = """
[bold magenta]
 ███╗   ███╗ █████╗ ██████╗ ██╗  ██╗███████╗████████╗
 ████╗ ████║██╔══██╗██╔══██╗██║ ██╔╝██╔════╝╚══██╔══╝
 ██╔████╔██║███████║██████╔╝█████╔╝ █████╗     ██║
 ██║╚██╔╝██║██╔══██║██╔══██╗██╔═██╗ ██╔══╝     ██║
 ██║ ╚═╝ ██║██║  ██║██║  ██║██║  ██╗███████╗   ██║
 ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝   ╚═╝
[/bold magenta]
[bold cyan]          AI Marketing Content Generator[/bold cyan]
[dim]   Landing Pages · Personal Branding · Google Ads · Social Ads[/dim]
"""

CONFIG_COLLECTORS = {
    ContentType.LANDING_PAGE: ask_landing_page_config,
    ContentType.GOOGLE_ADS: ask_google_ads_config,
    ContentType.SOCIAL_MEDIA_ADS: ask_social_media_config,
    ContentType.PERSONAL_BRANDING: ask_personal_branding_config,
}

CONTENT_LABELS = {
    ContentType.LANDING_PAGE: "Landing Page",
    ContentType.GOOGLE_ADS: "Google Ads",
    ContentType.SOCIAL_MEDIA_ADS: "Social Media Ads",
    ContentType.PERSONAL_BRANDING: "Personal Branding Content",
    ContentType.BOOK_FORMATTER: "Formatted Manuscript",
}


def run_session() -> None:
    """Run a single content generation session."""
    # --- Select content type first ---
    content_type = ask_content_type()

    # --- Book Formatter has its own standalone flow ---
    if content_type == ContentType.BOOK_FORMATTER:
        book_config = ask_book_formatter_config()

        console.print()
        console.print(
            Panel(
                Text.assemble(
                    ("Ready to format your ", ""),
                    (book_config.book_type.value.replace("_", " ").title(), "bold cyan"),
                    (" manuscript!", ""),
                ),
                border_style="green",
                padding=(0, 2),
            )
        )

        confirmed = questionary.confirm(
            "Start formatting now?",
            default=True,
            style=STYLE,
        ).ask()

        if not confirmed:
            console.print("[yellow]Formatting cancelled.[/yellow]")
            return

        generator_fn = GENERATORS[ContentType.BOOK_FORMATTER]
        filepath = generator_fn(book_config)

        console.print()
        console.print(
            Panel(
                Text.assemble(
                    ("✓ ", "bold green"),
                    ("Formatted Manuscript", "bold cyan"),
                    (" saved!\n\n", "bold green"),
                    ("Saved to: ", "dim"),
                    (str(filepath), "bold yellow"),
                ),
                title="[bold green]COMPLETE[/bold green]",
                border_style="green",
                padding=(1, 2),
            )
        )
        return

    # --- Collect brand profile (marketing tools) ---
    brand = ask_brand_profile()

    # --- Collect content-specific config ---
    config_fn = CONFIG_COLLECTORS[content_type]
    config = config_fn()

    # --- Confirm before generating ---
    console.print()
    console.print(
        Panel(
            Text.assemble(
                ("Ready to generate your ", ""),
                (CONTENT_LABELS[content_type], "bold cyan"),
                (" for ", ""),
                (brand.business_name, "bold magenta"),
                ("!", ""),
            ),
            border_style="green",
            padding=(0, 2),
        )
    )

    confirmed = questionary.confirm(
        "Start generating now?",
        default=True,
        style=STYLE,
    ).ask()

    if not confirmed:
        console.print("[yellow]Generation cancelled.[/yellow]")
        return

    # --- Generate content ---
    generator_fn = GENERATORS[content_type]
    filepath = generator_fn(brand, config)

    # --- Done ---
    console.print()
    console.print(
        Panel(
            Text.assemble(
                ("✓ ", "bold green"),
                (CONTENT_LABELS[content_type], "bold cyan"),
                (" generated successfully!\n\n", "bold green"),
                ("Saved to: ", "dim"),
                (str(filepath), "bold yellow"),
            ),
            title="[bold green]COMPLETE[/bold green]",
            border_style="green",
            padding=(1, 2),
        )
    )


def main() -> None:
    console.print(BANNER)

    while True:
        try:
            run_session()
        except KeyboardInterrupt:
            console.print("\n\n[dim]Interrupted.[/dim]")
            sys.exit(0)
        except SystemExit:
            raise
        except Exception as exc:
            console.print(f"\n[bold red]Error:[/bold red] {exc}")
            raise

        console.print()
        again = questionary.confirm(
            "Generate another piece of content?",
            default=True,
            style=STYLE,
        ).ask()

        if not again:
            console.print(
                "\n[bold magenta]Thanks for using the AI Marketing Generator. Good luck! 🚀[/bold magenta]\n"
            )
            break


if __name__ == "__main__":
    main()
