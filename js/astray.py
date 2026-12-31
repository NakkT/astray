"""Astray website. Change the price or the colors here and the whole page follows.
Each color needs two pictures in img/: bike-ID.webp and on-ID.webp."""

import asyncio
import json

import js
from jsffi import create_proxy, to_js

PRICE = 159
# The sign-up box's Web3Forms access key. It's meant to be public: all it can do is send mail to its owner.
# While it's empty, the box and its button stay hidden.
SIGNUP_KEY = ""
COLORS = [  # (id, name, swatch)
    ("black", "Black", "#1c1d1f"),
    ("dark_gray", "Dark gray", "#55595e"),
    ("light_gray", "Light gray", "#b4b7b9"),
    ("white", "White", "#efefec"),
    ("blue", "Blue", "#1f4e9e"),
    ("sky_blue", "Sky blue", "#6fa8cf"),
    ("green", "Green", "#1f6b3f"),
    ("olive", "Olive", "#5f6340"),
    ("red", "Red", "#b5262b"),
    ("orange", "Orange", "#e8692a"),
]
NAMES = {color_id: name for color_id, name, _ in COLORS}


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


for element in find_all(".price"):
    element.textContent = "$%d" % PRICE


# --- Color picker. It remembers the visitor's last choice in their own browser.
picked = {"bike": "blue", "astray": "red"}


def restore():
    # js.attempt: storage can be blocked, and then the defaults still work.
    ok, stored = js.attempt(js.localStorage, "getItem", "astray-colors")
    if not ok or not stored:
        return
    try:
        saved = json.loads(stored)
        for key in picked:
            if saved[key] in NAMES:
                picked[key] = saved[key]
    except Exception:
        pass  # not something this page saved


def save():
    js.attempt(js.localStorage, "setItem", "astray-colors", json.dumps(picked, separators=(",", ":")))


def changed(event):
    box = event.target
    if box.matches("input"):
        picked[box.name] = box.value
        show()
        save()


for group in ("bike", "astray"):
    dots = find("#%s .dots" % group)
    for color_id, name, swatch in COLORS:
        label = make("label", title=name)
        label.append(make("input", type="radio", name=group, id="%s-%s" % (group, color_id), value=color_id, aria_label=name))
        dot = make("span")
        dot.style.background = swatch
        label.append(dot)
        dots.append(label)
    on(dots, "change", changed)


def swap(img, src):
    """Load the new picture first, then swap it in, so the bike never blinks."""
    img.dataset.want = src
    if img.getAttribute("src") == src:
        return
    fresh = js.Image.new()

    def loaded(event):
        if img.dataset.want == src:
            img.setAttribute("src", src)

    fresh.onload = create_proxy(loaded)
    fresh.src = src


def show():
    bike, astray = picked["bike"], picked["astray"]
    same = bike == astray
    find("#bike-" + bike).checked = True
    find("#astray-" + astray).checked = True
    set_text("#bike legend b", NAMES[bike])
    set_text("#astray legend b", NAMES[astray])
    swap(find("#bikePic"), "img/bike-%s.webp" % bike)
    swap(find("#astrayPic"), "img/on-%s.webp" % astray)
    if same:
        verdict = "Matched. Astray is under the bottle, in %s." % NAMES[astray].lower()
    else:
        verdict = "%s Astray on a %s bike. Match them to hide it." % (NAMES[astray], NAMES[bike].lower())
    set_text("#verdict", verdict)
    find("#match").style.display = "none" if same else ""


def match(event):
    picked["astray"] = picked["bike"]
    show()
    save()
    find("#astray-" + picked["astray"]).focus()


restore()
on(find("#match"), "click", match)
show()


# --- What's inside: the numbered dots and the list open the same part.
def open_part(part):
    for element in find_all("[data-part]"):
        chosen = element.dataset.part == part
        element.classList.toggle("on", chosen)
        if element.matches(".plist button"):
            element.setAttribute("aria-expanded", "true" if chosen else "false")
    for element in find_all(".more"):
        element.style.display = "" if element.id == "more-" + part else "none"


for element in find_all("[data-part]"):
    on(element, "click", lambda event: open_part(event.currentTarget.dataset.part))
open_part("gps")


# --- The story: the phone shows the screen that belongs to the open step.
def open_step(name):
    for element in find_all(".scr"):
        element.classList.toggle("on", element.dataset.s == name)
    for element in find_all("[data-step]"):
        element.classList.toggle("on", element.dataset.step == name)
    for element in find_all("button[data-step]"):
        element.setAttribute("aria-pressed", "true" if element.dataset.step == name else "false")


for element in find_all("button[data-step]"):
    on(element, "click", lambda event: open_step(event.currentTarget.dataset.step))
open_step(find("[data-step]").dataset.step)

hours = find_all("li[data-step]")


def nearest(event=None):
    line = js.window.innerHeight * (0.5 if js.window.innerWidth > 820 else 0.72)
    best = hours[0]
    for hour in hours:
        if hour.getBoundingClientRect().top < line:
            best = hour
    open_step(best.dataset.step)


