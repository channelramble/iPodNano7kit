/* NanoThemes.dylib: SummerBoard's themes on iPhone OS 1.1.5 and the iPod's screen: wallpaper, dock picture and icons.

   The real SummerBoard was made for iPhone OS 1.0. Its settings app still works and writes the file that this reads. A
   changed setting is used as soon as the Home Screen comes back. MicroInjector loads this library into the Home Screen. */
#include <stdint.h>
#include <stddef.h>

typedef void *id;
typedef void *Class;
typedef void *SEL;
typedef void *Method;
typedef void *IMP;
typedef signed char BOOL;

typedef struct {
    float x, y;
} CGPoint;

typedef struct {
    float w, h;
} CGSize;

typedef struct {
    CGPoint origin;
    CGSize size;
} CGRect;

extern Class objc_getClass(const char *);
extern Class object_getClass(id);
extern const char *class_getName(Class);
extern SEL sel_registerName(const char *);
extern id objc_msgSend(id, SEL, ...);
extern void objc_msgSend_stret(void *, id, SEL, ...);
extern Method class_getInstanceMethod(Class, SEL);
extern IMP method_getImplementation(Method);
extern IMP method_setImplementation(Method, IMP);
extern int class_addMethod(Class, SEL, IMP, const char *);
extern const char *method_getTypeEncoding(Method);
extern int printf(const char *, ...);
extern int snprintf(char *, unsigned long, const char *, ...);
extern void *dlsym(void *, const char *);
extern int strcmp(const char *, const char *);
extern int strncmp(const char *, const char *, unsigned long);
#define S(n) sel_registerName(n)

/* writes into the kernel's log */
static void say(const char *m) {
    static int (*f)(const char *, void *, unsigned long *, void *, unsigned long);
    if (!f)
        f = (int (*)(const char *, void *, unsigned long *, void *, unsigned long))dlsym((void *)-2, "sysctlbyname");
    unsigned long n = 0;
    while (m[n])
        n++;
    if (f)
        f("kern.n31_ctl", NULL, NULL, (void *)m, n);
}

#define LOG(...)                                                                                                       \
    do {                                                                                                               \
        char t_[240];                                                                                                  \
        snprintf(t_, sizeof t_, __VA_ARGS__);                                                                          \
        say(t_);                                                                                                       \
    } while (0)

static int no_file(const char *p) {
    static int (*f)(const char *, int);
    if (!f)
        f = (int (*)(const char *, int))dlsym((void *)-2, "access");
    return f ? f(p, 4) : 1;
}

#define MID(o, s) ((id (*)(id, SEL))objc_msgSend)((o), S(s))
#define MID1(o, s, a) ((id (*)(id, SEL, id))objc_msgSend)((o), S(s), (id)(a))
#define MINT(o, s) ((int (*)(id, SEL))objc_msgSend)((o), S(s))
#define MSTR(o) ((const char *(*)(id, SEL))objc_msgSend)((o), S("UTF8String"))
#define MSETI(o, s, v) ((void (*)(id, SEL, int))objc_msgSend)((o), S(s), (v))
#define MBOOL1(o, s, a) ((BOOL (*)(id, SEL, id))objc_msgSend)((o), S(s), (id)(a))
#define PREFS "/private/var/mobile/Library/Preferences/com.nullriver.iphone.SummerBoard.plist"
#define THEMES "/private/var/mobile/Library/SummerBoard/Themes"

static id str(const char *s) {
    return ((id (*)(id, SEL, const char *))objc_msgSend)((id)objc_getClass("NSString"), S("stringWithUTF8String:"), s);
}

static int can(id o, const char *s) {
    return o && ((BOOL (*)(id, SEL, SEL))objc_msgSend)(o, S("respondsToSelector:"), S(s));
}

static IMP hook(const char *cls, const char *sel, IMP n) {
    Class c = objc_getClass(cls);
    Method m = c ? class_getInstanceMethod(c, S(sel)) : NULL;
    if (!m) {
        LOG("[THEME] missing %s %s", cls, sel);
        return NULL;
    }
    IMP o = method_getImplementation(m);
    if (class_addMethod(c, S(sel), n, method_getTypeEncoding(m)))
        return o;
    return method_setImplementation(m, n);
}

static CGRect frame(id v) {
    CGRect r;
    ((void (*)(CGRect *, id, SEL))objc_msgSend_stret)(&r, v, S("frame"));
    return r;
}

/* ---- settings ---- */

static id gPrefs, gStamp, gCache, gWall;
static char gTheme[128] = "Default";
static int gOn = 1, gWallOn = 1, gDockOn = 1, gIconsOn = 1, gHideDock, gHideLabels;

