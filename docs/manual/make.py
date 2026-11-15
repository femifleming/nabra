#!/usr/bin/env python3
"""Builds the nabra manual: docs/manual/manual.html (A4) -> "nabra Manual.pdf" via headless Chrome.
The guide and the module reference come from docs/HELP.md (the same text as the in-app help book);
the install section from the README; pictures from img/ (NabraSnapshot and docs/images).
No dependencies beyond Chrome: the markdown converter is in this file."""
import html, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VERSION = re.search(r'project\(Nabra VERSION ([\d.]+)', open(os.path.join(ROOT, 'CMakeLists.txt')).read()).group(1)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

# ------------------------------------------------------------------------------------------------
#  a small markdown -> html
# ------------------------------------------------------------------------------------------------
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', lambda m: '<code>' + m.group(1) + '</code>', s)
    s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<figure><img src="\2"><figcaption>\1</figcaption></figure>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![\w*])\*([^*\n]+)\*(?!\w)', r'<i>\1</i>', s)
    s = s.replace('&lt;br&gt;', '<br>')
    return s

def md(src):
    out, lines, i = [], src.split('\n'), 0
    para = []
    def flush():
        if para:
            text = ' '.join(para).strip()
            if text.startswith('<figure>') and text.endswith('</figure>'): out.append(text)
            else: out.append('<p>' + text + '</p>')
            para.clear()
    while i < len(lines):
        l = lines[i]
        if l.startswith('```'):
            flush(); j = i + 1; buf = []
            while j < len(lines) and not lines[j].startswith('```'): buf.append(lines[j]); j += 1
            out.append('<pre>' + html.escape('\n'.join(buf)) + '</pre>'); i = j + 1; continue
        m = re.match(r'^(#{1,4}) (.*)$', l)
        if m:
            flush(); n = len(m.group(1)); t = m.group(2)
            anchor = re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
            out.append(f'<h{n} id="{anchor}">{inline(t)}</h{n}>'); i += 1; continue
        if l.strip() == '---' and not para:
            out.append('<hr>'); i += 1; continue
        if l.startswith('|'):
            flush(); rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
            rows = [r for r in rows if not all(re.match(r'^:?-+:?$', c) for c in r)]
            head, body = rows[0], rows[1:]
            t = '<table><thead><tr>' + ''.join('<th>' + inline(c) + '</th>' for c in head) + '</tr></thead><tbody>'
            for r in body: t += '<tr>' + ''.join('<td>' + inline(c) + '</td>' for c in r) + '</tr>'
            out.append(t + '</tbody></table>'); continue
        if l.startswith('> '):
            flush(); buf = []
            while i < len(lines) and lines[i].startswith('>'):
                buf.append(lines[i][1:].strip()); i += 1
            out.append('<blockquote>' + inline(' '.join(buf)) + '</blockquote>'); continue
        m = re.match(r'^(\s*)([-*]|\d+\.) (.*)$', l)
        if m:
            flush(); ordered = m.group(2)[0].isdigit(); items = []
            while i < len(lines):
                m2 = re.match(r'^(\s*)([-*]|\d+\.) (.*)$', lines[i])
                if m2: items.append(m2.group(3))
                elif lines[i].startswith('  ') and items: items[-1] += ' ' + lines[i].strip()
                else: break
                i += 1
            tag = 'ol' if ordered else 'ul'
            out.append(f'<{tag}>' + ''.join('<li>' + inline(x) + '</li>' for x in items) + f'</{tag}>'); continue
        if l.strip() == '': flush(); i += 1; continue
        para.append(inline(l)); i += 1
    flush()
    return '\n'.join(out)

