# Parts made by others

The MIT license in this repository covers its original code. It does not cover what is listed here.

## Included

| File | From | License |
|---|---|---|
| `tools/hfs_fix_owners.py` | [nfzerox/iOSOniPodNano](https://github.com/nfzerox/iOSOniPodNano), release 1.0.2, unchanged except for a note at the top | MIT, text below |
| `iphone-os-1/libs/libn31ui.dylib` and `n31_ui_tweak.patch` | the same project, `n31/tools/n31_ui_tweak.c` with changes for iPhone OS 1 | MIT, text below |
| `ios-6-and-10/graphics/MBXGL` and `graphics.patch` | the same project, `n31/tools/n31_gles2_mbx.c` with changes for games | MIT, text below |
| `watchos/watchOS.nanoapp/` and `watchos/app/watchos.patch` | [nfzerox/NanoApps](https://github.com/nfzerox/NanoApps), commit da072f0, its iOS app with changes for watchOS | MIT, text below |
| LVGL, which draws the screens of the watchOS app | [lvgl/lvgl](https://github.com/lvgl/lvgl) | MIT, text below |
| Montserrat and Font Awesome 5, the letters and symbols that LVGL brings along | [Montserrat](https://github.com/JulietaUla/Montserrat), [Font Awesome](https://fontawesome.com) | SIL Open Font License 1.1, text in [`watchos/app/fonts-license.txt`](watchos/app/fonts-license.txt) |

<details>
<summary>The MIT license of these projects</summary>

```
MIT License

iOSOniPodNano:
Copyright (c) 2026 nfzerox

NanoApps:
Copyright (c) 2026 nfzerox
Copyright (c) 2026 Merquice
Copyright (c) 2026 Raphmatt
Copyright (c) 2026 Nikita Shimkus

LVGL:
Copyright (c) 2025 LVGL Kft

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>

## Downloaded by the scripts, not included

| What | From | License |
|---|---|---|
| NanoApps (`NanoApps-*.ipsw`, `NanoApps-disk.zip`) | [nfzerox/NanoApps](https://github.com/nfzerox/NanoApps) | MIT, with parts of others listed there. The `.ipsw` files contain Apple's iPod software |
| iOS on iPod nano (`xnu_ios.bin`, `iOS_*.zip`) | [nfzerox/iOSOniPodNano](https://github.com/nfzerox/iOSOniPodNano) | MIT for the project's own code. The images contain Apple's iOS |
| iPhone OS 1.1.5, Cydia, and the apps and games in `iphone-os-1/parts.json` | the addresses in that file: Apple, and the pages of the projects | Each has its own. They belong to their authors |
| watchOS 2.1 | Apple's own servers | Apple's |
| What makes it run on the iPod (scripts, `xnu_watchos.bin`, `libn31ui.dylib`) | [surfine/watchOS-but-on-iPod-nano](https://github.com/surfine/watchOS-but-on-iPod-nano) | MIT for the project's own code |
| ideviceinstaller | [libimobiledevice](https://github.com/libimobiledevice/ideviceinstaller) | GPL-2.0-or-later |
| ipsw, which you install yourself for watchOS | [blacktop/ipsw](https://github.com/blacktop/ipsw) | MIT |

Apple's software remains Apple's. None of it is in this repository.