static int pref(const char *k, int def) {
    id v = gPrefs ? MID1(gPrefs, "objectForKey:", str(k)) : NULL;
    return can(v, "intValue") ? MINT(v, "intValue") : def;
}

/* 1 = something changed */
static int load_prefs(void) {
    id fm = MID((id)objc_getClass("NSFileManager"), "defaultManager");
    id at = ((id (*)(id, SEL, id, BOOL))objc_msgSend)(fm, S("fileAttributesAtPath:traverseLink:"), str(PREFS), 1),
       t = at ? MID1(at, "objectForKey:", str("NSFileModificationDate")) : NULL;
    if (gStamp && t && MBOOL1(gStamp, "isEqual:", t))
        return 0;
    if (!t && gStamp)
        return 0;
    if (gStamp)
        MID(gStamp, "release");
    gStamp = t ? MID(t, "retain") : NULL;
    if (gPrefs)
        MID(gPrefs, "release");
    gPrefs = MID1((id)objc_getClass("NSDictionary"), "dictionaryWithContentsOfFile:", str(PREFS));
    if (gPrefs)
        MID(gPrefs, "retain");
    id n = gPrefs ? MID1(gPrefs, "objectForKey:", str("themeName")) : NULL;
    const char *c = can(n, "UTF8String") ? MSTR(n) : NULL;
    if (c && c[0] && !(c[0] == '.')) {
        unsigned i = 0;
        for (; c[i] && c[i] != '/' && i < sizeof gTheme - 1; i++)
            gTheme[i] = c[i];
        gTheme[i] = 0;
    }
    gOn = pref("wallpaperEnabled", 1);
    gWallOn = pref("useThemeWallpaper", 1);
    gDockOn = pref("useThemeDock", 1);
    gIconsOn = pref("useThemeIcons", 1);
    gHideDock = pref("hideDockLabels", 0);
    gHideLabels = pref("hideIconLabels", 0);
    if (gCache)
        MID(gCache, "removeAllObjects");
    else
        gCache = MID(MID((id)objc_getClass("NSMutableDictionary"), "alloc"), "init");
    LOG("[THEME] '%s' wallpaper=%d/%d dock=%d icons=%d hide=%d/%d", gTheme, gOn, gWallOn, gDockOn, gIconsOn, gHideDock,
        gHideLabels);
    return 1;
}

/* a picture of the theme, or nothing */
static id picture(const char *name) {
    char p[512];
    snprintf(p, sizeof p, "%s/%s/%s.png", THEMES, gTheme, name);
    id key = str(p), im = MID1(gCache, "objectForKey:", key);
    if (im)
        return im;
    if (no_file(p))
        return NULL;
    im = MID1(MID((id)objc_getClass("UIImage"), "alloc"), "initWithContentsOfFile:", key);
    if (!im)
        return NULL;
    ((void (*)(id, SEL, id, id))objc_msgSend)(gCache, S("setObject:forKey:"), im, key);
    MID(im, "release");
    return im;
}

/* ---- Home Screen ---- */

static void clear_back(id v) {
    static void *none;
    if (!none) {
        void *(*sp)(void) = dlsym((void *)-2, "CGColorSpaceCreateDeviceRGB"),
             *(*cc)(void *, const float *) = dlsym((void *)-2, "CGColorCreate");
        static const float z[4];
        if (sp && cc)
            none = cc(sp(), z);
    }
    if (v && none) {
        ((void (*)(id, SEL, void *))objc_msgSend)(v, S("setBackgroundColor:"), none);
        MSETI(v, "setOpaque:", 0);
    }
}

/* for finding problems: lists all views in the kernel's log if the file theme_debug exists */
static void tree(id v, int d) {
    if (!v || d > 7)
        return;
    CGRect f = frame(v);
    LOG("[THEME-TREE] %*s%s %p %d,%d %dx%d", d * 2, "", class_getName(object_getClass(v)), v, (int)f.origin.x,
        (int)f.origin.y, (int)f.size.w, (int)f.size.h);
    id s = MID(v, "subviews");
    int n = s ? MINT(s, "count") : 0;
    for (int i = 0; i < n && i < 14; i++)
        tree(((id (*)(id, SEL, unsigned))objc_msgSend)(s, S("objectAtIndex:"), i), d + 1);
}

static int is(id v, const char *cls) {
    return v && !strcmp(class_getName(object_getClass(v)), cls);
}

static id gDockPic; /* the dock's own picture */

