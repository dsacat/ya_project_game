"""Английские подписи для интерфейса и каталога улучшений."""

english = {
    "Главное меню": "Main Menu",
    "Продолжить": "Continue",
    "Настройки": "Settings",
    "Выход": "Quit",
    "Сохранения": "Save Slots",
    "Слот {slot}": "Slot {slot}",
    "СЛОТ {slot}": "SLOT {slot}",
    "Автосохранение после бросков и покупок": (
        "Autosaves after each toss and purchase"
    ),
    "Последняя игра": "Last played",
    "Создать": "New Game",
    "Загрузить": "Load",
    "Пустой слот": "Empty slot",
    "Файл не читается": "Unreadable save",
    "Защищён": "Protected",
    "Баланс {balance}  ·  Броски: {tosses}": (
        "Balance {balance}  ·  Tosses: {tosses}"
    ),
    "Перенести старое сохранение": "Import Previous Save",
    "Копия в первый пустой слот": "Copies into the first empty slot",
    "Для переноса нужен пустой слот": "An empty slot is needed to import",
    "Старое сохранение не читается": "The previous save cannot be read",
    "Не удалось открыть слот. Файл не изменён.": (
        "Could not open the slot. The file was not changed."
    ),
    "Не удалось создать слот. Файлы не изменены.": (
        "Could not create the slot. No existing files were changed."
    ),
    "Настройки не сохранились.": "Settings could not be saved.",
    "Не удалось сохранить CSV.": "Could not save your game.",
    "Ошибка чтения CSV. Игра без сохранения.": (
        "Could not read the CSV. Saving is disabled."
    ),
    "Язык": "Language",
    "Тема": "Theme",
    "Анимация": "Animation",
    "Светлая": "Light",
    "Тёмная": "Dark",
    "Включена": "On",
    "Выключена": "Off",
    "Язык меняет все надписи в игре.": "Changes all text in the game.",
    "Цвета меню и игровых экранов.": (
        "Menu and in-game colors."
    ),
    "Не влияет на время броска.": "Does not change the duration of a toss.",
    "Улучшения": "Upgrades",
    "БАЛАНС": "BALANCE",
    "Баланс": "Balance",
    "За орла": "Heads Payout",
    "Шанс орла": "Chance of Heads",
    "Шанс решки": "Chance of Tails",
    "Штраф": "Loss on Tails",
    "Время броска": "Toss Duration",
    "Серия при орле": "Next Heads Streak",
    "Бросить": "Toss",
    "Бросок…": "Tossing…",
    "Орёл": "Heads",
    "Решка": "Tails",
    "Клик по монете или пробел": "Click the coin or press Space",
    "Броски монеты": "Coin Tosses",
    "Орлы": "Heads",
    "Решки": "Tails",
    "Серия": "Streak",
    "Рекорд": "Best Streak",
    "Закрыто": "Locked",
    "закрыто": "locked",
    "Назад": "Back",
    "В начало": "Recenter",
    (
        "Колесо, перетаскивание или WASD   ·   Выбери значок   ·   Esc: "
        "закрыть"
    ): (
        "Scroll, drag, or use WASD   ·   Select a node   ·   Esc: close"
    ),
    "Уровень {level} из {limit}": "Level {level} of {limit}",
    "Время броска: {before} → {after}.": "Toss duration: {before} → {after}.",
    "Требования": "Requirements",
    "Без требований": "No Requirements",
    "Изучено": "Maxed Out",
    "Цена": "Cost",
    "Идёт бросок": "Toss in Progress",
    "Нужны улучшения": "Requires Upgrades",
    "Не хватает средств": "Not Enough Coins",
    "Купить": "Buy",
    "Начало": "The Beginning",
    "Повышение удачи": "Better Luck",
    "Награда за орла": "Heads Reward",
    "Снижение штрафов": "Reduced Losses",
    "Быстрый бросок": "Quick Toss",
    "Талисман": "Lucky Charm",
    "Крупный номинал": "Big Denomination",
    "Лунное серебро": "Moon Silver",
    "Тайный отблеск": "Secret Glint",
    "Открывает первые четыре ветки.": "Unlocks the first four branches.",
    "Шанс орла +3 п. п. за уровень.": (
        "Adds 3 percentage points to the chance of heads per level."
    ),
    "За орла ещё +0,50 за уровень.": "Heads pays 0.50 more per level.",
    "Потеря на решке меньше на 0,12 за уровень.": (
        "Reduces the loss on tails by 0.12 per level."
    ),
    "Время броска ×0,85 за уровень.": (
        "Multiplies toss duration by 0.85 per level."
    ),
    "Шанс орла +4 п. п.": "Adds 4 percentage points to the chance of heads.",
    "Ещё +0,20 за каждого орла в серии, до 10 орлов. За уровень.": (
        "Adds 0.20 per head in a streak of up to 10 heads, per level."
    ),
    "Базовая награда за орла +25% за уровень.": (
        "Adds 25% to the base heads reward per level."
    ),
    "Серебряная монетка. Штраф за решку меньше на 0,10.": (
        "A silver coin that reduces the loss on tails by 0.10."
    ),
    (
        "Шанс первого death +0,05 п. п. за уровень. Каждый death: выигрыш "
        "×1,10, штраф ×0,99."
    ): (
        "Adds 0.05 percentage points to the chance of death per level. Death "
        "multiplies the payout by 1.10 or the loss by 0.99."
    ),
}


def translate(language: str, title: str, **values) -> str:
    """Выбирает язык и подставляет значения в подпись."""
    if language == "en":
        title = english.get(title, title)
    return title.format(**values) if values else title