# ------------------------------------------------------------------------------------------------
#  words
# ------------------------------------------------------------------------------------------------
FRONT = f"""
# nabra

### An analog brain: the knobless tapestry synthesizer, as a VST3 / AU / LV2 instrument and a desktop app

nabra rebuilds the **Nabra**, the hanging "analog brain" tapestry synthesizer by **Peter Blasser** (2000),
described in his Wesleyan thesis *Stores at the Mall* (2015). Fifty-two circuit boards face out of a
splatter-painted canvas. Loops of braided copper act as patch points, joined by alligator-clip cords.
The original has no tuning knobs: every module has a fixed tuning, and you change it only by patching
something into it. There are knobs only for the volume of the sound-making boards, so they can be
mixed on site.

This version adds two things the thesis asked for or allowed: a sewn-on **MIDI-to-CV strip**, so you can
play the tapestry from a keyboard or a DAW, and **cords with parts in them** (wire, resistor, capacitor,
diode), so the type of cord is part of the composition.

It runs on macOS, Windows and Linux as a desktop app and as a VST3, AU (macOS) and LV2 (Linux) instrument.
The desktop app and the plug-in share one view: zoom in and patch, or fit the whole tapestry in the window.

![The whole tapestry, thesis theme, with recipe 4 (Kee sings) patched](img/tapestry.png)

Version {VERSION}. Source and releases: **github.com/femifleming/nabra**.

---

# 1. Installing it

Every release has ready-made downloads on the releases page, **github.com/femifleming/nabra/releases/latest**.

| Platform | Desktop app | Plug-ins |
|---|---|---|
| macOS 11+ (Apple Silicon and Intel) | `Nabra.app` | VST3, AU |
| Windows 10/11 (x64) | `Nabra.exe` (Start menu / desktop shortcut) | VST3 |
| Linux x86_64 | `Nabra` (applications menu entry) | VST3, LV2 |

## Homebrew (macOS and Linux)

```
brew tap femifleming/tap
brew trust --tap femifleming/tap
```

**macOS** installs the app into `/Applications` and the plug-ins into `~/Library/Audio/Plug-Ins`:

```
brew install --cask femifleming/tap/nabra
```

**Linux** (Homebrew on Linux) installs the app, then links the plug-ins and a menu entry into your home folder:

```
brew install --formula femifleming/tap/nabra
nabra-link-plugins        # ~/.vst3, ~/.lv2 and an applications-menu entry
```

To update, run `brew upgrade`. To remove, run `brew uninstall --cask nabra` on macOS, or
`nabra-link-plugins --remove && brew uninstall nabra` on Linux.

## Windows

Download `Nabra-x.y.z-Windows-Setup.exe` and run it. It installs the app with Start-menu and optional desktop
shortcuts, and puts the VST3 in `C:\\Program Files\\Common Files\\VST3`. There is also a portable `.zip`.
You can also install with Scoop:

```
scoop bucket add femifleming https://github.com/femifleming/homebrew-tap
scoop install femifleming/nabra
```

The builds are not code-signed yet, so Windows SmartScreen may warn you. Click **More info → Run anyway**.

## macOS without Homebrew

Unzip `Nabra-x.y.z-macOS.zip`, drag **Nabra.app** to Applications, then copy the plug-ins:

```
cp -R Nabra.vst3 ~/Library/Audio/Plug-Ins/VST3/
cp -R Nabra.component ~/Library/Audio/Plug-Ins/Components/
xattr -dr com.apple.quarantine /Applications/Nabra.app ~/Library/Audio/Plug-Ins/VST3/Nabra.vst3 ~/Library/Audio/Plug-Ins/Components/Nabra.component
```

The builds are ad-hoc signed, not notarized. The `xattr` line stops Gatekeeper from saying the app "is damaged".
The Homebrew cask runs that step for you.

## Linux without Homebrew

```
tar xzf Nabra-x.y.z-Linux-x86_64.tar.gz
cd Nabra-x.y.z-Linux-x86_64
./install.sh              # per user: ~/.local/bin, ~/.vst3, ~/.lv2, menu entry
# sudo ./install.sh --system   # everyone: /usr/local
# ./install.sh --uninstall
```

It needs ALSA, FreeType, fontconfig and X11, which nearly every desktop distro already has. JACK works if it is installed.

## Quick start

1. Open **Nabra** (the app), or load it on an instrument track in your DAW.
2. Play your MIDI keyboard. Recipe **4. Kee sings** loads at startup, so you hear sound right away. In the app,
   pick your audio and MIDI devices under **Options** (top-left).
3. Click **UNPATCH ALL**, then drag from a copper loop marked in CAPITALS (an output) to a lowercase loop (an input).
   Start with **Slope 3 ANGLE → Sine 5 env**.
4. Click **? HELP** for the illustrated guide inside the app. Right-click any board for its own help page.

| Action | How |
|---|---|
| Patch | drag from an output loop to an input loop (either direction) |
| Move a cord | drag it off an input loop; drop it on bare canvas to delete it |
| Delete a cord | double-click it, or right-click → remove |
| Change a cord's part | pick wire / resistor / capacitor / diode in the top bar, or right-click a cord |
| Undo | **⌘Z** (macOS) or **Ctrl+Z** (Windows/Linux), or **UNDO** |
| Recipes | **RECIPES**: 3 from the thesis, 4 using the MIDI strip |
| Zoom | pinch, ⌘/Ctrl + scroll, **−** / **+** buttons or keys; **FIT** (or **0**) shows everything |
| Pan | two-finger swipe / scroll wheel (Shift = sideways), drag bare canvas, arrow keys, or click the minimap |
| Labels on/off | **LABELS** hides the tape labels, like the unlabelled original |
| Theme | **COLOUR** switches between thesis photos and colour board scans |
| Help | **? HELP**, or right-click a board |

## The window

Along the top bar, left to right: the name and subtitle; **CORD IN HAND** (wire, resistor with its value, capacitor,
diode: the cord you will patch with next); **RECIPES**, **UNDO**, **UNPATCH ALL**, **LABELS**, **? HELP**; the
**minimap** (when the view is zoomed in) and **COLOUR**; and the **VOLUME** knob, the master level. The far left of the
tapestry is the raw-canvas **MIDI strip** with Kee, Duo, Wheel and Tick. The painted canvas holds thirteen columns of
four boards each, running like a sentence from control on the left to the final **Out** in the bottom right.

![Zoomed in: boards, copper loops and tape labels](img/screenshot-zoom.jpg)

## Host parameters

Nabra's patch lives in the plug-in state (and is saved with your project), not in parameters, so the only things a
host can automate are the levels. All of them are floats:

| Parameter | Range | Default | What it is |
|---|---|---|---|
| **Master** | 0 … 1.5 | 0.8 | the VOLUME knob in the top bar: the level of the final mix |
| **Trang 1–4 volume** | 0 … 1 | 0.7 | the pot on each Trang board: how much of its OBJET outputs reach the mix |
| **Noise 1–4 volume** | 0 … 1 | 0.7 | the pot on each Noise board |
| **Sine 1–8 volume** | 0 … 1 | 0.7 | the pot on each Sine board (its sine OBJET; the square OBJET is never mixed) |
| **Wave 1–4 volume** | 0 … 1 | 0.7 | the pot on each Wave board (its BP output) |

Turn a pot by dragging it on the board. Everything else (cords, cord parts, the view, the zoom, the theme, the
labels) is saved and restored with the session; recipes are the plug-in's programs, so a host's program menu
loads them too.

---

# 2. The guide
"""

