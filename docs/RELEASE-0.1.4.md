# Wangan Midnight Recomp 0.1.4

In preparation, not released. Changes for players since [0.1.3](RELEASE-0.1.3.md):

- On Windows, no empty console window stays beside the game when RecompLauncher starts it. It can still flash for a moment.
- Controllers the game does not know by their model are no longer ignored, for example 8BitDo pads in D-input mode. Press a button on the pad and it joins with the usual
  layout; a message says which player it is. Wrong buttons can be swapped under F1, Change keys.
- A controller that comes back, after an empty battery or a loose cable, is player 1's again. A message says that it is gone or back. The game does not pause by itself then;
  the keyboard works meanwhile, and Escape (Start) pauses.
- Saving to the memory card no longer costs a small hitch, which weak computers could show about a second after a save.
