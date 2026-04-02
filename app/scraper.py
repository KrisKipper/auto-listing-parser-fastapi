import asyncio
import re
from urllib.parse import urljoin

from app.config import ENCAR_LIST_URL, MAX_CARS
from app.models import Car


def normalize_spaces(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def parse_year(text: str) -> str:
    match = re.search(r"(19|20)\d{2}", text)
    return match.group(0) if match else "N/A"


def parse_mileage(text: str) -> str:
    match = re.search(r"([\d,]+)\s*km", text.lower())
    if not match:
        return "N/A"
    return f"{match.group(1)} km"


def parse_price(text: str) -> str:
    cleaned = normalize_spaces(text)
    if not cleaned:
        return "N/A"
    return cleaned


def demo_cars() -> list[Car]:
    return [
        Car(
            brand="Mercedes-Benz",
            model="S-Class",
            year="2021",
            mileage="42,000 km",
            price="$88,000",
            photo="https://images.unsplash.com/photo-1553440569-bcc63803a83d?auto=format&fit=crop&w=1200&q=80",
            source_url=ENCAR_LIST_URL,
        ),
        Car(
            brand="BMW",
            model="X5",
            year="2020",
            mileage="57,300 km",
            price="$54,500",
            photo="https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&w=1200&q=80",
            source_url=ENCAR_LIST_URL,
        ),
        Car(
            brand="Porsche",
            model="Cayenne",
            year="2019",
            mileage="63,100 km",
            price="$61,900",
            photo="https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=80",
            source_url=ENCAR_LIST_URL,
        ),
        Car(
            brand="Lexus",
            model="RX 350",
            year="2022",
            mileage="24,900 km",
            price="$52,000",
            photo="https://images.unsplash.com/photo-1494976388531-d1058494cdd8?auto=format&fit=crop&w=1200&q=80",
            source_url=ENCAR_LIST_URL,
        ),
        Car(
            brand="Audi",
            model="A7",
            year="2021",
            mileage="38,200 km",
            price="$49,700",
            photo="https://images.unsplash.com/photo-1549924231-f129b911e442?auto=format&fit=crop&w=1200&q=80",
            source_url=ENCAR_LIST_URL,
        ),
        Car(
            brand="Land Rover",
            model="Range Rover Sport",
            year="2020",
            mileage="51,600 km",
            price="$73,400",
            photo="https://images.unsplash.com/photo-1617814076668-8df43cc97cf8?auto=format&fit=crop&w=1200&q=80",
            source_url=ENCAR_LIST_URL,
        ),
    ]


async def scrape_cars(limit: int = MAX_CARS) -> list[Car]:
    try:
        from playwright.async_api import async_playwright
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Playwright is not installed. Run: pip install playwright && "
            "python -m playwright install chromium"
        ) from exc

    results: list[Car] = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
        )
        page = await context.new_page()
        await page.goto(ENCAR_LIST_URL, wait_until="domcontentloaded", timeout=120_000)
        await page.wait_for_timeout(3000)

        # Try a few common card selectors used by ENCAR pages.
        card_selectors = [
            ".srp_list li",
            ".vehicle_list li",
            ".list li",
            "li[data-index]",
        ]

        cards = []
        for selector in card_selectors:
            nodes = await page.query_selector_all(selector)
            if nodes:
                cards = nodes
                break

        for card in cards[:limit]:
            title = ""
            year_mileage_text = ""
            price_text = ""
            photo = ""
            href = ""

            title_selectors = [".model", ".title", ".name", "strong", "a"]
            for ts in title_selectors:
                el = await card.query_selector(ts)
                if el:
                    title = normalize_spaces(await el.inner_text())
                    if title:
                        break

            meta_selectors = [".year", ".info", ".etc", ".sub", ".txt"]
            for ms in meta_selectors:
                el = await card.query_selector(ms)
                if el:
                    year_mileage_text = normalize_spaces(await el.inner_text())
                    if year_mileage_text:
                        break

            price_selectors = [".price", ".cost", ".num", ".amount", ".pay"]
            for ps in price_selectors:
                el = await card.query_selector(ps)
                if el:
                    price_text = normalize_spaces(await el.inner_text())
                    if price_text:
                        break

            img = await card.query_selector("img")
            if img:
                photo = (await img.get_attribute("src")) or ""
                photo = urljoin(ENCAR_LIST_URL, photo)

            anchor = await card.query_selector("a")
            if anchor:
                href = (await anchor.get_attribute("href")) or ""
                href = urljoin(ENCAR_LIST_URL, href)

            full_title = normalize_spaces(title)
            parts = full_title.split(" ", 1)
            brand = parts[0] if parts else "N/A"
            model = parts[1] if len(parts) > 1 else full_title or "N/A"

            car = Car(
                brand=brand,
                model=model,
                year=parse_year(year_mileage_text),
                mileage=parse_mileage(year_mileage_text),
                price=parse_price(price_text),
                photo=photo or "https://via.placeholder.com/800x500?text=No+Image",
                source_url=href or ENCAR_LIST_URL,
            )

            # Keep only reasonably complete cards.
            if car.model != "N/A":
                results.append(car)

        await context.close()
        await browser.close()

    return results if results else demo_cars()


def scrape_cars_sync(limit: int = MAX_CARS) -> list[Car]:
    return asyncio.run(scrape_cars(limit=limit))