# the guide and the module reference, from the in-app help book
help_md = open(os.path.join(ROOT, 'docs', 'HELP.md'), encoding='utf-8').read()
help_md = help_md.split('\n## Start here', 1)[1]
help_md = '## Start here' + help_md
# pictures where they belong
help_md = help_md.replace('\n## Getting around (zoom & pan)',
    '\n![The help book inside the app (? HELP)](img/help-start.png)\n\n## Getting around (zoom & pan)')
help_md = help_md.replace('\n## Themes and display',
    '\n## Themes and display')
help_md = help_md.replace('\n## Using the desktop app',
    '\n![The colour theme: scans of the real circuit boards](img/screenshot-colour.jpg)\n\n## Using the desktop app')
help_md = help_md.replace('\n## Module reference\n', '\n---\n\n# 3. The modules\n\n'
    "The tapestry holds **52 boards**: 6 Slope, 2 Port, 4 Shot, 2 Dust, 2 Stair, 2 Rand, 2 Trand, 4 Swoop, 4 Pulse, "
    "4 Trang, 4 Noise, 8 Sine, 4 Wave, 3 Pow and 1 Out, in thirteen columns of four, plus the four boards of the "
    "MIDI strip (Kee, Duo, Wheel, Tick) on the raw canvas at the left. "
    "Each module type appears several times (Slope 1–6, Sine 1–8 …). Same-numbered boards share a circuit but differ "
    "in capacitor tuning. **UPPERCASE** loops are outputs and lowercase loops are inputs; a board's loops run in the order "
    "listed, top edge, then left, right and bottom. The same pages, with the thesis diagram and a photograph of the board, "
    "are in the app: right-click any board.\n\n![A module's page in the help book: the diagram from the thesis, the board, and every loop](img/help-slope.png)\n\n")
help_md = help_md.replace('\n## The MIDI strip\n', '\n---\n\n# 4. The MIDI strip\n\n![The MIDI strip in the help book](img/help-kee.png)\n\n')
help_md = help_md.replace('**UPPERCASE** loops are outputs and lowercase loops are inputs.\n', '')
help_md = re.sub(r'\n\*\*UPPERCASE\*\* loops are outputs.*?\n', '\n', help_md)

