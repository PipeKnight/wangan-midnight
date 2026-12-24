# Wangan Midnight

A local static recompilation of *Wangan Midnight* (湾岸ミッドナイト, Genki, 2002, PlayStation 2, Japan `SLPS-20185`), built on
[ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1).
**This is an early development project. There is no release and nothing to download yet.** You can only build it yourself, so far on Linux x64.

* Works in test runs without a window: boot, menus, the first seven stages of the story, one full Time Attack lap, the first
  mission, and saving and loading on a memory card.
* Nobody has tested yet: playing it in a window with a controller, the sound by ear, Windows, and macOS. The last battle of the
  first scenario has not been won yet, so its ending is unseen.

[docs/STATUS.md](docs/STATUS.md) says what has been observed, [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md) what is still open.

No game data is included. You need an image of your own disc. The image, translated code, captures and memory cards
stay in `local/`, which Git ignores.

    python3 tools/backend.py local/backend          # pinned runtime plus patches/order.txt
    python3 -I tools/disc.py game.iso               # recognition and completeness check
    tools/port.sh game.iso                          # translate, explore headless, build

Tests that need no game data: `python3 -m unittest discover -s tests`.

The runtime patches come from the sibling PipeKnight ports. See [patches/LICENSE](patches/LICENSE).
