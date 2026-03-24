"""
Interactive questionnaire engine using multiple-choice questions
to build a rich brand profile before content generation.
"""
import questionary
from questionary import Style
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from agent.models import (
    BookFormatterConfig,
    BookType,
    BrandProfile,
    ContentType,
    GoogleAdsConfig,
    LandingPageConfig,
    PersonalBrandingConfig,
    Platform,
    SocialMediaConfig,
    Tone,
)

console = Console()

STYLE = Style([
    ("qmark", "fg:#E91E8C bold"),
    ("question", "bold"),
    ("answer", "fg:#00BCD4 bold"),
    ("pointer", "fg:#E91E8C bold"),
    ("highlighted", "fg:#E91E8C bold"),
    ("selected", "fg:#00BCD4"),
    ("separator", "fg:#673AB7"),
    ("instruction", "fg:#9E9E9E"),
])


def print_section(title: str, subtitle: str = "") -> None:
    text = Text(title, style="bold magenta")
    if subtitle:
        text.append(f"\n{subtitle}", style="dim")
    console.print(Panel(text, border_style="magenta", padding=(0, 2)))


def ask_brand_profile() -> BrandProfile:
    """Collect core brand information via multiple-choice questionnaire."""
    print_section(
        "BRAND PROFILE",
        "Let's build your brand identity — answer a few questions to personalise your content."
    )

    business_name = questionary.text(
        "What is your business / brand name?",
        style=STYLE,
    ).ask()

    industry = questionary.select(
        "Which industry best describes your business?",
        choices=[
            "E-commerce / Retail",
            "Health & Wellness",
            "Technology / SaaS",
            "Finance / FinTech",
            "Education / Coaching",
            "Real Estate",
            "Food & Beverage",
            "Beauty & Fashion",
            "Travel & Hospitality",
            "Professional Services",
            "Non-profit / Charity",
            "Entertainment / Media",
            "Other",
        ],
        style=STYLE,
    ).ask()

    if industry == "Other":
        industry = questionary.text("Describe your industry:", style=STYLE).ask()

    target_audience = questionary.select(
        "Who is your primary target audience?",
        choices=[
            "Gen Z (18-24) — digital natives, trend-driven",
            "Millennials (25-40) — career & lifestyle focused",
            "Gen X (41-56) — value-conscious, professional",
            "Baby Boomers (57+) — trust & reliability driven",
            "Small business owners",
            "Corporate / Enterprise decision-makers",
            "Parents / Families",
            "Students",
            "Specific niche (I'll describe)",
        ],
        style=STYLE,
    ).ask()

    if "niche" in target_audience:
        target_audience = questionary.text(
            "Describe your specific audience:", style=STYLE
        ).ask()

    tone_choice = questionary.select(
        "What tone best represents your brand voice?",
        choices=[
            "Professional — authoritative & trustworthy",
            "Casual — friendly & approachable",
            "Bold — edgy & disruptive",
            "Inspirational — motivating & uplifting",
            "Humorous — witty & entertaining",
            "Empathetic — warm & understanding",
        ],
        style=STYLE,
    ).ask()

    tone_map = {
        "Professional": Tone.PROFESSIONAL,
        "Casual": Tone.CASUAL,
        "Bold": Tone.BOLD,
        "Inspirational": Tone.INSPIRATIONAL,
        "Humorous": Tone.HUMOROUS,
        "Empathetic": Tone.EMPATHETIC,
    }
    tone = tone_map[tone_choice.split(" —")[0]]

    uvp = questionary.text(
        "What is your unique value proposition?\n"
        "  (What makes you different? e.g. '30-day results or money back')",
        style=STYLE,
    ).ask()

    pain_points = questionary.checkbox(
        "Which customer pain points does your product/service solve? (select all that apply)",
        choices=[
            "Saves time",
            "Saves money",
            "Reduces stress / complexity",
            "Improves health / wellbeing",
            "Boosts confidence",
            "Increases revenue / ROI",
            "Solves a technical problem",
            "Provides community / belonging",
            "Offers expert knowledge / guidance",
            "Other",
        ],
        style=STYLE,
    ).ask()

    core_benefits = questionary.checkbox(
        "What are the core benefits you want to highlight?",
        choices=[
            "Proven results",
            "Fast delivery / quick wins",
            "Expert team",
            "Premium quality",
            "Affordable pricing",
            "Personalised experience",
            "24/7 support",
            "Risk-free guarantee",
            "Award-winning / certified",
            "Eco-friendly / sustainable",
        ],
        style=STYLE,
    ).ask()

    brand_personality = questionary.select(
        "If your brand were a person, which archetype fits best?",
        choices=[
            "The Hero — achieves great things, overcomes challenges",
            "The Sage — shares wisdom, educates",
            "The Creator — innovative, artistic, builds new things",
            "The Caregiver — nurtures, supports, protects",
            "The Rebel — challenges the status quo",
            "The Explorer — adventurous, freedom-loving",
            "The Jester — brings joy, humour, lightness",
            "The Ruler — authoritative, leads with confidence",
        ],
        style=STYLE,
    ).ask()

    cta = questionary.select(
        "What is your primary call-to-action?",
        choices=[
            "Book a free consultation",
            "Start free trial",
            "Shop now",
            "Get a quote",
            "Download free resource",
            "Subscribe / Sign up",
            "Learn more",
            "Contact us",
            "Claim offer",
        ],
        style=STYLE,
    ).ask()

    location = questionary.text(
        "Where is your business based / what location do you target? (e.g. 'Sydney, AU' or 'Global')",
        style=STYLE,
    ).ask()

    return BrandProfile(
        business_name=business_name or "My Business",
        industry=industry,
        target_audience=target_audience,
        tone=tone,
        unique_value_proposition=uvp or "",
        pain_points=pain_points or [],
        core_benefits=core_benefits or [],
        brand_personality=brand_personality,
        call_to_action=cta,
        location=location or "Global",
    )


