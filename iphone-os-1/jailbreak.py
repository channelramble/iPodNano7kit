"""Puts a 2008 jailbreak on an iPhone OS 1.1.5 image: Cydia, a theme engine, and apps from 2007 and 2008."""
import bz2
import gzip
import hashlib
import io
import json
import os
import plistlib
import re
import shutil
import stat
import struct
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROGRAMS = (b"\xce\xfa\xed\xfe", b"\xca\xfe\xba\xbe")
HOME = "private/var/mobile"
MEDIA = f"{HOME}/Media"
SPRINGBOARD = "System/Library/CoreServices/SpringBoard.app"
EXTENSIONS = "Library/MicroInjector/DynamicLibraries"
KIT_APPS = "iPhone2Gkit-setup/ios1-apps/iliberty-payloads"

# These come from the kit with the apps of 2007. The rest of it needs the internet, closes itself (Mines), crashes the
# Home Screen (Tetrominos), or there is a newer version for iPhone OS 1.1, see NEWER.
FROM_THE_KIT = """Aquarium Butterfly DockSwap DockSwapImages EBookSherlock EBookTarzan Fifteen FiveDice Frotz Installer
    Labyrinth Launcher Light LightsOff MusicQuiz NES NateDock PigShooter TTR TextEdit TicTacToe ToDoList Zork Zune2
    gpSPhone iBlackjack iSaber iSplit""".split()
NEWER = """MobileFinder_1_8_0 sudoku-1.0.2 books-1.3.7 BossPrefs-1.33 Chess-r23 Doom-0.1 TouchTest MapTest
    scummvm-iphone-snapshot""".split()
SCUMMVM_GAMES = (("sky", "Beneath a Steel Sky"), ("queen", "Flight of the Amazon Queen"),
                 ("lure", "Lure of the Temptress"))


def is_program(data):
    return data[:4] in PROGRAMS or data[:2] == b"#!"


# ---------------------------------------------------------------------------------------------------------------
# Files in the image
# ---------------------------------------------------------------------------------------------------------------

class Image:
    """The files of the image. Links such as /etc are followed inside the image, never on this Mac."""

    def __init__(self, root):
        self.root = Path(root).resolve()

    def path(self, name, follow_last=False):
        todo, done, links = [part for part in str(name).split("/") if part not in ("", ".")], [], 0
        while todo:
            part = todo.pop(0)
            if part == "..":
                done = done[:-1]
                continue
            here = self.root.joinpath(*done, part)
            if here.is_symlink() and (todo or follow_last):
                links += 1
                assert links < 40, f"{name} is a link that never ends"
                target = os.readlink(here)
                if target.startswith("/"):
                    done = []
                todo = [part for part in target.split("/") if part not in ("", ".")] + todo
            else:
                done.append(part)
        return self.root.joinpath(*done)

    def folder(self, name):
        path = self.path(name, follow_last=True)
        if not path.is_dir():
            if path != self.root:
                self.folder(path.parent.relative_to(self.root))
            path.mkdir()
            path.chmod(0o755)
        return path

    def free_place(self, name):
        parent, _, last = str(name).rpartition("/")
        path = self.folder(parent) / last
        if path.is_symlink():
            path.unlink()
        elif path.exists():
            path.chmod(0o644)
            path.unlink()
        return path

    def write(self, name, data, mode=None):
        if data[:4] == PROGRAMS[0]:
            # Tools from 2008 look up a private setting of the system library and write to its fixed address. On the
            # iPod the library is somewhere else, so they crashed. They don't find it under another name and go on.
            data = data.replace(b"_useMDNSResponder\0", b"_n31_not_there_xx\0")
        path = self.free_place(name)
        path.write_bytes(data)
        path.chmod(mode or (0o755 if is_program(data) else 0o644))

    def read(self, name):
        return self.path(name).read_bytes()

    def link(self, target, name):
        os.symlink(target, self.free_place(name))

    def plist(self, name):
        return plistlib.loads(self.read(name))

    def write_plist(self, name, content, format=plistlib.FMT_BINARY):
        self.write(name, plistlib.dumps(content, fmt=format), 0o644)

    def change(self, name, *changes):
        """Replaces bytes at fixed places in a program, and only if it is the expected one."""
        data = bytearray(self.read(name))
        for at, old, new in changes:
            assert len(old) == len(new) and data[at:at + len(old)] == old, f"{name} is not the expected version"
            data[at:at + len(new)] = new
        self.write(name, bytes(data), 0o755)

    def unzip(self, file, rename=lambda name: name, keep_modes=False):
        """Unpacks an archive. "rename" says where a file goes, or nothing if it is left out."""
        with zipfile.ZipFile(file) as archive:
            for item in archive.infolist():
                name = rename(item.filename)
                if not name or "__MACOSX" in name or name.endswith(".DS_Store") or "/._" in name:
                    continue
                assert not name.startswith("/") and ".." not in name.split("/"), name
                mode = item.external_attr >> 16
                if item.is_dir():
                    self.folder(name.rstrip("/"))
                elif stat.S_ISLNK(mode):
                    self.link(archive.read(item).decode(), name)
                else:
                    self.write(name, archive.read(item), stat.S_IMODE(mode) or None if keep_modes else None)


