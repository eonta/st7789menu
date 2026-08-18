"""
example.py — minimal working example for st7789menu
Pi Pico - Wiring assumed (adjust pins to match your board):
  Display (ST7789, SPI):
    CLK  -> GP18
    MOSI -> GP19
    DC   -> GP14
    CS   -> GP17
    RST  -> GP15
  Buttons (each to GND, internal pull-up):
    Up     -> GP13
    Down   -> GP11
    Left   -> GP10
    Right  -> GP9
    Select -> GP12
  LED:
    -> GP16
"""

import board
import busio
import displayio
import fourwire
import digitalio
from adafruit_st7789 import ST7789

from st7789menu import Menu, Button

# --- Display setup ---

displayio.release_displays()

spi = busio.SPI(clock=board.GP18, MOSI=board.GP19)
display_bus = fourwire.FourWire(
    spi, command=board.GP14, chip_select=board.GP17, reset=board.GP15,
    baudrate=24000000,
)
display = ST7789(display_bus, width=320, height=240, rowstart=0, colstart=0, rotation=270)

# --- Example hardware the menu will control ---

led = digitalio.DigitalInOut(board.GP16)
led.direction = digitalio.Direction.OUTPUT


def toggle_led():
    led.value = not led.value


def print_hello():
    print("Hello from the menu!")


def print_world():
    print("World!")


# --- Menu contents ---
# Rows of (text, callback). Rows can have different numbers of columns.

rows = [
    [("Toggle LED", toggle_led), ("Say Hi", print_hello)],
    [("Say World", print_world)],
]

# --- Buttons ---

btn_up = Button(board.GP13)
btn_down = Button(board.GP11)
btn_left = Button(board.GP10)
btn_right = Button(board.GP9)
btn_select = Button(board.GP12)

# --- Build the menu ---

group = displayio.Group()
menu = Menu(
    rows, group,
    width=display.width, height=display.height,
    btn_up=btn_up, btn_down=btn_down,
    btn_left=btn_left, btn_right=btn_right,
    btn_select=btn_select,
)
display.root_group = group

# --- Main loop ---

while True:
    menu.update()