def ask_content_type() -> ContentType:
    """Ask what type of content to generate."""
    print_section("CONTENT TYPE", "Choose what you'd like to create today.")

    choice = questionary.select(
        "What would you like to generate?",
        choices=[
            "🌐  Landing Page  — high-converting HTML page",
            "👤  Personal Branding  — bio, content pillars & post ideas",
            "🔍  Google Ads  — headlines, descriptions & extensions",
            "📱  Social Media Ads  — platform-specific ad copy & captions",
            "📚  Book Formatter  — format your manuscript (novel / short story / children's book)",
        ],
        style=STYLE,
    ).ask()

    mapping = {
        "🌐": ContentType.LANDING_PAGE,
        "👤": ContentType.PERSONAL_BRANDING,
        "🔍": ContentType.GOOGLE_ADS,
        "📱": ContentType.SOCIAL_MEDIA_ADS,
        "📚": ContentType.BOOK_FORMATTER,
    }
    return mapping[choice[:2].strip()]


def ask_landing_page_config() -> LandingPageConfig:
    print_section("LANDING PAGE SETTINGS")

    goal = questionary.select(
        "What is the primary goal of this landing page?",
        choices=[
            "Lead generation (capture emails / sign-ups)",
            "Direct sales / purchase",
            "Event registration",
            "App / product download",
            "Consultation booking",
            "Webinar sign-up",
            "Waitlist / early access",
        ],
        style=STYLE,
    ).ask()

    sections = questionary.checkbox(
        "Which sections should the page include?",
        choices=[
            "Hero (headline + subheadline + CTA)",
            "Problem statement",
            "Solution / product overview",
            "Features & benefits",
            "Social proof (testimonials / reviews)",
            "Pricing table",
            "FAQ section",
            "About / team section",
            "Video embed section",
            "Newsletter sign-up footer",
        ],
        style=STYLE,
    ).ask()

    offer_type = questionary.select(
        "What offer are you promoting?",
        choices=[
            "Free trial / freemium",
            "Discount / limited-time deal",
            "Bonus / freebie with purchase",
            "Standard product/service",
            "Subscription plan",
            "One-time event",
        ],
        style=STYLE,
    ).ask()

    social_proof = questionary.select(
        "What social proof can you provide?",
        choices=[
            "Customer reviews / star ratings",
            "Case studies / success stories",
            "Client logos / brand partners",
            "Media mentions / press",
            "Number of customers / users",
            "Awards / certifications",
            "No social proof yet",
        ],
        style=STYLE,
    ).ask()

    urgency = questionary.select(
        "What urgency/scarcity element would you like to use?",
        choices=[
            "Limited-time offer (countdown timer)",
            "Limited spots / stock remaining",
            "Early-bird pricing",
            "Seasonal / holiday promotion",
            "No urgency needed",
        ],
        style=STYLE,
    ).ask()

    style = questionary.select(
        "What visual style should the page have?",
        choices=[
            "Minimal & clean",
            "Bold & colourful",
            "Dark mode / premium",
            "Corporate & professional",
            "Playful & fun",
            "Elegant & luxurious",
        ],
        style=STYLE,
    ).ask()

    color_theme = questionary.select(
        "Preferred colour palette direction?",
        choices=[
            "Blues & whites — trust & calm",
            "Greens & earth tones — natural & fresh",
            "Blacks & golds — luxury & premium",
            "Bright pops (orange/yellow) — energetic",
            "Purples & pinks — creative & feminine",
            "Reds & oranges — bold & urgent",
            "Match my brand (I'll describe in UVP)",
        ],
        style=STYLE,
    ).ask()

    return LandingPageConfig(
        page_goal=goal,
        sections=sections or [],
        offer_type=offer_type,
        social_proof=social_proof,
        urgency_type=urgency,
        color_theme=color_theme,
        style=style,
    )