BACK = """

---

# 5. Credits and licence

- The Nabra instrument, its design, the photographs, the diagrams and the quoted text are by **Peter Blasser**, from
  *Stores at the Mall*, MA thesis in Music, Wesleyan University, May 2015 (advisors Ron Kuivila, David Behrman,
  Jonathan Zorn), and are used with credit for non-commercial purposes. The thesis is *In Copyright – Non-Commercial
  Use Permitted*; read it at **digitalcollections.wesleyan.edu/documents/detail/stores-at-the-mall/213035**.
- The app icon is the letter n in Septambres Neau.
- Built with **JUCE**. The code is licensed under the **GNU AGPL v3**, matching JUCE's open-source licence.
- nabra's code was written with Claude Code (Anthropic) under the direction of its author, femifleming. Everything that
  was asked for while it was designed and built is in `REQUESTS.md` in the repository.

![The Nabra, rolled, from the thesis](img/nabra-rolled.jpg)
"""

CSS = """
@page { size: A4; margin: 18mm 17mm 20mm 17mm; }
body { font-family: Georgia, 'Times New Roman', serif; color: #1a1917; background: #fff; font-size: 10.4pt; line-height: 1.5; margin: 0; }
h1 { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; font-weight: 800; font-size: 24pt; letter-spacing: .01em;
     margin: 1.2em 0 .4em; page-break-before: always; }
h1:first-of-type { page-break-before: avoid; font-size: 40pt; margin-top: .1em; }
h1 + h3 { color: #5a5751; font-weight: normal; font-style: italic; margin-top: 0; font-family: Georgia, serif; font-size: 13pt; }
h2 { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; font-weight: 700; font-size: 11.5pt; letter-spacing: .08em;
     text-transform: uppercase; color: #fff; background: #111; display: block; width: fit-content; padding: 3px 9px 2px; margin: 1.7em 0 .5em; page-break-after: avoid; }
h3 { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; font-size: 12.5pt; margin: 1.4em 0 .3em; page-break-after: avoid; }
h3:before { content: ''; display: inline-block; width: 9px; height: 9px; border: 2px solid #b87333; border-radius: 50%; margin-right: 7px; vertical-align: 0; }
h1 + h3:before { display: none; }
code, pre { font-family: Menlo, Consolas, monospace; font-size: 8.8pt; }
pre { background: #f3f1ec; border-left: 3px solid #111; padding: 9px 12px; white-space: pre-wrap; page-break-inside: avoid; }
p code, td code, li code { background: #f3f1ec; padding: 0 3px; }
table { border-collapse: collapse; width: 100%; margin: .7em 0 1em; font-size: 9.2pt; }
th { text-align: left; background: #e9e6df; font-family: 'Helvetica Neue', Helvetica, sans-serif; font-weight: 600; font-size: 8.4pt; letter-spacing: .05em; text-transform: uppercase; }
th, td { padding: 4px 7px; border-bottom: 1px solid #ddd8ce; vertical-align: top; }
tr { page-break-inside: avoid; }
td:first-child code { background: #f6f2e7; border: 1px solid #c9c2b2; padding: 1px 5px; font-size: 8.2pt; }
figure { margin: 1em 0; page-break-inside: avoid; }
figure img { width: 100%; border: 1px solid #c9c2b2; }
figcaption { font-style: italic; font-size: 9pt; color: #6a665e; margin-top: 4px; }
blockquote { border-left: 3px solid #b87333; margin: 1em 0; padding: 4px 14px; color: #3a3833; font-style: italic; }
blockquote b { font-style: normal; }
hr { border: 0; margin: 0; }
a { color: inherit; text-decoration: none; }
ul, ol { padding-left: 1.4em; }
li { margin: .2em 0; }
"""

body = md(FRONT + help_md + BACK)
page = f"<!doctype html><html><head><meta charset='utf-8'><title>nabra Manual</title><style>{CSS}</style></head><body>{body}</body></html>"
out_html = os.path.join(HERE, 'manual.html')
open(out_html, 'w', encoding='utf-8').write(page)
pdf = os.path.join(HERE, 'nabra Manual.pdf')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={pdf}', 'file://' + out_html], check=True, capture_output=True)
print('wrote', pdf)
