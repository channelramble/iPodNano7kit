/* ScummFix.dylib: ScummVM writes its picture with rows of exactly 2 bytes per pixel, so 200 pixels are 400 bytes. On the
   iPod every row is a multiple of 32 bytes, here 416, and the picture came out slanted. With this, ScummVM writes to a
   surface of its own and the rows are copied to the visible one. MicroInjector loads this library into ScummVM. */
#include <stdint.h>

typedef struct objc_object *id;
typedef struct objc_selector *SEL;
typedef struct objc_class *Class;
typedef id (*IMP)(id, SEL, ...);
typedef struct objc_method *Method;
extern void *dlsym(void *, const char *);
extern void *memcpy(void *, const void *, unsigned long);
extern Class objc_getClass(const char *);
extern SEL sel_registerName(const char *);
extern Method class_getInstanceMethod(Class, SEL);
extern IMP method_getImplementation(Method);
extern IMP method_setImplementation(Method, IMP);
extern const char *method_getTypeEncoding(Method);
extern signed char class_addMethod(Class, SEL, IMP, const char *);
typedef void *Surf;
static Surf (*mk)(int, int), shadow;
static uint32_t (*rowb)(Surf), (*wid)(Surf), (*hei)(Surf);
static uint8_t *(*base)(Surf);
static void (*rel)(Surf);
static int (*lock)(Surf, int), (*unlock)(Surf);
static IMP oInit, oGet, oUpd, oAll;
static void *(*ivar)(id, const char *, void **);

static Surf real_of(id self) {
    void *v = 0;
    ivar(self, "_screenSurface", &v);
    return v;
}

static void my_init(id self, SEL c) {
    ((void (*)(id, SEL))oInit)(self, c);
    if (shadow) {
        rel(shadow);
        shadow = 0;
    }
    Surf r = real_of(self);
    if (r && rowb(r) != wid(r) * 2)
        shadow = mk(320, (int)((wid(r) * hei(r) + 319) / 320));
    if (shadow) { /* its memory only has an address after the first lock */
        lock(shadow, 3);
        unlock(shadow);
    }
}

static Surf my_get(id self, SEL c) {
    return shadow ? shadow : ((Surf (*)(id, SEL))oGet)(self, c);
}

static void copy_rows(id self) {
    Surf r = real_of(self);
    if (shadow && r) {
        uint8_t *s = base(shadow), *d = base(r);
        uint32_t w = wid(r) * 2, h = hei(r), b = rowb(r);
        if (s && d)
            for (uint32_t i = 0; i < h; i++)
                memcpy(d + i * b, s + i * w, w);
    }
}

static void my_upd(id self, SEL c, id rect) {
    copy_rows(self);
    ((void (*)(id, SEL, id))oUpd)(self, c, rect);
}

static void my_all(id self, SEL c) {
    copy_rows(self);
    ((void (*)(id, SEL))oAll)(self, c);
}

/* an inherited method is only replaced in this class */
static IMP hook(Class k, const char *n, IMP f) {
    SEL q = sel_registerName(n);
    Method m = class_getInstanceMethod(k, q);
    if (!m)
        return 0;
    IMP o = method_getImplementation(m);
    return class_addMethod(k, q, f, method_getTypeEncoding(m)) ? o : method_setImplementation(m, f);
}

__attribute__((constructor)) static void start(void) {
    void *any = (void *)-2;
    Class k = objc_getClass("iPhoneView");
    mk = (Surf (*)(int, int))dlsym(any, "createSurface");
    rowb = (uint32_t (*)(Surf))dlsym(any, "CoreSurfaceBufferGetBytesPerRow");
    wid = (uint32_t (*)(Surf))dlsym(any, "CoreSurfaceBufferGetWidth");
    hei = (uint32_t (*)(Surf))dlsym(any, "CoreSurfaceBufferGetHeight");
    base = (uint8_t *(*)(Surf))dlsym(any, "CoreSurfaceBufferGetBaseAddress");
    rel = (void (*)(Surf))dlsym(any, "CFRelease");
    lock = (int (*)(Surf, int))dlsym(any, "CoreSurfaceBufferLock");
    unlock = (int (*)(Surf))dlsym(any, "CoreSurfaceBufferUnlock");
    ivar = (void *(*)(id, const char *, void **))dlsym(any, "object_getInstanceVariable");
    if (!lock || !unlock || !ivar || !k || !mk || !rowb || !wid || !hei || !base || !rel)
        return;
    oInit = hook(k, "initSurface", (IMP)my_init);
    oGet = hook(k, "getSurface", (IMP)my_get);
    oUpd = hook(k, "updateScreenRect:", (IMP)my_upd);
    oAll = hook(k, "setNeedsDisplay", (IMP)my_all);
}
