# Mystic Tarot

Приложение для раскладов Таро: автономный Android-клиент на **Kotlin + Jetpack Compose**, статичная веб-версия на **GitHub Pages**, REST API на **FastAPI**, база **PostgreSQL**, упаковка в **Docker** и пайплайны **GitHub Actions (CI/CD)**.

В колоде все 78 карт: 22 старших аркана и 56 младших (Жезлы, Кубки, Мечи, Пентакли) с прямыми и перевёрнутыми значениями на русском языке. Каждая карта проиллюстрирована гравюрой из колоды Райдера–Уэйта–Смита 1910 года (общественное достояние).

- **Android-приложение работает полностью офлайн**: колода лежит в `assets/cards.json`, иллюстрации — в `assets/cards/*.webp`, история — в `SharedPreferences`. Сервер и интернет не нужны.
- **Веб-версия**: https://tixoni322.github.io/Taro/ — данные и иллюстрации встроены в страницу, история хранится в `localStorage`.
- **APK**: https://github.com/tixoni322/Taro/releases/latest

## Возможности

- Каталог из 12 собственных раскладов с поиском и фильтрами по категориям.
- Экран гадания для выбранной схемы: вопрос, позиции карт и сохранение результата.
- Тематический подбор карт: система определяет тему вопроса и учитывает смысл позиции расклада, а тема сохраняется в истории.
- Анимация перемешивания колоды и поочерёдное 3D-появление карт (с поддержкой отключения анимаций).
- 17 офлайн-практик в трёх разделах: нумерология (5), символическая астрология (7), архетипы, сны и имена (5) — всего 30 режимов.
- Главный экран-хаб с популярными схемами, практиками и последним раскладом.
- Случайная ориентация карт (прямая/перевёрнутая) и сохранение истории раскладов.
- Иллюстрации всех 78 карт (общественное достояние, Rider–Waite–Smith 1910): веер в hero-блоке веб-версии, карты расклада с поворотом перевёрнутых, офлайн-картинки в Android.
- Авторский логотип Mystic Tarot (золотой месяц со звездой) и собственный набор из 30 SVG-иконок: 12 раскладов, 17 практик и логотип; в вебе используются inline-спрайт и favicon, в Android — vector drawables и adaptive launcher icon.
- Автономный режим: главный экран открывается сразу, аккаунт и вход не нужны.
- Просмотр и удаление сохранённых раскладов, детали с полными значениями карт.
- Веб-версия без API-запросов: каталог, гадание и история работают в браузере.
- Бэкенд с JWT-аутентификацией, Swagger UI и OpenAPI-схемой сохранён для развития API.
- Миграции Alembic, автоматический сидинг колоды при старте.
- Тёмная «мистическая» тема Compose, экраны каталога, гадания, истории и деталей.
- Тесты API на pytest (каталог раскладов, гадания, авторизация), unit-тесты Android, линтеры.
- Docker Compose для локального запуска и production-конфигурация.
- CI для бэкенда и Android, CD с публикацией Docker-образа в GHCR и APK в GitHub Releases.

## Стек

| Слой | Технологии |
| --- | --- |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2 (async), Pydantic 2, Alembic, PyJWT, Argon2 |
| База данных | PostgreSQL 18 |
| Android | Kotlin 2.4, Jetpack Compose (Material 3), Navigation Compose, ViewModel + StateFlow, Gson, SharedPreferences |
| Веб-версия | HTML/CSS/JS без фреймворков, данные встроены в страницу, GitHub Pages |
| Сборка Android | Gradle 9.8.1, AGP 9.5.1, JDK 21, compileSdk 37 |
| Инфраструктура | Docker, Docker Compose, GitHub Actions |

## Быстрый старт

### 1. Запуск бэкенда и PostgreSQL

Нужен установленный Docker Desktop (или Docker Engine + Compose).

```bash
cp .env.example .env
# при необходимости отредактируйте .env и задайте свой SECRET_KEY
docker compose up --build -d
```

Проверка:

```bash
curl http://localhost:8000/health
# {"status":"ok","database":"ok","version":"1.0.0"}
```

- Swagger UI: http://localhost:8000/docs
- API: http://localhost:8000/api/v1
- PostgreSQL доступен на хосте по порту **5433** (чтобы не конфликтовать с локальным Postgres на 5432).

Остановить:

```bash
docker compose down          # данные сохранятся в volume pgdata
docker compose down -v       # удалить и данные
```

### 2. Запуск Android-приложения

Требования: Android Studio (или JDK 21 + Android SDK 37), эмулятор или устройство. Нужные пакеты SDK устанавливаются командой `sdkmanager "platforms;android-37.0" "build-tools;36.0.0" "platform-tools"` (в новых cmdline-tools — `android sdk install "platforms/android-37.0" "build-tools/36.0.0" "platform-tools"`).

