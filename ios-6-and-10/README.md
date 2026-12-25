# iOS 6 and iOS 10

Both start on the iPod, but they are here for fun, not for use. If you want to play games, take
[iPhone OS 2](../iphone-os-2) or iPhone OS 3.

## iOS 6 with games

The iOS 6 from the main guide has two problems with games. The part that draws the picture only knows what iOS itself
needs, so games stay black or close themselves. And iOS closes every app that isn't ready after 20 seconds. This script
repairs both. It doesn't make the iPod any faster.

### How to do it

1. Get iOS 6 if you haven't yet: `./download 2012 ios6` (or `2015`).
2. Make the repaired one. It takes less than a minute:

   ```sh
   ./ios-6-and-10/repair-ios6
   ```

3. Copy it to the iPod. If there is an iOS 6 on it already, add `--replace`. That also throws away everything you did
   in the old one:

   ```sh
   ./copy-to-ipod "ready/iOS 6.img"
   ```

4. Start iOS 6 on the iPod, wait for its Home Screen, plug the iPod in and
   [install your games](../README.md#6-install-games-and-apps):

   ```sh
   ./install-apps ~/Downloads/MyGames
   ```

### What to expect

This is the same iOS 6 as in the video. On the real iPod, the menus lagged and Settings took 13 seconds to open. Flow Free
played, but was cut off. Flappy Bird still hadn't started after 30 minutes.

The emulator is faster than the real iPod. There, the repair makes this difference:

| | iOS 6 from the main guide | Repaired |
|---|---|---|
| Flappy Bird | Shows its first picture, then closes itself | Plays |
| Flow Free | Closes itself | Plays, with its sides cut off |
| A test app that needs 60 seconds to start | Closed by iOS | Starts |

Where's My Water?, Hill Climb Racing and Tiny Wings also play in the emulator. Plague Inc., Threes!, Smash Hit, Temple
Run and Subway Surfers freeze or never finish loading.

### What the script changes

| What | Why |
|---|---|
| Games may bring their own way of drawing (OpenGL ES 2 shaders) | The library only knew the ones of iOS itself, and drew nothing for all others. It now finds out what a game calls its matrix, picture and colour. That is made for simple 2D games, not for 3D |
| 64 drawing commands for older games (OpenGL ES 1.1) are where iOS 6 looks for them | They were in another place, so games crashed or stopped at their first picture |
| Games that keep their last picture ("retained backing") show up | They ran, but nothing reached the screen |
| iOS no longer closes apps that need long to start | It gives them 20 seconds, and on the iPod many need more. This is Apple's own switch for it, `BKNoWatchdogs` |

All of this happens in the copy that the script makes. It only works with the iOS 6 from release 1.0.2, and it uses the
same kernel as before.

The library comes ready to use. [`graphics/build`](graphics/build) makes it again from its source: the file
`n31_gles2_mbx.c` of [iOSOniPodNano](https://github.com/nfzerox/iOSOniPodNano) with
[our changes](graphics/graphics.patch).

## iOS 10

The project calls iOS 10 experimental and has no finished one to download. You make it yourself from Apple's files, with
one command of the project. **On the real iPod in the video it took seven minutes to start and was unusable after
that.** That one also had ten games in it. In the emulator none of them got as far as playing, so they are left out here.

You need [Homebrew](https://brew.sh), about 10 GB of free space on the Mac, and 4.6 GB on the iPod: 3.6 GB for iOS 10
and 1 GB so that it can save.

1. Get the project, next to the folder of this guide, and let it build iOS 10:

   ```sh
   cd ..
   git clone --branch 1.0.2 https://github.com/nfzerox/iOSOniPodNano.git
   cd iOSOniPodNano
   ./start rootfs 10
   ```

   It installs what it needs through Homebrew (a compiler and some libraries), downloads 2.4 GB from Apple, and builds
   iOS 10. Without the download that took two minutes on a fast Mac.

2. Go back, give the result the name that the iPod looks for, and copy it:

   ```sh
   cd ../iPodNano7kit
   mkdir -p ready
   mv ../iOSOniPodNano/build/ios10.img "ready/iOS 10.img"
   ./copy-to-ipod "ready/iOS 10.img"
   ```

3. In the iOS app on the iPod, set **Boot Settings > CPU Overclock > 684 MHz**, pick iOS 10 and tap **Boot**. Give it
   ten minutes. The screen goes dark after about a minute without a touch, so tap it now and then.

`install-apps` doesn't work with iOS 10.

After that you can delete the folder `iOSOniPodNano`. It takes up several GB.

For this guide, iOS 10 was built again with exactly these steps. In the emulator it opened its Home Screen after a good
five minutes.