def ask_google_ads_config() -> GoogleAdsConfig:
    print_section("GOOGLE ADS SETTINGS")

    campaign_type = questionary.select(
        "What type of Google Ads campaign?",
        choices=[
            "Search (text ads on search results)",
            "Performance Max (AI-optimised across channels)",
            "Display (banner ads on websites)",
            "Responsive Search Ads (RSA)",
        ],
        style=STYLE,
    ).ask()

    goal = questionary.select(
        "What is the campaign goal?",
        choices=[
            "Drive website traffic",
            "Generate leads / form fills",
            "Increase sales / revenue",
            "Build brand awareness",
            "App installs",
            "Local store visits",
        ],
        style=STYLE,
    ).ask()

    match_type = questionary.select(
        "What keyword match type strategy?",
        choices=[
            "Broad match — maximum reach",
            "Phrase match — balanced targeting",
            "Exact match — precise targeting",
            "Mixed — combination of all types",
        ],
        style=STYLE,
    ).ask()

    num_ads = questionary.select(
        "How many ad variations would you like?",
        choices=["3", "5", "10"],
        style=STYLE,
    ).ask()

    include_extensions = questionary.confirm(
        "Include ad extensions (sitelinks, callouts, structured snippets)?",
        default=True,
        style=STYLE,
    ).ask()

    budget = questionary.select(
        "Approximate daily budget range?",
        choices=[
            "Under $20/day — starter",
            "$20–$100/day — growth",
            "$100–$500/day — scale",
            "$500+/day — enterprise",
        ],
        style=STYLE,
    ).ask()

    return GoogleAdsConfig(
        campaign_type=campaign_type,
        goal=goal,
        match_type=match_type,
        num_ads=int(num_ads),
        include_extensions=include_extensions,
        budget=budget,
    )


