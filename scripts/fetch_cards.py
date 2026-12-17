"""Загружает иллюстрации карт Таро из общественного достояния.

Источник — Wikimedia Commons, категория «Rider-Waite tarot deck», файлы
«RWS Tarot 1910 - …» (колода Rider–Waite–Smith 1910 года, художник
Pamela Colman Smith). Все файлы отмечены как Public domain.

Скрипт:
1. читает список карт из android/app/src/main/assets/cards.json;
2. сверяет лицензию каждой картинки через API Wikimedia Commons;
3. скачивает оригиналы в высоком разрешении и сохраняет WebP 400 px;
4. складывает файлы в web/cards и android/app/src/main/assets/cards;
5. пишет web/cards/CREDITS.md с источниками.

Запуск: python scripts/fetch_cards.py
"""

from __future__ import annotations

import io
import json
import re
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CARDS_JSON = ROOT / "android" / "app" / "src" / "main" / "assets" / "cards.json"
WEB_DIR = ROOT / "web" / "cards"
ANDROID_DIR = ROOT / "android" / "app" / "src" / "main" / "assets" / "cards"
USER_AGENT = "MysticTarotApp/1.0 (offline tarot project; card illustrations from Wikimedia Commons)"
API = "https://commons.wikimedia.org/w/api.php"
TARGET_WIDTH = 400
TARGET_HEIGHT = 680
WEBP_QUALITY = 78
DOWNLOAD_WORKERS = 3

MAJOR_TITLES = {
    0: "00 The Fool",
    1: "01 The Magician",
    2: "02 The High Priestess",
    3: "03 The Empress",
    4: "04 The Emperor",
    5: "05 The Hierophant",
    6: "06 The Lovers",
    7: "07 The Chariot",
    8: "08 Strength",
    9: "09 The Hermit",
    10: "10 Wheel of Fortune",
    11: "11 Justice",
    12: "12 The Hanged Man",
    13: "13 Death",
    14: "14 Temperance",
    15: "15 The Devil",
    16: "16 The Tower",
    17: "17 The Star",
    18: "18 The Moon",
    19: "19 The Sun",
    20: "20 Judgement",
    21: "21 The World",
}
SUIT_TITLES = {"wands": "Wands", "cups": "Cups", "swords": "Swords", "pentacles": "Pentacles"}
RANK_TITLES = {
    1: "01 (Ace)",
    11: "11 (Page)",
    12: "12 (Knight)",
    13: "13 (Queen)",
    14: "14 (King)",
}


def commons_title(card: dict) -> str:
    if card["arcana"] == "major":
        suffix = MAJOR_TITLES[int(card["number"])]
    else:
        number = int(card["number"])
        rank = RANK_TITLES.get(number, f"{number:02d}")
        suffix = f"{SUIT_TITLES[card['suit']]} {rank}"
    return f"File:RWS Tarot 1910 - {suffix}.png"


def api(params: dict) -> dict:
    query = {**params, "format": "json", "formatversion": "2"}
    url = f"{API}?{urllib.parse.urlencode(query)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def strip_html(value: str) -> str:
    return re.sub(r"<[^>]+>", "", value or "").strip()


def fetch_metadata(titles: list[str]) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for start in range(0, len(titles), 40):
        chunk = titles[start : start + 40]
        data = api(
            {
                "action": "query",
                "titles": "|".join(chunk),
                "prop": "imageinfo",
                "iiprop": "url|size|extmetadata",
                "iiurlwidth": "500",
            }
        )
        pages = data.get("query", {}).get("pages", [])
        normalized = {
            item.get("from"): item.get("to")
            for item in data.get("query", {}).get("normalized", [])
        }
        by_title = {}
        for page in pages:
            if page.get("missing") or not page.get("imageinfo"):
                raise RuntimeError(f"Файл не найден на Wikimedia Commons: {page.get('title')}")
            by_title[page["title"]] = page
        for title in chunk:
            page = by_title.get(normalized.get(title, title)) or by_title.get(title)
            if page is None:
                raise RuntimeError(f"Не удалось получить метаданные для {title}")
            info = page["imageinfo"][0]
            meta = info.get("extmetadata", {})
            license_short = strip_html(meta.get("LicenseShortName", {}).get("value", ""))
            license_code = strip_html(meta.get("License", {}).get("value", ""))
            copyrighted = strip_html(meta.get("Copyrighted", {}).get("value", ""))
            attribution = strip_html(meta.get("AttributionRequired", {}).get("value", ""))
            if not (
                license_short.lower() == "public domain"
                and license_code.lower() == "pd"
                and copyrighted.lower() == "false"
                and attribution.lower() == "false"
            ):
                raise RuntimeError(
                    f"Лицензия {title} не является общественным достоянием: "
                    f"{license_short!r}, {license_code!r}, copyrighted={copyrighted!r}, "
                    f"attribution={attribution!r}"
                )
            result[title] = {
                "title": page["title"],
                "source_page": "https://commons.wikimedia.org/wiki/"
                + urllib.parse.quote(page["title"].replace(" ", "_")),
                "download_url": info.get("thumburl") or info["url"],
                "original_url": info["url"],
                "original_width": info["width"],
                "original_height": info["height"],
                "license": license_short,
                "artist": strip_html(meta.get("Artist", {}).get("value", "")),
                "credit": strip_html(meta.get("Credit", {}).get("value", "")),
                "date": strip_html(meta.get("DateTimeOriginal", {}).get("value", "")),
            }
    return result