# ---------------------------------------------------------------------------------------------------------------
# Cydia
# ---------------------------------------------------------------------------------------------------------------

DPKG = "private/var/lib/dpkg"
APT = "private/var/lib/apt/lists"


def register(image, control, package):
    """Adds a package to the list of what is installed."""
    status = image.path(f"{DPKG}/status")
    others = [entry for entry in status.read_text(errors="surrogateescape").strip("\n").split("\n\n")
              if not re.search(rf"^Package: {re.escape(package)}$", entry, re.M)]
    first, rest = control.split("\n", 1)
    entry = f"{first}\nStatus: install ok installed\n{rest}"
    status.write_text("\n\n".join(others + [entry]) + "\n\n", errors="surrogateescape")


def install_package(image, file):
    """Installs a .deb file and registers it, like Cydia would do it."""
    data, at, parts = file.read_bytes(), 8, {}
    assert data[:8] == b"!<arch>\n"
    while at < len(data):
        name, size = data[at:at + 16].decode().strip().rstrip("/"), int(data[at + 48:at + 58])
        parts[name] = data[at + 60:at + 60 + size]
        at += 60 + size + size % 2
    with tarfile.open(fileobj=io.BytesIO(parts["control.tar.gz"])) as archive:
        scripts = {member.name.lstrip("./"): (archive.extractfile(member).read(), member.mode & 0o777)
                   for member in archive if member.isfile()}
    control = scripts.pop("control")[0].decode().strip("\n")
    package = re.search(r"^Package: (.+)$", control, re.M)[1]
    for name, (script, mode) in scripts.items():
        image.write(f"{DPKG}/info/{package}.{name}", script, mode)
    files = []
    content = next(part for name, part in parts.items() if name.startswith("data.tar"))
    with tarfile.open(fileobj=io.BytesIO(content)) as archive:
        for member in archive:
            name = member.name.lstrip("./").rstrip("/")
            files.append("/" + name if name else "/.")
            assert ".." not in name.split("/")
            if member.isdir():
                image.folder(name)
            elif member.issym():
                image.link(member.linkname, name)
            elif member.islnk():
                image.write(name, image.read(member.linkname.lstrip("./")), member.mode & 0o7777)
            elif member.isfile():
                image.write(name, archive.extractfile(member).read(), member.mode & 0o7777)
    image.write(f"{DPKG}/info/{package}.list", ("\n".join(files) + "\n").encode())
    register(image, control, package)


