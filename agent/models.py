from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class ContentType(str, Enum):
    LANDING_PAGE = "landing_page"
    PERSONAL_BRANDING = "personal_branding"
    GOOGLE_ADS = "google_ads"
    SOCIAL_MEDIA_ADS = "social_media_ads"
    BOOK_FORMATTER = "book_formatter"


class BookType(str, Enum):
    NOVEL = "novel"
    SHORT_STORY = "short_story"
    CHILDRENS_BOOK = "childrens_book"


@dataclass
class BookFormatterConfig:
    manuscript_path: str = ""
    book_type: BookType = BookType.NOVEL
    title: str = ""
    author: str = ""
    font: str = "Times New Roman"
    include_page_numbers: bool = True
    include_running_header: bool = True
    # Children's book extras
    large_print: bool = False
    center_text: bool = False


class Tone(str, Enum):
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    BOLD = "bold"
    INSPIRATIONAL = "inspirational"
    HUMOROUS = "humorous"
    AUTHORITATIVE = "authoritative"
    EMPATHETIC = "empathetic"


class Platform(str, Enum):
    INSTAGRAM = "Instagram"
    FACEBOOK = "Facebook"
    LINKEDIN = "LinkedIn"
    TWITTER_X = "Twitter/X"
    TIKTOK = "TikTok"
    YOUTUBE = "YouTube"


@dataclass
class BrandProfile:
    business_name: str = ""
    industry: str = ""
    target_audience: str = ""
    tone: Tone = Tone.PROFESSIONAL
    unique_value_proposition: str = ""
    pain_points: list[str] = field(default_factory=list)
    core_benefits: list[str] = field(default_factory=list)
    competitors: str = ""
    brand_personality: str = ""
    call_to_action: str = ""
    budget_range: str = ""
    location: str = ""
    color_theme: str = ""

    def summary(self) -> str:
        return (
            f"Business: {self.business_name}\n"
            f"Industry: {self.industry}\n"
            f"Target Audience: {self.target_audience}\n"
            f"Tone: {self.tone.value}\n"
            f"Unique Value Proposition: {self.unique_value_proposition}\n"
            f"Pain Points Solved: {', '.join(self.pain_points)}\n"
            f"Core Benefits: {', '.join(self.core_benefits)}\n"
            f"Brand Personality: {self.brand_personality}\n"
            f"Call to Action: {self.call_to_action}\n"
            f"Location: {self.location}\n"
        )


@dataclass
class LandingPageConfig:
    page_goal: str = ""
    sections: list[str] = field(default_factory=list)
    offer_type: str = ""
    social_proof: str = ""
    urgency_type: str = ""
    color_theme: str = ""
    style: str = ""


@dataclass
class GoogleAdsConfig:
    campaign_type: str = ""
    keywords: list[str] = field(default_factory=list)
    match_type: str = ""
    num_ads: int = 3
    include_extensions: bool = True
    goal: str = ""
    budget: str = ""


@dataclass
class SocialMediaConfig:
    platforms: list[Platform] = field(default_factory=list)
    content_formats: list[str] = field(default_factory=list)
    campaign_theme: str = ""
    hashtag_strategy: str = ""
    post_frequency: str = ""
    num_variations: int = 3


@dataclass
class PersonalBrandingConfig:
    platform: str = ""
    content_pillars: list[str] = field(default_factory=list)
    personal_story: str = ""
    expertise_level: str = ""
    content_goals: list[str] = field(default_factory=list)
    bio_length: str = ""
