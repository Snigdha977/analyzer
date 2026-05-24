import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
from urllib.parse import urlparse

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}

competitor_urls = [
    "https://timesofindia.indiatimes.com",
    "https://www.ndtv.com",
    "https://www.indiatoday.in",
    "https://indianexpress.com",
    "https://www.hindustantimes.com"
]

all_data = []


def safe_extract(tag, attr=None):
    try:
        if attr:
            return tag.get(attr, "N/A")
        return tag.text.strip()
    except:
        return "N/A"


for url in competitor_urls:
    print(f"Analyzing: {url}")

    try:
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.text, "lxml")

        title = safe_extract(soup.title)

        meta_description = "N/A"
        meta_keywords = "N/A"

        description_tag = soup.find(
            "meta", attrs={"name": "description"}
        )

        if description_tag:
            meta_description = safe_extract(
                description_tag,
                "content"
            )

        keywords_tag = soup.find(
            "meta", attrs={"name": "keywords"}
        )

        if keywords_tag:
            meta_keywords = safe_extract(
                keywords_tag,
                "content"
            )

        canonical = "N/A"
        canonical_tag = soup.find("link", rel="canonical")

        if canonical_tag:
            canonical = safe_extract(canonical_tag, "href")

        og_title = "N/A"
        og_description = "N/A"
        og_image = "N/A"

        og_title_tag = soup.find(
            "meta", property="og:title"
        )

        if og_title_tag:
            og_title = safe_extract(
                og_title_tag,
                "content"
            )

        og_desc_tag = soup.find(
            "meta", property="og:description"
        )

        if og_desc_tag:
            og_description = safe_extract(
                og_desc_tag,
                "content"
            )

        og_image_tag = soup.find(
            "meta", property="og:image"
        )

        if og_image_tag:
            og_image = safe_extract(
                og_image_tag,
                "content"
            )

        twitter_card = "N/A"

        twitter_tag = soup.find(
            "meta", attrs={"name": "twitter:card"}
        )

        if twitter_tag:
            twitter_card = safe_extract(
                twitter_tag,
                "content"
            )

        h1_tags = [
            h.get_text(strip=True)
            for h in soup.find_all("h1")
        ]

        h2_tags = [
            h.get_text(strip=True)
            for h in soup.find_all("h2")
        ]

        h3_tags = [
            h.get_text(strip=True)
            for h in soup.find_all("h3")
        ]

        schema_types = []

        json_scripts = soup.find_all(
            "script",
            type="application/ld+json"
        )

        for script in json_scripts:
            try:
                if script.string:
                    data = json.loads(script.string)

                    if isinstance(data, dict):
                        schema_type = data.get("@type")

                        if schema_type:
                            schema_types.append(schema_type)

                    elif isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict):
                                schema_type = item.get("@type")

                                if schema_type:
                                    schema_types.append(schema_type)

            except Exception:
                pass

        schema_types = list(set(schema_types))

        has_https = url.startswith("https")

        viewport = soup.find(
            "meta",
            attrs={"name": "viewport"}
        )

        mobile_friendly = viewport is not None

        all_data.append({
            "Website": url,
            "Title": title,
            "Meta Description": meta_description,
            "Meta Keywords": meta_keywords,
            "Canonical URL": canonical,
            "OG Title": og_title,
            "OG Description": og_description,
            "OG Image": og_image,
            "Twitter Card": twitter_card,
            "H1 Count": len(h1_tags),
            "H2 Count": len(h2_tags),
            "H3 Count": len(h3_tags),
            "Schema Types": ", ".join(schema_types),
            "HTTPS": has_https,
            "Mobile Friendly": mobile_friendly
        })

    except Exception as e:
        print(f"Failed for {url}")
        print(e)

seo_df = pd.DataFrame(all_data)

print("\\nSEO ANALYSIS REPORT\\n")
print(seo_df)

seo_df.to_csv("competitor_seo_report.csv", index=False)

print("\\nCSV report generated successfully.")
