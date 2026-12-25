# iPhone OS 1 with a 2008 jailbreak

The jailbroken iPhone OS 1.1.5 from the video: Cydia, themes, Doom, a terminal and much more, 32 extra apps in all,
nearly all of them from 2007 and 2008. Five more can be installed in Cydia.

There is no finished download for iPhone OS 1, so this makes one. It takes one command.

It is janky, and that's the fun of it. For everyday use, pick iPhone OS 2.

## How to do it

1. Make the image. The script downloads 235 MB, from Apple and from the pages of the projects, and checks every file.
   After the downloads it takes less than a minute:

   ```sh
   ./iphone-os-1/build
   ```

2. Repair the kernel. iPhone OS 1 needs this, see [kernel/](../kernel):

   ```sh
   ./download 2012
   ./kernel/repair-kernel
   ```

   Write `2015` if that's your model. You can skip the first line if you did step 2 of the main guide.

3. Copy both to the iPod, then start it like any other version, in the **iOS** app:

   ```sh
   ./copy-to-ipod "ready/iOS 1.img"
   ```

**Your own console games:** put `.nes` and `.gba` files in a folder and give it to the script:
`./iphone-os-1/build ~/Downloads/MyROMs`. A file with the name `gba_bios.bin` is taken along too.

## What's on it

The results are from the emulator. On the real iPod in the video, it reacted quicker than iPhone OS 3, but the
picture was a bit broken and buttons needed several tries.

| App | What it does |
|---|---|
| Cydia | Opens and lists its packages. "can't find host" is normal, there is no internet. **Install > Games** and **Toys** have five apps that install without it: Aquarium, 15 Puzzle, PigShooter, Butterfly and iSaber. The Home Screen restarts afterwards |
| SummerBoard (called SMBPrefs) | Changes the theme. Tap Theme, pick one of the five, press Home |
| Terminal | Works, with an on-screen keyboard |
| BossPrefs, Finder, Launcher | Open |
| Customize, DockSwap | Open, but there is nothing new to pick, or the dock stays the same |
| Installer | Opens with an empty list |
| NES, gpSPhone | Run your own games. Tap OK on the message, tap the game, then Start New Game |
| Doom | Shows its title and demo. The free first part is included |
| ScummVM | Three free adventure games start: Beneath a Steel Sky, Flight of the Amazon Queen, Lure of the Temptress |
| Tap Tap Revolution (TTR) | Opens, but has no songs |
| Labyrinth | Opens and asks you to tilt it. In the emulator, the Home button didn't leave it. If that happens to you, hold Home + Power |
| LightsOff, Sudoku, FiveDice, iBlackjack, Chess, BrickBreak, TicTacToe, Music Quiz, Frotz (with Zork) | Open |
| Books, TextEdit, ToDoList, Light, iSplit, Zune2, TouchTest, MapTest | Open. The last two have a white icon |

## What the script changes

First it makes a plain iPhone OS 1.1.5 with the builder of
[iOSOniPodNano](https://github.com/nfzerox/iOSOniPodNano). Then [jailbreak.py](jailbreak.py) installs everything and
repairs what didn't work:

| Problem | Repair |
|---|---|
| Every app with a keyboard closed itself, and windows lay under the status bar | A changed version of the library that fits iPhone OS to the iPod's screen: [n31_ui_tweak.patch](libs/n31_ui_tweak.patch) |
| SummerBoard was made for iPhone OS 1.0 | A small extension that shows its themes: [NanoThemes.c](libs/NanoThemes.c) |
| Cydia didn't fit the screen | A small program that starts it differently: [cydia_start.c](libs/cydia_start.c) |
| ScummVM's picture was slanted | [ScummFix.c](libs/ScummFix.c) |
| Games that asked for sound waited forever | Two names in the settings of the sound service |
| gpSPhone and BossPrefs crashed | A few bytes in each |
| Icons lay on top of each other on new pages | One number in the Home Screen |
| Colours, Terminal and crashes of the whole iPod | The repaired kernel |

The small programs come ready to use. [`libs/build`](libs/build) makes them again from their source.

Everything that gets downloaded is listed in [parts.json](parts.json), with its address and checksum. The apps belong
to their authors.
