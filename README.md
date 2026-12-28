# Hash Mandala

Every file has its own mandala. Change one letter and the whole picture changes.

![Six mandalas, each drawn from a different word](gallery.jpg)

The first two above are `hello` and `hello.` with a full stop. Two people can compare a file by looking at its mandala instead of reading 64 characters aloud.

## Use it

It is one Python file with no dependencies. It needs Python 3.8 or newer.

```
python mandala.py photo.jpg
python mandala.py --text "hello" -o hello.svg
cat notes.txt | python mandala.py -
```

It prints the SHA-256 fingerprint and saves an SVG that stays sharp at any size.

## How it works

The SHA-256 digest is read a few bits at a time. Those bits choose the palette, the number of folds, and the width, shape and colours of eight rings. The same file always gives exactly the same picture. The palettes follow the mineral colours of thangka painting.

The picture is for people. To check a download properly, compare the printed fingerprint.

```
python -m unittest
```

Developed by [Anuz Yadav](https://www.instagram.com/anuzz_yadu/). MIT licence.