if hours:
    on(js.window, "scroll", nearest, passive=True)
    on(js.window, "resize", nearest)
    nearest()


# --- The bike with no bottle: a button shows where Astray is hiding.
def reveal(event):
    button = event.currentTarget
    shown = button.getAttribute("aria-pressed") != "true"
    button.setAttribute("aria-pressed", "true" if shown else "false")
    button.textContent = "Hide it again" if shown else "Show me where"
    find("#ring").classList.toggle("on", shown)
    set_text("#where", "It's on the lower diagonal tube, just above the pedals." if shown else "")


on(find("#reveal"), "click", reveal)


# --- Will it fit? Astray is 21.7 cm long. The no-bottle version is 34 cm and needs about 34.5.
def fits(event=None):
    cm = int(find("#tube").value)
    carry = find("#carry input:checked").value
    need = 35 if carry == "none" else 22
    set_text("#tubeOut", "%d cm (%.1f in)" % (cm, cm / 2.54))
    short, tight = cm < need, cm < need + 2
    answer = find("#fitAnswer")
    answer.classList.toggle("no", short)
    if short and carry == "none":
        answer.textContent = "Too short. The no-bottle version needs about 34.5 cm of clear tube." + (
            " One under a bottle holder needs only 22 cm." if cm >= 22 else "")
    elif short:
        answer.textContent = "Too short. Astray needs about 22 cm of clear tube."
    else:
        answer.textContent = ("Just enough room. " if tight else "It should fit. ") + (
            {"bolts": "Bolt it on under the bottle holder.",
             "straps": "Use the strap plate.",
             "none": "Use the no-bottle version. It hides best on tubes at least 41 mm thick."}[carry])


for element in (find("#tube"), find("#carry")):
    on(element, "input", fits)
    on(element, "change", fits)
on(find("#checker"), "submit", lambda event: event.preventDefault())
fits()


# --- The film: phones get the square version. It plays only while it's on screen.
video = find("#filmVideo")
film_button = find("#filmButton")
film = "video/astray-" + ("square" if js.window.matchMedia("(max-width: 640px)").matches else "wide")
connection = getattr(js.navigator, "connection", None)
calm = js.window.matchMedia("(prefers-reduced-motion: reduce)").matches or bool(connection and connection.saveData)
wanted = not calm
video.poster = film + ".webp"
ignore = create_proxy(lambda error: None)


def play():
    if not video.src:
        video.src = film + ".mp4"
    video.play().catch(ignore)


def label_film_button(event):
    film_button.textContent = "Play" if video.paused else "Pause"


def press_film_button(event):
    global wanted
    wanted = video.paused
    if wanted:
        play()
    else:
        video.pause()


def film_seen(entries, observer):
    if entries[entries.length - 1].isIntersecting and wanted:
        play()
    else:
        video.pause()


on(video, "play", label_film_button)
on(video, "pause", label_film_button)
on(film_button, "click", press_film_button)
js.IntersectionObserver.new(create_proxy(film_seen), js_object(threshold=0.25)).observe(video)


# --- The sign-up box. It says "you're on the list" only when the service confirms it got the email.
if SIGNUP_KEY:
    for element in find_all("#signup, .want"):
        element.hidden = False
send_button = find("#signupForm button")
result = find("#signupResult")
leaving = False


def switch_mode(event):
    global leaving
    leaving = not leaving
    send_button.textContent = "Take me off the list" if leaving else "Tell me when it's ready"
    find("#signupForm label").textContent = "Email to take off the list" if leaving else "Your email"
    event.currentTarget.textContent = "Go back to signing up" if leaving else "Take me off the list"
    result.textContent = ""
    find("#signupEmail").focus()


def busy(state):
    send_button.disabled = state
    find("#signupMode").disabled = state


async def send(off):
    try:
        message = {
            "access_key": SIGNUP_KEY,
            "from_name": "Astray website",
            "subject": "Astray: take this person off the list" if off else "Astray: someone wants one at $%d" % PRICE,
            "email": find("#signupEmail").value.strip(),
        }
        response = await js.fetch("https://api.web3forms.com/submit", js_object(
            method="POST", body=json.dumps(message, separators=(",", ":")), signal=js.AbortSignal.timeout(20000),
            headers=js_object(**{"Content-Type": "application/json", "Accept": "application/json"})))
        answer = await response.json() if response.ok else None
        if not answer or not getattr(answer, "success", False):
            raise ValueError("refused")
        find("#signupEmail").value = ""
        result.textContent = "Got it. You'll be taken off the list." if off else "You're on the list. Thank you!"
    except Exception:
        result.textContent = "That didn't go through. Please try again later."
    finally:
        busy(False)


def sign_up(event):
    event.preventDefault()
    busy(True)
    result.textContent = "Sending..."
    asyncio.create_task(send(leaving))


on(find("#signupMode"), "click", switch_mode)
on(find("#signupForm"), "submit", sign_up)
