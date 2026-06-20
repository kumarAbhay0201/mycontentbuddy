import json
from typing import Dict, Any, List, Optional

class SEOService:
    DOMAIN = "https://mycontentbuddy.com"  # Replace with actual domain if different
    SITE_NAME = "MyContentBuddy"
    DEFAULT_IMAGE = f"{DOMAIN}/static/images/og-image.jpg"
    
    PAGES = {
        "home": {
            "title": "AI YouTube Script Generator & Creator Tools | MyContentBuddy",
            "description": "Create viral YouTube scripts in seconds with our AI generator. Explore free tools for YouTube to MP3, MP4, and thumbnail downloads. Boost your channel today!",
            "canonical": "/",
            "og_type": "website",
        },
        "script-generator": {
            "title": "AI YouTube Script Generator - Create Viral Scripts in Seconds",
            "description": "Generate high-quality, engaging YouTube scripts using AI. Perfect for creators looking to save time and increase views. 100% free to start.",
            "canonical": "/",
            "og_type": "website",
        },
        "youtube-to-mp3": {
            "title": "YouTube to MP3 Converter - Free High-Quality Music Downloader",
            "description": "Convert YouTube videos to 320kbps MP3 music files instantly. Best free tool for downloading high-quality audio, music, and podcasts for offline listening.",
            "canonical": "/tools?tool=mp3",
            "og_type": "website",
        },
        "youtube-to-mp4": {
            "title": "YouTube to MP4 Downloader - 4K Video & Instagram Reels Tool",
            "description": "Download YouTube videos in 4K/HD and save Instagram Reels easily. Fast, free, and secure downloader for all your favorite video content.",
            "canonical": "/tools?tool=mp4",
            "og_type": "website",
        },
        "thumbnail-downloader": {
            "title": "YouTube Thumbnail Downloader - HD Images & Reels Covers",
            "description": "Download HD YouTube thumbnails and Instagram video covers. Get high-resolution images for any video link in seconds. Free creator tool.",
            "canonical": "/tools?tool=thumbnail",
            "og_type": "website",
        },
        "pricing": {
            "title": "Pricing Plans - Flexible Options for Content Creators | MyContentBuddy",
            "description": "Choose the best plan for your YouTube growth. Free and premium options available for AI script generation and advanced creator tools.",
            "canonical": "/pricing",
            "og_type": "website",
        },
        "login": {
            "title": "Login - MyContentBuddy",
            "description": "Log in to your MyContentBuddy account to manage your scripts and downloads.",
            "canonical": "/auth/login",
            "og_type": "website",
            "noindex": True,
        },
    }

    @classmethod
    def get_metadata(cls, page_key: str) -> Dict[str, str]:
        page_data = cls.PAGES.get(page_key, cls.PAGES["home"])
        return {
            "title": page_data["title"],
            "description": page_data["description"],
            "canonical": f"{cls.DOMAIN}{page_data['canonical']}",
            "og_title": page_data["title"],
            "og_description": page_data["description"],
            "og_url": f"{cls.DOMAIN}{page_data['canonical']}",
            "og_type": page_data["og_type"],
            "og_image": cls.DEFAULT_IMAGE,
            "twitter_card": "summary_large_image",
            "twitter_title": page_data["title"],
            "twitter_description": page_data["description"],
            "twitter_image": cls.DEFAULT_IMAGE,
            "noindex": page_data.get("noindex", False),
        }

    @classmethod
    def get_organization_schema(cls) -> str:
        schema = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": cls.SITE_NAME,
            "url": cls.DOMAIN,
            "logo": f"{cls.DOMAIN}/static/images/logo.png",
            "sameAs": [
                "https://twitter.com/mycontentbuddy",
                "https://youtube.com/@mycontentbuddy"
            ]
        }
        return json.dumps(schema)

    @classmethod
    def get_software_schema(cls, name: str, description: str, path: str) -> str:
        schema = {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": name,
            "description": description,
            "applicationCategory": "MultimediaApplication",
            "operatingSystem": "Any",
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "USD"
            },
            "url": f"{cls.DOMAIN}{path}"
        }
        return json.dumps(schema)

    @classmethod
    def get_pricing_schema(cls) -> str:
        schema = {
            "@context": "https://schema.org",
            "@type": "OfferCatalog",
            "name": "MyContentBuddy Pricing",
            "itemListElement": [
                {
                    "@type": "Offer",
                    "itemOffered": {
                        "@type": "Service",
                        "name": "Free Plan"
                    },
                    "price": "0",
                    "priceCurrency": "USD"
                },
                {
                    "@type": "Offer",
                    "itemOffered": {
                        "@type": "Service",
                        "name": "Pro Plan"
                    },
                    "price": "9.99",
                    "priceCurrency": "USD"
                }
            ]
        }
        return json.dumps(schema)

    @classmethod
    def get_faq_schema(cls, faqs: List[Dict[str, str]]) -> str:
        schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": faq["q"],
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": faq["a"]
                    }
                } for faq in faqs
            ]
        }
        return json.dumps(schema)
