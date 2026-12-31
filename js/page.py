"""Small helpers for reading and changing the page. astray.py and phone.py both use them."""

import js
from jsffi import create_proxy


def find(selector):
    return js.document.querySelector(selector)


def find_all(selector):
    found = js.document.querySelectorAll(selector)
    return [found.item(i) for i in range(found.length)]


def make(tag, **attributes):
    element = js.document.createElement(tag)
    for name, value in attributes.items():
        element.setAttribute(name.replace("_", "-"), value)
    return element


def on(element, event, handler, **options):
    if options:
        element.addEventListener(event, create_proxy(handler), js_object(**options))
    else:
        element.addEventListener(event, create_proxy(handler))


def js_object(**values):
    result = js.Object.new()
    for name, value in values.items():
        setattr(result, name, value)
    return result


def set_text(selector, text):
    for element in find_all(selector):
        element.textContent = text


# True when the visitor asked their device for less motion.
calm = js.window.matchMedia("(prefers-reduced-motion: reduce)").matches
