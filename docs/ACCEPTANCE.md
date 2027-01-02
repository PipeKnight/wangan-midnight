# Acceptance

| Check | State on 26 December 2026 |
| --- | --- |
| Disc recognised by contents, unrelated and truncated images rejected | Real disc passes. Rejections tested on synthetic images |
| Boot to title and menu | Passed, software renderer |
| Story encounter from dialogue to result | Passed for stages 1 to 7, each lost and won, and for both battles of the final stage, through the staff roll to the unlocked car |
| Battle gauge | Passed: both drains, lead change, and a win by emptying the rival's gauge |
| Night visibility | Readable in captures. Reference comparison open |
| Graphics card renderer | C1, Route 11 and Bayshore battles, the lap and the main menu match the software renderer to 0.06% of pixels |
| Sound | Captured, no gaps or clicks by measurement. Listening open |
| Window, pacing | Two slow cores hold 60 pictures/s up to 4x in a busy battle, with a fast graphics card ([figures](STATUS.md#speed)). Pacing on a real screen and slow graphics cards open |
| Save, reload, card format | Format, save, cold boot, load and overwrite passed. A finished scenario is kept with its record and the car it unlocks. An unfinished one is not |
| Time Attack | One full C1 lap, 5'06"890, kept in the records after a restart |
| Mission mode | First four missions won, each kept by the card after a restart. The fifth runs up to its battle |
| Classic pad, racing triggers, wheels, force feedback | Virtual controllers pass the runtime's test, also one without a known layout (1.0.0). Real ones open (`LGDEV.IRX` suggests a Logitech wheel driver) |
| Packages for Windows, Linux and macOS | 1.1.0 was set up over 1.0.2 on Linux with card, keys and quick save unchanged (2 January 2027). v1.0.2 was published on 29 December 2026. Its Linux AppImage set the game up from the DVD copy and from the turned-back CD image, and over 1.0.1 with its card, quick saves and keys. The Windows EXE began the setup under Wine with both images. [Details](STATUS.md). A player runs 1.0.1 from the original CD (SteamOS). Open: a real Windows PC and a Mac with a disc |
| RecompLauncher | Card on 26 December 2026: 3 of 4 features for 0.1.3. The cards of 1.0.1, 1.0.2 and 1.1.0 have not been looked at yet. [The fourth](LAUNCHER.md), Straight to Game, is claimed from 1.0.0. The features were tried with the Linux AppImage, without the launcher |

## Route (absolute frames, unformatted card)

| Run | Continues | Input | Saves |
| --- | --- | --- | --- |
| `card-prompt` | boot | none | 700 |
| `name-entry` | `card-prompt` | 730 left, 760 cross, 1000/1300/1600/1900 start, 2200/2500/2800/3100/3400 cross | 3700 |
| `drive-start` | `name-entry` | 3750 cross, 3850 start, 3950/4250/4550/4850/5150/5450 cross | 5600 |
| `battle-start` | `drive-start` | none | 7750 |
| `battle-lose` | `battle-start` | none, to 13000 | |
| `battle-gas` | `battle-start` | cross held 7760 to 11000, left for 12 frames at 7900/8000/8100/8250/8400 | |
| `pre-battle` | `drive-start` | none | 7500 |
| `battle-win` | `pre-battle` | `tests/inputs/stage1-win.txt` | 9150 |
| `win-after` | `battle-win` | the rest of the same file | 13800 |
| `lose-second` | `win-after` | none | 19700 |
| `pre-second` | `win-after` | none | 14960 |
| `second-win` | `pre-second` | `tests/inputs/stage2-win.txt`, `--timeout` above 1300 on a busy computer | |
| `card-save` | `lose-second` | 19740 down, 19790 cross, 19920 left, 19960 cross | |
| `card-round` | cold boot, `--card card-save` | 1000/1300/1600/1900 start, 2200 cross, 2350 down, 2400 cross, 2530 left, 2570 cross | |
| `pre-third` | `second-mid` (state of the stage 2 replay at 16600) | `tests/inputs/stage2-win.txt` | 21700 |
| `third-win` | `pre-third` | `tests/inputs/stage3-win.txt` | 26850 |
| `rival3-log` | `pre-third` | none | 26400 |
| `card-two` | `rival3-log` | 26440 down, 26490 cross, 26620 left, 26660 cross | |
| `mission-drive` | cold boot, `--card card-save` | 1000/1300 start, 1500 right, 1640/1900/2200/2500/2800 cross, cross every 120 from 3400 to 5920, 6130 cross held, stick 60 at 6900 and 200 at 7200 for 25 frames | 6100 |
| `mission-win` | `mission-drive` | `tests/inputs/mission1-win.txt` | 11400 |
| `mission-save` | `mission-win` | 11440/11480/11520 down, 11600 cross, cross every 90 from 11900 to 12620, 12960 triangle, 13080 down, 13130 cross, 13260 left, 13300 cross | |
| `mission-kept` | cold boot, `--card mission-save` | 1000/1300 start, 1500 right, 1640/1900 cross | |
| `pre-fourth` | `third-win` | none | 27520 |
| `fourth-mid` | `pre-fourth` | `tests/inputs/stage4-win.txt`, `--frames 31560` | 31500 |
| `fourth-win` | `pre-fourth` | `tests/inputs/stage4-win.txt` | 35550 |
| `stage4-full` | `pre-fourth` | `tests/inputs/stage4-full-win.txt` | 41850 |
| `stage5-full` | `stage4-full` | `tests/inputs/stage5-win.txt` | 49950 |
| `stage6-full` | `stage4-full` | `tests/inputs/stage6-win.txt` | 55650 |
| `stage8-start` | `stage6-full` | `tests/inputs/stage7-win.txt` | 61900 |
| `stage8-second` | `stage8-start` | `tests/inputs/stage8-win.txt` | 69900 |
| `final-win` | `stage8-second` | `tests/inputs/stage8-final-win.txt`, to 82000 | 79600 |
| `ending2` | `final-win` | none | 88400 |
| `after1` | `ending2` | 88600/88760/88920/89080 cross | 91100 |
| `done-save` | `after1` | 91140 down, 91190 cross, 91320 left, 91360 cross | |
| `done-car` | cold boot, `--card done-save` | 1000/1300 start, 1500/1750 cross, 1950 up, 2050/2350 cross | |
| `done-records` | cold boot, `--card done-save` | 1000/1300 start, 1500 cross, 1700/1760 down, 1820 cross | |
| `m2-pre` | `mission2`, saved at 2330 | 2350 cross, cross every 160 from 2700 to 7100 | 7240 |
| `mission2-skip` | `m2-pre` | `tests/inputs/mission2-win.txt` | 14300 |
| `m2-save` | `mission2-skip` | 14340/14380/14420 down, 14500 cross, cross every 90 from 14800 to 15070, 15400 triangle, 15520 down, 15570 cross, 15700 left, 15740 cross | |
| `m2-replay` | `mission2-skip` | 14340 cross | |
| `mission3` | cold boot, `--card m2-save` | 1000/1300 start, 1500 right, 1640/1900 cross, 2150/2230 right, 2380 cross, cross every 160 from 2700 to 8800 | 2360 |
| `m3-pre` | `mission3`, saved at 2360 | 2380 cross, cross every 160 from 2700 to 8300 | 8330 |
| `mission3-skip` | `m3-pre` | `tests/inputs/mission3-win.txt` | 15000 |
| `m3-save` | `mission3-skip` | 15040/15080/15120 down, 15200 cross, cross every 90 from 15500 to 15770, 16100/16400 triangle, 16520 down, 16570 cross, 16700 left, 16740 cross | |
| `mission4` | cold boot, `--card m3-save` | 1000/1300 start, 1500 right, 1640/1900 cross, 2150/2230/2310 right, 2460 cross, cross every 160 from 2780 to 9400 | 2440 |
| `m4-pre` | `mission4`, saved at 2440 | 2460 cross, cross every 160 from 2780 to 8220 | 8450 |
| `mission4-skip` | `m4-pre` | `tests/inputs/mission4-win.txt` | 14600 |
| `m4-save` | `mission4-skip` | 14640/14680/14720 down, 14800 cross, cross every 90 from 15100 to 15370, 15700/16000 triangle, 16120 down, 16170 cross, 16300 left, 16340 cross | |
| `mission5` | cold boot, `--card m4-save` | 1000/1300 start, 1500 right, 1640/1900 cross, 2150/2230/2310/2390 right, 2540 cross, cross every 160 from 2860 to 9600 | 2520 |
| `mission2` | cold boot, `--card mission-save` | 1000/1300 start, 1500 right, 1640/1900 cross, 2200 right, 2350 cross, cross every 160 from 2700 to 7500 | 2330 |
| `time-start` | cold boot, `--card card-save` | 1000/1300 start, 1500/1600 right, 1700 cross, cross every 200 from 1950 to 3750 | 3850 |
| `lap-win` | `time-start` | `tests/inputs/c1-lap.txt`, then 23100/23400 cross | 22800 |
| `lap-save` | `lap-win` | 23000 triangle, 23160/23200/23240 down, 23300 cross, 23640 down, 23700 cross, 23830 left, 23870 cross | |
| `lap-kept` | cold boot, `--card lap-save` | 1000/1300 start, 1500/1600 right, 1700 cross, 1900/1950 down, 2000 cross | |

Every press lasts 6 frames unless noted.
