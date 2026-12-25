# iPodNano7kit

Run real iPhone OS, iOS and even watchOS on an **iPod nano 7**. This is the guide to the video: every step, the
scripts that do the boring parts, and the changes that make more games run.

The iPod keeps its normal system. iOS is an app on it that you open when you want it.

<p align="center">
  <img src="pictures/home-screens.png" width="576" alt="Home Screens of iPhone OS 1, 2 and 3 on the iPod's tall screen, with games like Doom and Cut the Rope">
  <br>
  <sub>iPhone OS 1 with its jailbreak, iPhone OS 2 with games, and iPhone OS 3. Pictures from the emulator.</sub>
</p>

**In a hurry?** Follow steps 1 to 5 with iPhone OS 2 and iPhone OS 3. Those are the two that are worth using.

## What you need

- An **iPod nano 7th generation**: 2.5-inch screen, round Home button, model A1446 on the back. Other nanos don't work.
- A **Mac** and a **Lightning to USB-A cable**. On a Mac with only USB-C, add a USB-C to USB-A adapter.
- **5.3 GB of free space on the iPod** for iPhone OS 2 or 3: 4.3 GB for the system and 1 GB so that it can save. For
  both you need 9.6 GB.
- About an hour. Most of it is waiting: in the video, copying took about 20 minutes a time.

Back up your music and photos first. If you ever want everything gone, select the iPod in Finder and click
**Restore iPod**.

