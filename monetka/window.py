"""Окно Arcade и обработка ввода."""

import os

import arcade

from .config import game_title, game_version, root
from .graphics.canvas import Canvas
from .graphics.effects import Effects
from .graphics.ending import Ending
from .graphics.theme import light, dark
from .graphics.token import landing_time
from .gameplay.catalog import nodes, objects
from .gameplay.game import Game
from .screens.home import home
from .screens.menu import draw_menu
from .gameplay.upgrade_levels import next_key
from .screens.settings import draw_settings
from .screens.texts import translate
from .storage.csv_save import save_game
from .storage.settings import load_settings, save_settings
from .storage.slots import create_slot, read_profile, slot_numbers, slot_path
from .screens.tree import (
    by_tree, center, keep_selected, map_limits, map_parents,
    map_screen, pan, pos,
)
from .screens.altar import altar_screen, gifts_screen, reset_screen


class Window(Canvas):
    """Связывает ввод и экраны с состоянием игры."""

    def __init__(self, data_root: str = root) -> None:
        """
        Создаёт окно Arcade и читает настройки и список слотов.

        :param data_root: Папка профилей, настроек и старого CSV.
        :type data_root: str

        :return: None; инициализирует состояние интерфейса и отрисовки.
        :rtype: None
        """
        super().__init__(
            1050, 630, f"{game_title} | {game_version}",
            resizable=True, antialiasing=False,
        )
        self.set_minimum_size(640, 384)
        arcade.load_font(":system:fonts/ttf/Kenney/Kenney_Pixel.ttf")
        self.unit = max(0.001, min(self.width / 1100, self.height / 660))
        self.game = Game()
        self.data_root = os.fspath(data_root)
        self.legacy_path = os.path.join(self.data_root, "monetka_full_v1.csv")
        (
            self.language, self.game.dark, self.game.animation,
            self.last_slot, self.imported,
        ) = load_settings(self.data_root)
        self.slot = 0
        self.save_path = ""
        self.opened = set()
        self.dirty = False
        self.notice = ""
        self.settings_path = os.path.join(self.data_root, "settings.csv")
        self.slot_offset = 0
        self.dialog = ""
        self.target = 0
        self.name_text = ""
        self.refresh_slots()
        self.show_last_slot()
        self.fx = Effects(self)
        self.page = "menu"
        self.tree = 0
        self.chapter = 0
        self.gift_page = 0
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
        center(self)
        self.scene = None

    def translate(self, title: str, **values: object) -> str:
        """Подставляет язык меню и значения в подпись."""
        return translate(self.language, title, **values)

    def refresh_slots(self) -> None:
        """Обновляет карточки профилей без изменений в сохранениях."""
        try:
            ids = slot_numbers(self.data_root)
        except OSError:
            self.notice = "Не удалось прочитать список слотов."
            ids = []
        self.slots = {
            i: read_profile(slot_path(self.data_root, i)) for i in ids
        }
        self.slot_ids = list(self.slots)
        self.slot_offset = min(self.slot_offset, max(0, len(ids) - 3))
        self.legacy_status, _ = read_profile(self.legacy_path)

    def show_last_slot(self) -> None:
        """Показывает последнюю игру при запуске и возврате в меню."""
        if self.last_slot in self.slots:
            i = self.slot_ids.index(self.last_slot)
            self.slot_offset = max(i - 2, min(i, self.slot_offset))

    def continue_slot(self) -> int:
        """Выбирает последнюю игру или первый доступный профиль."""
        if self.last_slot in self.slots:
            if self.slots[self.last_slot][0] == "ready":
                return self.last_slot
        return next(
            (i for i, (state, _) in self.slots.items() if state == "ready"),
            0,
        )

    def empty_slot(self) -> int:
        """Добавляет новый номер после последнего файла."""
        return self.slot_ids[-1] + 1 if self.slot_ids else 1

    def scroll_slots(self, step: int) -> None:
        """Прокручивает список и отменяет нажатие на старую карточку."""
        if self.dialog:
            return
        self.press = None
        self.buttons = []
        end = max(0, len(self.slots) - 3)
        self.slot_offset = max(0, min(end, self.slot_offset + step))

    def slot_title(self, slot: int, game) -> str:
        """Показывает номер и имя профиля без перевода введённого текста."""
        if game.slot_name:
            return f"{slot} · {game.slot_name}"
        title = "СЛОТ {slot}" if self.slot else "Слот {slot}"
        return self.translate(title, slot=slot)

    def edit_slot(self, action: str) -> None:
        """Выполняет только подтверждённое действие над выбранным файлом."""
        if action == "cancel":
            self.dialog = ""
            return
        if action != "confirm":
            return
        slot = self.target
        path = slot_path(self.data_root, slot)
        status, game = read_profile(path)
        if status != "ready":
            self.notice = "Не удалось открыть слот. Файл не изменён."
        elif self.dialog == "rename":
            if not self.name_text.strip():
                return
            game.slot_name = self.name_text.strip()
            save_game(game, path)
            self.notice = game.error
        elif self.dialog == "delete":
            try:
                os.unlink(path)
            except OSError:
                self.notice = "Не удалось изменить слот."
            else:
                self.opened.discard(slot)
                if slot == self.last_slot:
                    self.last_slot = 0
                    self.persist_settings()
        self.dialog = ""
        self.refresh_slots()

    def on_text(self, text: str) -> None:
        """Принимает печатные символы русской и английской раскладок."""
        if self.page == "menu" and self.dialog == "rename":
            if text and text.isprintable():
                self.name_text = (self.name_text + text)[:24]

    def persist_settings(self) -> None:
        """Записывает общие настройки и показывает ошибку записи."""
        g = self.game
        ok = save_settings(
            self.data_root, self.language, g.dark, g.animation,
            self.last_slot, self.imported,
        )
        self.notice = "" if ok else "Настройки не сохранились."

    def open_slot(self, slot: int, import_old: bool = False) -> None:
        """Открывает, создаёт или импортирует профиль в отдельный слот."""
        if slot not in self.slots and slot != self.empty_slot():
            return
        path = slot_path(self.data_root, slot)
        status, g = read_profile(path)
        if (status == "empty") != (slot not in self.slots):
            self.refresh_slots()
            self.notice = "Не удалось открыть слот. Файл не изменён."
            return
        if import_old:
            legacy, old = read_profile(self.legacy_path)
            if status != "empty" or legacy != "ready" or self.imported:
                return
            g = old
        if status == "damaged":
            self.notice = "Не удалось открыть слот. Файл не изменён."
            self.refresh_slots()
            return
        if os.path.isfile(self.settings_path):
            g.dark, g.animation = self.game.dark, self.game.animation
        if status == "empty" and not create_slot(self.data_root, slot, g):
            self.notice = "Не удалось создать слот. Файлы не изменены."
            self.refresh_slots()
            return
        self.game = g
        self.slot = self.last_slot = slot
        self.save_path = path
        self.opened.add(slot)
        self.imported |= int(import_old)
        self.persist_settings()
        self.dirty = False
        self.fx.clear()
        self.landing = self.launch_delay = 0.0
        self.tree = 0
        center(self)
        self.resume()

    def save_progress(self) -> bool:
        """Записывает изменившийся профиль и сохраняет право повтора."""
        if self.slot and self.dirty:
            save_game(self.game, self.save_path)
            self.dirty = bool(self.game.error)
        return not self.dirty

    def resume(self) -> None:
        """Обрабатывает перезапуск или повтор записи перед игрой."""
        g = self.game
        if g.departed:
            g.reopen(self.save_path)
        elif self.page == "retry":
            self.save_progress()
        self.page = "retry" if g.error else "home"
        if g.pending and not g.error:
            self.scene = Ending(g.ending)

    def return_to_menu(self) -> None:
        """Заканчивает работу со слотом без отметки перезапуска."""
        if self.save_progress():
            self.game = Game()
            _, self.game.dark, self.game.animation, _, _ = load_settings(
                self.data_root
            )
            self.slot = 0
            self.save_path = ""
            self.notice = ""
            self.refresh_slots()
            self.show_last_slot()
            self.keys.clear()
            self.page = "menu"

    def close(self) -> None:
        """Закрывает игру и отмечает подходящие профили для перезапуска."""
        if not self.closed and hasattr(self, "opened"):
            if self.page == "retry":
                self.resume()
                if self.page == "retry":
                    return
            if not self.save_progress():
                return
            for slot in self.opened:
                path = slot_path(self.data_root, slot)
                if slot == self.slot:
                    g = self.game
                else:
                    status, g = read_profile(path)
                    if status != "ready":
                        continue
                g.leave(path)
                if g.error:
                    if self.slot:
                        self.game.error = g.error
                    else:
                        self.page = "menu"
                        self.notice = g.error
                    return
        super().close()

    def on_close(self) -> None:
        """Даёт повторить запись, если закрытие окна прервал сбой."""
        self.close()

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
        self.buttons = []
        self.index = 0
        if self.scene:
            if self.scene.time < self.scene.reveal:
                self.clear(arcade.color.BLACK)
            else:
                self.clear(self.bg)
                home(self)
                self.buttons = []
            self.scene.draw(self.width, self.height)
            return
        self.clear(self.bg)
        if self.page == "retry":
            self.text(g.error, 550, 414, 22, self.red, True)
            self.text("Проверь доступ к папке игры и повтори запись.",
                      550, 347, 16)
            self.button("retry", "Повторить запись", 550, 254, 330, 52, True)
            return
        if self.page == "menu":
            draw_menu(self)
        elif self.page == "settings":
            draw_settings(self)
        elif self.page == "home":
            home(self)
            self.fx.home()
        elif self.page == "map":
            map_screen(self)
        elif self.page in ("altar", "confirm"):
            altar_screen(self)
        elif self.page == "gifts":
            gifts_screen(self)
        else:
            reset_screen(self)
        if self.notice and self.page in ("menu", "settings"):
            self.box(550, 39, 756, 45, self.paper)
            self.text(self.notice, 550, 39, 13, self.red, width=722)
        if g.error:
            if self.page == "home":
                self.text(g.error, 220, 554, 12, self.red, True, width=392)
            elif self.page == "gifts":
                self.box(550, 106, 1100, 36, self.bg)
                self.text(g.error, 550, 106, 12, self.red, True)
            else:
                self.box(550, 29, 1100, 50, self.paper)
                self.text(g.error, 550, 29, 12, self.red, True)

    def start_roll(self) -> None:
        """Запускает бросок с учётом отскока кубика.

        :return: None; таймер запускается сразу после принятого ввода.
        :rtype: None
        """
        item = self.game.item
        if self.game.start():
            if item != self.game.item:
                self.landing = 0.0
            self.launch_delay = self.landing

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
        left, right = map_limits(self)
        if not left < x < right:
            return ""
        for k in by_tree[self.tree]:
            a, b = pos(self, k)
            if abs(x - a) <= 37 and abs(y - b) <= 37:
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
        self.mouse = self.point(x, y)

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
            a, b = self.point(x, y)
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
        a, b = self.point(x, y)
        i, j, k = self.press
        if abs(a - i) + abs(b - j) > 5:
            self.dragged = True
        if self.dragged and (k == "pan" or k.startswith("node:")):
            pan(self, dx / self.unit, dy / self.unit)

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
        a, b = self.point(x, y)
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
            left, right = map_limits(self)
            x, _ = pos(self, self.selected)
            self.dx += (left + right) / 2 - x
            keep_selected(self)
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
        if self.scene:
            return
        if self.page == "retry":
            if k == "retry":
                self.resume()
            return
        if self.page == "menu":
            if self.dialog:
                self.edit_slot(k)
            elif k == "continue":
                self.open_slot(self.continue_slot())
            elif k == "new":
                self.open_slot(self.empty_slot())
            elif k in ("up", "down"):
                self.scroll_slots(3 if k == "down" else -3)
            elif k.startswith(("slot:", "rename:", "delete:")):
                action, _, value = k.partition(":")
                if not value.isdecimal() or int(value) not in self.slots:
                    return
                slot = int(value)
                if action == "slot":
                    self.open_slot(slot)
                elif self.slots[slot][0] == "ready":
                    self.notice = ""
                    self.dialog = action
                    self.target = slot
                    self.name_text = ""
            elif k == "import":
                self.open_slot(self.empty_slot(), import_old=True)
            elif k == "settings":
                self.notice = ""
                self.page = "settings"
            elif k == "quit":
                self.close()
            return
        if self.page == "settings":
            if k == "back":
                self.page = "menu"
                return
            if k == "language":
                self.language = "en" if self.language == "ru" else "ru"
            elif k == "theme":
                g.dark = 1 - g.dark
            elif k == "animation":
                g.animation = 1 - g.animation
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
            self.tree = 0
            self.selected = ""
        elif k == "back":
            if self.page in ("confirm", "gifts"):
                self.page = "altar"
            elif self.page == "altar":
                self.page = "reset"
            elif self.page == "map" and self.tree:
                self.page = "reset"
                self.dx, self.dy = self.saved
            else:
                self.page = "home"
            self.selected = ""
        elif k == "close":
            self.selected = ""
        elif k == "center":
            center(self)
        elif k == "prev":
            center(self, self.chapter - 1)
        elif k == "next":
            center(self, self.chapter + 1)
        elif k == "buy" and self.selected:
            sale = next_key(g, self.selected)
            if g.buy(sale) and g.animation:
                opened = [
                    k
                    for k, n in by_tree[self.tree].items()
                    if self.selected in map_parents(k)
                    and n.parents.get(sale) == g.level[sale]
                    and g.available(k)
                ]
                self.fx.buy(self.selected, opened)
        elif k == "object" and not g.remaining:
            items = [s for s in objects if not s or g.level[f"open{s}"]]
            g.select(items[(items.index(g.item) + 1) % len(items)])
            self.fx.clear()
            self.landing = self.launch_delay = 0.0
        elif k == "auto" and g.level["auto"]:
            g.auto = 1 - g.auto
        elif k == "cycles":
            self.page = "reset"
            self.tree = 1
        elif k in ("cycle1", "cycle2"):
            self.tree = int(k[-1])
        elif k == "altar" and self.page == "reset":
            self.page = "altar"
        elif k == "gifts" and self.page == "altar" and g.slain:
            self.gift_page = (g.multiplier() - 2) // 7
            self.page = "gifts"
        elif k in ("earlier", "later") and self.page == "gifts":
            i = self.gift_page + (1 if k == "later" else -1)
            if 0 <= 7 * i < g.multiplier() - 1:
                self.gift_page = i
        elif k == "offer" and self.page == "altar" and g.affordable():
            if not g.remaining and not g.blocked:
                self.page = "confirm"
        elif k == "sacrifice" and self.page == "confirm":
            if g.sacrifice(self.save_path):
                self.landing = self.launch_delay = 0.0
                center(self)
                self.page = "home"
                if g.pending:
                    self.fx.clear()
                    self.scene = Ending(g.ending)
                else:
                    self.fx.reset(1)
        elif k == "extra":
            self.saved = self.dx, self.dy
            self.page = "map"
            center(self)
        elif k == "reset" and g.reset(self.tree):
            self.fx.reset(self.tree)
            self.landing = self.launch_delay = 0.0
            center(self)
            self.page = "home"
        if k in ("buy", "auto", "reset", "object"):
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
        if self.page == "menu" and scroll_y:
            self.scroll_slots(int(-scroll_y) or (1 if scroll_y < 0 else -1))
        elif self.page == "map":
            self.press = None
            pan(self, -scroll_x * 60, -scroll_y * 72)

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
        if self.page == "menu" and self.dialog:
            if symbol == key.ESCAPE:
                self.action("cancel")
            elif self.dialog == "rename":
                if symbol == key.ENTER:
                    self.action("confirm")
                elif symbol == key.BACKSPACE:
                    self.name_text = self.name_text[:-1]
            self.press = None
            self.buttons = []
            return
        if self.scene or symbol in self.keys:
            return
        self.keys.add(symbol)
        if symbol == key.SPACE and self.page == "home":
            self.start_roll()
        elif symbol == key.ESCAPE and self.page != "menu":
            self.press = None
            self.buttons = []
            k = "close" if self.page == "map" and self.selected else "back"
            self.action("menu" if self.page == "home" else k)
        elif symbol == key.HOME and self.page == "map":
            center(self)
            self.press = None
            self.buttons = []
        elif self.page == "gifts" and symbol in (key.LEFT, key.RIGHT):
            self.action("earlier" if symbol == key.LEFT else "later")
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
        if self.scene:
            self.scene.time += delta_time
            if self.scene.time >= self.scene.end:
                self.scene = None
                self.game.pending = 0
                self.dirty = True
                if not self.save_progress():
                    self.page = "retry"
                self.press = None
                self.keys.clear()
            return
        if self.page in ("retry", "menu", "settings"):
            return
        self.fx.update(delta_time)
        self.landing = max(0.0, self.landing - delta_time)
        if self.page == "map":
            k = self.keys
            a = arcade.key
            x = int(a.A in k or a.LEFT in k) - int(a.D in k or a.RIGHT in k)
            y = int(a.S in k or a.DOWN in k) - int(a.W in k or a.UP in k)
            if x or y:
                self.press = None
                pan(self, x * 440 * delta_time, y * 440 * delta_time)
        g = self.game
        if g.remaining or self.page == "home":
            was_idle = not g.remaining
            item = g.item
            if g.update(delta_time):
                if g.animation and self.page == "home":
                    self.landing = landing_time if g.item else 0.0
                    self.fx.result(not g.item)
                self.dirty = True
                self.save_progress()
            elif was_idle and g.remaining:
                if item != g.item:
                    self.landing = 0.0
                self.launch_delay = self.landing