def cydia(image, downloads):
    """Cydia, following the steps of its installer from 2008."""
    archive = downloads / "Packager-1.0.281-1.zip"
    image.unzip(archive, lambda name: "" if name.startswith("usr/libexec/cydia_/")
                or name.endswith("com.saurik.Cydia.Firmware") else name, keep_modes=True)
    packages = plistlib.loads((downloads / "cydia-steps.xml").read_bytes())["packages"]
    steps = next(p for p in packages if p["name"] == "Cydia Installer")["scripts"]["install"]
    with zipfile.ZipFile(archive) as files:
        for step in steps:
            if step[0] == "MovePath":
                image.write(step[2].lstrip("/"), files.read(step[1].lstrip("/")), 0o755)
    for step in steps:
        if step[0] == "Exec" and "/symlink " in step[1]:
            _, target, name = step[1].split(" ")
            image.link(target, name.lstrip("/"))
    image.link("/var/mobile", "User")

    register(image, "Package: firmware\nEssential: yes\nPriority: required\nSection: System\nInstalled-Size: 0\n"
             "Maintainer: Jay Freeman (saurik) <saurik@saurik.com>\nArchitecture: darwin-arm\nVersion: 1.1.5\n"
             "Description: almost impressive Apple frameworks\nName: iPhone Firmware", "firmware")
    image.write(f"{DPKG}/info/firmware.list", b"/.\n")

    # the list of packages from 2008, without what is installed already, because there is no internet to update it
    name_of = lambda entry: re.search(r"^Package: (\S+)$", entry, re.M)[1]  # noqa: E731
    installed = set(re.findall(r"^Package: (\S+)$", image.read(f"{DPKG}/status").decode(errors="replace"), re.M))
    installed |= {"mobileterminal", "top", "system-cmds"}
    entries = bz2.decompress((downloads / "cydia-Packages.bz2").read_bytes()).decode("utf-8", "surrogateescape")
    entries = [entry for entry in entries.strip("\n").split("\n\n")
               if name_of(entry) not in installed and not re.search(r"^Essential: yes", entry, re.M)]
    server = f"{APT}/apt.saurik.com_dists_tangelo"
    image.write(f"{server}_main_binary-darwin-arm_Packages",
                ("\n\n".join(entries) + "\n\n").encode("utf-8", "surrogateescape"))
    image.write(f"{server}_Release", (downloads / "cydia-Release").read_bytes())
    for folder in ("private/var/cache/apt/archives/partial", f"{APT}/partial"):
        image.folder(folder)
    for package in ("mobileterminal", "top", "system-cmds"):
        install_package(image, downloads / f"{package}.deb")


# ---------------------------------------------------------------------------------------------------------------
# Extensions and apps
# ---------------------------------------------------------------------------------------------------------------

def extensions(image, downloads):
    """MicroInjector loads small extensions into the Home Screen and into apps."""
    for name in ("MicroInjector", "FullIconList", "brickbreak"):
        image.unzip(downloads / f"{name}.pxl", lambda n: n[len("instroot/"):] if n.startswith("instroot/")
                    and "inject_launchd" not in n and "launchd_trampoline" not in n else "")
    job = "System/Library/LaunchDaemons/com.apple.SpringBoard.plist"
    settings = image.plist(job)
    settings["EnvironmentVariables"]["DYLD_INSERT_LIBRARIES"] = \
        "/usr/lib/libn31ui.dylib:/Library/MicroInjector/MicroLoader.dylib"
    image.write_plist(job, settings)


def apps(image, downloads, kit):
    for name in FROM_THE_KIT:
        image.unzip(io.BytesIO(kit.read(f"{KIT_APPS}/iOS1-{name}.zip")),
                    lambda n: "" if n.startswith(("bin/", "usr/lib/libarmfp")) else n)
    for folder in ("usr/local/arm-apple-darwin/lib", "usr/local/arm-apple-darwin/arm-apple-darwin/lib"):
        image.link("/usr/lib/libgcc_s.1.dylib", f"{folder}/libgcc_s.1.dylib")

    def into_applications(name):
        found = re.search(r"(^|/)([^/]+\.app)(/.*)$", name)
        return f"Applications/{found[2]}{found[3]}" if found else ""

    for name in NEWER:
        image.unzip(downloads / f"{name}.zip", into_applications)
    with tarfile.open(downloads / "Customize-1.22.tar.gz") as archive:
        for member in archive:
            if member.isfile() and member.name.startswith("Customize.app/") and "/._" not in member.name:
                image.write(f"Applications/{member.name}", archive.extractfile(member).read())


