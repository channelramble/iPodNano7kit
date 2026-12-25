# The repaired iOS kernel

All iOS versions on the iPod share one kernel, `iOS/xnu_ios.bin`. The one in release 1.0.2 has three bugs that show up
with iPhone OS 1 and old apps. This script fixes them, 74 bytes in total:

```sh
./kernel/repair-kernel
```

It reads `downloads/xnu_ios.bin` and writes `downloads/xnu_ios.repaired.bin`. From then on `./copy-to-ipod` puts the
repaired kernel on the iPod. To go back to the original, delete `xnu_ios.repaired.bin` and run `./copy-to-ipod` again.

| Bug | What you saw |
|---|---|
| A signal interrupts a system call that has to run again, and the kernel stops everything | The whole iPod crashed |
| A program comes back from a signal, and the call before it counts as failed | Terminal, BossPrefs and other apps that start programs didn't work |
| Two 16-bit picture formats are swapped | Wrong colours in games on iPhone OS 1 |

**Do you need it?** For [iPhone OS 1](../iphone-os-1), yes. iPhone OS 2 and 3 work with either kernel. iOS 6 and
iOS 10 were only used with the original one.

It only works with the kernel of release 1.0.2 and changes nothing if it finds another one.