def download(url: str, attempts: int = 3) -> bytes:
    clean_url = url.split("?")[0]
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(clean_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except Exception as error:  # noqa: BLE001
            last_error = error
            if attempt < attempts:
                time.sleep(2 * attempt)
    raise RuntimeError(f"Не удалось скачать {clean_url}: {last_error}")


def normalize(image: Image.Image) -> Image.Image:
    """Центрирует скан под соотношение 400×680, срезая только внешние поля."""
    image = image.convert("RGB")
    target_ratio = TARGET_WIDTH / TARGET_HEIGHT
    width, height = image.size
    if width / height > target_ratio:
        new_width = round(height * target_ratio)
        left = (width - new_width) // 2
        image = image.crop((left, 0, left + new_width, height))
    elif width / height < target_ratio:
        new_height = round(width / target_ratio)
        top = (height - new_height) // 2
        image = image.crop((0, top, width, top + new_height))
    return image.resize((TARGET_WIDTH, TARGET_HEIGHT), Image.LANCZOS)


def convert(raw: bytes, target: Path) -> None:
    image = normalize(Image.open(io.BytesIO(raw)))
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, "WEBP", quality=WEBP_QUALITY, method=6)


def build_credits(entries: list[tuple[dict, dict]]) -> str:
    lines = [
        "# Иллюстрации карт Таро",
        "",
        "Колода: Rider–Waite–Smith, издание 1910 года (William Rider & Son, Лондон).",
        "Художник: Pamela Colman Smith (1878–1951) под руководством Arthur Edward Waite.",
        "Статус: общественное достояние (Public domain), атрибуция не требуется.",
        "",
        "Файлы загружены из категории [Rider-Waite tarot deck]"
        "(https://commons.wikimedia.org/wiki/Category:Rider-Waite_tarot_deck) "
        "на Wikimedia Commons и оптимизированы в WebP (400 px по ширине).",
        "Скрипт загрузки: `scripts/fetch_cards.py`.",
        "",
        "| Файл | Карта | Источник | Лицензия |",
        "| --- | --- | --- | --- |",
    ]
    for card, meta in entries:
        slug = card["slug"]
        title = meta["title"].removeprefix("File:")
        lines.append(
            f"| `{slug}.webp` | {card['name_ru']} ({card['name']}) | "
            f"[{title}]({meta['source_page']}) | {meta['license']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    cards = json.loads(CARDS_JSON.read_text(encoding="utf-8"))
    if len(cards) != 78:
        raise RuntimeError(f"Ожидалось 78 карт, найдено {len(cards)}")
    titles = [commons_title(card) for card in cards]
    if len(set(titles)) != len(titles):
        raise RuntimeError("Названия файлов на Commons повторяются")

    print(f"Проверяем лицензии {len(titles)} файлов на Wikimedia Commons...")
    metadata = fetch_metadata(titles)
    print("Все файлы в общественном достоянии (Public domain).")

    WEB_DIR.mkdir(parents=True, exist_ok=True)
    ANDROID_DIR.mkdir(parents=True, exist_ok=True)
    entries: list[tuple[dict, dict]] = [(card, metadata[commons_title(card)]) for card in cards]

    with tempfile.TemporaryDirectory(prefix="mystic-cards-") as tmp:
        def task(pair: tuple[dict, dict]) -> tuple[str, int]:
            card, meta = pair
            raw = download(meta["download_url"])
            normalized = Path(tmp) / f"{card['slug']}.webp"
            convert(raw, normalized)
            data = normalized.read_bytes()
            for directory in (WEB_DIR, ANDROID_DIR):
                (directory / f"{card['slug']}.webp").write_bytes(data)
            return card["slug"], len(data)

        total_bytes = 0
        done = 0
        with ThreadPoolExecutor(max_workers=DOWNLOAD_WORKERS) as pool:
            for slug, size in pool.map(task, entries):
                done += 1
                total_bytes += size
                print(f"[{done:02d}/78] {slug}.webp — {size // 1024} КБ", flush=True)

    (WEB_DIR / "CREDITS.md").write_text(build_credits(entries), encoding="utf-8")
    (WEB_DIR / "manifest.json").write_text(
        json.dumps(
            [
                {
                    "slug": card["slug"],
                    "name": card["name"],
                    "name_ru": card["name_ru"],
                    "commons_title": meta["title"],
                    "source_page": meta["source_page"],
                    "license": meta["license"],
                    "artist": meta["artist"],
                    "date": meta["date"],
                }
                for card, meta in entries
            ],
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"Готово: 78 карт, {total_bytes / 1024 / 1024:.2f} МБ "
        f"(WebP {TARGET_WIDTH}×{TARGET_HEIGHT}, q{WEBP_QUALITY})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
