"""The demo phone: a small made-up app that visitors can tap around in.
Nothing here is real tracking. The town, the times and the battery are all invented.

Everything the phone shows comes from the dictionary `now`. A tap changes `now`,
then draw() puts it on the screen."""

import js
from page import calm, create_proxy, find, find_all, on, set_text

LIBRARY = (250, 400)
# The thief's way through town: where each stretch ends, and the name of its street.
ROUTE = [((250, 540), "Library Road"), ((680, 540), "Bridge Street"), ((680, 640), "Station Road"),
         ((770, 640), "Mill Street"), ((770, 690), "Mill Street")]
SPOTS = {"library": (LIBRARY, "Library", "Tonight at 9:40 PM"),
         "home": ((590, 200), "Home", "This morning at 8:05 AM"),
         "cafe": ((150, 700), "Corner cafe", "Yesterday at 4:30 PM")}
MY_BIKE = 6  # which of the eight bikes in the room is yours
SIGNALS = ["Very weak", "Weak", "Getting stronger", "Strong", "Strongest: it's this one"]
RIDE_SECONDS = 7
touched = -5000  # when somebody last tapped the phone

now = {}
view = {"x": 250, "y": 400, "zoom": 1.0}  # the middle of the map, and how close it is


def start(phase="parked", screen="map", clock="9:40", tile=None):
    now.update(phase=phase, screen=screen, clock=clock, tile=tile, ride=0.0, riding=False, follow=True,
               spot=None, sharing="", found=False, battery=82, alerts=True, low=True, banner=False)
    view.update(x=LIBRARY[0], y=LIBRARY[1], zoom=1.0)


def in_use():
    """True for a few seconds after a tap, so a small scroll doesn't take the phone away from its user."""
    return js.performance.now() < touched + 5000


def touch(event=None):
    global touched
    touched = js.performance.now()


def scene(name):
    """The story asks for the screen that belongs to the hour on the page."""
    if name == "alert":
        start("moving", "lock", "2:14")
    elif name == "moving":
        start("moving", "map", "2:14")
        ride()
    elif name == "near":
        start("near", "find", "7:32", tile=4)
        arrive()
    else:
        start()
    say("")
    draw()


def say(text):
    find("#demoSays").textContent = text


# --- The ride: the pin follows the streets, and the map follows the pin.
def along(share):
    """Where the bike is after this share of the way, its street, and the corners behind it."""
    stops = [LIBRARY] + [end for end, _ in ROUTE]
    lengths = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(stops, stops[1:])]
    left = share * sum(lengths)
    behind = [LIBRARY]
    for (end, street), length, begin in zip(ROUTE, lengths, stops):
        if left <= length:
            part = left / length
            here = (begin[0] + (end[0] - begin[0]) * part, begin[1] + (end[1] - begin[1]) * part)
            return here, street, behind + [here]
        left -= length
        behind.append(end)
    return behind[-1], ROUTE[-1][1], behind


def arrive():
    now["ride"], now["riding"] = 1.0, False
    view["x"], view["y"] = along(1)[0]


def ride():
    if calm:
        arrive()
        now["clock"] = "2:21"
    elif not now["riding"]:
        now["riding"] = True
        now["began"] = None
        js.requestAnimationFrame(next_frame)


def ride_frame(time):
    if not now["riding"]:
        return
    if now["began"] is None:
        now["began"] = time
    now["ride"] = min(1.0, (time - now["began"]) / 1000 / RIDE_SECONDS)
    now["clock"] = "2:%d" % (14 + int(7 * now["ride"]))
    if now["follow"]:
        view["x"], view["y"] = along(now["ride"])[0]
    if now["ride"] == 1:
        now["riding"] = False
        draw()
    else:
        draw_map()
        draw_sheet()
        find("#clock").textContent = now["clock"]
        js.requestAnimationFrame(next_frame)


next_frame = create_proxy(ride_frame)


# --- Putting `now` on the screen.
def place(selector, point):
    find(selector).setAttribute("transform", "translate(%.1f %.1f) scale(%.3f)" % (point[0], point[1], 1 / view["zoom"]))


def draw_map():
    wide, high = 300 / view["zoom"], 376 / view["zoom"]
    view["x"] = min(max(view["x"], wide / 2), 900 - wide / 2)
    view["y"] = min(max(view["y"], high / 2), 1000 - high / 2)
    find("#map").setAttribute("viewBox", "%.1f %.1f %.1f %.1f" % (view["x"] - wide / 2, view["y"] - high / 2, wide, high))
    find("#map").style.setProperty("--shrink", "%.3f" % (1 / view["zoom"]))
    here, _, corners = along(now["ride"])
    place("#pin", here)
    place("#from", LIBRARY)
    find("#from").setAttribute("visibility", "visible" if now["ride"] else "hidden")
    find("#trail").setAttribute("points", " ".join("%.1f,%.1f" % point for point in corners) if now["ride"] else "")
    spot = now["spot"]
    find("#spot").setAttribute("visibility", "visible" if spot else "hidden")
    if spot:
        place("#spot", SPOTS[spot][0])


