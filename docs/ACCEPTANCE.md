# Acceptance

| Check | State on 23 December 2026 |
| --- | --- |
| Disc recognised by contents, unrelated and truncated images rejected | Real disc passes. Rejections tested on synthetic images |
| Boot to title and menu | Passed, software renderer |
| Story encounter from dialogue to result | Passed for a loss. Win open |
| Battle gauge | Player's gauge passed. Lead change and rival's gauge open |
| Night visibility | Readable in captures. Reference comparison open |
| Graphics card renderer, window, sound, pacing | Open |
| Save, reload, card format | Open |
| Classic pad, racing triggers, wheels, force feedback | Open (`LGDEV.IRX` suggests a Logitech wheel driver) |
| Packages for Windows, Linux and macOS, RecompLauncher score | Open |

## Route (absolute frames, unformatted card)

| Run | Continues | Input | Saves |
| --- | --- | --- | --- |
| `card-prompt` | boot | none | 700 |
| `name-entry` | `card-prompt` | 730 left, 760 cross, 1000/1300/1600/1900 start, 2200/2500/2800/3100/3400 cross | 3700 |
| `drive-start` | `name-entry` | 3750 cross, 3850 start, 3950/4250/4550/4850/5150/5450 cross | 5600 |
| `battle-start` | `drive-start` | none | 7750 |
| `battle-lose` | `battle-start` | none, to 13000 | |
| `battle-gas` | `battle-start` | cross held 7760 to 11000, left for 12 frames at 7900/8000/8100/8250/8400 | |

Every press lasts 6 frames unless noted.