def games(image, downloads, roms):
    image.path(MEDIA).chmod(0o755)
    image.folder(f"{HOME}/Library")
    for file in sorted(roms.iterdir()) if roms else ():
        ending = file.suffix.lower()
        if ending in (".nes", ".gba") and not file.name.startswith("."):
            image.write(f"{MEDIA}/ROMs/{ending[1:].upper()}/{file.name}", file.read_bytes())
        elif file.name.lower() == "gba_bios.bin":
            for place in (f"{MEDIA}/ROMs/GBA", "Applications/gpSPhone.app"):
                image.write(f"{place}/gba_bios.bin", file.read_bytes())

    with tarfile.open(downloads / "doom-shareware.tar.gz") as archive:
        for member in archive:
            if member.name.lower().endswith("doom1.wad"):
                image.write(f"{MEDIA}/Doom/doom1.wad", archive.extractfile(member).read())

    # the three free games stand in ScummVM's list from the start
    settings = ("[scummvm]\nversioninfo=0.12.0svn\nextrapath=/Applications/ScummVM.app/\nlastselectedgame=sky\n")
    for short, name in SCUMMVM_GAMES:
        image.unzip(downloads / f"{name}.zip",
                    lambda n: "" if n.endswith("/") else f"{MEDIA}/ScummVM/{name}/{n.split('/')[-1]}")
        settings += (f"\n[{short}]\ndescription={name}\npath=/var/mobile/Media/ScummVM/{name}/\n"
                     f"gameid={short}\nlanguage=en\nplatform=pc\n")
    image.write(f"{HOME}/Library/ScummVM/Preferences", settings.encode())
    image.folder(f"{HOME}/Library/ScummVM/Savegames")


def themes(image, summerboard):
    """SummerBoard's settings app and its themes. NanoThemes.dylib shows them, SummerBoard itself only fits 1.0."""
    with tempfile.TemporaryDirectory() as folder:
        for item in summerboard.infolist():
            if item.is_dir():
                continue
            name, data = item.filename, summerboard.read(item)
            if "/SummerBoard/Themes/" in name:
                if name.endswith("/Wallpaper.png"):     # as high as the iPod's screen, then cut off at the sides
                    picture = f"{folder}/picture.png"
                    Path(picture).write_bytes(data)
                    for size in (("-s", "format", "png", "-z", "432", "288"), ("-c", "432", "240")):
                        subprocess.run(["sips", *size, picture], check=True, capture_output=True)
                    data = Path(picture).read_bytes()
                image.write(name.replace("private/var/root/Library/", f"{HOME}/Library/"), data)
            elif "Applications/SMBPrefs.app/" in name:
                image.write(name[name.index("Applications/"):], data)
    info = "Applications/SMBPrefs.app/Info.plist"
    image.write_plist(info, {**image.plist(info), "CFBundleName": "SummerBoard", "CFBundleDisplayName": "SummerBoard"},
                      plistlib.FMT_XML)
    image.write_plist(f"{HOME}/Library/Preferences/com.nullriver.iphone.SummerBoard.plist", {
        "themeName": "Leopard", "wallpaperEnabled": True, "useThemeWallpaper": True, "useThemeDock": True,
        "useThemeIcons": True, "wallpaperAlpha": 1.0, "hideDockLabels": False, "hideIconLabels": False})


# ---------------------------------------------------------------------------------------------------------------
# Repairs
# ---------------------------------------------------------------------------------------------------------------

def own_libraries(image):
    libs = HERE / "libs"
    image.write("usr/lib/libn31ui.dylib", (libs / "libn31ui.dylib").read_bytes(), 0o755)
    for name, app in (("NanoThemes", "com.apple.springboard"), ("ScummFix", "org.scummvm.scummvm.svn")):
        image.write(f"{EXTENSIONS}/{name}.dylib", (libs / f"{name}.dylib").read_bytes(), 0o755)
        image.write(f"{EXTENSIONS}/{name}.plist", f'{{ Filter = {{ Bundles = ( "{app}" ); }}; }}'.encode())
    image.write("Applications/Cydia.app/Cydia", (libs / "cydia_start").read_bytes(), 0o6755)
    image.path("Applications/Cydia.app/Cydia_").chmod(0o755)