def draw_sheet():
    """The panel under the map: a title, a line, a few rows and one button."""
    phase, street = now["phase"], along(now["ride"])[1]
    row, button = ("Left from", "the library"), ""
    if now["spot"]:
        _, title, line = SPOTS[now["spot"]]
        row, button = ("Moves since then", "None" if now["spot"] == "library" and phase == "parked" else "Yes"), "Back to my bike"
    elif now["sharing"] == "ready":
        title, line = "Share this position", "Bike stolen from the library. Last seen on %s at %s AM." % (street, now["clock"])
        row, button = ("Send to", "Police"), "Send"
    elif now["sharing"] == "sent":
        title, line = "Sent, in this demo", "Nothing really left this page."
        row, button = ("Next", "Police get the bike"), "Demo: skip to morning"
    elif phase == "parked":
        title, line = "Parked", "Watching for movement" if now["alerts"] else "Movement alerts are off"
        row = ("Since", "9:40 PM")
    elif phase == "moving":
        title = "Moving" if now["ride"] < 1 else "Stopped"
        line, button = "%s, %s AM" % (street, now["clock"]), "Share this position"
    elif phase == "near":
        title, line, button = "Stopped", "On Mill Street since 2:21 AM", "Look for it up close"
    else:
        title, line, row = "Found", "Back with you at 7:40 AM", ("Found on", "Mill Street")
    texts = {"#sheetTitle": title, "#sheetSub": line, "#row1Name": row[0], "#row1": row[1],
             "#row3": "On" if now["alerts"] else "Off", "#sheetGo": button}
    for selector, text in texts.items():
        element = find(selector)
        if element.textContent != text:
            element.textContent = text
    find("#sheetGo").hidden = not button
    find("#row2Line").hidden = bool(now["sharing"])
    find("#row3Line").hidden = bool(button)


