/* libios3.dylib: a small library for iPhone OS 2.2.1 on the iPod nano 7.

   It has the few things that games made for iPhone OS 3 look for and iPhone OS 2 doesn't have. In-app shops and the
   like simply answer "not available". It also works around what stopped single games, see the comments below.
   Build it with ./build. */

/* The parts of Apple's headers that are used here. Xcode has no headers for iPhone OS 2 anymore. */
typedef signed char BOOL;
typedef struct objc_class *Class;
typedef struct objc_selector *SEL;

typedef struct objc_object {
    Class isa;
} *id;

typedef id (*IMP)(id, SEL, ...);
typedef struct objc_method *Method;

typedef struct {
    float x, y, w, h;
} CGRect;

#define nil ((id)0)
extern int snprintf(char *, unsigned long, const char *, ...);
extern int open(const char *, int, ...);
extern long write(int, const void *, unsigned long);
extern int close(int);
extern int strncmp(const char *, const char *, unsigned long);
extern unsigned long strlen(const char *);
extern Class objc_getClass(const char *);
extern SEL sel_registerName(const char *);
extern const char *sel_getName(SEL);
extern const char *object_getClassName(id);
extern id objc_msgSend(id, SEL, ...);
extern Method class_getInstanceMethod(Class, SEL);
extern IMP method_setImplementation(Method, IMP);
extern BOOL class_addMethod(Class, SEL, IMP, const char *);
extern const void *CFRetain(const void *);

@interface NSObject {
    Class isa;
}
+ (id)alloc;
- (id)init;
@end

@interface NSString : NSObject
@end

@interface UIView : NSObject
@end

@interface NSConstantString : NSString {
    char *c;
    unsigned l;
}
@end

#define EXPORT __attribute__((visibility("default")))

/* constants */
EXPORT NSString *const kSecAttrAccessGroup = @"agrp";
EXPORT NSString *const NSURLAuthenticationMethodServerTrust = @"NSURLAuthenticationMethodServerTrust";
EXPORT NSString *const UIImagePickerControllerEditedImage = @"UIImagePickerControllerEditedImage";
EXPORT NSString *const kUTTagClassFilenameExtension = @"public.filename-extension";
EXPORT NSString *const kUTTagClassMIMEType = @"public.mime-type";

/* file types: the callers release what they get, so never return nothing */
EXPORT const void *UTTypeCreatePreferredIdentifierForTag(const void *tagClass, const void *tag, const void *conf) {
    return CFRetain(tag ? tag : (const void *)@"public.data");
}

EXPORT const void *UTTypeCopyPreferredTagWithClass(const void *uti, const void *tagClass) {
    return CFRetain((const void *)@"application/octet-stream");
}

/* compiler helpers */
EXPORT double __floatundidf(unsigned long long a) {
    return (double)(unsigned)(a >> 32) * 4294967296.0 + (double)(unsigned)a;
}

EXPORT float __floatundisf(unsigned long long a) {
    return (float)((double)(unsigned)(a >> 32) * 4294967296.0 + (double)(unsigned)a);
}

EXPORT void memset_pattern16(void *b, const void *p16, unsigned long n) {
    unsigned char *d = b;
    const unsigned char *s = p16;
    unsigned long i;
    if (!((unsigned)b & 3) && !((unsigned)p16 & 3)) {
        const unsigned *w = p16;
        unsigned *q = b;
        for (; n >= 16; n -= 16, q += 4) {
            q[0] = w[0];
            q[1] = w[1];
            q[2] = w[2];
            q[3] = w[3];
        }
        d = (unsigned char *)q;
    }
    for (i = 0; i < n; i++)
        d[i] = s[i & 15];
}

extern void *os_write(void *, const char *, int) __asm__("__ZNSo5writeEPKci");
EXPORT void *os_insert(void *, const char *,
                       int) __asm__("__ZSt16__ostream_insertIcSt11char_traitsIcEERSt13basic_ostreamIT_T0_ES6_PKS3_i");

void *os_insert(void *os, const char *s, int n) {
    return os_write(os, s, n);
}

/* classes: whatever else they are asked goes to the fallback below */
EXPORT @interface NSPredicate : NSObject
@end
@implementation NSPredicate

+ (id)predicateWithFormat:(id)f, ... {
    return nil;
}

@end

EXPORT @interface UIPasteboard : NSObject
@end
@implementation UIPasteboard

+ (id)generalPasteboard {
    return nil;
}

+ (id)pasteboardWithName:(id)n create:(BOOL)c {
    return nil;
}

@end