def repairs(image):
    seconds = lambda value: struct.pack("<d", value)  # noqa: E731
    image.change(f"{SPRINGBOARD}/SpringBoard",
                 # New pages had 4 columns, but the iPod's screen has 3, so some icons lay on top of each other
                 (0x4C698, bytes.fromhex("0440a0e3"), bytes.fromhex("0340a0e3")),
                 # The names of the icons are white instead of gray, there is a wallpaper behind them now
                 (0x8C870, bytes.fromhex("3333333f"), bytes.fromhex("0000803f")),
                 # Apps get 90 seconds to start instead of 20. Customize needs that long the first time
                 (0x1D7D4, seconds(20), seconds(90)), (0x1D7DC, seconds(35), seconds(90)))

    # gpSPhone loads a number with an instruction that also changes the place it reads from. The first iPhone ignored
    # that part. The iPod's processor doesn't, and gpSPhone crashed.
    image.change("Applications/gpSPhone.app/gpSPhone",
                 (0x2E64C, bytes.fromhex("50c01fe4"), bytes.fromhex("50c01fe5")))

    # BossPrefs releases a list of networks that doesn't exist on the iPod, and crashed. These two calls are left out.
    nothing = bytes.fromhex("0000a0e1")
    image.change("Applications/BossPrefs.app/BossPrefs",
                 (0x69B8, bytes.fromhex("3d1500eb"), nothing), (0x69C0, bytes.fromhex("3b1500eb"), nothing))

    # The sound service registers itself under names that are reserved for it, but from a place where the system
    # refuses that. Every game that asked for sound waited forever. Now the names aren't reserved.
    job = "System/Library/LaunchDaemons/com.apple.mediaserverd.plist"
    settings = image.plist(job)
    for name in ("com.apple.audio.AudioQueueServer", "com.apple.audio.AURemoteIOServer"):
        settings["MachServices"].pop(name)
    settings["MachServices"]["com.apple.audio.systemsoundserver2"] = {"ResetAtClose": True}
    image.write_plist(job, settings)

    # Customize keeps the original pictures and sounds. Its package made that folder on an iPhone. Without it,
    # Customize copied 205 files at every start and never got further.
    for line in (HERE / "customize-backup.txt").read_text().splitlines():
        source, copy = line.split("\t")
        if image.path(source).is_file() and not image.path(copy).exists():
            image.write(copy, image.read(source))
    backup = image.path("private/var/root/Library/Customize")
    for folder in [backup, *(entry for entry in backup.rglob("*") if entry.is_dir())]:
        folder.chmod(0o777)
    # Customize and DockSwap change the pictures of the Home Screen
    board = image.path(SPRINGBOARD)
    board.chmod(0o777)
    for file in board.iterdir():
        if file.suffix in (".png", ".caf") and not file.is_symlink():
            file.chmod(0o666)

    # Apps from 2007 ran as "root" and look for their files there. On 1.1.5 they run as "mobile".
    for name in ("DockSwap", "Widgets", "Frotz", "Customize"):
        if image.path(f"private/var/root/Library/{name}").is_dir() and not image.path(f"{HOME}/Library/{name}").exists():
            image.link(f"/var/root/Library/{name}", f"{HOME}/Library/{name}")

    # Nate True's Dock always uses 8.5 of the 64 MB, so it is installed but doesn't start by itself
    dock = image.path("Library/LaunchDaemons/com.natetrue.dock.plist")
    if dock.exists():
        dock.rename(image.folder("usr/local/share/dock") / dock.name)


# ---------------------------------------------------------------------------------------------------------------
# Packages that Cydia can install without the internet, and the Home Screen
# ---------------------------------------------------------------------------------------------------------------

