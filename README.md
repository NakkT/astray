# Astray: https://nakkt.github.io/astray/

A product page for Astray, a planned GPS tracker that hides under a bike's bottle holder,
or looks like part of the frame on a bike with no bottle.
It opens on a bike at night and tells the story of a theft hour by hour, then shows every part
inside. Visitors pick a bike color and an Astray color and see both on the bike. Plain HTML and CSS,
with the page's behavior written in Python. The price and the colors are at the top of `js/astray.py`.
The phone in the story is a small demo app that visitors can use, written in `js/phone.py`.
Astray isn't built or on sale yet, and the page says so.

The Python runs in the browser with [MicroPython](https://micropython.org) (copied into `js/vendor/`).
`js/boot.js` is the one piece of JavaScript: it starts Python. To try the page on your own computer,
serve the folder (`python -m http.server`), since browsers don't run it from a double-clicked file.

## How it's built

`python how_its_built.py` explains the project piece by piece.