```bash
cd android
./gradlew assembleDebug
```

APK: `android/app/build/outputs/apk/debug/app-debug.apk`.

Приложение автономно: при первом запуске главный экран открывается сразу, колода читается из `assets/cards.json`, расклады сохраняются в `SharedPreferences`. Адрес API, вход и интернет не требуются.

Готовый debug APK также публикуется в [GitHub Releases](https://github.com/tixoni322/Taro/releases/latest).

### 3. Веб-версия

Публичная ссылка: **https://tixoni322.github.io/Taro/** (источник — каталог `docs/`; прежний адрес `user569name.github.io/my-project` после переезда репозитория не работает).

Пересобрать страницу с актуальными раскладами и колодой:

```bash
# бэкенд должен быть запущен на http://127.0.0.1:8000
python scripts/build_web.py
```

Скрипт встраивает данные в `web/index.template.html`, подставляет SVG-спрайт иконок `web/icons.svg`, записывает результат в `backend/static/index.html` и `docs/index.html`, копирует `web/favicon.svg`, а также 78 иллюстраций из `web/cards/` в `docs/cards/` и `backend/static/cards/` (бэкенд раздаёт их по пути `/cards`). Страница не делает API-запросов; история хранится в `localStorage`.

### Иллюстрации карт

Все 78 иллюстраций взяты из категории [Rider-Waite tarot deck](https://commons.wikimedia.org/wiki/Category:Rider-Waite_tarot_deck) на Wikimedia Commons (файлы `RWS Tarot 1910 - …`, колода Rider–Waite–Smith 1910 года, художник Pamela Colman Smith). У каждого файла проверена лицензия через API Commons: **Public domain**, атрибуция не требуется.

- Формат: WebP 400×680 px, качество 78 (единый формат для веба и Android, около 5,3 МБ на 78 карт).
- Где лежат: `web/cards/` — источник, `android/app/src/main/assets/cards/` — офлайн-копия для APK, `docs/cards/` и `backend/static/cards/` — копии для публикации и бэкенда.
- Источники и лицензии: `web/cards/CREDITS.md` и `web/cards/manifest.json`.
- Пересобрать/проверить лицензии:

```bash
python scripts/fetch_cards.py
python scripts/build_web.py
```

Для `fetch_cards.py` нужен Pillow (`pip install pillow`). Скрипт заново сверяет лицензию каждого файла на Commons, скачивает и нормализует изображения; если хотя бы один файл не в общественном достоянии, загрузка прерывается.

### Логотип и иконки

Вся графика интерфейса, кроме иллюстраций 78 карт, авторская: золотой месяц с четырёхлучевой звездой и 30 линейных SVG-иконок в едином стиле (толщина штриха 1,6 px, `currentColor`, сетка 24×24).

- **Веб**: `web/icons.svg` — inline-спрайт из 30 `<symbol>` (`icon-logo`, 12 иконок раскладов `icon-single`…`icon-open`, 17 иконок практик `icon-matrix`…`icon-names`). Спрайт встраивается в начало `<body>` при сборке, элементы используют `<svg viewBox="0 0 24 24"><use href="#icon-…"></use></svg>`. `web/favicon.svg` подключён в `<head>` и копируется в `docs/` и `backend/static/`.
- **Android**: те же пути сгенерированы как vector drawables в `android/app/src/main/res/drawable/` (`ic_logo`, `ic_<id>`) и foreground адаптивной иконки запуска `ic_launcher_foreground` (фон `#0B0A14`); маппинг — `ui/components/AppIcons.kt`. Работает офлайн, без растровых PNG.
- **Пересобрать всё из одного источника** (после правки путей в генераторе):

```bash
python scripts/build_icons.py   # web/icons.svg, web/favicon.svg, res/drawable/ic_*.xml
python scripts/build_web.py     # пересборка страницы с новым спрайтом и favicon
```

## Локальная разработка бэкенда без Docker

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env   # DATABASE_URL указывает на localhost:5433
alembic upgrade head
uvicorn app.main:app --reload
```

Если PostgreSQL запущен через `docker compose`, backend можно запускать локально, используя `localhost:5433`.

### Тесты и линтеры

```bash
cd backend
ruff check .
ruff format --check .
pytest -q
```

Тесты по умолчанию используют SQLite in-memory, а в CI — PostgreSQL из service-контейнера.

### Сборка Android и проверки

```bash
cd android
./gradlew testDebugUnitTest lintDebug assembleDebug
```

## API

API используется веб-бэкендом и доступен для развития интеграций; Android-приложению и статичной веб-версии он не нужен.

Базовый префикс: `/api/v1`.

| Метод | Путь | Описание | Авторизация |
| --- | --- | --- | --- |
| POST | `/auth/register` | Регистрация, возвращает JWT | — |
| POST | `/auth/login` | Вход по email/паролю | — |
| POST | `/auth/token` | OAuth2 form-вход для Swagger | — |
| GET | `/auth/me` | Текущий пользователь | Bearer |
| GET | `/tarot/cards` | Колода (можно фильтровать `?arcana=major`) | — |
| GET | `/tarot/spreads` | Каталог раскладов и их позиций | — |
| POST | `/tarot/draw` | Сделать расклад | Bearer |
| GET | `/tarot/readings` | История раскладов (`limit`, `offset`) | Bearer |
| GET | `/tarot/readings/{id}` | Расклад по id | Bearer |
| DELETE | `/tarot/readings/{id}` | Удалить расклад | Bearer |
| GET | `/health` | Проверка API и БД | — |

Пример:

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"luna@example.com","password":"password123","display_name":"Луна"}'

curl -X POST http://localhost:8000/api/v1/tarot/draw \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"question":"Стоит ли мне менять работу?","spread":"three"}'
```

## Структура проекта

```
.
├── backend/
│   ├── app/
│   │   ├── api/            # роутеры и зависимости
│   │   ├── core/           # конфигурация, JWT, расклады
│   │   ├── db/             # сессии, модели, сидинг колоды
│   │   ├── schemas/        # Pydantic-схемы
│   │   ├── services/       # бизнес-логика раскладов
│   │   └── main.py         # точка входа FastAPI
│   ├── migrations/         # Alembic
│   ├── tests/
│   ├── Dockerfile
│   └── requirements*.txt
├── android/
│   └── app/src/main/
│       ├── assets/cards.json  # локальная колода из 78 карт
│       ├── assets/cards/      # 78 иллюстраций WebP (Public domain)
│       ├── res/drawable/      # ic_logo, 29 ic_<id> и ic_launcher_foreground
│       └── java/com/example/tarot/
│           ├── data/          # локальный repository и история
│           ├── domain/        # модели предметной области
│           ├── ui/            # Compose-экраны, ViewModel, тема, AppIcons.kt
│           └── util/
├── web/                     # шаблон автономной веб-версии, icons.svg, favicon.svg и web/cards/
├── scripts/
│   ├── fetch_cards.py       # загрузка и проверка лицензий иллюстраций
│   ├── build_web.py         # генерация статичной страницы, встраивание спрайта и копирование картинок
│   └── build_icons.py       # генератор логотипа, спрайта, favicon и Android-иконок
├── docs/                    # GitHub Pages (index.html, favicon.svg и cards/)
├── dist/                    # собранные APK
├── docker-compose.yml
├── docker-compose.prod.yml
└── .github/workflows/       # CI/CD
```

Подробнее — в [ARCHITECTURE.md](ARCHITECTURE.md). Инструкции для контрибьюторов и релизный процесс — в [CONTRIBUTING.md](CONTRIBUTING.md), детали Android-клиента — в [android/README.md](android/README.md).

## CI/CD

| Workflow | Что делает |
| --- | --- |
| `backend-ci.yml` | Ruff, pytest на PostgreSQL, проверка миграций Alembic, сборка образа и smoke-тест контейнера с БД |
| `android-ci.yml` | Unit-тесты, lint, сборка debug APK, публикация артефактов |
| `release.yml` | На тег `v*`: публикация backend-образа в GHCR, сборка APK и GitHub Release, опциональный деплой по SSH |

### Секреты для деплоя

Добавьте в GitHub → Settings → Secrets and variables → Actions:

| Секрет | Назначение |
| --- | --- |
| `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY`, `DEPLOY_PATH` | SSH-доступ к серверу и путь к репозиторию |
| `GHCR_TOKEN` | Токен для `docker login ghcr.io` на сервере |
| `ANDROID_KEYSTORE_BASE64` | (опционально) release-keystore в base64 |
| `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` | (опционально) параметры подписи |

Если `DEPLOY_HOST` не задан, шаг деплоя пропускается. На сервере должен быть установлен Docker Compose и склонирован репозиторий; деплой выполняется командой `docker compose -f docker-compose.prod.yml`.

Production-запуск:

```bash
cp .env.production.example .env
# заполните пароли, SECRET_KEY и BACKEND_IMAGE
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d
```

## Безопасность: что важно перед production

- Замените `SECRET_KEY` и пароль PostgreSQL; не коммитьте `.env`.
- Включите HTTPS (reverse proxy с TLS) и отключите `usesCleartextTraffic` в Android-манифесте.
- Ограничьте `CORS_ORIGINS` конкретными доменами.
- Настройте регулярные бэкапы volume `pgdata`.
- Для горизонтального масштабирования вынесите сидинг/миграции в отдельный job (сейчас они идемпотентны и безопасны для одного инстанса).

## Лицензия

Учебный/демонстрационный проект. Используйте свободно в своих целях.
