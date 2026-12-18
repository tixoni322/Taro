# Mystic Tarot — Android

Автономный клиент для раскладов Таро: Kotlin, Jetpack Compose (Material 3), Navigation Compose, ViewModel + StateFlow, Gson, SharedPreferences. Один Activity, ручное внедрение зависимостей. Сервер и интернет не нужны. Помимо раскладов, доступны 17 символических практик с расчётами на устройстве и иллюстрации всех 78 карт (общественное достояние).

## Требования

| Компонент | Версия |
| --- | --- |
| JDK | 21 |
| Gradle | 9.8.1 (wrapper в репозитории) |
| Android Gradle Plugin | 9.5.1 |
| Kotlin | 2.4.21 (встроенный Kotlin AGP + Compose compiler plugin) |
| compileSdk / targetSdk | 37 |
| minSdk | 26 |
| Android SDK Platform | `platforms;android-37.0` |
| Build-Tools | `36.0.0` |

Проверить Java:

```bash
java -version
```

Gradle использует `JAVA_HOME`. Если команда `java` указывает на старую или сломанную установку, задайте JDK 21:

```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
```

```bash
export JAVA_HOME=/path/to/jdk-21
```

## Настройка SDK

Android Studio обычно создаёт `local.properties` автоматически. Если файла нет:

```properties
sdk.dir=C\:\\Users\\<user>\\AppData\\Local\\Android\\Sdk
```

Установка пакетов через классический sdkmanager:

```bash
sdkmanager "platforms;android-37.0" "build-tools;36.0.0" "platform-tools"
```

Новые cmdline-tools перенаправляют `sdkmanager` в Android CLI. Эквивалентная команда:

```bash
android sdk install "platforms/android-37.0" "build-tools/36.0.0" "platform-tools"
```

> Важно: пакет называется `platforms;android-37.0` (с `.0`), а не `platforms;android-37`. Старое имя в актуальном репозитории SDK отсутствует.

## Сборка и запуск

Из каталога `android`:

```bash
# Windows
.\gradlew.bat testDebugUnitTest lintDebug assembleDebug

# Linux/macOS
./gradlew testDebugUnitTest lintDebug assembleDebug
```

Готовый APK:

```text
android/app/build/outputs/apk/debug/app-debug.apk
```

Установка на подключённое устройство/эмулятор:

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

### Автономный режим

Приложение не обращается к API: колода читается из `app/src/main/assets/cards.json`, иллюстрации карт — из `app/src/main/assets/cards/*.webp`, история раскладов хранится в `SharedPreferences`. Вход и регистрация не используются; главный экран открывается сразу.

### Иллюстрации карт

Все 78 иллюстраций — из колоды Rider–Waite–Smith 1910 года (Wikimedia Commons, категория `Rider-Waite tarot deck`, файлы `RWS Tarot 1910 - …`). Лицензия каждого файла проверена через API Commons: **Public domain**, атрибуция не требуется. Это WebP 400×680 px (около 5,3 МБ на все карты), они лежат в `assets/cards/` и упаковываются в APK, поэтому работают без интернета.

- Компонент `CardArt` (`ui/components/CardArt.kt`) декодирует WebP из assets через `BitmapFactory` в фоне и кэширует в `LruCache`; `ReadingCardView` показывает иллюстрацию 92 dp и поворачивает её на 180° для перевёрнутых карт.
- Обновить или проверить иллюстрации можно из корня репозитория: `python scripts/fetch_cards.py` (нужен Pillow; скрипт заново сверяет лицензию на Commons и пишет `CREDITS.md` и `manifest.json` в `web/cards/`).

### Логотип и иконки

Вся остальная графика интерфейса авторская — золотой месяц с четырёхлучевой звездой и 30 линейных SVG-иконок в едином стиле. В Android те же пути, что и в веб-спрайте, сгенерированы как vector drawables:

