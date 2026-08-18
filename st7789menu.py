import time
import digitalio
import terminalio
from adafruit_display_text import label
from adafruit_display_shapes.rect import Rect
from adafruit_display_shapes.roundrect import RoundRect

class Button:
    def __init__(self, pin):
        self.pin = digitalio.DigitalInOut(pin)
        self.pin.direction = digitalio.Direction.INPUT
        self.pin.pull = digitalio.Pull.UP
        self.prev_state = True  # not pressed
        self.held_since = None
        self.last_repeat = 0

    def pressed(self):
        btn_now = self.pin.value
        result = self.prev_state and not btn_now
        self.prev_state = btn_now
        return result

    def held(self, delay=0.5, interval=0.15):
        now = time.monotonic()
        btn_now = self.pin.value  # False = pressed

        if not btn_now:
            # button is currently pressed
            if self.held_since is None:
                # just started holding — record when
                self.held_since = now
                self.last_repeat = now
            else:
                if (now - self.held_since > delay) and (now - self.last_repeat > interval):
                    self.last_repeat = now
                    return True
        else:
            # button released — reset
            self.held_since = None

        return False

class MenuItem:
    def __init__(self, text, callback):
        self.text = text
        self.callback = callback

class Menu:
    def __init__(self, rows, group, width, height,
                 btn_up, btn_down, btn_left, btn_right, btn_select,
                 bg_color=0x000033, highlight_color=0xCC99FF,
                 outline_color=0xFFFFFF, text_color=0xFFFFFF):
        
        self.btn_up = btn_up
        self.btn_down = btn_down
        self.btn_left = btn_left
        self.btn_right = btn_right
        self.btn_select = btn_select

        self.rows = [
            [MenuItem(text, cb) for text, cb in row]
            for row in rows
        ]
        self.row = 0
        self.col = 0
        self.group = group

        background = Rect(0, 0, width, height, fill = bg_color)
        self.group.append(background)

        self.labels = []
        self.xborder = 25
        self.yborder = 15
        self.col_spacing = 105  # horizontal gap between columns, tune later

        self.highlight = RoundRect(self.xborder - 22, self.yborder - 12, 100, 25, r = 8, fill = highlight_color, outline = outline_color) #cursor highlight
        self.group.append(self.highlight)

        for r, row in enumerate(self.rows):
            for c, item in enumerate(row):
                x_pos = self.xborder + c * self.col_spacing
                y_pos = self.yborder + r * 25
                lbl = label.Label(terminalio.FONT, text=item.text, color = text_color, x=x_pos, y=y_pos) #menu item text
                self.labels.append(lbl)
                self.group.append(lbl)



    def update_highlight(self):
        self.highlight.x = self.xborder - 22 + self.col * self.col_spacing
        self.highlight.y = self.yborder - 12 + self.row * 25

    def select(self):
        self.rows[self.row][self.col].callback()
        
    def move_down(self):
        self.row = (self.row + 1) % len(self.rows)
        self.col = min(self.col, len(self.rows[self.row]) - 1)
        self.update_highlight()

    def move_up(self):
        self.row = (self.row - 1) % len(self.rows)
        self.col = min(self.col, len(self.rows[self.row]) - 1)
        self.update_highlight()

    def move_right(self):
        self.col = (self.col + 1) % len(self.rows[self.row])
        self.update_highlight()

    def move_left(self):
        self.col = (self.col - 1) % len(self.rows[self.row])
        self.update_highlight()

    def update(self):
        if self.btn_down.pressed() or self.btn_down.held():
            self.move_down()
        if self.btn_up.pressed() or self.btn_up.held():
            self.move_up()
        if self.btn_left.pressed() or self.btn_left.held():
            self.move_left()
        if self.btn_right.pressed() or self.btn_right.held():
            self.move_right()
        if self.btn_select.pressed():
            self.select()
