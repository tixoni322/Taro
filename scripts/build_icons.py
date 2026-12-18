"""Генерирует авторский логотип и набор иконок Mystic Tarot.

Один набор SVG-путей используется для:
- веб-спрайта web/icons.svg (встраивается в страницу);
- favicon web/favicon.svg;
- Android vector drawables в res/drawable;
- adaptive launcher icon.

Запуск: python scripts/build_icons.py
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_ICONS = ROOT / "web" / "icons.svg"
WEB_FAVICON = ROOT / "web" / "favicon.svg"
ANDROID_DRAWABLE = ROOT / "android" / "app" / "src" / "main" / "res" / "drawable"

STROKE = (
    'fill="none" stroke="currentColor" stroke-width="1.6" '
    'stroke-linecap="round" stroke-linejoin="round"'
)
FILL = 'fill="currentColor" stroke="none"'


def rr(x: float, y: float, w: float, h: float, r: float) -> str:
    """Скруглённый прямоугольник как path data."""
    return (
        f"M{x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}"
        f"V{y + h - r}A{r} {r} 0 0 1 {x + w - r} {y + h}"
        f"H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}"
        f"V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z"
    )


def circle(cx: float, cy: float, r: float) -> str:
    """Окружность как path data (для SVG и Android)."""
    return (
        f"M{cx - r} {cy}a{r} {r} 0 1 0 {2 * r} 0"
        f"a{r} {r} 0 1 0 {-2 * r} 0Z"
    )


def star4(cx: float, cy: float, r: float) -> str:
    """Четырёхлучевая звезда с тонкими лучами."""
    inner = r * 0.28
    return (
        f"M{cx} {cy - r}L{cx + inner} {cy - inner}L{cx + r} {cy}"
        f"L{cx + inner} {cy + inner}L{cx} {cy + r}"
        f"L{cx - inner} {cy + inner}L{cx - r} {cy}"
        f"L{cx - inner} {cy - inner}Z"
    )


# Логотип: месяц, несущий звезду. Авторская геометрия Mystic Tarot.
LOGO_CRESCENT = "M15.4 3.2A9.2 9.2 0 1 0 20.8 19.4A7.5 7.5 0 1 1 15.4 3.2Z"
LOGO_STAR = star4(19, 5, 2.2)

ICONS: dict[str, dict] = {
    # ── Расклады ──────────────────────────────────────────
    "single": {
        "label": "Одна карта",
        "attrs": STROKE,
        "paths": [
            rr(8.5, 3.5, 7, 17, 1.8),
            star4(12, 12, 2.4),
        ],
    },
    "three": {
        "label": "Три карты",
        "attrs": STROKE,
        "paths": [
            rr(4.5, 7, 4, 10, 1.2),
            rr(10, 3.5, 4, 17, 1.2),
            rr(15.5, 7, 4, 10, 1.2),
        ],
    },
    "celtic": {
        "label": "Кельтский крест",
        "attrs": STROKE,
        "paths": [
            rr(10, 2.5, 4, 19, 1.4),
            rr(2.5, 10, 19, 4, 1.4),
            circle(12, 12, 1.2),
        ],
    },
    "horseshoe": {
        "label": "Подкова",
        "attrs": STROKE,
        "paths": [
            "M6 3.5v8a6 6 0 0 0 12 0v-8",
            circle(6, 3.5, 0.8),
            circle(18, 3.5, 0.8),
            circle(12, 17.5, 0.8),
        ],
    },
    "choice": {
        "label": "Перекрёсток",
        "attrs": STROKE,
        "paths": [
            "M12 3.5v16",
            "M5 6.5h14",
            "M5 6.5L3 11.5M5 6.5L7 11.5",
            "M3 11.5a2.5 2.5 0 0 0 5 0",
            "M19 6.5L17 11.5M19 6.5L21 11.5",
            "M17 11.5a2.5 2.5 0 0 0 5 0",
            "M8 20.5h8",
        ],
    },
    "yesno": {
        "label": "Да или нет",
        "attrs": STROKE,
        "paths": [
            circle(12, 12, 8.5),
            "M12 3.5v17",
            star4(8, 12, 1.8),
            circle(16.2, 12, 0.9),
        ],
    },
    "bridge": {
        "label": "Мост между вами",
        "attrs": STROKE,
        "paths": [
            "M3 18.5v-5a9 9 0 0 1 18 0v5",
            "M2.5 18.5h19",
            "M7 18.5v-5M12 18.5v-7M17 18.5v-5",
            circle(3, 18.5, 0.8),
            circle(21, 18.5, 0.8),
        ],
    },
    "spark": {
        "label": "Искра",
        "attrs": STROKE,
        "paths": [
            "M12 20.5s-7.5-4.7-7.5-9.6A4.2 4.2 0 0 1 12 8a4.2 4.2 0 0 1 7.5 2.9c0 4.9-7.5 9.6-7.5 9.6Z",
            star4(18.5, 4.5, 2),
        ],
    },
    "career": {
        "label": "Карьерный компас",
        "attrs": STROKE,
        "paths": [
            circle(12, 12, 8.5),
            "M15.5 8.5l-2.2 5.3-5.3 2.2 2.2-5.3Z",
            circle(12, 12, 0.9),
            "M12 3.5v1.5M12 19v1.5M3.5 12h1.5M19 12h1.5",
        ],
    },
    "money": {
        "label": "Денежный поток",
        "attrs": STROKE,
        "paths": [
            circle(12, 12, 8.5),
            circle(12, 12, 5.5),
            star4(12, 12, 2.4),
        ],
    },
    "month": {
        "label": "Лунный месяц",
        "attrs": STROKE,
        "paths": [
            "M15.4 3.2A9.2 9.2 0 1 0 20.8 19.4A7.5 7.5 0 1 1 15.4 3.2Z",
            star4(19, 5, 1.8),
            circle(5.5, 18.5, 0.7),
        ],
    },
    "open": {
        "label": "Открытая книга",
        "attrs": STROKE,
        "paths": [
            "M12 6.2C10 4.8 7 4.2 4 4.2v13.6c3 0 6 .6 8 2 2-1.4 5-2 8-2V4.2c-3 0-6 .6-8 2Z",
            "M12 6.2v13.6",
            "M6 8.5c1.5 0 3 .3 4 .8M6 12c1.5 0 3 .3 4 .8",
            "M14 9.3c1-.5 2.5-.8 4-.8M14 12.8c1-.5 2.5-.8 4-.8",
        ],
    },
    # ── Практики ──────────────────────────────────────────
    "matrix": {
        "label": "Матрица судьбы",
        "attrs": STROKE,
        "paths": [
            "M12 3l2.1 6.9L21 12l-6.9 2.1L12 21l-2.1-6.9L3 12l6.9-2.1Z",
            circle(6.5, 6.5, 0.7),
            circle(17.5, 6.5, 0.7),
            circle(6.5, 17.5, 0.7),
            circle(17.5, 17.5, 0.7),
        ],
    },
    "pythagoras": {
        "label": "Квадрат Пифагора",
        "attrs": STROKE,
        "paths": [
            rr(3.5, 3.5, 17, 17, 1.5),
            "M9.2 3.5v17M14.8 3.5v17",
            "M3.5 9.2h17M3.5 14.8h17",
        ],
    },
    "fate-graph": {
        "label": "График судьбы",
        "attrs": STROKE,
        "paths": [
            "M4 3.5v17h17",
            "M6 16.5l4-5 3 3 5-7",
            circle(6, 16.5, 0.9),
            circle(10, 11.5, 0.9),
            circle(13, 14.5, 0.9),
            circle(18, 7.5, 0.9),
        ],
    },
    "energy": {
        "label": "Энергетический тип",
        "attrs": STROKE,
        "paths": [
            circle(12, 12, 8.5),
            "M13.2 6.5l-4 6h3l-1.4 5 4.2-6.2h-3Z",
        ],
    },
    "destiny-number": {
        "label": "Число судьбы",
        "attrs": STROKE,
        "paths": [
            "M12 12c-1.6-2.1-3.1-3.5-5-3.5a3.5 3.5 0 0 0 0 7c1.9 0 3.4-1.4 5-3.5 1.6 2.1 3.1 3.5 5 3.5a3.5 3.5 0 0 0 0-7c-1.9 0-3.4 1.4-5 3.5Z",
        ],
    },
    "natal": {
        "label": "Натальная карта",
        "attrs": STROKE,
        "paths": [
            circle(12, 12, 4.2),
            "M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2",
            "M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6",
        ],
    },
    "transits": {
        "label": "Транзиты",
        "attrs": STROKE,
        "paths": [
            circle(9, 12, 4.5),
            circle(15, 12, 4.5),
            circle(12, 12, 0.9),
        ],
    },
    "bazi": {
        "label": "Бацзы",
        "attrs": STROKE,
        "paths": [
            "M5 3.5v17M9.7 3.5v17M14.3 3.5v17M19 3.5v17",
            "M3.5 4h17M3.5 20h17",
            circle(12, 12, 2.2),
        ],
    },
    "iching": {
        "label": "Книга перемен",
        "attrs": STROKE,
        "paths": [
            "M4 7h16",
            "M4 12h6M14 12h6",
            "M4 17h16",
        ],
    },
    "human-design": {
        "label": "Дизайн человека",
        "attrs": STROKE,
        "paths": [
            "M12 3.5L21 19H3Z",
            "M12 9l4.5 8h-9Z",
            circle(12, 14, 0.9),
        ],
    },
    "hologenetics": {
        "label": "Хологенетика",
        "attrs": STROKE,
        "paths": [
            "M12 3l1.8 7.2L21 12l-7.2 1.8L12 21l-1.8-7.2L3 12l7.2-1.8Z",
            circle(5, 5, 0.7),
            circle(19, 5, 0.7),
            circle(19, 19, 0.7),
        ],
    },
    "astrocart": {
        "label": "Астрокарта",
        "attrs": STROKE,
        "paths": [
            circle(12, 12, 8.5),
            "M12 3.5c2.8 3 2.8 14 0 17M12 3.5c-2.8 3-2.8 14 0 17",
            "M3.5 12h17",
            star4(17, 7, 1.6),
        ],
    },
    "three-archetypes": {
        "label": "Три архетипа",
        "attrs": STROKE,
        "paths": [
            "M12 4v16",
            "M7 7v3a5 5 0 0 0 10 0V7",
            "M7 7h2M15 7h2",
            "M9 20h6",
            circle(12, 4, 0.8),
        ],
    },
    "dreams": {
        "label": "Сны",
        "attrs": STROKE,
        "paths": [
            "M15.4 3.2A9.2 9.2 0 1 0 20.8 19.4A7.5 7.5 0 1 1 15.4 3.2Z",
            circle(19, 5, 1),
            circle(21, 9, 0.7),
            circle(18, 12, 0.6),
        ],
    },
    "book-of-fate": {
        "label": "Книга судеб",
        "attrs": STROKE,
        "paths": [
            "M12 6.2C10 4.8 7 4.2 4 4.2v13.6c3 0 6 .6 8 2 2-1.4 5-2 8-2V4.2c-3 0-6 .6-8 2Z",
            "M12 6.2v13.6",
            star4(16, 11, 1.6),
        ],
    },
    "past-life": {
        "label": "Прошлая жизнь",
        "attrs": STROKE,
        "paths": [
            "M6 3.5h12M6 20.5h12",
            "M7.5 3.5c0 4.5 4.5 5.5 4.5 8.5s-4.5 4-4.5 8.5",
            "M16.5 3.5c0 4.5-4.5 5.5-4.5 8.5s4.5 4 4.5 8.5",
            star4(12, 12, 1.4),
        ],
    },
    "names": {
        "label": "Мир имён",
        "attrs": STROKE,
        "paths": [
            "M20.5 3.5c-6 1-10.5 5-12.5 9.5l-2.5 2.5 3-1c4.5-2 8.5-6.5 12-11Z",
            "M8 16.5l-3 4",
            "M11 10c2-2 4.5-3.5 7-4.5",
        ],
    },
}


def svg_symbol(icon_id: str, icon: dict) -> str:
    paths = "".join(f'<path d="{path}"/>' for path in icon["paths"])
    return (
        f'<symbol id="icon-{icon_id}" viewBox="0 0 24 24" {icon["attrs"]}>'
        f"{paths}</symbol>"
    )


def write_web_sprite() -> None:
    symbols = [
        f'<symbol id="icon-logo" viewBox="0 0 24 24" {FILL}>'
        f'<path d="{LOGO_CRESCENT}"/><path d="{LOGO_STAR}"/></symbol>'
    ]
    symbols.extend(svg_symbol(name, icon) for name, icon in ICONS.items())
    content = (
        '<svg xmlns="http://www.w3.org/2000/svg" style="display:none" '
        'aria-hidden="true">\n  '
        + "\n  ".join(symbols)
        + "\n</svg>\n"
    )
    WEB_ICONS.write_text(content, encoding="utf-8", newline="\n")


def write_favicon() -> None:
    content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="15" fill="#0B0A14"/>
  <circle cx="32" cy="32" r="26" fill="none" stroke="#D9B56C" stroke-opacity=".3"/>
  <g transform="translate(8 8) scale(2)">
    <path d="{LOGO_CRESCENT}" fill="#D9B56C"/>
    <path d="{LOGO_STAR}" fill="#F2EDFF"/>
  </g>
</svg>
"""
    WEB_FAVICON.write_text(content, encoding="utf-8", newline="\n")