- `res/drawable/ic_logo.xml` — логотип (шапка главного экрана, hero-луна, кнопки, чипы, пустые состояния, экран входа).
- `res/drawable/ic_<id>.xml` — 12 иконок раскладов (`ic_single`, `ic_three`, `ic_celtic`, `ic_horseshoe`, `ic_choice`, `ic_yesno`, `ic_bridge`, `ic_spark`, `ic_career`, `ic_money`, `ic_month`, `ic_open`) и 17 иконок практик (`ic_matrix`, `ic_pythagoras`, `ic_fate_graph`, `ic_energy`, `ic_destiny_number`, `ic_natal`, `ic_transits`, `ic_bazi`, `ic_iching`, `ic_human_design`, `ic_hologenetics`, `ic_astrocart`, `ic_three_archetypes`, `ic_dreams`, `ic_book_of_fate`, `ic_past_life`, `ic_names`).
- `res/drawable/ic_launcher_foreground.xml` + `res/mipmap-anydpi-v26/ic_launcher.xml` и `ic_launcher_round.xml` (фон `#0B0A14`) — адаптивная иконка запуска и splash-экран Android 12+.
- `ui/components/AppIcons.kt` — маппинг `spreadIconRes(apiValue)` и `practiceIconRes(id)`; все иконки — `Icon(painterResource(...), tint = ...)`, растровые PNG не нужны.

Пересобрать набор из корня репозитория (пути для веба и Android создаются одним скриптом):

```bash
python scripts/build_icons.py
```

Проверить работу без сети можно в авиарежиме эмулятора:

```bash
adb shell cmd connectivity airplane-mode enable
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell pm clear com.example.tarot
adb shell am start -n com.example.tarot/.MainActivity
```

> Для локальной разработки в манифесте может оставаться `android:usesCleartextTraffic="true"`; приложение всё равно не делает сетевых запросов.

## Структура

```text
app/src/main/
├── assets/
│   ├── cards.json              # локальная колода из 78 карт
│   └── cards/*.webp            # 78 иллюстраций карт (Public domain)
└── java/com/example/tarot/
    ├── TarotApplication.kt     # создаёт AppContainer
    ├── MainActivity.kt         # setContent { AppRoot() }
    ├── data/
    │   ├── AppContainer.kt     # ручной DI: Repository
    │   ├── TarotRepository.kt  # локальная колода, draw и история
    │   └── remote/ApiModels.kt # DTO, общие с backend-контрактом
    ├── domain/
    │   ├── SpreadOption.kt     # 12 раскладов, категории и позиции
    │   ├── TarotSelector.kt    # тематический подбор карт и ориентации
    │   ├── PracticeModels.kt   # модели практик, полей и результатов
    │   ├── PracticeCatalog.kt  # 17 практик, 30 режимов и их поля
    │   └── PracticeEngine.kt   # офлайн-расчёты практик
    ├── ui/
    │   ├── AppRoot.kt          # Scaffold + нижняя панель
    │   ├── navigation/AppNavHost.kt
    │   ├── home/               # главный экран-хаб
    │   ├── spreads/            # каталог с поиском и фильтрами
    │   ├── reading/            # экран гадания и анимация выдачи карт
    │   ├── practices/          # каталог и экраны 17 практик
    │   ├── history/            # история и детали
    │   ├── components/         # общие composable (ReadingCardView, CardArt, AppIcons)
    │   └── theme/              # тёмная тема
    └── util/DateFormatter.kt
res/
├── drawable/                 # ic_logo, ic_<id> и ic_launcher_foreground (генерируются build_icons.py)
├── mipmap-anydpi-v26/        # адаптивные ic_launcher и ic_launcher_round
└── values/                   # строки, цвета, тема
```

### Как устроен поток данных

1. `TarotApplication` создаёт `AppContainer`.
2. `AppContainer` создаёт локальный `TarotRepository`.
3. Экран получает ViewModel через фабрику, ViewModel вызывает repository.
4. Repository читает `assets/cards.json`, передаёт колоду в `TarotSelector`: тот определяет тему вопроса и взвешенно выбирает карты под позиции расклада.
5. Результат сохраняется в `SharedPreferences` и возвращается как `ReadingDto` вместе с темой.
6. ViewModel обновляет `StateFlow`, Compose перерисовывает состояние.