EXPORT @interface UISwipeGestureRecognizer : NSObject
@end
@implementation UISwipeGestureRecognizer

- (id)initWithTarget:(id)t action:(SEL)a {
    return [self init];
}

- (void)setDirection:(int)d {
}

- (void)setNumberOfTouchesRequired:(int)n {
}

- (void)setDelegate:(id)d {
}

@end

/* games add methods to this one, and iPhone OS 2 can't do that with a class that isn't there */
EXPORT @interface SKProduct : NSObject
@end
@implementation SKProduct
@end

EXPORT @interface MKAnnotationView : UIView
@end
@implementation MKAnnotationView
@end

EXPORT @interface SKPayment : NSObject
@end
@implementation SKPayment

+ (id)paymentWithProduct:(id)p {
    return nil;
}

+ (id)paymentWithProductIdentifier:(id)p {
    return nil;
}

@end

EXPORT @interface SKPaymentQueue : NSObject
@end
@implementation SKPaymentQueue

+ (BOOL)canMakePayments {
    return 0;
}

+ (id)defaultQueue {
    return nil;
}

@end

EXPORT @interface SKProductsRequest : NSObject
@end
@implementation SKProductsRequest

- (id)initWithProductIdentifiers:(id)s {
    return [self init];
}

- (void)setDelegate:(id)d {
}

- (void)start {
}

- (void)cancel {
}

@end

static void say(const char *s) {
    int f = open("/dev/console", 1);
    if (f >= 0) {
        write(f, s, strlen(s));
        close(f);
    }
}

/* The fallback. Messages that don't exist in 2.2.1 get 0 as their answer, normally they would end the game. */
static id (*osig)(id, SEL, SEL), (*csig)(id, SEL, SEL);
static SEL seen[96];
static int nseen;

static id sig(id self, SEL s, id r) {
    if (r)
        return r;
    int i;
    for (i = 0; i < nseen && seen[i] != s; i++)
        ;
    if (i == nseen && nseen < 96) {
        char b[256];
        seen[nseen++] = s;
        snprintf(b, sizeof b, "[ios3] not in 2.2.1: %s %s\n", object_getClassName(self), sel_getName(s));
        say(b);
    }
    return ((id (*)(id, SEL, const char *))objc_msgSend)((id)objc_getClass("NSMethodSignature"),
                                                         sel_registerName("signatureWithObjCTypes:"), "@@:@@@");
}

static id nsig(id self, SEL c, SEL s) {
    return sig(self, s, osig(self, c, s));
}

static id nsigc(id self, SEL c, SEL s) {
    return sig(self, s, csig(self, c, s));
}

static void fwd(id self, SEL c, id inv) {
    id z[4] = {nil, nil, nil, nil};
    ((void (*)(id, SEL, void *))objc_msgSend)(inv, sel_registerName("setReturnValue:"), z);
}

static id cell(id self, SEL c, int style, id ident) {
    CGRect r = {0, 0, 0, 0};
    return ((id (*)(id, SEL, CGRect, id))objc_msgSend)(self, sel_registerName("initWithFrame:reuseIdentifier:"), r,
                                                       ident);
}

/* waits t seconds, then sends the message s with x to self */
static void later(id self, const char *s, id x, double t) {
    ((void (*)(id, SEL, SEL, id, double))objc_msgSend)(self, sel_registerName("performSelector:withObject:afterDelay:"),
                                                       sel_registerName(s), x, t);
}

/* Videos: iPhone OS 2 can't play them on the iPod. So the game hears that its video is ready and, as soon as it starts
   it, that it is over. */
static id (*oinit)(id, SEL, id);

static void post(id self, SEL c, id name) {
    ((void (*)(id, SEL, id, id))objc_msgSend)(
        objc_msgSend((id)objc_getClass("NSNotificationCenter"), sel_registerName("defaultCenter")),
        sel_registerName("postNotificationName:object:"), name, self);
}

static id minit(id self, SEL c, id url) {
    self = oinit(self, c, url);
    if (self)
        later(self, "ios3Post:", @"MPMoviePlayerContentPreloadDidFinishNotification", 0.4);
    return self;
}

static void mplay(id self, SEL c) {
    say("[ios3] video skipped\n");
    later(self, "ios3Post:", @"MPMoviePlayerPlaybackDidFinishNotification", 0.3);
}

/* PopCap's games ask for a name with a keyboard on its side, and on the iPod its return key is off the screen. This
   fills in "iPod" and confirms it. */
static void (*oshow)(id, SEL);