def android_path(path: str, fill: str, stroke: str | None = None) -> str:
    if stroke:
        return (
            f'    <path\n'
            f'        android:pathData="{path}"\n'
            f'        android:fillColor="@android:color/transparent"\n'
            f'        android:strokeColor="{stroke}"\n'
            f'        android:strokeWidth="1.6"\n'
            f'        android:strokeLineCap="round"\n'
            f'        android:strokeLineJoin="round" />'
        )
    return (
        f'    <path\n'
        f'        android:pathData="{path}"\n'
        f'        android:fillColor="{fill}" />'
    )


def write_android_icon(name: str, icon: dict) -> None:
    body = "\n".join(android_path(path, "#FFFFFFFF", "#FFFFFFFF") for path in icon["paths"])
    content = (
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="24dp"\n'
        '    android:height="24dp"\n'
        '    android:viewportWidth="24"\n'
        '    android:viewportHeight="24">\n'
        f"{body}\n"
        "</vector>\n"
    )
    (ANDROID_DRAWABLE / f"ic_{name.replace('-', '_')}.xml").write_text(
        content, encoding="utf-8", newline="\n"
    )


def write_android_logo() -> None:
    content = (
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="24dp"\n'
        '    android:height="24dp"\n'
        '    android:viewportWidth="24"\n'
        '    android:viewportHeight="24">\n'
        f'    <path android:pathData="{LOGO_CRESCENT}" android:fillColor="#FFFFFFFF" />\n'
        f'    <path android:pathData="{LOGO_STAR}" android:fillColor="#FFFFFFFF" />\n'
        "</vector>\n"
    )
    (ANDROID_DRAWABLE / "ic_logo.xml").write_text(content, encoding="utf-8", newline="\n")


