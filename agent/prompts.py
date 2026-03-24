"""
Prompt templates for each content type.
"""
from agent.models import (
    BookFormatterConfig,
    BookType,
    BrandProfile,
    GoogleAdsConfig,
    LandingPageConfig,
    PersonalBrandingConfig,
    SocialMediaConfig,
)


def landing_page_prompt(brand: BrandProfile, config: LandingPageConfig) -> str:
    return f"""You are a world-class conversion copywriter and web designer.

## Brand Context
{brand.summary()}

## Landing Page Brief
- Primary Goal: {config.page_goal}
- Visual Style: {config.style}
- Colour Theme: {config.color_theme}
- Offer Type: {config.offer_type}
- Social Proof Available: {config.social_proof}
- Urgency / Scarcity: {config.urgency_type}
- Sections Required: {', '.join(config.sections)}

## Your Task
Generate a COMPLETE, production-ready HTML landing page that:

1. Uses semantic HTML5 with embedded CSS (in a <style> tag) and minimal vanilla JS
2. Is fully responsive (mobile-first design)
3. Matches the requested visual style and colour theme
4. Includes ALL requested sections with compelling, original copy
5. Uses the brand tone: **{brand.tone.value}**
6. Maximises conversion through:
   - A magnetic headline that speaks directly to {brand.target_audience}
   - Copy that agitates these pain points: {', '.join(brand.pain_points)}
   - Clear articulation of benefits: {', '.join(brand.core_benefits)}
   - A compelling UVP: "{brand.unique_value_proposition}"
   - A strong CTA: "{brand.call_to_action}"
7. Includes placeholder image suggestions (with descriptive alt text)
8. The copy must feel ORIGINAL, human, and specific — never generic

Output the complete HTML file and nothing else. No explanations outside the HTML comments.
"""


def google_ads_prompt(brand: BrandProfile, config: GoogleAdsConfig) -> str:
    return f"""You are a certified Google Ads specialist and direct-response copywriter.

## Brand Context
{brand.summary()}

## Campaign Brief
- Campaign Type: {config.campaign_type}
- Campaign Goal: {config.goal}
- Keyword Match Type Strategy: {config.match_type}
- Daily Budget Range: {config.budget}
- Include Ad Extensions: {config.include_extensions}
- Number of Ad Variations: {config.num_ads}

## Your Task
Generate {config.num_ads} complete Google Ads ready to launch, following Google Ads policies.

For EACH ad variation include:

### Ad [N] — [Unique Angle/Hook Name]
**Headlines (provide 10–15, max 30 chars each):**
1. [Headline]
...

**Descriptions (provide 4–6, max 90 chars each):**
1. [Description]
...

**Display URL path suggestions:**
- /[path1]/[path2]

{"**Ad Extensions:**" if config.include_extensions else ""}
{"- Sitelinks (4 options with 2 description lines each)" if config.include_extensions else ""}
{"- Callout extensions (8–10 short phrases, max 25 chars)" if config.include_extensions else ""}
{"- Structured snippets (header + 3–5 values)" if config.include_extensions else ""}

**Recommended Keywords ({config.match_type}):**
- [keyword list of 10–15 terms]

**Negative Keywords (suggested):**
- [list of 10 negative keywords]

**Strategy Notes:** [brief tactical note on why this angle works for {brand.target_audience}]

---

Make each ad variation take a DIFFERENT psychological angle (e.g., curiosity, urgency, social proof, direct benefit, question hook).
All copy must be specific to {brand.business_name} and its UVP: "{brand.unique_value_proposition}".
Strictly follow character limits.
"""


def social_media_ads_prompt(brand: BrandProfile, config: SocialMediaConfig) -> str:
    platforms_str = ", ".join(p.value for p in config.platforms)
    formats_str = ", ".join(config.content_formats)

    return f"""You are a social media advertising strategist and viral copywriter.

## Brand Context
{brand.summary()}

## Social Media Campaign Brief
- Target Platforms: {platforms_str}
- Content Formats: {formats_str}
- Campaign Theme: {config.campaign_theme}
- Hashtag Strategy: {config.hashtag_strategy}
- Variations per Platform: {config.num_variations}

## Your Task
Generate {config.num_variations} ad variations for EACH platform: {platforms_str}

For each platform, adapt the tone, format, and length to platform best practices.

---

### PLATFORM: [Platform Name]

**Variation [N] — [Hook/Angle Name]**

📌 **Hook (first line / opening):**
[Attention-grabbing opening — this is the scroll-stopper]

📝 **Body Copy:**
[Main copy — platform-appropriate length and style]

🎯 **CTA:**
[Clear call to action]

🏷️ **Hashtags:**
[Hashtag set matching the {config.hashtag_strategy} strategy]

{"📹 **Visual/Video Direction:**" if any(f in config.content_formats for f in ["Video script (short-form, 15–30s)", "Reel / TikTok script"]) else "🖼️ **Visual Direction:**"}
[Brief creative direction for the image/video]

---

Rules:
- Instagram: visual-led, punchy captions, emoji use
- Facebook: story-driven, slightly longer, community feel
- LinkedIn: professional value-first, minimal emoji, thought leadership angle
- Twitter/X: concise, punchy, conversation-starting (max 280 chars per tweet)
- TikTok: hook in first 1-2 seconds, trend-aware, raw/authentic feel
- YouTube: focus on thumbnail text + video title + description snippet

Pain points to address: {', '.join(brand.pain_points)}
Benefits to highlight: {', '.join(brand.core_benefits)}
Brand personality: {brand.brand_personality}
"""