static void name(id self, SEL c, id f) {
    id t = objc_msgSend(f, sel_registerName("text"));
    if (!t || !objc_msgSend(t, sel_registerName("length")))
        objc_msgSend(f, sel_registerName("setText:"), @"iPod");
    objc_msgSend(self, sel_registerName("textFieldShouldReturn:"), f);
    say("[ios3] name confirmed\n");
}

static void show(id self, SEL c) {
    oshow(self, c);
    id f = objc_msgSend(self, sel_registerName("sharedUITextField"));
    if (f)
        later(self, "ios3Name:", f, 1.2);
}

/* iPhone OS 3 loads the view of a modal screen before viewWillAppear:, iPhone OS 2 after it. Labyrinth sets up its
   level there and got no view, so its game screen closed at once. */
static void (*omodal)(id, SEL, id, BOOL);

static void modal(id self, SEL c, id vc, BOOL anim) {
    if (vc)
        objc_msgSend(vc, sel_registerName("view"));
    omodal(self, c, vc, anim);
}

/* Cut the Rope makes its drawing area as large as the frame of its window. The window is shrunk to the iPod's screen,
   so the area was 240 points wide and the rest of the 320x480 picture was cut off. This gives it the size of the
   screen as apps see it: 320x480 when the app is scaled, the real one when it isn't. */
extern void objc_msgSend_stret(void *, id, SEL, ...);
static id (*ocanvas)(id, SEL, CGRect);

static id canvas(id self, SEL c, CGRect r) {
    ((void (*)(void *, id, SEL))objc_msgSend_stret)(
        &r, objc_msgSend((id)objc_getClass("UIScreen"), sel_registerName("mainScreen")), sel_registerName("bounds"));
    return ocanvas(self, c, r);
}

/* Peggle keeps all its pictures in graphics memory at the same time. Together with the system that is too much for
   64 MB, and the iPod froze. 32-bit pictures are handed over with 16 bits, and the two sheets with the level previews
   (1024x1024) at half the size. Places in a picture go from 0 to 1, so the game doesn't notice. */
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern void *malloc(unsigned long);
extern void free(void *);
typedef void (*TexF)(unsigned, int, int, int, int, int, unsigned, unsigned, const void *);
static TexF otex, osub;
static void (*oget)(unsigned, int *);
static int halved[8], nhalved;

static void gl(void) {
    void *g = dlopen("/System/Library/Frameworks/OpenGLES.framework/OpenGLES", 1);
    osub = (TexF)dlsym(g, "glTexSubImage2D");
    oget = (void (*)(unsigned, int *))dlsym(g, "glGetIntegerv");
    otex = (TexF)dlsym(g, "glTexImage2D");
}

static unsigned short *to4444(const unsigned char *d, int w, int h) {
    static const unsigned char m[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5};
    int a = 4, x, y, c;
    oget(0x0CF5, &a);
    int row = (w * 2 + a - 1) & -a;
    unsigned char *o = malloc(row * h);
    if (!o)
        return 0;
    for (y = 0; y < h; y++) {
        unsigned short *q = (unsigned short *)(o + y * row);
        for (x = 0; x < w; x++, d += 4) {
            unsigned v = 0;
            int t = m[(y & 3) * 4 + (x & 3)] - 8;
            for (c = 0; c < 3; c++) {
                int k = d[c] + t;
                k = k < 0 ? 0 : k > 255 ? 255 : k;
                v = v << 4 | (k * 15 + 127) / 255;
            }
            q[x] = v << 4 | (d[3] * 15 + 127) / 255;
        }
    }
    return (unsigned short *)o;
}

/* average of 2x2 points */
static unsigned short *half565(const unsigned char *d, int w, int h) {
    int a = 4, x, y;
    oget(0x0CF5, &a);
    int in = (w * 2 + a - 1) & -a, row = ((w / 2) * 2 + a - 1) & -a;
    unsigned char *o = malloc(row * (h / 2));
    if (!o)
        return 0;
    for (y = 0; y < h / 2; y++) {
        const unsigned short *p = (const unsigned short *)(d + 2 * y * in),
                             *r = (const unsigned short *)(d + (2 * y + 1) * in);
        unsigned short *q = (unsigned short *)(o + y * row);
        for (x = 0; x < w / 2; x++) {
            unsigned e = p[2 * x], f = p[2 * x + 1], g = r[2 * x], i = r[2 * x + 1];
            q[x] = (((e >> 11) + (f >> 11) + (g >> 11) + (i >> 11) + 2) >> 2) << 11 |
                   (((e >> 5 & 63) + (f >> 5 & 63) + (g >> 5 & 63) + (i >> 5 & 63) + 2) >> 2) << 5 |
                   ((e & 31) + (f & 31) + (g & 31) + (i & 31) + 2) >> 2;
        }
    }
    return (unsigned short *)o;
}