Практики считаются полностью на устройстве через `PracticeEngine`: даты, имена, сны и символические расклады не отправляются в сеть. История ограничена 100 раскладами. Перевёрнутые карты выпадают с вероятностью 27%, а при тревожной или негативной формулировке вопроса — до 40%.

## Практики

В приложении 17 практик и 30 режимов в трёх разделах:

- **Нумерология**: матрица судьбы, квадрат Пифагора, график судьбы, энергетический тип, число судьбы.
- **Астрология**: натальная карта, транзиты, бацзы, книга перемен, дизайн человека, хологенетика, города и места силы.
- **Архетипы, сны и имена**: три архетипа, сны, книга судеб, прошлая жизнь, мир имён.

Практики носят символический и развлекательный характер и не заменяют консультацию специалиста. Даты принимаются в форматах `ДД.ММ.ГГГГ`, `ГГГГ-ММ-ДД` и `ДД/ММ/ГГГГ`; несуществующие даты отклоняются.

## Тесты и линт

```bash
.\gradlew.bat testDebugUnitTest
.\gradlew.bat lintDebug
```

- Unit-тесты: `ApiModelsTest.kt` (JSON и контракт раскладов), `PracticeEngineTest.kt` (17 практик / 30 режимов, матрица, даты), `TarotSelectorTest.kt` (темы, уникальность и распределение мастей).
- Lint-отчёт: `app/build/reports/lint-results-debug.html`.
- Отчёт тестов: `app/build/reports/tests/testDebugUnitTest/index.html`.

## Release-сборка

Без keystore:

```bash
.\gradlew.bat assembleRelease
```

Результат — `app/build/outputs/apk/release/app-release-unsigned.apk`. Такой APK нельзя публиковать.

С подписью (переменные окружения читает `app/build.gradle.kts`):

```bash
export ANDROID_KEYSTORE_PATH=/absolute/path/release-keystore.jks
export ANDROID_KEYSTORE_PASSWORD=...
export ANDROID_KEY_ALIAS=...
export ANDROID_KEY_PASSWORD=...
./gradlew assembleRelease
```

PowerShell:

```powershell
$env:ANDROID_KEYSTORE_PATH = "C:\keys\release-keystore.jks"
$env:ANDROID_KEYSTORE_PASSWORD = "..."
$env:ANDROID_KEY_ALIAS = "mystic-tarot"
$env:ANDROID_KEY_PASSWORD = "..."
.\gradlew.bat assembleRelease
```

Создание keystore:

```bash
keytool -genkeypair -v -keystore release-keystore.jks \
  -alias mystic-tarot -keyalg RSA -keysize 2048 -validity 10000
```

В CI/CD подпись настраивается секретами `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`. Если keystore не задан, release-шаг пропускается, а к GitHub Release прикладывается только debug APK.

## Частые проблемы

| Проблема | Решение |
| --- | --- |
| `SDK location not found` | Создайте `local.properties` с корректным `sdk.dir` |
| `Package platforms not found` | Используйте `platforms;android-37.0` или `android sdk install platforms/android-37.0` |
| `Unsupported class file major version` | Задайте `JAVA_HOME` на JDK 21 |
| `NavigationBarItem` не найден | Он является extension-функцией `RowScope`; вызывайте внутри `NavigationBar { ... }` или `RowScope` |
| История пустая после переустановки | `pm clear` или удаление приложения очищает `SharedPreferences`; это ожидаемо |
| Ошибка Kotlin-кэша после `clean` | Остановите демон `gradlew --stop`, удалите `app/build/kotlin` и повторите сборку |

## Полезные команды

```bash
# Полная очистка сборки
.\gradlew.bat clean

# Список задач
.\gradlew.bat tasks

# Зависимости приложения
.\gradlew.bat :app:dependencies --configuration debugRuntimeClasspath

# Проверка подписи APK
apksigner verify --print-certs app/build/outputs/apk/release/app-release.apk
```
