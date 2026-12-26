# Nature

![An old tree and a wooden boat by a river, drawn with letters](preview.gif)

An old tree and a wooden boat by a river. Summer, autumn and winter each last five seconds.

## Run it

1. Install [Python](https://www.python.org/downloads/).
2. On this page press **Code**, then **Download ZIP**, and unzip it.
3. Open a terminal in the unzipped folder and run:

```
pip install -r requirements.txt
python codecratu.py
```

The picture is 180 letters wide and 98 high, so make the terminal full screen and zoom out (Ctrl and minus) until it fits. Press Ctrl+C to stop.

Use a terminal that shows full colour, such as Windows Terminal, iTerm2 or the one in VS Code.

## How it is made

1. The screen is a grid of 180 x 98 cells. Every cell has one letter and one colour.
2. `draw(t)` paints the whole picture for the second `t`, from back to front: sky, hills, river, boat, grass, tree, then falling leaves and snow.
3. Every season has its own dark, middle and light colours in the lists at the top. The code blends from one season to the next.
4. Bright cells get heavy letters like `@` and dark cells get light ones like `.`, which is what `RAMP` is for.
5. `play()` prints the pictures one after another in the terminal.

## Try changing

- The colours in `LEAVES`, `FIELD`, `WOODS` and `RIVER`
- The letters in `RAMP`
- The number in `default_rng(21)`, which moves the leaves and grass around

Watch this reel: [Nature on Instagram](https://www.instagram.com/reel/DhaZRpZSiG-/)

More reels: [@codecratu on Instagram](https://www.instagram.com/codecratu/)

© 2026 codecratu. Free to run and learn from. Please do not repost.