static int is_half(int put) {
    int t = 0, i;
    oget(0x8069, &t);
    for (i = 0; i < nhalved && halved[i] != t; i++)
        ;
    if (i < nhalved) {
        if (put < 0)
            halved[i] = halved[--nhalved];
        return 1;
    }
    if (put > 0 && nhalved < 8) {
        halved[nhalved++] = t;
        return 1;
    }
    return 0;
}

EXPORT void glTexImage2D(unsigned t, int l, int i, int w, int h, int b, unsigned f, unsigned ty, const void *d) {
    if (!otex)
        gl();
    if (f == 0x1908 && ty == 0x1401) { /* RGBA, 8 bits each */
        void *o = d ? to4444(d, w, h) : 0;
        if (!d || o) {
            is_half(-1);
            otex(t, l, i, w, h, b, f, 0x8033, o);
            if (o)
                free(o);
            return;
        }
    }
    if (f == 0x1907 && ty == 0x8363 && w == 1024 && h == 1024 && !d && is_half(1)) {
        otex(t, l, i, w / 2, h / 2, b, f, ty, 0);
        return;
    }
    is_half(-1);
    otex(t, l, i, w, h, b, f, ty, d);
}

EXPORT void glTexSubImage2D(unsigned t, int l, int x, int y, int w, int h, unsigned f, unsigned ty, const void *d) {
    if (!osub)
        gl();
    void *o = 0;
    if (f == 0x1908 && ty == 0x1401) {
        if ((o = to4444(d, w, h))) {
            osub(t, l, x, y, w, h, f, 0x8033, o);
            free(o);
        }
        return;
    }
    if (f == 0x1907 && ty == 0x8363 && is_half(0)) {
        if ((o = half565(d, w, h))) {
            osub(t, l, x / 2, y / 2, w / 2, h / 2, f, ty, o);
            free(o);
        }
        return;
    }
    osub(t, l, x, y, w, h, f, ty, d);
}

static void hook(Class k, id (**old)(id, SEL, SEL), IMP nw) {
    Method m = class_getInstanceMethod(k, sel_registerName("methodSignatureForSelector:"));
    if (m)
        *old = (id (*)(id, SEL, SEL))method_setImplementation(m, nw);
    m = class_getInstanceMethod(k, sel_registerName("forwardInvocation:"));
    if (m)
        method_setImplementation(m, (IMP)fwd);
    else
        class_addMethod(k, sel_registerName("forwardInvocation:"), (IMP)fwd, "v@:@");
}

__attribute__((constructor)) static void start(void) {
    Class o = objc_getClass("NSObject"), t = objc_getClass("UITableViewCell");
    if (!o)
        return;
    hook(o, &osig, (IMP)nsig);
    hook(((id)o)->isa, &csig, (IMP)nsigc);
    if (t)
        class_addMethod(t, sel_registerName("initWithStyle:reuseIdentifier:"), (IMP)cell, "@@:i@");
    Method m;
    Class mp = objc_getClass("MPMoviePlayerController"), ac = objc_getClass("AppController");
    if ((m = class_getInstanceMethod(objc_getClass("UIViewController"),
                                     sel_registerName("presentModalViewController:animated:"))))
        omodal = (void (*)(id, SEL, id, BOOL))method_setImplementation(m, (IMP)modal);
    Class gc = objc_getClass("GLCanvas");
    if (gc && objc_getClass("GameScene") && (m = class_getInstanceMethod(gc, sel_registerName("initWithFrame:"))))
        ocanvas = (id (*)(id, SEL, CGRect))method_setImplementation(m, (IMP)canvas);
    if (mp && (m = class_getInstanceMethod(mp, sel_registerName("initWithContentURL:")))) {
        oinit = (id (*)(id, SEL, id))method_setImplementation(m, (IMP)minit);
        class_addMethod(mp, sel_registerName("ios3Post:"), (IMP)post, "v@:@");
        if ((m = class_getInstanceMethod(mp, sel_registerName("play"))))
            method_setImplementation(m, (IMP)mplay);
    }
    if (ac && class_getInstanceMethod(ac, sel_registerName("sharedUITextField")) &&
        (m = class_getInstanceMethod(ac, sel_registerName("showTextField")))) {
        oshow = (void (*)(id, SEL))method_setImplementation(m, (IMP)show);
        class_addMethod(ac, sel_registerName("ios3Name:"), (IMP)name, "v@:@");
    }
    say("[ios3] loaded\n");
}
