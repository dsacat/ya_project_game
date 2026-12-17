"""Запуск окна и обработка ввода Arcade."""

import os

import arcade

from module.config import coin_landing_time, game_title, root
from module.gameplay.catalog import nodes
from module.gameplay.coin import start_throw, update_throw
from module.gameplay.state import CoinGame
from module.graphics.canvas import draw_box, draw_label, window_to_canvas
from module.graphics.effects import ScreenEffects
from module.graphics.theme import dark, light
from module.screens.home import draw_home
from module.screens.menu import draw_menu
from module.screens.settings import draw_settings
from module.screens.texts import translate
from module.screens.tree_map import (
    draw_tree,
    node_position,
    tree_canvas_limits,
)
from module.storage.csv_save import save_game
from module.storage.settings import load_settings, save_settings
from module.storage.slots import (
    create_slot,
    read_profile,
    slot_numbers,
    slot_path,
)


class GameWindow(arcade.Window):
    """Связывает состояние игры с интерфейсом Arcade.

    Показывает главный экран и карту улучшений. Хранит текущий экран,
    выделенный узел, сдвиг карты и кэши графики. Бросок, покупки и
    сохранение делегирует CoinGame.
    """

    def __init__(self, data_root: str = root) -> None:
        """
        Создаёт окно Arcade и читает настройки и состояния слотов.

        :param data_root: Папка сохранений и настроек.
        :type data_root: str

        :return: None; инициализирует состояние интерфейса и отрисовки.
        :rtype: None
        """
        super().__init__(
            1050,
            630,
            game_title,
            resizable=True,
            antialiasing=False,
        )
        self.set_minimum_size(640, 384)
        arcade.load_font(":system:fonts/ttf/Kenney/Kenney_Pixel.ttf")
        self.unit = max(0.001, min(self.width / 1100, self.height / 660))
        self.data_root = os.fspath(data_root)
        self.game = CoinGame()
        (
            self.language,
            self.game.dark,
            self.game.animation,
            self.last_slot,
            self.imported,
        ) = load_settings(self.data_root)
        self.legacy_path = os.path.join(
            self.data_root, "monetka_10_percent.csv"
        )
        self.slot = 0
        self.dirty = False
        self.notice = ""
        self.refresh_slots()
        self.fx = ScreenEffects(self)
        self.page = "menu"
        self.selected = ""
        self.panel_x = 895
        self.keys = set()
        self.images = {}
        self.labels = {}
        self.label_sizes = {}
        self.buttons = []
        self.mouse = (-1, -1)
        self.press = None
        self.landing = 0.0
        self.launch_delay = 0.0
        self.center()

    def translate(self, title: str, **values) -> str:
        """Подставляет язык интерфейса и значения в подпись."""
        return translate(self.language, title, **values)

    def refresh_slots(self) -> None:
        """Обновляет состояние слотов для карточек меню."""
        self.slots = {}
        for slot in slot_numbers:
            self.slots[slot] = read_profile(slot_path(self.data_root, slot))
        self.legacy_status, _ = read_profile(self.legacy_path)

    def continue_slot(self) -> int:
        """Выбирает последний доступный слот или первый читаемый."""
        if self.last_slot and self.slots[self.last_slot][0] == "ready":
            return self.last_slot
        return next(
            (k for k in slot_numbers if self.slots[k][0] == "ready"), 0
        )

    def empty_slot(self) -> int:
        """Находит первый слот без сохранения."""
        return next(
            (k for k in slot_numbers if self.slots[k][0] == "empty"), 0
        )

    def persist_settings(self) -> None:
        """Сохраняет общие настройки и показывает ошибку записи."""
        g = self.game
        ok = save_settings(
            self.data_root,
            self.language,
            g.dark,
            g.animation,
            self.last_slot,
            self.imported,
        )
        self.notice = "" if ok else "Настройки не сохранились."

    def save_progress(self) -> bool:
        """Записывает только изменившийся активный слот."""
        if not self.slot or not self.dirty:
            return True
        save_game(self.game, slot_path(self.data_root, self.slot))
        self.dirty = bool(self.game.error or self.game.blocked)
        return not self.dirty

    def open_slot(self, slot: int, import_old: bool = False) -> None:
        """Читает слот, создаёт пустой или импортирует копию старого."""
        if slot not in slot_numbers:
            return
        status, game = read_profile(slot_path(self.data_root, slot))
        if import_old:
            old_status, saved = read_profile(self.legacy_path)
            if status != "empty" or old_status != "ready" or self.imported:
                return
            game = saved
        if status == "damaged":
            self.notice = "Не удалось открыть слот. Файл не изменён."
            self.refresh_slots()
            return
        game.dark, game.animation = self.game.dark, self.game.animation
        if status == "empty" and not create_slot(self.data_root, slot, game):
            self.notice = "Не удалось создать слот. Файлы не изменены."
            self.refresh_slots()
            return
        self.game = game
        self.slot = self.last_slot = slot
        if import_old:
            self.imported = 1
        self.persist_settings()
        self.landing = self.launch_delay = 0.0
        self.fx.clear()
        self.dirty = False
        self.center()
        self.page = "home"

    def return_to_menu(self) -> None:
        """Сохраняет изменения перед выходом из слота."""
        if self.save_progress():
            self.slot = 0
            self.game.remaining = 0
            self.notice = ""
            self.refresh_slots()
            self.page = "menu"

    def on_close(self) -> None:
        """Пробует записать последнюю правку перед закрытием окна."""
        if self.save_progress():
            super().on_close()

    def on_draw(self) -> None:
        """Обновляет масштаб и рисует открытый экран в текущей теме.

        :return: None; готовит кадр и заново собирает активные области.
        :rtype: None
        """
        g = self.game
        self.unit = max(0.001, min(self.width / 1100, self.height / 660))
        (
            self.bg,
            self.paper,
            self.fg,
            self.mute,
            self.line,
            self.good,
            self.red,
            self.dim,
        ) = (
            dark if g.dark else light
        )
        self.clear(self.bg)
        self.buttons = []
        self.index = 0
        if self.page == "home":
            draw_home(self)
            self.fx.home()
        elif self.page == "map":
            draw_tree(self)
        elif self.page == "settings":
            draw_settings(self)
        else:
            draw_menu(self)
        if self.notice:
            draw_box(self, 550, 39, 756, 45, self.paper)
            draw_label(self, self.notice, 550, 39, 12, self.red, width=722)
        if g.error and self.slot:
            if self.page == "home":
                draw_label(
                    self, g.error, 220, 554, 12, self.red, True, width=392
                )
            else:
                draw_box(self, 550, 29, 1100, 50, self.paper)
                draw_label(self, g.error, 550, 29, 12, self.red, True)

    def start_roll(self) -> None:
        """Запускает бросок, не прерывая посадку предыдущего кадра.

        :return: None; таймер запускается сразу после принятого ввода.
        :rtype: None
        """
        if self.slot and start_throw(self.game):
            self.launch_delay = self.landing

    def center(self) -> None:
        """Возвращает карту к началу и закрывает панель.

        :return: None; изменяет смещение карты и состояние выбора.
        :rtype: None
        """
        self.dx = self.dy = 0
        self.selected = ""

    def pan(self, dx: float, dy: float) -> None:
        """Сдвигает карту, не позволяя выйти за пределы навигации.

        :param dx: Горизонтальная прибавка к смещению карты.
        :type dx: float
        :param dy: Вертикальная прибавка к смещению карты.
        :type dy: float
        :return: None; меняет только смещение карты.
        :rtype: None
        """
        self.dx = max(-415, min(415, self.dx + dx))
        self.dy = max(-260, min(536, self.dy + dy))

    def hit(self, x: float, y: float) -> str:
        """Определяет активную область под указанной точкой холста.

        :param x: Координата по горизонтали в логических единицах.
        :type x: float
        :param y: Координата по вертикали в логических единицах.
        :type y: float
        :return: Ключ кнопки, node:<ключ>, pan для фона или пустая
            строка.
        :rtype: str
        """
        for k, a, b, w, h in self.buttons:
            if abs(x - a) <= w / 2 and abs(y - b) <= h / 2:
                return k
        if self.page != "map" or not 60 < y < 564:
            return ""
        left, right = tree_canvas_limits(self)
        if not left < x < right:
            return ""
        for k, n in nodes.items():
            a, b = node_position(self, k)
            if abs(x - a) <= 37 and -41 <= y - b <= 37:
                return "node:" + k
        return "pan"

    def on_mouse_motion(
        self,
        x: float,
        y: float,
        dx: float,
        dy: float,
    ) -> None:
        """Запоминает положение мыши для подсветки кнопок.

        :param x: Положение указателя по горизонтали в пикселях.
        :type x: float
        :param y: Положение указателя по вертикали в пикселях.
        :type y: float
        :param dx: Смещение указателя по горизонтали в пикселях. Не
            используется.
        :type dx: float
        :param dy: Смещение указателя по вертикали в пикселях. Не
            используется.
        :type dy: float
        :return: None; обновляет положение указателя.
        :rtype: None
        """
        self.mouse = window_to_canvas(self, x, y)

    def on_mouse_press(
        self,
        x: float,
        y: float,
        button: int,
        modifiers: int,
    ) -> None:
        """Запоминает место и цель нажатия левой кнопки.

        :param x: Положение указателя по горизонтали в пикселях.
        :type x: float
        :param y: Положение указателя по вертикали в пикселях.
        :type y: float
        :param button: Код кнопки мыши Arcade.
        :type button: int
        :param modifiers: Битовая маска клавиш-модификаторов; не
            используется.
        :type modifiers: int
        :return: None; начинает отслеживать клик или перетаскивание.
        :rtype: None
        """
        if button == arcade.MOUSE_BUTTON_LEFT:
            a, b = window_to_canvas(self, x, y)
            self.press = (a, b, self.hit(a, b))
            self.dragged = False

    def on_mouse_drag(
        self,
        x: float,
        y: float,
        dx: float,
        dy: float,
        buttons: int,
        modifiers: int,
    ) -> None:
        """Отличает перетаскивание от клика и сдвигает карту.

        :param x: Положение указателя по горизонтали в пикселях.
        :type x: float
        :param y: Положение указателя по вертикали в пикселях.
        :type y: float
        :param dx: Смещение указателя по горизонтали в пикселях.
        :type dx: float
        :param dy: Смещение указателя по вертикали в пикселях.
        :type dy: float
        :param buttons: Битовая маска зажатых кнопок мыши; не
            используется.
        :type buttons: int
        :param modifiers: Битовая маска клавиш-модификаторов; не
            используется.
        :type modifiers: int
        :return: None; двигает карту только при захвате её области.
        :rtype: None
        """
        if not self.press:
            return
        a, b = window_to_canvas(self, x, y)
        i, j, k = self.press
        if abs(a - i) + abs(b - j) > 5:
            self.dragged = True
        if self.dragged and (k == "pan" or k.startswith("node:")):
            self.pan(dx / self.unit, dy / self.unit)

    def on_mouse_release(
        self,
        x: float,
        y: float,
        button: int,
        modifiers: int,
    ) -> None:
        """Принимает клик только над той же целью без перетаскивания.

        :param x: Положение указателя по горизонтали в пикселях.
        :type x: float
        :param y: Положение указателя по вертикали в пикселях.
        :type y: float
        :param button: Код кнопки мыши Arcade.
        :type button: int
        :param modifiers: Битовая маска клавиш-модификаторов; не
            используется.
        :type modifiers: int
        :return: None; выбирает узел или выполняет действие кнопки.
        :rtype: None
        """
        if not self.press or button != arcade.MOUSE_BUTTON_LEFT:
            return
        i, j, k = self.press
        self.press = None
        a, b = window_to_canvas(self, x, y)
        if (
            self.dragged
            or abs(a - i) + abs(b - j) > 5
            or not k
            or k != self.hit(a, b)
        ):
            return
        if k.startswith("node:"):
            self.selected = k[5:]
            # Сторона панели фиксируется при выборе узла.
            self.panel_x = 895 if a < 550 else 205
        else:
            self.action(k)
        self.buttons = []

    def action(self, k: str) -> None:
        """Обрабатывает команду кнопки и сохраняет изменения игры.

        :param k: Идентификатор действия, например roll или buy.
        :type k: str
        :return: None; выполняет действие по идентификатору.
        :rtype: None
        """
        g = self.game
        if self.page == "menu":
            if k == "continue":
                self.open_slot(self.continue_slot())
            elif k.startswith("slot:") and k[5:] in ("1", "2", "3"):
                self.open_slot(int(k[5:]))
            elif k == "import":
                self.open_slot(self.empty_slot(), import_old=True)
            elif k == "settings":
                self.notice = ""
                self.page = "settings"
            elif k == "quit":
                self.close()
            return
        if self.page == "settings":
            if k == "language":
                self.language = "en" if self.language == "ru" else "ru"
            elif k == "theme":
                g.dark = 1 - g.dark
            elif k == "animation":
                g.animation = 1 - g.animation
            elif k == "back":
                self.return_to_menu()
                return
            else:
                return
            self.persist_settings()
            return
        if k == "roll":
            self.start_roll()
        elif k == "menu":
            self.return_to_menu()
        elif k == "map":
            self.page = "map"
            self.selected = ""
        elif k == "back":
            self.page = "home"
            self.selected = ""
        elif k == "close":
            self.selected = ""
        elif k == "center":
            self.center()
        elif k == "buy" and self.selected and g.buy(self.selected):
            if g.animation:
                opened = [
                    k
                    for k, n in nodes.items()
                    if n.parents.get(self.selected) == g.level[self.selected]
                    and g.available(k)
                ]
                self.fx.buy(self.selected, opened)
            self.dirty = True
            self.save_progress()

    def on_mouse_scroll(
        self,
        x: float,
        y: float,
        scroll_x: float,
        scroll_y: float,
    ) -> None:
        """Прокручивает карту и отменяет ожидающий клик.

        :param x: Положение указателя по горизонтали в пикселях. Не
            используется.
        :type x: float
        :param y: Положение указателя по вертикали в пикселях. Не
            используется.
        :type y: float
        :param scroll_x: Горизонтальный шаг прокрутки колеса.
        :type scroll_x: float
        :param scroll_y: Вертикальный шаг прокрутки колеса.
        :type scroll_y: float
        :return: None; меняет положение карты на её экране.
        :rtype: None
        """
        if self.page == "map":
            self.press = None
            self.pan(-scroll_x * 60, -scroll_y * 72)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Обрабатывает первый сигнал нажатия и сохраняет код клавиши.

        :param symbol: Код клавиши в Arcade.
        :type symbol: int
        :param modifiers: Битовая маска клавиш-модификаторов; не
            используется.
        :type modifiers: int
        :return: None; запускает бросок или управляет картой.
        :rtype: None
        """
        key = arcade.key
        if symbol in self.keys:
            return
        self.keys.add(symbol)
        if symbol == key.SPACE and self.page == "home":
            self.start_roll()
        elif symbol == key.ESCAPE and self.page != "menu":
            self.press = None
            self.buttons = []
            if self.page == "home":
                self.action("menu")
            else:
                self.action("close" if self.selected else "back")
        elif symbol == key.HOME and self.page == "map":
            self.center()
            self.press = None
            self.buttons = []

    def on_deactivate(self) -> None:
        """Отпускает клавиши и мышь при потере фокуса.

        :return: None. Камера останавливается, начатый клик отменяется.
        :rtype: None
        """
        self.keys.clear()
        self.press = None
        self.mouse = (-1, -1)

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        """Убирает клавишу из набора удерживаемых.

        :param symbol: Код клавиши в Arcade.
        :type symbol: int
        :param modifiers: Битовая маска клавиш-модификаторов; не
            используется.
        :type modifiers: int
        :return: None; прекращает её действие в следующих кадрах.
        :rtype: None
        """
        self.keys.discard(symbol)

    def on_update(self, delta_time: float) -> None:
        """
        Обновляет навигацию и бросок; сохраняет завершённый результат.

        :param delta_time: Длительность кадра обновления в секундах.
        :type delta_time: float
        :return: None; продвигает состояние игры на один шаг.
        :rtype: None
        """
        self.fx.update(delta_time)
        self.landing = max(0.0, self.landing - delta_time)
        if self.page == "map":
            k = self.keys
            a = arcade.key
            x = int(a.A in k or a.LEFT in k) - int(a.D in k or a.RIGHT in k)
            y = int(a.S in k or a.DOWN in k) - int(a.W in k or a.UP in k)
            if x or y:
                self.press = None
                self.pan(x * 440 * delta_time, y * 440 * delta_time)
        g = self.game
        if self.slot and update_throw(g, delta_time):
            if g.animation and self.page == "home":
                self.landing = coin_landing_time
                self.fx.result()
            self.dirty = True
            self.save_progress()