> **Risk:** this changes the software on your iPod, and you do it at your own risk. Early releases left some 2012 iPods
> stuck on the Apple logo. The project says that is fixed in the version used here, and it has a
> [rescue tool](#stuck-on-the-apple-logo).

## 1. Find out which iPod you have

There are two models, 2012 and 2015, and each needs its own file. Both say A1446 on the back, so look for one of these:

| | 2012 model | 2015 model |
|---|---|---|
| Software version, before you change anything (plug it in and click it in Finder) | 1.0.x | 1.1.x |
| Order number on the box | starts with MD | starts with MK |
| Colours that only this model has | purple, yellow, green, slate | gold |

In the video it was the small print on the back: the line **CMIIT ID** started with 2012. Gray doesn't tell you
anything, both models came in space gray.

## 2. Download

Open **Terminal** and paste this. Write `2015` instead of `2012` if that's your model.

```sh
git clone https://github.com/channelramble/iPodNano7kit.git
cd iPodNano7kit
./download 2012 ios2 ios3
```

If your Mac asks to install the command line developer tools, say yes, wait, and paste it again. You can also ask for
`ios4`, `ios4.3.5`, `ios5` and `ios6`. Every file is checked after the download.

<details>
<summary>Without Terminal: the links</summary>

| What | File |
|---|---|
| NanoApps for the 2012 model | [NanoApps-2012-Model.ipsw](https://github.com/nfzerox/NanoApps/releases/download/build-da072f0159c5c1af324c8a679cc618624fa9007a/NanoApps-2012-Model.ipsw) |
| NanoApps for the 2015 model | [NanoApps-2015-Model.ipsw](https://github.com/nfzerox/NanoApps/releases/download/build-da072f0159c5c1af324c8a679cc618624fa9007a/NanoApps-2015-Model.ipsw) |
| The apps for the iPod's disk | [NanoApps-disk.zip](https://github.com/nfzerox/NanoApps/releases/download/build-da072f0159c5c1af324c8a679cc618624fa9007a/NanoApps-disk.zip) |
| The iOS kernel (all versions need it) | [xnu_ios.bin](https://github.com/nfzerox/iOSOniPodNano/releases/download/1.0.2/xnu_ios.bin) |
| iPhone OS 2.2.1 | [iOS_2.zip](https://github.com/nfzerox/iOSOniPodNano/releases/download/1.0.2/iOS_2.zip) |
| iPhone OS 3.1.3 | [iOS_3.zip](https://github.com/nfzerox/iOSOniPodNano/releases/download/1.0.2/iOS_3.zip) |
| iOS 4.2.1 | [iOS_4.zip](https://github.com/nfzerox/iOSOniPodNano/releases/download/1.0.2/iOS_4.zip) |
| iOS 4.3.5 | [iOS_4_3_5.zip](https://github.com/nfzerox/iOSOniPodNano/releases/download/1.0.2/iOS_4_3_5.zip) |
| iOS 5.1.1 | [iOS_5.zip](https://github.com/nfzerox/iOSOniPodNano/releases/download/1.0.2/iOS_5.zip) |
| iOS 6.1.6 | [iOS_6.zip](https://github.com/nfzerox/iOSOniPodNano/releases/download/1.0.2/iOS_6.zip) |

</details>

These are exactly the versions from the video. Newer ones may be out:
[NanoApps](https://github.com/nfzerox/NanoApps/releases), [iOS](https://github.com/nfzerox/iOSOniPodNano/releases).
Don't mix them. If you take one newer file, take the newest NanoApps, kernel and iOS image together.

## 3. Install NanoApps

This adds apps to the iPod, one of them starts iOS.

1. Plug the iPod in, open **Finder** and click the iPod in the sidebar.
2. Hold **Option** and click **Check for Update**.
3. Pick `NanoApps-2012-Model.ipsw` (or 2015) from the `downloads` folder.
4. Enter your Mac password if it asks. Wait until the iPod has restarted.

## 4. Copy iOS to the iPod

The iPod shows up in Finder twice: as a device, and as a **disk**. The files go on the disk. In Terminal:

```sh
./copy-to-ipod ios2 ios3
```

It copies NanoApps' folders, the kernel and the iOS versions you name, and tells you how much space is left. An iOS
version that is already there is never overwritten unless you add `--replace`: everything you did in it is saved in
that file.

<details>
<summary>By hand in Finder</summary>

1. Unzip `NanoApps-disk.zip` and copy its four folders (`Apps`, `Data`, `iOS`, `Library`) to the top level of the
   iPod's disk.
2. Copy `xnu_ios.bin` into the `iOS` folder on the iPod.
3. Unzip `iOS_2.zip` and copy `iOS 2.img` into the same folder. The same goes for the other versions.

</details>

Eject the iPod in Finder and unplug it. The new apps are on its Home Screen now. If they aren't, open Settings, go back
to the Home Screen, or restart the iPod.

## 5. Start iOS

Open the **iOS** app on the iPod, pick a version and tap **Boot**.

| You want to | Do this |
|---|---|
| Go back to the normal iPod | Hold **Home + Power** until it restarts. If iOS starts again by itself, hold **Volume Up** as soon as the Apple logo appears |
| Make it faster | In the iOS app: **Boot Settings > CPU Overclock > 684 MHz**. That is twice the normal speed. The iPod gets warm. If it freezes, go back to Stock |
| Fix an app that is cut off | In iOS: **Settings > Zoom**, and try another mode for that app |
| Control your music in iPhone OS 2 | Press Home twice |

There is no Wi-Fi, the iPod doesn't have the hardware for it. Sound comes out of the headphone jack.

## 6. Install games and apps

This works in **iPhone OS 3** and **iOS 6**. Start one of them on the iPod, wait for its Home Screen, plug the iPod in
and give the script your folder with `.ipa` files:

```sh
./install-apps ~/Downloads/MyGames
```

- The apps are yours to bring, none are included. They must be decrypted, 32-bit, and made for that iOS version or an
  older one. The script checks this and tells you why it skips one.
- iOS can save about 1 GB before it needs a restart. The script stops before that and tells you to run it again.
- It uses [ideviceinstaller](https://github.com/libimobiledevice/ideviceinstaller) and gets it through
  [Homebrew](https://brew.sh) the first time.
- **iPhone OS 2** needs another way, and it's worth it: [ten games on iPhone OS 2](iphone-os-2).
- **iOS 6** needs [a repair](ios-6-and-10) first. Without it, games like Flappy Bird close themselves.
- Looking for free ones? [Doom and a Game Boy player](https://github.com/HectorZarate/ipod-nano-ios-apps) made for this
  iPod, to build yourself.

## Which version should you pick?

What happened on the real iPod in the video, mostly at 684 MHz:

| Version | How it runs |
|---|---|
| **iPhone OS 2.2.1** | **The best one to use.** Much more fluid than the others. The auto-rotation can get annoying |
| **iPhone OS 3.1.3** | Slower and warmer, but runs a few more apps |
| iPhone OS 1.1.5 | Quicker than iPhone OS 3, but janky. Fun with a [2008 jailbreak](iphone-os-1) |
| iOS 6.1.6 | The menus lag. Settings took 13 seconds to open, and most games don't run, even with [the repair](ios-6-and-10) |
| iOS 10.3.4 | Seven minutes to start, unusable after that. You have to [build it yourself](ios-6-and-10#ios-10) |
| watchOS 2.1 | Starts, but is too slow and buggy to use. [This is how you get it](watchos) |
| watchOS 1.0, an internal build | Starts much faster. It only has Apple's test apps, no watch face |

Games, also on the real iPod:

| Game | iPhone OS 3 |
|---|---|
| Plants vs. Zombies | Works well. Don't tap "If this is not you, tap here", that froze it |
| Angry Birds | Loads for about a minute, then plays with dropped frames |
| Tetris | Plays, but lags and misses taps |
| Cut the Rope | Opens, but no level starts |
| Fruit Ninja | Crashes |
| Peggle | Loads for three minutes, then crashes the iPod |

On iOS 6, Flow Free played but was cut off, and Flappy Bird still hadn't started after 30 minutes.

## If something goes wrong

### Stuck on the Apple logo

Big iOS versions take minutes to start, so wait ten minutes first. Then hold Home + Power. If the iPod doesn't come
back at all, use the project's rescue tool. Your music and files stay on it:

```sh
git clone https://github.com/nfzerox/iOSOniPodNano.git
cd iOSOniPodNano
./start unbrick
```

### Everything I did in iOS is gone after a restart

iOS saves into the free space of the iPod, 1 GB at most. When there is no room, nothing is kept. Free up space, and
check that **Boot Settings > Persistent Storage** is on in the iOS app.

### The iPod isn't in Finder as a disk

It only shows up while the normal iPod system runs, not while iOS runs. Hold Home + Power, and hold Volume Up when the
Apple logo appears. If it still isn't there, click the iPod in Finder and turn on **Enable disk use**.

### I have Windows

The NanoApps project says steps 1 to 5 also work on Windows, by hand: use iTunes or the Apple Devices app, and hold
**Shift** instead of Option. That wasn't tried for the video. The scripts here need a Mac.

## More

- [iphone-os-2/](iphone-os-2): put games like Angry Birds and Plants vs. Zombies on iPhone OS 2.
- [iphone-os-1/](iphone-os-1): make a jailbroken iPhone OS 1 with Cydia, themes and Doom.
- [watchos/](watchos): put watchOS 2.1 on the iPod, with its own app to start it.
- [ios-6-and-10/](ios-6-and-10): repair iOS 6 so that games can run, and build iOS 10.
- [kernel/](kernel): a small repair for the iOS kernel. iPhone OS 1 needs it.

## What isn't in here

Apple's software, games and ROMs are not in this repository. The scripts download iOS from the project that made it
run on the iPod, and you bring your own apps. The internal watchOS 1.0 build was never released by Apple, so there is
no download for it here either.

## Credits

None of this would exist without the people who did the hard part:

- [iOSOniPodNano](https://github.com/nfzerox/iOSOniPodNano) by nfzerox: iOS on the iPod nano. It builds on
  [xnu-hd2](https://github.com/Garysss123/xnu-hd2) and [NanoOS](https://github.com/j-w-i/NanoOS).
- [NanoApps](https://github.com/nfzerox/NanoApps) by nfzerox: the homebrew system that starts it.
- [watchOS-but-on-iPod-nano](https://github.com/surfine/watchOS-but-on-iPod-nano) by surfine: watchOS on the iPod nano.
- [NanoEmu](https://github.com/tenspav/NanoEmu) by tenspav: the emulator that most of the changes here were tested in.

The code in this repository is under the [MIT license](LICENSE). Parts made by others keep their own, see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This is a hobby project and has nothing to do with Apple.
