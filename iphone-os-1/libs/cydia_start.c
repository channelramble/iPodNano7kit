/* cydia_start: takes the place of the small script that starts Cydia, and runs as root like Cydia needs it.

   A program that starts as root gets no extra libraries, and without libn31ui.dylib Cydia doesn't fit the iPod's screen.
   So this becomes root first and then starts the real Cydia normally, with that library. */
static int call(int n, long a, long b, long c) {
    register long r0 __asm__("r0") = a, r1 __asm__("r1") = b, r2 __asm__("r2") = c, r12 __asm__("r12") = n;
    __asm__ volatile("svc 0x80" : "+r"(r0), "+r"(r1) : "r"(r2), "r"(r12) : "cc", "memory", "r3");
    return (int)r0;
}

static int starts(const char *s, const char *p) {
    while (*p)
        if (*s++ != *p++)
            return 0;
    return 1;
}

__attribute__((used, noreturn)) void run(long *sp) {
    static char *env[128];
    long argc = sp[0];
    char **argv = (char **)(sp + 1), **e = argv + argc + 1;
    int n = 0;
    for (; *e && n < 120; e++)
        if (!starts(*e, "DYLD_") && !starts(*e, "N31_NATIVE_240="))
            env[n++] = *e;
    env[n++] = "DYLD_INSERT_LIBRARIES=/usr/lib/libn31ui.dylib";
    env[n++] = "N31_NATIVE_240=1";
    env[n] = 0;
    call(181, 0, 0, 0); /* setgid(0) */
    call(23, 0, 0, 0);  /* setuid(0) */
    argv[0] = "/Applications/Cydia.app/Cydia_";
    call(59, (long)argv[0], (long)argv, (long)env); /* execve */
    call(1, 127, 0, 0); /* exit, if that didn't work */
    for (;;)
        ;
}

__attribute__((naked, used)) void _start(void) {
    __asm__("mov r0, sp\n bic sp, sp, #7\n b _run\n");
}