def signal():
    """0 to 4: how strong Bluetooth is, by how many bikes away yours is."""
    if now["tile"] is None:
        return 0
    row, column = divmod(now["tile"], 4)
    away = abs(row - MY_BIKE // 4) + abs(column - MY_BIKE % 4)
    return max(0, 4 - away)


def draw_find():
    far = now["phase"] == "moving"
    level, tile, found = signal(), now["tile"], now["found"]
    find("#room").hidden = far
    find("#far").hidden = not far
    find(".signal").hidden = far
    if far:
        title, line, button = "Too far away", "Your bike isn't near you", "Demo: skip to morning"
    elif found:
        title, line, button = "You found it!", "Right where Bluetooth said", "Start the night again"
    else:
        title, line = "Look for your bike", "Tap a bike to walk over to it"
        button = "I found it" if level == 4 else ""
    find("#findTitle").textContent = title
    find("#findSub").textContent = line
    find("#findGo").textContent = button
    find("#findGo").hidden = not button
    find("#findHint").hidden = bool(button) and not far
    find("#findHint").textContent = "Or jump ahead in this demo." if far else "The bars fill as you get closer."
    find("#signal").textContent = SIGNALS[level]
    for number, bar in enumerate(find_all("#bars i")):
        bar.classList.toggle("on", number <= level)
    for element in find_all("[data-tile]"):
        mine = int(element.dataset.tile) == tile
        element.classList.toggle("on", mine)
        element.classList.toggle("found", mine and found)
        element.setAttribute("aria-pressed", "true" if mine else "false")
    you = find("#you")
    you.dataset.level = str(level)
    row, column = divmod(tile, 4) if tile is not None else (0, 0)
    you.style.left = "%.2fem" % (3.45 + 6.9 * column if tile is not None else 1.2)
    you.style.top = "%.1fem" % (13.5 if tile is None else 11.2 if row == 0 else 15.8)


def draw():
    screen, battery = now["screen"], now["battery"]
    for element in find_all("#app [data-view]"):
        element.hidden = element.dataset.view != screen
    for element in find_all("#tabs button"):
        element.setAttribute("aria-current", "true" if element.dataset.go == screen else "false")
    find("#tabs").hidden = screen == "lock"
    find("#app").classList.toggle("locked", screen == "lock")
    find("#app").classList.toggle("loose", now["phase"] in ("moving", "near"))
    find("#app").classList.toggle("low", battery < 20)
    find("#clock").textContent = "" if screen == "lock" else now["clock"]
    set_text("#app .battery", "%d%%" % battery)
    find("#gauge").setAttribute("stroke-dasharray", "%d 100" % battery)
    find("#gadgetSub").textContent = "Charge it soon" if battery < 20 else "Awake and connected"
    find("#alertsOn").setAttribute("aria-checked", "true" if now["alerts"] else "false")
    find("#lowOn").setAttribute("aria-checked", "true" if now["low"] else "false")
    find("#banner").hidden = not now["banner"]
    find("#moveBike").textContent = "Move the bike" if now["phase"] == "parked" else "Put it back"
    find("#drain").textContent = "Charge it" if battery < 20 else "Drain the battery"
    draw_map()
    draw_sheet()
    draw_find()


# --- What each tap does.
def tap(selector, action):
    def tapped(event):
        action(event.currentTarget)
        draw()

    for element in find_all(selector):
        on(element, "click", tapped)


def go(screen):
    now["screen"] = screen
    if now["phase"] == "moving" and now["ride"] == 0:
        ride()


def look_at(point):
    view["x"], view["y"] = point


def center(button=None):
    now["spot"], now["follow"] = None, True
    look_at(along(now["ride"])[0])


def morning():
    battery, alerts, low = now["battery"], now["alerts"], now["low"]
    start("near", "find", "7:32")
    now.update(battery=battery, alerts=alerts, low=low)
    arrive()


def sheet_button(button):
    if now["spot"]:
        center()
    elif now["sharing"] == "ready":
        now["sharing"] = "sent"
    elif now["sharing"] == "sent":
        morning()
    elif now["phase"] == "near":
        go("find")
    else:
        now["sharing"] = "ready"


def find_button(button):
    if now["phase"] == "moving":
        morning()
    elif now["found"]:
        start()
    else:
        now["found"] = True
        if now["phase"] == "near":
            now["phase"], now["clock"] = "found", "7:40"


def walk(button):
    now["tile"], now["found"] = int(button.dataset.tile), False


def open_spot(button):
    now["spot"], now["follow"] = button.dataset.spot, False
    look_at(SPOTS[now["spot"]][0])
    go("map")


def flip(name):
    def flipped(button):
        now[name] = not now[name]

    return flipped


def move_bike(button):
    if now["phase"] != "parked":
        start()
        say("The bike is back at the library.")
        return
    now.update(phase="moving", clock="2:14", spot=None, tile=None, found=False)
    center()
    if now["alerts"]:
        now["screen"] = "lock"
        say("The bike moved, so the phone got an alert. Tap it.")
    else:
        ride()
        say("Movement alerts are off, so the phone stayed quiet.")


def drain(button):
    low = now["battery"] < 20
    now["battery"] = 82 if low else 15
    now["banner"] = now["low"] and not low
    if low:
        say("Charged again.")
    elif now["low"]:
        say("The battery ran down, so a warning came in.")
    else:
        say("The low battery warning is off, so the phone stayed quiet.")


def open_banner(button):
    now["banner"] = False
    go("gadget")


def zoom(times):
    def zoomed(button=None):
        view["zoom"] = min(2.5, max(0.5, view["zoom"] * times))

    return zoomed


tap("#alert", lambda button: go("map"))
tap("#tabs button", lambda button: go(button.dataset.go))
tap("#sheetGo", sheet_button)
tap("#findGo", find_button)
tap("[data-tile]", walk)
tap("[data-spot]", open_spot)
tap("#alertsOn", flip("alerts"))
tap("#lowOn", flip("low"))
tap("#banner", open_banner)
tap("#moveBike", move_bike)
tap("#drain", drain)
tap("#zoomIn", zoom(1.5))
tap("#zoomOut", zoom(1 / 1.5))
tap("#center", center)


# --- Dragging the map, or moving it with the arrow keys.
the_map = find("#map")
held = None


def grab(event):
    global held
    held = (event.clientX, event.clientY)
    js.attempt(the_map, "setPointerCapture", event.pointerId)


def drag(event):
    global held
    if held is None:
        return
    unit = 300 / view["zoom"] / the_map.clientWidth
    now["follow"] = False
    look_at((view["x"] - (event.clientX - held[0]) * unit, view["y"] - (event.clientY - held[1]) * unit))
    held = (event.clientX, event.clientY)
    draw_map()


def let_go(event):
    global held
    held = None


ARROWS = {"ArrowLeft": (-1, 0), "ArrowRight": (1, 0), "ArrowUp": (0, -1), "ArrowDown": (0, 1)}


def arrow(event):
    if event.key in ARROWS:
        event.preventDefault()
        x, y = ARROWS[event.key]
        now["follow"] = False
        look_at((view["x"] + x * 40 / view["zoom"], view["y"] + y * 40 / view["zoom"]))
        draw_map()


on(the_map, "pointerdown", grab)
on(the_map, "pointermove", drag)
for name in ("pointerup", "pointercancel"):
    on(the_map, name, let_go)
on(the_map, "keydown", arrow)


for name in ("pointerdown", "keydown"):
    on(find("#device"), name, touch)


# --- On small screens the phone in the story is too small to tap, so it opens large.
small = js.window.matchMedia("(max-width: 820px)")
dialog, device, figure = find("#demo"), find("#device"), find(".story figure")


def sizes(event=None):
    find("#app").inert = small.matches and not dialog.open


def open_demo(event):
    figure.style.minHeight = "%dpx" % figure.offsetHeight  # keeps the page from jumping
    dialog.append(device)
    dialog.showModal()
    sizes()


def closed(event):
    figure.prepend(device)
    figure.style.minHeight = ""
    sizes()
    find("#openDemo").focus(js.JSON.parse('{"preventScroll": true}'))


on(find("#openDemo"), "click", open_demo)
on(find("#closeDemo"), "click", lambda event: dialog.close())
on(dialog, "close", closed)
on(small, "change", sizes)
sizes()
start()
draw()
