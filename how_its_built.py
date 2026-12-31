"""How Astray is built, explained in plain words.

    python how_its_built.py

Each step names the files it talks about. The script stops if one has gone
missing, so the explanation can't quietly fall out of date.
"""

import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent

IDEA = """
A product page for Astray, a planned GPS tracker that hides under a bike's
bottle holder, or looks like part of the frame if there's no bottle. It isn't built or on sale yet.
"""

# (what this step is, the files that do it, how it works)
STEPS = [
    ('The page',
     ['index.html', 'css/style.css'],
     'Plain HTML and CSS: the bike at night, the story of a theft, a close-up, the parts inside, the film, picking colors, sizes, the version for bikes with no bottle, fitting it, how far along it is, and questions.'),
    ('The pictures',
     ['img/night.webp', 'img/macro.webp', 'img/parts.webp', 'img/fan.webp', 'img/step1.webp', 'img/strap.webp', 'img/bare.webp', 'img/bare-close.webp'],
     'Made in Blender, a free 3D program, from the real design of the case. The phone screens and the size drawing are drawn in index.html itself.'),
    ('Python in the browser',
     ['js/boot.js', 'js/vendor/micropython/micropython.wasm'],
     'Browsers only run JavaScript by themselves, so the page carries MicroPython, a small Python. boot.js starts it and hands it astray.py.'),
    ('The story',
     ['js/astray.py'],
     'As you scroll from 9:40 PM to 7:32 AM, astray.py checks which time you have reached and asks the phone for the screen that goes with it.'),
    ('The demo phone',
     ['js/phone.py', 'img/map.svg'],
     'A made-up app you can tap around in. phone.py keeps one list of what is going on, such as where the bike is and how full the battery is. Each tap changes that list, then the screen is drawn again from it. No real tracking happens. On small screens the phone opens large.'),
    ('Shared helpers',
     ['js/page.py'],
     'Short commands for finding and changing things on the page, used by both astray.py and phone.py.'),
    ('The parts inside',
     ['js/astray.py', 'img/parts.webp'],
     'Each numbered dot and each line in the list has the name of a part. Tapping either one opens the text for that part.'),
    ('Picking colors',
     ['js/astray.py', 'img'],
     'The price and colors are listed at the top of astray.py. Choosing one loads the new picture before swapping it in, so the bike never blinks, and the browser remembers the choice.'),
    ('No bottle? Find Astray.',
     ['index.html', 'js/astray.py', 'img/bare.webp'],
     'A picture of a bike with the no-bottle version on it. The button shows or hides a ring drawn on top of the picture, right where Astray is.'),
    ('Will it fit?',
     ['js/astray.py'],
     'Under a bottle holder Astray needs 22 cm of clear tube, and the no-bottle version about 34.5 cm. The checker compares that with your number, then picks bolts, straps or the no-bottle version from what you choose.'),
    ('The film',
     ['video'],
     'Phones get the square film and wider screens the wide one. It plays only while on screen, and waits for a click if the visitor prefers less motion or saves data.'),
    ('The sign-up box',
     ['index.html', 'js/astray.py'],
     'Hidden for now. It appears once SIGNUP_KEY at the top of astray.py holds a Web3Forms key, which sends each sign-up to the owner by email.'),
]


def main():
    print("How Astray is built")
    print()
    print(textwrap.fill(" ".join(IDEA.split()), 78))
    for number, (title, files, explanation) in enumerate(STEPS, 1):
        missing = [f for f in files if not (HERE / f).exists()]
        if missing:
            sys.exit(f"This explanation is out of date. Missing: {', '.join(missing)}")
        print(f"\n{number}. {title}")
        print(f"   Files: {', '.join(files)}")
        print(textwrap.fill(explanation, 78, initial_indent="   ", subsequent_indent="   "))


if __name__ == "__main__":
    main()
