import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse
from playwright.sync_api import sync_playwright


# Function definition to extract the top 5 articles from entertainment section
def get_entertainment_articles(page, url="https://ekantipur.com/entertainment"):
    """
    Navigate to the entertainment section and extract the top 5 news articles.
    """
    print(f"1. Navigating to {url}...")
    page.goto(url, wait_until="networkidle")

    page.wait_for_selector("div.category-inner-wrapper")
    print("2. Entertainment page loaded and article cards located.")

    # Extraction of category label dynamically from page header
    category_el = page.query_selector("div.category-name a")
    default_category = category_el.text_content().strip() if category_el else None

    cards = page.query_selector_all("div.category-inner-wrapper")
    articles = []

    for index, card in enumerate(cards[:5], start=1):
        try:
            # Extract title headline
            title_el = card.query_selector("div.category-description h2 a")
            title = title_el.text_content().strip() if title_el else None

            # Extract author name
            author_el = card.query_selector("div.author-name a")
            author = author_el.text_content().strip() if author_el else None

            # Read data-src before src for lazy-loaded images, and extract direct image from thumb.php "src" param
            img_el = card.query_selector("div.category-image img")
            image_url = None
            if img_el:
                raw_src = img_el.get_attribute("data-src") or img_el.get_attribute("src")
                if raw_src:
                    # Resolve relative image paths with urljoin to ensure absolute URLs
                    image_url = urljoin(url, raw_src)

            articles.append({
                "title": title,
                "image_url": image_url,
                "category": default_category,
                "author": author
            })
        except Exception as e:
            # One broken card should not lose the other articles
            print(f"Warning: could not extract article card {index}: {e}")

    if len(articles) < 5:
        print(f"Warning: expected 5 articles but extracted {len(articles)}.")

    print(f"3. Extracted {len(articles)} entertainment articles successfully.")
    return articles


# Function definition to extract the cartoon of the day from cartoon section
def get_cartoon_of_the_day(page, url="https://ekantipur.com/cartoon"):
    """
    Navigate to the cartoon section and extract the Cartoon of the Day.
    """
    print(f"1. Navigating to {url}...")
    page.goto(url, wait_until="networkidle")

    # wait_for_selector returns the element once it exists, so no separate lookup is needed
    wrapper = page.wait_for_selector("div.cartoon-wrapper")
    print("2. Cartoon page loaded and cartoon wrapper located.")

    # Read data-src before src for lazy-loaded images
    img_el = wrapper.query_selector("div.cartoon-image img")
    image_url = None
    if img_el:
        raw_src = img_el.get_attribute("data-src") or img_el.get_attribute("src")
        if raw_src:
            abs_url = urljoin(url, raw_src)
            parsed = urlparse(abs_url)
            query_params = parse_qs(parsed.query)
            # Use direct image URL instead of resized thumb wrapper
            if "src" in query_params and query_params["src"]:
                image_url = query_params["src"][0]
            else:
                image_url = abs_url

    # Caption has format "<title> - <author>"
    desc_el = wrapper.query_selector("div.cartoon-description p")
    caption = desc_el.text_content().strip() if desc_el else ""

    title = caption
    author = None

    if " - " in caption:
        parts = caption.split(" - ", 1)
        title = parts[0].strip()
        author_part = parts[1].strip()
        author = author_part if author_part else None
    elif caption.endswith(" -"):
        title = caption[:-2].strip()
        author = None

    print("3. Extracted cartoon of the day successfully.")
    return {
        "title": title,
        "image_url": image_url,
        "author": author
    }


# Function definition to save the extracted result to 'output.json' file
def save_output(articles, cartoon, filename="output.json"):
    """
    Save the extracted data into output.json with ensure_ascii=False.
    """
    output_data = {
        "entertainment_news": articles if articles is not None else [],
        "cartoon_of_the_day": cartoon if cartoon is not None else {}
    }

    output_path = Path(__file__).resolve().parent / filename
    print(f"1. Saving output to {output_path}...")

    # Use ensure_ascii=False so Nepali Devanagari text is saved directly instead of unicode escape sequences
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=4)
    print("2. Successfully saved output.json!")


# Main function definition to run the script
def main() -> None:
    articles = []
    cartoon = {}

    print("Starting the Ekantipur Web Scraping Task: ")
    print("==========================================\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Task 1: Extract entertainment news wrapped in try/except so one failure doesn't stop the other
        try:
            articles = get_entertainment_articles(page)
            print("Completed Task 1: Entertainment news extraction.\n")
        except Exception as e:
            print(f"Error extracting entertainment news: {e}")

        # Task 2: Extract cartoon of the day wrapped in try/except so one failure doesn't stop the other
        try:
            cartoon = get_cartoon_of_the_day(page)
            print("Completed Task 2: Cartoon of the day extraction.\n")
        except Exception as e:
            print(f"Error extracting cartoon of the day: {e}")

        browser.close()
        print("Browser closed successfully.\n")

    # Exit with code 1 if both extractions failed to avoid generating an empty output file
    if not articles and not cartoon:
        print("Warning: Both articles and cartoon came back empty. Aborting save.")
        sys.exit(1)

    save_output(articles, cartoon)
    print("\n==========================================")
    print("All tasks completed successfully!")


if __name__ == "__main__":
    main()