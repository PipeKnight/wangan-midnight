# Wangan Midnight Recomp 0.1.4

In preparation, not released. Changes for players since [0.1.3](RELEASE-0.1.3.md):

- On Windows, no empty console window stays beside the game when RecompLauncher starts it. It can still flash for a moment.
- Many more controllers get their right button layout at once, from the list that the community keeps for over two thousand models and systems, for example 8BitDo pads in
  D-input mode, also with two of the same model. A pad that is not on the list joins at its first button with the usual layout; before, it was ignored. Wrong buttons can be swapped under F1, Change keys.
- A controller that comes back, after an empty battery or a loose cable, is player 1's again. A message says that it is gone or back. The game does not pause by itself then;
  the keyboard works meanwhile, and Escape (Start) pauses.
- On a Windows computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013, the game could crash before it began. It now draws
  with the processor and says over the picture what is missing. Without a suitable graphics card it is too slow to play.
- Saving to the memory card no longer costs a small hitch, which weak computers could show about a second after a save.
