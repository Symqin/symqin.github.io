# Portfolio on paper

Live at https://symqin.github.io/porto-kertas/

Plain HTML and CSS with one tiny script, no build step. Open `index.html`, or serve the folder:

    python -m http.server 8123

- `index.html`: all the text and links. To add a project, copy an `<article>` block in the section it belongs to.
- `style.css`: colours are at the top.
- `img/room.webp` is made by `tools/make_room.py` from two rooms of *When Did It Fade*.
- `img/room-tall.webp` (first screen on phones) and `img/torn.png` are made by `tools/make_phone_art.py`.
- `script.js`: underlines the current section in the top bar.
- Font: Patrick Hand (SIL Open Font License, `fonts/patrick_hand_OFL.txt`).