def write_launcher() -> None:
    content = (
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="108dp"\n'
        '    android:height="108dp"\n'
        '    android:viewportWidth="108"\n'
        '    android:viewportHeight="108">\n'
        '    <group\n'
        '        android:scaleX="2.4"\n'
        '        android:scaleY="2.4"\n'
        '        android:translateX="25.2"\n'
        '        android:translateY="25.2">\n'
        f'        <path\n'
        f'            android:pathData="{circle(12, 12, 10.2)}"\n'
        '            android:fillColor="@android:color/transparent"\n'
        '            android:strokeColor="#55D9B56C"\n'
        '            android:strokeWidth="0.7" />\n'
        f'        <path android:pathData="{LOGO_CRESCENT}" android:fillColor="#D9B56C" />\n'
        f'        <path android:pathData="{LOGO_STAR}" android:fillColor="#F2EDFF" />\n'
        "    </group>\n"
        "</vector>\n"
    )
    (ANDROID_DRAWABLE / "ic_launcher_foreground.xml").write_text(
        content, encoding="utf-8", newline="\n"
    )


def main() -> None:
    ANDROID_DRAWABLE.mkdir(parents=True, exist_ok=True)
    write_web_sprite()
    write_favicon()
    write_android_logo()
    write_launcher()
    for name, icon in ICONS.items():
        write_android_icon(name, icon)
    print(f"web sprite: {WEB_ICONS} ({len(ICONS) + 1} symbols)")
    print(f"favicon: {WEB_FAVICON}")
    print(f"android icons: {len(ICONS) + 2} drawables -> {ANDROID_DRAWABLE}")


if __name__ == "__main__":
    main()