def ask_social_media_config() -> SocialMediaConfig:
    print_section("SOCIAL MEDIA ADS SETTINGS")

    platform_choices = questionary.checkbox(
        "Which platforms are you targeting?",
        choices=[p.value for p in Platform],
        style=STYLE,
    ).ask()
    platforms = [Platform(p) for p in (platform_choices or [])]

    content_formats = questionary.checkbox(
        "What content formats do you need?",
        choices=[
            "Single image ad",
            "Carousel / multi-image ad",
            "Video script (short-form, 15–30s)",
            "Reel / TikTok script",
            "Story ad (vertical)",
            "Sponsored post / feed caption",
            "Influencer brief",
        ],
        style=STYLE,
    ).ask()

    campaign_theme = questionary.select(
        "What is the campaign theme / angle?",
        choices=[
            "Product launch / new arrival",
            "Seasonal sale / promotion",
            "Brand awareness / storytelling",
            "User-generated content angle",
            "Problem → solution narrative",
            "Behind-the-scenes / authentic",
            "Testimonial / results-driven",
            "Educational / how-to",
        ],
        style=STYLE,
    ).ask()

    hashtag_strategy = questionary.select(
        "What hashtag strategy should be used?",
        choices=[
            "Niche-specific (high relevance, lower volume)",
            "Trending (broad reach)",
            "Branded hashtag (build community)",
            "Mix of niche + trending",
            "No hashtags needed",
        ],
        style=STYLE,
    ).ask()

    num_variations = questionary.select(
        "How many ad copy variations per platform?",
        choices=["2", "3", "5"],
        style=STYLE,
    ).ask()

    return SocialMediaConfig(
        platforms=platforms,
        content_formats=content_formats or [],
        campaign_theme=campaign_theme,
        hashtag_strategy=hashtag_strategy,
        num_variations=int(num_variations),
    )


def ask_personal_branding_config() -> PersonalBrandingConfig:
    print_section("PERSONAL BRANDING SETTINGS")

    platform = questionary.select(
        "Which platform is your primary focus?",
        choices=[
            "LinkedIn — thought leadership",
            "Instagram — visual storytelling",
            "Twitter/X — micro-content & commentary",
            "YouTube — long-form video",
            "TikTok — short-form video",
            "Personal website / blog",
            "Multiple platforms",
        ],
        style=STYLE,
    ).ask()

    expertise_level = questionary.select(
        "What is your current level of public presence?",
        choices=[
            "Starting from scratch — no audience yet",
            "Growing — a small but engaged following",
            "Established — known in my niche",
            "Authority — widely recognised expert",
        ],
        style=STYLE,
    ).ask()

    content_pillars = questionary.checkbox(
        "Choose your 3–5 content pillars (core topics you'll post about):",
        choices=[
            "Industry insights & trends",
            "Personal journey / story",
            "Tips & how-to guides",
            "Behind-the-scenes",
            "Client wins / case studies",
            "Controversial takes / hot opinions",
            "Interviews / collaborations",
            "Product / service promotion",
            "Motivational / mindset content",
            "Tools & resources I use",
        ],
        style=STYLE,
    ).ask()

    personal_story = questionary.text(
        "In 2–3 sentences, describe your personal journey / origin story:\n  (This makes your content unique — the more specific, the better!)",
        style=STYLE,
    ).ask()

    content_goals = questionary.checkbox(
        "What are your content goals?",
        choices=[
            "Attract clients / customers",
            "Get speaking opportunities",
            "Build an email list",
            "Land media features / PR",
            "Monetise via courses / products",
            "Build a community",
            "Position as industry thought leader",
        ],
        style=STYLE,
    ).ask()

    bio_length = questionary.select(
        "What bio format do you need?",
        choices=[
            "Short (Twitter/X — 160 chars)",
            "Medium (Instagram — 150 words)",
            "Long (LinkedIn — 300 words)",
            "All three formats",
        ],
        style=STYLE,
    ).ask()

    return PersonalBrandingConfig(
        platform=platform,
        content_pillars=content_pillars or [],
        personal_story=personal_story or "",
        expertise_level=expertise_level,
        content_goals=content_goals or [],
        bio_length=bio_length,
    )