def packed(files):
    """A .tar.gz with these files. A folder has no content."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name, content in files:
            entry = tarfile.TarInfo(name)
            entry.uname, entry.gname, entry.mtime = "root", "wheel", 1219000000
            if content is None:
                entry.type, entry.mode = tarfile.DIRTYPE, 0o755
                archive.addfile(entry)
            else:
                entry.size, entry.mode = len(content), 0o755 if is_program(content) else 0o644
                archive.addfile(entry, io.BytesIO(content))
    return gzip.compress(buffer.getvalue(), mtime=0)


def packages(image, wanted):
    """Turns some apps into packages, so that there is something to install in Cydia."""
    folder, index = "private/var/repo", []
    for package in wanted:
        app = image.path(f"Applications/{package['app']}")
        files, size = [("./", None), ("./Applications/", None), (f"./Applications/{app.name}/", None)], 0
        for file in sorted(app.rglob("*")):
            name = f"./Applications/{app.name}/{file.relative_to(app)}"
            files.append((f"{name}/", None) if file.is_dir() else (name, file.read_bytes()))
            size += 0 if file.is_dir() else file.stat().st_size
        about = (f"Package: {package['package']}\nVersion: {package['version']}\nArchitecture: darwin-arm\n"
                 f"Maintainer: unknown\nInstalled-Size: {size // 1024 + 1}\n")
        more = (f"Section: {package['section']}\nPriority: optional\nDescription: {package['text']}\n"
                f"Name: {package['name']}")
        control = packed([("./", None), ("./control", (about + more + "\n").encode())])
        data = b"!<arch>\n"
        for name, content in ("debian-binary", b"2.0\n"), ("control.tar.gz", control), ("data.tar.gz", packed(files)):
            data += f"{name:<16}{1219000000:<12}{0:<6}{0:<6}{'100644':<8}{len(content):<10}`\n".encode()
            data += content + b"\n" * (len(content) % 2)
        file = f"{package['package']}_{package['version']}_darwin-arm.deb"
        image.write(f"{folder}/{file}", data)
        index.append(f"{about}Filename: ./{file}\nSize: {len(data)}\nMD5sum: {hashlib.md5(data).hexdigest()}\n{more}")
        shutil.rmtree(app)
    text = ("\n\n".join(index) + "\n\n").encode()
    image.write(f"{folder}/Packages", text)
    image.write(f"{APT}/_private_var_repo_._Packages", text)
    image.write("private/etc/apt/sources.list.d/nano.list", b"deb file:/private/var/repo ./\n")


def all_apps(image):
    """The identifiers of all apps. Some have property lists that are a bit broken."""
    found = []
    for app in sorted(image.path("Applications").glob("*.app")):
        data = (app / "Info.plist").read_bytes() if (app / "Info.plist").exists() else b""
        try:
            info = plistlib.loads(data)
        except Exception:
            info = dict(re.findall(r"<key>\s*([^<]+?)\s*</key>\s*<string>\s*([^<]*?)\s*</string>",
                                   data.decode("utf-8", "replace")))
        program = app / info.get("CFBundleExecutable", app.stem)
        if app.name != "Cydia.app" and program.exists() and is_program(program.read_bytes()[:4]):
            program.chmod(0o755)
        found.append(info.get("CFBundleIdentifier", "?"))
    return found


def home_screen(image, settings):
    apps_there = all_apps(image)
    image.write_plist(f"{HOME}/Library/Preferences/com.n31.appscaling.plist", settings["zoom"])
    pages = [list(page) for page in settings["pages"]]
    rest = [app for app in apps_there if not app.startswith("com.apple.") and not any(app in page for page in pages)]
    pages += [rest[at:at + 9] for at in range(0, len(rest), 9)]
    icons = [{"iconMatrix": [[{"displayIdentifier": app} for app in page[row:row + 3]]
                             for row in range(0, len(page), 3)]} for page in pages]
    for model in ("N45AP", "N72AP", "N31AP"):
        layout = image.plist(f"{SPRINGBOARD}/{model}.plist")
        layout["iconState"]["iconLists"] = icons
        image.write_plist(f"{SPRINGBOARD}/{model}.plist", layout)
    return len(apps_there)


def install(root, downloads, roms=None):
    image = Image(root)
    assert image.path(f"{SPRINGBOARD}/SpringBoard").exists()
    settings = json.loads((HERE / "home-screen.json").read_text())
    print("Installing Cydia")
    cydia(image, downloads)
    print("Installing apps and games")
    extensions(image, downloads)
    with zipfile.ZipFile(downloads / "iPhone2Gkit-setup-v1.zip") as kit:
        apps(image, downloads, kit)
        games(image, downloads, roms)
        with zipfile.ZipFile(io.BytesIO(kit.read(f"{KIT_APPS}/iOS1-SummerBoard.zip"))) as summerboard:
            themes(image, summerboard)
    own_libraries(image)
    repairs(image)
    packages(image, settings["packages"])
    return home_screen(image, settings)
