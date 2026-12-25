# RecompLauncher features

[recomplauncher.json](../recomplauncher.json) claims five of the launcher's six features. The last column says what
`tools/check_profile.py` did with the published AppImage of 0.1.0 on Linux on 25 December 2026: it ran the profile's own commands with a real
disc image, without the launcher and without a real screen. The launcher itself has not been tried, and the score on its card is unknown.

| Feature | Where in the profile | Evidence |
| --- | --- | --- |
| Easy Setup | `inputs`, `start` | The profile fits the launcher's schema and lies at the top of the Windows and macOS ZIPs, the AppImage and the tarball; `tools/check_artifacts.py` compares each with the source. The game starts and ends normally with the profile's command. |
| Settings in the launcher | `settings` | The game started with all seven choices: display mode, internal resolution, controller layout. That a choice looks right on a screen is untested. |
| Save backups | `saves` | The game puts its memory card and `keys.ini` exactly where the profile says. Quick saves are not included, and a restored backup is untested; the card itself keeps records and mission progress after a restart. |
| Setup step | `prepare` | It builds the game from the disc without a window, prints rising progress and ends with code 0. A second start uses the finished build. |
| Checks the player's copy | `inputs.check` | The profile names the serial `SLPS-20185` and the file `CDDATA.LOC`. The setup refuses a wrong file with a `wrong-input game` line, and a changed boot program with a reason. |
| Mods | - | Not claimed. The game has no mod support. |