/* icons keep their picture, so ask for it again after a change */
static void icons_again(id list, int dock) {
    id a = can(list, "icons") ? MID(list, "icons") : NULL;
    int n = a ? MINT(a, "count") : 0;
    for (int i = 0; i < n; i++) {
        id ic = ((id (*)(id, SEL, unsigned))objc_msgSend)(a, S("objectAtIndex:"), i);
        if (can(ic, "resetIconImage"))
            MID(ic, "resetIconImage");
        if (can(ic, "setDrawsLabel:"))
            MSETI(ic, "setDrawsLabel:", !(dock ? gHideDock : gHideLabels));
    }
}

static void apply(int again) {
    id ui = MID((id)objc_getClass("SBUIController"), "sharedInstance"), content = ui ? MID(ui, "contentView") : NULL,
       win = ui ? MID(ui, "window") : NULL;
    if (!content)
        return;
    if (!no_file("/private/var/mobile/theme_debug"))
        tree(win, 0);
    id pic = gOn && gWallOn ? picture("Wallpaper") : NULL;
    if (!gWall) {
        CGRect r = {{0, 0}, {240, 432}};
        id v = MID((id)objc_getClass("UIImageView"), "alloc");
        gWall = ((id (*)(id, SEL, CGRect))objc_msgSend)(v, S("initWithFrame:"), r);
        MSETI(gWall, "setEnabled:", 0);
        ((void (*)(id, SEL, id, unsigned))objc_msgSend)(content, S("insertSubview:atIndex:"), gWall, 0);
    }
    MID1(gWall, "setImage:", pic);
    {
        CGRect r = {{0, 0}, {240, 432}};
        ((void (*)(id, SEL, CGRect))objc_msgSend)(gWall, S("setFrame:"), r);
    }
    if (pic) {
        id s = MID(content, "subviews");
        int n = s ? MINT(s, "count") : 0;
        for (int i = 0; i < n; i++) {
            id c = ((id (*)(id, SEL, unsigned))objc_msgSend)(s, S("objectAtIndex:"), i);
            if (c != gWall && !is(c, "SBButtonBar"))
                clear_back(c);
        }
    }
    {
        id m = MID((id)objc_getClass("SBIconModel"), "sharedInstance"), bar = m ? MID(m, "buttonBar") : NULL;
        if (bar && can(bar, "image")) {
            CGRect f = frame(bar);
            id cur = MID(bar, "image");
            if (!gDockPic && cur)
                gDockPic = MID(cur, "retain");
            id d = gDockOn ? picture("Dock") : NULL;
            LOG("[THEME] dock picture %p own %p theme %p", cur, gDockPic, d);
            if (d || gDockPic) {
                MID1(bar, "setImage:", d ? d : gDockPic);
                ((void (*)(id, SEL, CGRect))objc_msgSend)(bar, S("setFrame:"), f);
            }
        }
    }
    if (again || gHideDock || gHideLabels) {
        id m = MID((id)objc_getClass("SBIconModel"), "sharedInstance"), l = m ? MID(m, "iconLists") : NULL;
        int n = l ? MINT(l, "count") : 0;
        for (int i = 0; i < n; i++)
            icons_again(((id (*)(id, SEL, unsigned))objc_msgSend)(l, S("objectAtIndex:"), i), 0);
        if (m)
            icons_again(MID(m, "buttonBar"), 1);
    }
}

/* ---- what is replaced in the Home Screen ---- */

static IMP oFinish, oRestore, oIcon;

static void h_finish(id self, SEL c) {
    ((void (*)(id, SEL))oFinish)(self, c);
    load_prefs();
    apply(0);
}

static void h_restore(id self, SEL c, BOOL a, BOOL b) {
    if (load_prefs())
        apply(1);
    ((void (*)(id, SEL, BOOL, BOOL))oRestore)(self, c, a, b);
}

static id h_icon(id self, SEL c) {
    if (!gCache)
        load_prefs();
    if (gIconsOn) {
        id n = MID(self, "displayName");
        const char *s = n ? MSTR(n) : NULL;
        char f[160];
        if (s && !strcmp(s, "Music"))
            s = "iPod";
        if (s && s[0]) {
            snprintf(f, sizeof f, "Icons/%s", s);
            id p = picture(f);
            if (p)
                return p;
        }
    }
    return ((id (*)(id, SEL))oIcon)(self, c);
}

__attribute__((constructor)) static void start(void) {
    if (!objc_getClass("SBUIController") || objc_getClass("UIScreen"))
        return; /* SpringBoard of iPhone OS 1 only */
    oIcon = hook("SBApplicationIcon", "icon", (IMP)h_icon);
    oRestore = hook("SBUIController", "restoreIconList:force:", (IMP)h_restore);
    oFinish = hook("SBUIController", "finishLaunching", (IMP)h_finish);
}
