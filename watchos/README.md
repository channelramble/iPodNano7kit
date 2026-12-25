# watchOS 2.1 on the iPod

This puts the system of the first Apple Watch on the iPod nano 7, with its own app to start it. It is only good
for showing it to people: **on the real iPod in the video, watchOS 2.1 was too slow and buggy to use.**

The hard part was done by the project
[watchOS-but-on-iPod-nano](https://github.com/surfine/watchOS-but-on-iPod-nano) by surfine. The script here runs it for
you, and gets the result ready for the iPod.

## What you need

- An iPod with NanoApps on it: steps 1 to 3 of the [main guide](../README.md).
- 3.7 GB of free space on the iPod: 2.7 GB for watchOS and 1 GB so that it can save.
- 8 GB of free space on your Mac's own disk.
- A tool that unpacks Apple's file. Get it through [Homebrew](https://brew.sh):

  ```sh
  brew install blacktop/tap/ipsw
  ```

## How to do it

1. Make watchOS 2.1. This downloads 925 MB from Apple. The rest took less than a minute on a fast Mac:

   ```sh
   ./watchos/get-watchos-2.1
   ```

2. Copy it to the iPod. This also copies the kernel that belongs to it and the watchOS app:

   ```sh
   ./copy-to-ipod "ready/watchOS 2.1.img"
   ```

3. Eject the iPod in Finder and unplug it. Open the **watchOS** app on it, pick watchOS 2.1 and tap **Boot**.

The Apple logo stays on the screen the whole time, without a progress bar. In the video it took about three minutes.
Wait ten before you give up.

## Buttons

| On the iPod | On the watch |
|---|---|
| Home | Press the crown: switches between the clock and the apps |
| Volume Up and Down | Turn the crown |
| Play/Pause | Back |
| Power | Sleep |
| **Home + Power**, held until it restarts | Leaves watchOS, back to the normal iPod |

## What doesn't work

- There is only one clock face, X-Large.
- Sound only comes out of the headphone jack.
- Some apps close themselves, and apps that need an iPhone don't work.

## If something goes wrong

| What you see | What to do |
|---|---|
| "Missing /iOS/watchOS 2.1.bin" in the app | The kernel isn't on the iPod. Do step 2 again. The image that is already there stays as it is |
| A yellow bar at the top with numbers under it, then the iPod restarts | The iPod couldn't read the image, for example because it lies on its disk in too many pieces. Do step 2 again with `--replace` |
| The same with another colour | It couldn't read something else, such as the kernel. Try once more, then do step 2 again with `--replace` |
| It freezes | In the watchOS app, set **Boot Settings > CPU Overclock > Stock**. It normally starts with 684 MHz, twice the normal speed |

`--replace` throws away everything you did in watchOS.

## Other versions

The watchOS app starts every `watchOS ….img` in the `iOS` folder that has a kernel with the same name next to it, for
example `watchOS 2.2.2.img` and `watchOS 2.2.2.bin`. The project has pages for these:

- [watchOS 2.2.2](https://github.com/surfine/watchOS-but-on-iPod-nano/releases/tag/watchos-2.2.2): a test version. The
  project says it is slow on a real iPod, and it isn't in the video.
- watchOS 1.0, two builds from Apple's factory:
  [one with test apps](https://github.com/surfine/watchOS-but-on-iPod-nano/releases/tag/watchos-1.0) and
  [another one](https://github.com/surfine/watchOS-but-on-iPod-nano/releases/tag/sightglass). Apple never released
  them, so you need your own copy of the factory image. The first one is in the video: it starts much faster than 2.1,
  but only has Apple's test apps and no clock face, and without a crown it is hard to leave an app.

## The app

The watchOS app is the iOS app of [NanoApps](https://github.com/nfzerox/NanoApps) with
[these changes](app/watchos.patch). It leaves the iOS app, its kernel and its settings alone. It comes ready to use, and
[`app/build`](app/build) makes it again from its source.

## What was tested

With macOS 27, the script made a watchOS 2.1 with exactly the same files as the one that ran on the real iPod in the
video. In the emulator, it starts up to the clock and the apps. Results from the real iPod on this page are from the
video.