def ask_book_formatter_config() -> BookFormatterConfig:
    """Collect manuscript details and formatting preferences."""
    import os
    from pathlib import Path

    print_section(
        "BOOK FORMATTER",
        "Upload your Word manuscript (.docx) and choose your formatting style.",
    )

    # --- Manuscript file path ---
    while True:
        manuscript_path = questionary.text(
            "Path to your manuscript (.docx file):\n"
            "  (drag & drop the file here or type the full path)",
            style=STYLE,
        ).ask()

        manuscript_path = (manuscript_path or "").strip().strip("'\"")

        if not manuscript_path:
            console.print("[red]Please provide a file path.[/red]")
            continue

        path = Path(manuscript_path)
        if not path.exists():
            console.print(f"[red]File not found:[/red] {manuscript_path}")
            continue
        if path.suffix.lower() != ".docx":
            console.print("[red]Only .docx files are supported.[/red]")
            continue
        break

    # --- Book type ---
    book_type_choice = questionary.select(
        "What type of book is this?",
        choices=[
            "Novel  — full-length fiction (industry manuscript format)",
            "Short Story  — single short-story submission format",
            "Children's Book  — larger text, illustration-friendly layout",
        ],
        style=STYLE,
    ).ask()

    book_type_map = {
        "Novel": BookType.NOVEL,
        "Short Story": BookType.SHORT_STORY,
        "Children's Book": BookType.CHILDRENS_BOOK,
    }
    book_type = book_type_map[book_type_choice.split("  —")[0]]

    # --- Title & author ---
    title = questionary.text(
        "Book title (leave blank to auto-detect from manuscript):",
        style=STYLE,
    ).ask() or ""

    author = questionary.text(
        "Author name:",
        style=STYLE,
    ).ask() or ""

    # --- Font choice ---
    if book_type == BookType.CHILDRENS_BOOK:
        font_choices = [
            "Calibri  — clean & modern (recommended for children's books)",
            "Arial  — simple & readable",
            "Comic Sans MS  — playful & informal",
            "Georgia  — warm serif",
            "Times New Roman  — traditional",
        ]
        default_font = "Calibri"
    else:
        font_choices = [
            "Times New Roman  — industry standard for manuscripts",
            "Courier New  — classic typewriter style",
            "Garamond  — elegant serif",
            "Georgia  — warm serif",
            "Calibri  — modern & clean",
        ]
        default_font = "Times New Roman"

    font_choice = questionary.select(
        "Font preference:",
        choices=font_choices,
        style=STYLE,
    ).ask()
    font = font_choice.split("  —")[0].strip()

    # --- Page numbers ---
    include_page_numbers = questionary.confirm(
        "Include page numbers?",
        default=True,
        style=STYLE,
    ).ask()

    # --- Running header (novels / short stories only) ---
    include_running_header = False
    if book_type != BookType.CHILDRENS_BOOK:
        include_running_header = questionary.confirm(
            "Include running header (Author / Title) at the top of each page?",
            default=True,
            style=STYLE,
        ).ask()

    # --- Children's book extras ---
    large_print = False
    center_text = False
    if book_type == BookType.CHILDRENS_BOOK:
        large_print = questionary.confirm(
            "Use large print (18pt instead of 16pt)? Recommended for picture books.",
            default=False,
            style=STYLE,
        ).ask()
        center_text = questionary.confirm(
            "Centre-align text? (common in picture books)",
            default=True,
            style=STYLE,
        ).ask()

    return BookFormatterConfig(
        manuscript_path=str(path),
        book_type=book_type,
        title=title,
        author=author,
        font=font,
        include_page_numbers=include_page_numbers,
        include_running_header=include_running_header,
        large_print=large_print,
        center_text=center_text,
    )