def personal_branding_prompt(brand: BrandProfile, config: PersonalBrandingConfig) -> str:
    pillars_str = ", ".join(config.content_pillars)
    goals_str = ", ".join(config.content_goals)

    return f"""You are a personal branding strategist and ghostwriter for top-tier content creators and executives.

## Brand Context
{brand.summary()}

## Personal Branding Brief
- Primary Platform: {config.platform}
- Expertise Level: {config.expertise_level}
- Content Pillars: {pillars_str}
- Personal Origin Story: "{config.personal_story}"
- Content Goals: {goals_str}
- Bio Format Needed: {config.bio_length}
- Tone: {brand.tone.value}

## Your Task
Generate a complete personal branding content package:

---

## 1. BIOS

{"**Twitter/X Bio (max 160 chars):**" if "Short" in config.bio_length or "All" in config.bio_length else ""}
{"[Bio text]" if "Short" in config.bio_length or "All" in config.bio_length else ""}

{"**Instagram Bio (max 150 words, with line breaks and emoji):**" if "Medium" in config.bio_length or "All" in config.bio_length else ""}
{"[Bio text]" if "Medium" in config.bio_length or "All" in config.bio_length else ""}

{"**LinkedIn About Section (300 words, first-person, story-driven):**" if "Long" in config.bio_length or "All" in config.bio_length else ""}
{"[Bio text]" if "Long" in config.bio_length or "All" in config.bio_length else ""}

---

## 2. CONTENT PILLAR FRAMEWORK

For each pillar ({pillars_str}), provide:
- **Pillar Name & Why It Matters** for {brand.target_audience}
- **3 Specific Post Ideas** (with hooks/angles)
- **One full sample post** written in {brand.tone.value} tone

---

## 3. CONTENT CALENDAR — 30-DAY PLAN

Generate a 30-day posting schedule with:
- Day/Date slot
- Platform
- Pillar
- Post format (carousel, reel, article, thread, etc.)
- Specific topic/hook

---

## 4. SIGNATURE CONTENT PIECE

Write one complete, high-quality {config.platform.split(" —")[0]} post that could go viral.
Make it deeply personal using this story: "{config.personal_story}"
It must showcase expertise while being relatable.
Include: hook, story, insight, CTA.

---

## 5. HEADLINE / TAGLINE OPTIONS (10 variations)
Punchy one-liners that capture {brand.business_name}'s personal brand promise.

---

Rules:
- Use {brand.business_name}'s story and personality throughout — no generic platitudes
- Every post idea must be SPECIFIC, not "share your journey" but an actual post angle
- Bio must differentiate clearly from competitors
- The 30-day calendar must be realistic and varied
"""


_BOOK_TYPE_GUIDE = {
    BookType.NOVEL: (
        "novel",
        "industry-standard manuscript format: Times New Roman 12pt, double-spaced, "
        "1-inch margins, chapter headings centred, first-line indents of 0.5\", "
        "scene breaks as a lone '#', running header Author / Title.",
    ),
    BookType.SHORT_STORY: (
        "short story",
        "standard short-story submission format: author block top-right with name/address/"
        "word count, title centred, byline 'by Author', double-spaced, 1-inch margins, "
        "Times New Roman 12pt, scene breaks as a lone '#'.",
    ),
    BookType.CHILDRENS_BOOK: (
        "children's picture book",
        "children's book format: larger friendly font (Calibri 16-18pt), 1.5 spacing, "
        "wider margins for illustrations, each scene on its own spread/page, "
        "centred text, simple clear language.",
    ),
}


def book_formatter_analysis_prompt(excerpt: str, config: BookFormatterConfig) -> str:
    book_label, format_guide = _BOOK_TYPE_GUIDE[config.book_type]
    word_count = len(excerpt.split())
    return f"""You are an expert manuscript editor with 20+ years of experience in traditional publishing.

## Manuscript Details
- Book Type: {book_label}
- Title: {config.title or "Unknown"}
- Author: {config.author or "Unknown"}
- Excerpt Word Count: {word_count:,}

## Format Standard
{format_guide}

## Your Task
Analyse this manuscript excerpt and provide a concise editorial report covering:

1. **Structure detected** — chapters found, scene breaks, approximate structure
2. **Formatting issues** — inconsistencies, odd spacing, heading problems
3. **Readiness summary** — brief note on overall formatting readiness
4. **Top 3 recommendations** — most important things the author should fix

Keep the report under 300 words. Be direct and helpful.

---

## Manuscript Excerpt (first 1,500 words)

{excerpt}
"""
