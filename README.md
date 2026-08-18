# st7789menu

A small, dependency-light menu library for CircuitPython, built for `displayio`-based
displays (tested on ST7789). Supports multi-column/multi-row grid menus, debounced
button input with hold-to-repeat, and per-item callbacks.

## Requirements

- CircuitPython (uses `displayio`, `digitalio`, `terminalio`)
- `adafruit_display_text`
- `adafruit_display_shapes`

## Install

Copy `st7789menu.py` into the `lib/` folder on your `CIRCUITPY` drive.

```python
from st7789menu import Menu, MenuItem, Button
```

## Quick start

```python
import board
import displayio
import st7789menu

def turn_on_led():
    print("LED on!")

# Rows of (text, callback) tuples. Each row can have a different number of columns.
rows = [
    [("Item 1", turn_on_led), ("Item A", turn_on_led)],
    [("Item 2", turn_on_led), ("Item B", turn_on_led)],
    [("Item 3", turn_on_led)],
]

btn_up     = st7789menu.Button(board.GP13)
btn_down   = st7789menu.Button(board.GP11)
btn_left   = st7789menu.Button(board.GP10)
btn_right  = st7789menu.Button(board.GP9)
btn_select = st7789menu.Button(board.GP12)

group = displayio.Group()
menu = st7789menu.Menu(
    rows, group,
    width=display.width, height=display.height,
    btn_up=btn_up, btn_down=btn_down,
    btn_left=btn_left, btn_right=btn_right,
    btn_select=btn_select,
)
display.root_group = group

while True:
    menu.update()
```

## API

### `MenuItem(text, callback)`

A single menu entry.

| Param      | Type       | Description                          |
|------------|------------|---------------------------------------|
| `text`     | `str`      | Label shown on screen                 |
| `callback` | `callable` | Called with no args when selected     |

You normally won't construct these directly — pass `(text, callback)` tuples to `Menu`
instead, and it builds `MenuItem`s for you.

### `Button(pin)`

Debounced digital input on an internal pull-up.

| Method | Returns | Behaviour |
|---|---|---|
| `pressed()` | `bool` | `True` exactly once per press (rising→falling edge). Won't re-fire while held. |
| `held(delay=0.5, interval=0.15)` | `bool` | `True` repeatedly while held, starting after `delay` seconds, then every `interval` seconds. |

Call one or both every loop pass — they track independent internal state and don't
interfere with each other.

### `Menu(rows, group, width, height, btn_up, btn_down, btn_left, btn_right, btn_select, bg_color=0x000033, highlight_color=0xCC99FF, outline_color=0xFFFFFF, text_color=0xFFFFFF)`

| Param | Type | Description |
|---|---|---|
| `rows` | `list[list[tuple[str, callable]]]` | Row-major grid. Rows may have different lengths ("ragged" grids are supported). |
| `group` | `displayio.Group` | Group the menu renders into. Assign this to `display.root_group`. |
| `width`, `height` | `int` | Display dimensions, used to size the background. |
| `btn_up/down/left/right/select` | `Button` | Wired-up `Button` instances. |
| `bg_color`, `highlight_color`, `outline_color`, `text_color` | `int` (hex) | Colors, override per project. |

**Methods:**

- `move_up()` / `move_down()` — move within the current column, wrapping only among
  rows that have an item in that column.
- `move_left()` / `move_right()` — move within the current row, wrapping.
- `select()` — calls the callback of the currently highlighted item.
- `update()` — polls all five buttons and dispatches the above. Call this once per
  loop iteration; it's the only method most projects need to call directly.

## Known limitations

- No scrolling — grids taller or wider than the screen will render off-screen.
- No submenus — a callback can't currently open a nested `Menu` with a "back" action.
- No built-in item types beyond a plain callback (e.g. no toggles or adjustable values).
- Single display backend — currently coupled to `displayio` (`Label`, `Rect`,
  `RoundRect`). Not yet portable to `framebuf`-based drivers (e.g. SSD1306 on
  MicroPython).
