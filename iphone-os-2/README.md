# Games on iPhone OS 2

iPhone OS 2 is the version that runs best on the iPod. But most well-known games were made for iPhone OS 3, and the
iPhone OS 2 from the main guide can't open any games from the App Store. This script makes one that can, with your own
`.ipa` files in it.

## How to do it

1. Get iPhone OS 2 if you haven't yet: `./download 2012 ios2` (or `2015`).
2. Put your `.ipa` files in one folder and run this. It takes less than a minute, and your files are only read:

   ```sh
   ./iphone-os-2/add-games ~/Downloads/MyGames
   ```

3. Copy the result to the iPod. If there is an iPhone OS 2 on it already, add `--replace`. That also throws away
   everything you did in the old one:

   ```sh
   ./copy-to-ipod "ready/iOS 2.img"
   ```

To change the selection later, run the script again with another folder and copy the result again.

## The ten games from the video

The script knows what each of these needs, but only in **exactly this version**. The files must be decrypted.

| Game | Version | What happens |
|---|---|---|
| Plants vs. Zombies | 1.8.1 | Plays. The name ("iPod") fills itself in |
| Peggle | 1.4 | Plays. The name fills itself in |
| Angry Birds | 2.1.0 | Plays. Loads for about half a minute first |
| Cut the Rope | 1.7.1 | Plays. Level 1-1 was finished with three stars |
| Fruit Ninja | 1.3 | Plays. Tap "I don't want these awesome features" first |
| Labyrinth | 1.9.0 | Plays. The first tap on Play takes about 25 seconds |
| Tetris | 1.2.61 | Plays |
| Doodle Jump | 1.29 | Plays |
| Flight Control | 1.2 | Plays |
| Fieldrunners | 1.5.3 | Plays |

These results are from the emulator. On the real iPod in the video, games felt better than on iPhone OS 3, but 64 MB of
memory stays the limit: expect some of them to close themselves.

**Other games** are added too. The script tells you if iPhone OS 2 lacks something they ask for. Games that need
iPhone OS 2 or older have the best chance.

## Good to know

- After a short time without a touch the screen dims, and the next tap only wakes it. Tap again.
- Videos in the games are skipped. iPhone OS 2 can't play them on the iPod.
- If a game is cut off, change its mode in **Settings > Zoom**.

## What the script changes

| What | Why |
|---|---|
| The list of apps no longer asks for a sandbox | The iPod's kernel has none, and iPhone OS then refused to start every App Store game |
| The Home Screen accepts apps without checking their signature | Nothing on the iPod can check one |
| Where the graphics driver looks up the size of the picture | It thought the picture was 0 high, so nothing was cleared and parts got lost |
| 82 places in three system files ([thread-pointer.json](thread-pointer.json)) | iPhone OS 2 keeps something important in a processor register (r9) that newer games use for themselves, and crashed |
| A small library is added ([libios3/ios3.m](libios3/ios3.m)) | It stands in for what only iPhone OS 3 has, and works around problems of single games |
| Music becomes IMA4 | iPhone OS 2 plays MP3 and AAC with extra hardware that it can't use on the iPod |
| Peggle's pictures get fewer colours | All of them together were too much for 64 MB |

All of this happens in the copy that the script makes. It only works with the iPhone OS 2 from release 1.0.2.

The library comes ready to use. [`libios3/build`](libios3/build) makes it again from its source.
