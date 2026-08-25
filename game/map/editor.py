import os
from enum import StrEnum
from typing import Callable, Concatenate, ParamSpec, cast

from ..display import (
    Button,
    GameWindow,
    Image,
    KeyboardEvent,
    KeyboardEventType,
    Label,
    Panel,
    TextBox,
    UIManager,
    Event,
    Rect,
    Surface,
    font,
    draw,
    KEYDOWN,
    K_ESCAPE,
    K_TAB,
    K_LEFT,
    K_RIGHT,
    K_UP,
    K_DOWN,
    key,
    mouse,
    transform,
)
from .entity import Entity
from .map import Map
from .tile import Tile


_ArgsType = ParamSpec("_ArgsType")


class _GUIPrompt:
    """Modal text prompt using the backend-agnostic GUI wrapper."""

    def __init__(
        self,
        window: GameWindow,
        prompt: str,
        initial: str,
        on_done: Callable[[str | None], None],
    ):
        self.window = window
        self.on_done = on_done
        self.cancelled = False

        self.ui = UIManager((window.width, window.height))

        self._filter = self._event_filter
        self._update = self.ui.update
        self._draw = self.ui.draw

        window.add_event_filter(self._filter)
        window.add_update(self._update)
        window.add_draw(self._draw)

        self._build_ui(prompt, initial)

    def _build_ui(self, prompt: str, initial: str):
        w = self.window.width
        h = self.window.height
        box_w = max(400, w // 2)
        box_h = 140
        box_x = (w - box_w) // 2
        box_y = (h - box_h) // 2

        self.panel = self.ui.create_panel(Rect(box_x, box_y, box_w, box_h))

        self.label = self.ui.create_label(
            Rect(box_x + 10, box_y + 10, box_w - 20, 30), prompt
        )

        self.text_box = self.ui.create_text_box(
            Rect(box_x + 10, box_y + 50, box_w - 20, 30), initial
        )
        self.text_box.on_submit(self._confirm)
        self.text_box.focus()

        btn_w = 80
        btn_h = 28
        gap = 20
        start_x = box_x + (box_w - (btn_w * 2 + gap)) // 2
        btn_y = box_y + box_h - btn_h - 15

        self.ok_button = self.ui.create_button(
            Rect(start_x, btn_y, btn_w, btn_h), "OK"
        )
        self.ok_button.on_click(self._confirm)

        self.cancel_button = self.ui.create_button(
            Rect(start_x + btn_w + gap, btn_y, btn_w, btn_h), "Cancel"
        )
        self.cancel_button.on_click(self._cancel)

    def _confirm(self):
        text = self.text_box.text
        self.close()
        self.on_done(text)

    def _cancel(self):
        self.cancelled = True
        self.close()
        self.on_done(None)

    def _event_filter(self, event: Event) -> bool:
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            self._cancel()
            return True
        return self.ui.process_event(event)

    def close(self):
        self.window.remove_event_filter(self._filter)
        self.window.update_callbacks.remove(self._update)
        self.window.draw_callbacks.remove(self._draw)
        self.panel.kill()
        self.label.kill()
        self.text_box.kill()
        self.ok_button.kill()
        self.cancel_button.kill()


class _Tool(StrEnum):
    TILE_BRUSH = "tile_brush"
    TILE_ERASER = "tile_eraser"
    ENTITY_BRUSH = "entity_brush"
    ENTITY_ERASER = "entity_eraser"
    TEXTURE = "texture"
    HAND = "hand"


_TOOL_SHORTCUTS = {
    "1": _Tool.TILE_BRUSH,
    "2": _Tool.TILE_ERASER,
    "3": _Tool.ENTITY_BRUSH,
    "4": _Tool.ENTITY_ERASER,
    "5": _Tool.TEXTURE,
    "6": _Tool.HAND,
}

_TOOL_LABELS: dict[_Tool, str] = {
    _Tool.TILE_BRUSH: "Tile Brush (1)",
    _Tool.TILE_ERASER: "Tile Eraser (2)",
    _Tool.ENTITY_BRUSH: "Entity Brush (3)",
    _Tool.ENTITY_ERASER: "Entity Eraser (4)",
    _Tool.TEXTURE: "Texture (5)",
    _Tool.HAND: "Hand / Pan (6)",
}


class _MapSelector:
    """Screen that lets the user pick or create a map."""

    def __init__(self, window: GameWindow):
        self.window = window
        self.ui = UIManager((window.width, window.height))
        self.font = font.SysFont("arial", 22)
        self.title_font = font.SysFont("arial", 36)
        self.selected_index = 0
        self.state: str = "list"  # "list" or "new"
        self.result: Map | None = None
        self.closed = False
        self._confirmed = False

        self._callbacks: list[KeyboardEvent] = []
        self._form_elements: dict[str, Panel | Label | list[TextBox] | Button | list[Label]] | None = None
        self._active_field = 0

        self._filter = self._event_filter
        self._update = self.ui.update
        self._draw = self.ui.draw

    def attach(self):
        self._callbacks.clear()

        confirm = KeyboardEvent("return", KeyboardEventType.DOWN)
        confirm.add_listener(lambda _e: self._on_confirm())
        self.window.keyboard_manager.register(confirm)
        self._callbacks.append(confirm)

        up = KeyboardEvent("up", KeyboardEventType.DOWN)
        up.add_listener(lambda _e: self._on_up())
        self.window.keyboard_manager.register(up)
        self._callbacks.append(up)

        down_key = KeyboardEvent("down", KeyboardEventType.DOWN)
        down_key.add_listener(lambda _e: self._on_down())
        self.window.keyboard_manager.register(down_key)
        self._callbacks.append(down_key)

        n_key = KeyboardEvent("n", KeyboardEventType.DOWN)
        n_key.add_listener(lambda _e: self._on_new())
        self.window.keyboard_manager.register(n_key)
        self._callbacks.append(n_key)

        esc = KeyboardEvent("escape", KeyboardEventType.DOWN)
        esc.add_listener(lambda _e: self._on_cancel())
        self.window.keyboard_manager.register(esc)
        self._callbacks.append(esc)

        self.window.add_draw(self.draw)
        self.window.add_update(self.update)
        self.window.add_mouse_down(self._on_mouse_down)
        self.window.add_event_filter(self._filter)
        self.window.add_update(self._update)
        self.window.add_draw(self._draw)

    def detach(self):
        self.window.remove_event_filter(self._filter)
        self.window.update_callbacks.remove(self._update)
        self.window.draw_callbacks.remove(self._draw)
        self.window.draw_callbacks.remove(self.draw)
        self.window.update_callbacks.remove(self.update)
        self.window.mouse_down_callbacks.remove(self._on_mouse_down)
        for cb in self._callbacks:
            self.window.keyboard_manager.unregister(cb)
        self._callbacks.clear()
        self._destroy_form()

    def _maps(self) -> list[Map]:
        return Map.get_map_list()

    def _on_up(self):
        if self.state == "list":
            self.selected_index = max(0, self.selected_index - 1)

    def _on_down(self):
        if self.state == "list":
            max_index = len(self._maps())
            self.selected_index = min(max_index, self.selected_index + 1)

    def _on_new(self):
        if self.state == "list":
            self.state = "new"
            self._build_form()

    def _on_cancel(self):
        if self.state == "new":
            self.state = "list"
            self._destroy_form()
        else:
            self.closed = True

    def _on_confirm(self):
        if self._confirmed:
            return
        if self.state == "list":
            maps = self._maps()
            if self.selected_index < len(maps):
                self.result = maps[self.selected_index]
                self._confirmed = True
                self.closed = True
            else:
                self.state = "new"
                self._build_form()
        elif self.state == "new":
            self._create_map_from_form()

    def _event_filter(self, event: Event) -> bool:
        if self.closed:
            return False
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            self._on_cancel()
            return True
        if event.type == KEYDOWN and event.key == K_TAB and self.state == "new":
            self._next_field()
            return True
        return self.ui.process_event(event)

    def _next_field(self):
        if self._form_elements is None:
            return
        text_boxes = self._form_elements["text_boxes"]
        assert isinstance(text_boxes, list)
        assert all(isinstance(tb, TextBox) for tb in text_boxes)
        self._active_field = (self._active_field + 1) % len(text_boxes)
        cast(TextBox, text_boxes[self._active_field]).focus()

    def _build_form(self):
        self._destroy_form()

        w = self.window.width
        h = self.window.height
        box = Rect(w // 2 - 220, h // 2 - 130, 440, 260)

        panel = self.ui.create_panel(box)
        title = self.ui.create_label(
            Rect(box.x + 20, box.y + 15, box.width - 40, 40),
            "Create New Map",
        )

        fields = [
            ("Name:", "NewMap"),
            ("Width:", "20"),
            ("Height:", "15"),
        ]
        text_boxes: list[TextBox] = []
        labels: list[Label] = []
        for i, (label, initial) in enumerate(fields):
            label_y = box.y + 70 + i * 45
            lbl = self.ui.create_label(
                Rect(box.x + 20, label_y, 90, 30), label
            )
            labels.append(lbl)
            tb = self.ui.create_text_box(
                Rect(box.x + 120, label_y, box.width - 150, 30), initial
            )
            tb.on_submit(self._on_confirm)
            text_boxes.append(tb)

        text_boxes[0].focus()

        btn_w = 100
        btn_h = 30
        gap = 20
        start_x = box.x + (box.width - (btn_w * 2 + gap)) // 2
        btn_y = box.y + box.height - 55

        create_btn = self.ui.create_button(
            Rect(start_x, btn_y, btn_w, btn_h), "Create"
        )
        create_btn.on_click(self._on_confirm)

        cancel_btn = self.ui.create_button(
            Rect(start_x + btn_w + gap, btn_y, btn_w, btn_h), "Cancel"
        )
        cancel_btn.on_click(self._on_cancel)

        self._form_elements = {
            "panel": panel,
            "title": title,
            "labels": labels,
            "text_boxes": text_boxes,
            "create_btn": create_btn,
            "cancel_btn": cancel_btn,
        }
        self._active_field = 0

    def _destroy_form(self):
        if self._form_elements is None:
            return
        for element in self._form_elements.values():
            if isinstance(element, list):
                for item in element:
                    item.kill()
            elif hasattr(element, "kill"):
                element.kill()
        self._form_elements = None

    def _create_map_from_form(self):
        if self._form_elements is None:
            return
        text_boxes = self._form_elements["text_boxes"]
        assert isinstance(text_boxes, list)
        name = text_boxes[0].text
        try:
            width = int(text_boxes[1].text)
            height = int(text_boxes[2].text)
        except ValueError:
            return
        self.result = Map(name, width, height)
        self._confirmed = True
        self.closed = True
        self._destroy_form()

    def update(self, _dt: float):
        if self.closed:
            self.window.close()

    def _on_mouse_down(self, button: int, pos: tuple[int, int]):
        if button != 1 or self.state != "list" or self.closed:
            return
        x, y = pos
        maps = self._maps()
        start_y = 140
        line_h = 32
        for i in range(len(maps) + 1):
            rect = Rect(80, start_y + i * line_h, 400, line_h)
            if rect.collidepoint(x, y):
                self.selected_index = i
                if i < len(maps):
                    self.result = maps[i]
                    self._confirmed = True
                    self.closed = True
                else:
                    self.state = "new"
                    self._build_form()
                return

    def draw(self, screen: Surface):
        screen.fill((25, 25, 30))
        title = self.title_font.render("Map Editor", True, (220, 220, 255))
        screen.blit(title, (self.window.width // 2 - title.get_width() // 2, 40))

        hint = self.font.render(
            "Select a map or choose 'New Map'. [N] new, [Esc] quit, [Enter] confirm",
            True,
            (180, 180, 180),
        )
        screen.blit(hint, (60, 100))

        maps = self._maps()
        start_y = 140
        line_h = 32
        for i, map_ in enumerate(maps):
            color = (60, 80, 120) if i == self.selected_index else (45, 45, 55)
            draw.rect(screen, color, (80, start_y + i * line_h, 400, line_h))
            label = self.font.render(
                f"  {map_.name} ({map_.width}x{map_.height})", True, (230, 230, 230)
            )
            screen.blit(label, (80, start_y + i * line_h + 4))

        new_index = len(maps)
        color = (60, 80, 120) if new_index == self.selected_index else (45, 45, 55)
        draw.rect(screen, color, (80, start_y + new_index * line_h, 400, line_h))
        label = self.font.render("  + New Map", True, (230, 230, 230))
        screen.blit(label, (80, start_y + new_index * line_h + 4))


class MapEditor:
    """Real-time editor for maps, tile textures, and entities."""

    def __init__(
        self,
        map_folder_path: str = "./maps",
        assets_folder_path: str = "./assets"
    ):
        self.map: Map | None = None
        self.window: GameWindow | None = None

        self.camera_x = 0.0
        self.camera_y = 0.0
        self.zoom = 1.0
        self.base_cell_size = 32
        self.dragging = False
        self.last_mouse_pos: tuple[int, int] | None = None
        self.tool = _Tool.TILE_BRUSH
        self.tile_folder = f"{assets_folder_path}/tiles/"
        self.entity_folder = f"{assets_folder_path}/entities/"
        self.status_text = ""
        self.hovered_cell: tuple[int, int] | None = None
        self._folder_path = map_folder_path
        self.selected_tile_texture = "unknown"
        self.selected_entity_texture = "unknown"

        self.font: font.Font | None = None
        self.title_font: font.Font | None = None

        self._active_prompt: _GUIPrompt | None = None
        self._pending_callbacks: list[KeyboardEvent] = []
        self._callbacks_registered = False

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------
    def run(self) -> Map | None:
        """Open the editor window and return the last edited map, or None if cancelled."""
        self.window = GameWindow(1200, 800, "Map Editor")
        selector = _MapSelector(self.window)
        selector.attach()
        self.window.run()
        selector.detach()

        if selector.result is None:
            return None

        self.map = selector.result
        self._setup_editor_view()
        self.window.run()
        self._teardown_editor_view()
        return self.run() or self.map

    # ------------------------------------------------------------------
    # Editor view setup
    # ------------------------------------------------------------------
    def _setup_editor_view(self):
        assert self.window is not None
        assert self.map is not None

        self.font = font.SysFont("arial", 18)
        self.title_font = font.SysFont("arial", 24)

        self.camera_x = self.window.width / 2 - self.map.width * self.base_cell_size * self.zoom / 2
        self.camera_y = self.window.height / 2 - self.map.height * self.base_cell_size * self.zoom / 2

        self.window.add_update(self.update)
        self.window.add_draw(self.draw)
        self.window.add_mouse_down(self._on_mouse_down)
        self.window.add_mouse_up(self._on_mouse_up)
        self.window.add_mouse_motion(self._on_mouse_motion)
        self.window.add_mouse_wheel(self._on_mouse_wheel)

        def set_tool(tool: _Tool):
            if self._active_prompt is None:
                self.tool = tool

        for key_str, tool in _TOOL_SHORTCUTS.items():
            event = KeyboardEvent(key_str, KeyboardEventType.DOWN)
            event.add_listener(lambda _e: set_tool(tool))
            self.window.keyboard_manager.register(event)
            self._pending_callbacks.append(event)

        save_event = KeyboardEvent("ctrl+s", KeyboardEventType.DOWN)
        save_event.add_listener(
            lambda _e: self._save() if self._active_prompt is None else None
        )
        self.window.keyboard_manager.register(save_event)
        self._pending_callbacks.append(save_event)

        esc_event = KeyboardEvent("escape", KeyboardEventType.DOWN)
        esc_event.add_listener(
            lambda _e: self._close_editor() if self._active_prompt is None else None
        )
        self.window.keyboard_manager.register(esc_event)
        self._pending_callbacks.append(esc_event)

        self._callbacks_registered = True

    def _close_editor(self):
        if self.window is not None:
            self.window.close()

    def _teardown_editor_view(self):
        if not self._callbacks_registered or self.window is None:
            return
        self.window.draw_callbacks.remove(self.draw)
        self.window.update_callbacks.remove(self.update)
        self.window.mouse_down_callbacks.remove(self._on_mouse_down)
        self.window.mouse_up_callbacks.remove(self._on_mouse_up)
        self.window.mouse_motion_callbacks.remove(self._on_mouse_motion)
        self.window.mouse_wheel_callbacks.remove(self._on_mouse_wheel)
        for cb in self._pending_callbacks:
            self.window.keyboard_manager.unregister(cb)
        self._pending_callbacks.clear()
        self._callbacks_registered = False

    # ------------------------------------------------------------------
    # Coordinate helpers
    # ------------------------------------------------------------------
    def _cell_size(self) -> float:
        return self.base_cell_size * self.zoom

    def _world_to_screen(self, world_x: float, world_y: float) -> tuple[float, float]:
        cell = self._cell_size()
        return (world_x * cell + self.camera_x, world_y * cell + self.camera_y)

    def _screen_to_world(self, screen_x: float, screen_y: float) -> tuple[float, float]:
        cell = self._cell_size()
        return ((screen_x - self.camera_x) / cell, (screen_y - self.camera_y) / cell)

    def _screen_to_cell(self, screen_x: float, screen_y: float) -> tuple[int, int]:
        wx, wy = self._screen_to_world(screen_x, screen_y)
        return (int(wx), int(wy))

    def _cell_in_bounds(self, x: int, y: int) -> bool:
        if self.map is None:
            return False
        return 0 <= x < self.map.width and 0 <= y < self.map.height

    # ------------------------------------------------------------------
    # Update / draw
    # ------------------------------------------------------------------
    def update(self, _dt: float):
        if self._active_prompt is not None:
            return

        window = self.window
        if window is None:
            return
        mx, my = mouse.get_pos()
        cx, cy = self._screen_to_cell(mx, my)
        self.hovered_cell = (cx, cy) if self._cell_in_bounds(cx, cy) else None

        # Pan with arrow keys
        keys = key.get_pressed()
        speed = 300 * _dt / self.zoom
        if keys[K_LEFT]:
            self.camera_x += speed
        if keys[K_RIGHT]:
            self.camera_x -= speed
        if keys[K_UP]:
            self.camera_y += speed
        if keys[K_DOWN]:
            self.camera_y -= speed

    def draw(self, screen: Surface):
        screen.fill((35, 35, 40))

        if self.map is None:
            return

        self._draw_grid(screen)
        self._draw_tiles(screen)
        self._draw_entities(screen)
        self._draw_hovered_cell(screen)
        self._draw_ui(screen)

    def _draw_grid(self, screen: Surface):
        map_ = self.map
        assert map_ is not None
        window = self.window
        assert window is not None
        cell = self._cell_size()
        w = map_.width
        h = map_.height
        x0, y0 = self._world_to_screen(0, 0)
        x1, y1 = self._world_to_screen(w, h)

        left = max(int(x0), 0)
        top = max(int(y0), 0)
        right = min(int(x1), window.width)
        bottom = min(int(y1), window.height)

        start_col = max(0, int((left - self.camera_x) / cell))
        end_col = min(w, int((right - self.camera_x) / cell) + 1)
        start_row = max(0, int((top - self.camera_y) / cell))
        end_row = min(h, int((bottom - self.camera_y) / cell) + 1)

        for col in range(start_col, end_col + 1):
            sx, _ = self._world_to_screen(col, 0)
            draw.line(screen, (60, 60, 70), (sx, top), (sx, bottom))
        for row in range(start_row, end_row + 1):
            _, sy = self._world_to_screen(0, row)
            draw.line(screen, (60, 60, 70), (left, sy), (right, sy))

    def _draw_tiles(self, screen: Surface):
        map_ = self.map
        assert map_ is not None
        window = self.window
        assert window is not None
        cell = self._cell_size()
        for y in range(map_.height):
            for x in range(map_.width):
                stack = map_.tiles[y][x]
                if not stack:
                    continue
                tile = stack[-1]
                sx, sy = self._world_to_screen(x, y)
                rect = Rect(int(sx), int(sy), int(cell), int(cell))
                if rect.right < 0 or rect.bottom < 0 or rect.left > window.width or rect.top > window.height:
                    continue
                self._draw_tile(screen, tile, rect)

    def _draw_tile(self, screen: Surface, tile: Tile, rect: Rect):
        if tile.image is None:
            tile.image = Image()
        if tile.image.image is None:
            tile.image.load_safe()
        if tile.image.image is not None:
            scaled = transform.smoothscale(
                tile.image.image,
                (max(1, rect.width), max(1, rect.height))
            )
            screen.blit(scaled, rect.topleft)
        else:
            draw.rect(screen, (200, 0, 200), rect)

    def _draw_entities(self, screen: Surface):
        map_ = self.map
        assert map_ is not None
        cell = self._cell_size()
        for entity in map_.entities:
            sx, sy = self._world_to_screen(entity.position.x, entity.position.y)
            size = max(4, int(cell * 0.6))
            rect = Rect(int(sx - size // 2), int(sy - size // 2), size, size)
            if entity.image is None:
                entity.image = Image()
            if entity.image.image is None:
                entity.image.load_safe()
            if entity.image.image is not None:
                scaled = transform.smoothscale(
                    entity.image.image,
                    (max(1, rect.width), max(1, rect.height))
                )
                screen.blit(scaled, rect.topleft)
            else:
                draw.ellipse(screen, (0, 200, 200), rect)

    def _draw_hovered_cell(self, screen: Surface):
        if self.hovered_cell is None:
            return
        cell = self._cell_size()
        sx, sy = self._world_to_screen(self.hovered_cell[0], self.hovered_cell[1])
        rect = Rect(int(sx), int(sy), int(cell), int(cell))
        draw.rect(screen, (255, 255, 0), rect, 2)

    def _draw_ui(self, screen: Surface):
        assert self.font is not None
        window = self.window
        assert window is not None
        # Top toolbar
        toolbar_h = 40
        draw.rect(screen, (45, 45, 55), (0, 0, window.width, toolbar_h))

        x = 10
        button_w = 130
        button_h = 28
        for tool, label in _TOOL_LABELS.items():
            color = (80, 120, 180) if tool == self.tool else (60, 60, 70)
            rect = Rect(x, 6, button_w, button_h)
            draw.rect(screen, color, rect)
            surf = self.font.render(label, True, (255, 255, 255))
            screen.blit(surf, (x + 6, 6 + (button_h - surf.get_height()) // 2))
            x += button_w + 8

        # Texture info
        texture_text = f"Tile: {self.selected_tile_texture}  |  Entity: {self.selected_entity_texture}"
        texture_surf = self.font.render(texture_text, True, (200, 200, 200))
        screen.blit(texture_surf, (x + 10, 12))

        # Bottom status bar
        bar_h = 28
        draw.rect(
            screen,
            (45, 45, 55),
            (0, window.height - bar_h, window.width, bar_h)
        )
        if self.hovered_cell is not None:
            cell_info = f"cell {self.hovered_cell}"
            map_ = self.map
            assert map_ is not None
            stack = map_.tiles[self.hovered_cell[1]][self.hovered_cell[0]]
            if stack:
                top = stack[-1]
                cell_info += f" | tiles: {len(stack)} | texture: {top.image.image_path if top.image else 'None'}"
        else:
            cell_info = ""
        status = f"Tool: {_TOOL_LABELS[self.tool]}  |  {cell_info}  |  [Ctrl+S] save  [Esc] quit"
        status_surf = self.font.render(status, True, (220, 220, 220))
        screen.blit(status_surf, (10, window.height - bar_h + 5))

        self.status_text = status

    # ------------------------------------------------------------------
    # Input handling
    # ------------------------------------------------------------------
    def _set_tool(self, tool: _Tool):
        self.tool = tool

    def _on_mouse_down(self, button: int, pos: tuple[int, int]):
        if self._active_prompt is not None:
            return

        # Toolbar clicks
        if pos[1] < 40:
            self._handle_toolbar_click(pos[0])
            return

        if self.tool == _Tool.HAND or button == 2:
            self.dragging = True
            self.last_mouse_pos = pos
            return

        if button != 1:
            return

        if self.tool == _Tool.TILE_BRUSH:
            self._paint_tile(pos)
        elif self.tool == _Tool.TILE_ERASER:
            self._erase_tile(pos)
        elif self.tool == _Tool.ENTITY_BRUSH:
            self._paint_entity(pos)
        elif self.tool == _Tool.ENTITY_ERASER:
            self._erase_entity(pos)
        elif self.tool == _Tool.TEXTURE:
            self._edit_texture(pos)

    def _on_mouse_up(self, button: int, _pos: tuple[int, int]):
        if button == 2 or self.tool == _Tool.HAND:
            self.dragging = False
            self.last_mouse_pos = None

    def _on_mouse_motion(self, pos: tuple[int, int], rel: tuple[int, int], buttons: tuple[bool, bool, bool]):
        if self.dragging and self.last_mouse_pos is not None:
            self.camera_x += pos[0] - self.last_mouse_pos[0]
            self.camera_y += pos[1] - self.last_mouse_pos[1]
            self.last_mouse_pos = pos
            return

        if buttons[0] and self.tool in (_Tool.TILE_BRUSH, _Tool.TILE_ERASER):
            if self.tool == _Tool.TILE_BRUSH:
                self._paint_tile(pos)
            else:
                self._erase_tile(pos)

    def _on_mouse_wheel(self, x: int, y: int, _flipped: bool):
        if y > 0:
            self.zoom = min(5.0, self.zoom * 1.1)
        elif y < 0:
            self.zoom = max(0.1, self.zoom / 1.1)

    def _handle_toolbar_click(self, x: int):
        button_w = 130
        gap = 8
        start = 10
        tools = list(_TOOL_LABELS.keys())
        for i, tool in enumerate(tools):
            left = start + i * (button_w + gap)
            right = left + button_w
            if left <= x <= right:
                self._set_tool(tool)
                return

    # ------------------------------------------------------------------
    # Tool actions
    # ------------------------------------------------------------------
    def _paint_tile(self, pos: tuple[int, int]):
        cx, cy = self._screen_to_cell(pos[0], pos[1])
        if not self._cell_in_bounds(cx, cy):
            return
        tile = Tile()
        tile.load_image(f"{self.tile_folder}{self.selected_tile_texture}")
        assert self.map is not None
        self.map.tiles[cy][cx].append(tile)

    def _erase_tile(self, pos: tuple[int, int]):
        cx, cy = self._screen_to_cell(pos[0], pos[1])
        if not self._cell_in_bounds(cx, cy):
            return
        assert self.map is not None
        stack = self.map.tiles[cy][cx]
        if stack:
            stack.pop()

    def _paint_entity(self, pos: tuple[int, int]):
        wx, wy = self._screen_to_world(pos[0], pos[1])
        entity = Entity(wx, wy)
        entity.load_image(f"{self.entity_folder}{self.selected_entity_texture}")
        assert self.map is not None
        self.map.entities.append(entity)

    def _erase_entity(self, pos: tuple[int, int]):
        wx, wy = self._screen_to_world(pos[0], pos[1])
        threshold = self._cell_size() * 0.5
        closest: Entity | None = None
        closest_dist = float("inf")
        assert self.map is not None
        for entity in self.map.entities:
            dx = entity.position.x - wx
            dy = entity.position.y - wy
            dist = (dx * dx + dy * dy) ** 0.5
            if dist < threshold and dist < closest_dist:
                closest = entity
                closest_dist = dist
        if closest is not None:
            self.map.entities.remove(closest)

    def _edit_texture(self, pos: tuple[int, int]):
        assert self.map is not None
        cx, cy = self._screen_to_cell(pos[0], pos[1])
        if self._cell_in_bounds(cx, cy) and self.map.tiles[cy][cx]:
            stack = self.map.tiles[cy][cx]
            current = (stack[-1].image.image_path or "") if stack[-1].image else ""
            self._start_prompt("Tile texture path:", current, self._set_tile_texture, cx, cy)
            return

        wx, wy = self._screen_to_world(pos[0], pos[1])
        threshold = self._cell_size() * 0.5
        for entity in self.map.entities:
            dx = entity.position.x - wx
            dy = entity.position.y - wy
            if (dx * dx + dy * dy) ** 0.5 < threshold:
                current = (entity.image.image_path or "") if entity.image else ""
                self._start_prompt("Entity texture path:", current, self._set_entity_texture, entity)
                return

    def _start_prompt(
        self,
        prompt: str,
        initial: str,
        callback: Callable[Concatenate[str, _ArgsType], None],
        *args: _ArgsType.args,
        **kwargs: _ArgsType.kwargs
    ):
        assert self.window is not None

        def on_done(text: str | None):
            self._active_prompt = None
            if text is not None:
                callback(text, *args, **kwargs)

        self._active_prompt = _GUIPrompt(self.window, prompt, initial, on_done)

    def _set_tile_texture(self, path: str, x: int, y: int):
        assert self.map is not None
        stack = self.map.tiles[y][x]
        if stack:
            stack[-1].load_image(path)

    def _set_entity_texture(self, path: str, entity: Entity):
        entity.load_image(path)

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------
    def _save(self, _event: None = None):
        if self.map is None:
            return
        os.makedirs(self._folder_path, exist_ok=True)
        path = f"{self._folder_path}/{self.map.name}.map"
        self.map.save(path)
        print(f"Saved map to {path}")


__all__ = ["MapEditor"]
