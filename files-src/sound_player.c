// The app's sound player: a small program kept open beside the app. It plays the film's finished mix through the Mac's
// own output and keeps telling which second is being heard, so the picture can follow the sound. Built with:
//   clang -std=c17 -O2 -framework AudioToolbox -framework CoreAudio sound_player.c -o player
//
//   player ORDERS CLOCK [PARENT]
// Both are named pipes it makes. ORDERS takes one order per line:
//   load N PATH | play SECONDS | on | pause | run SCRIPT | quit
// `run` starts a shell script in the background, so the app's window never waits for a program to start.
// `on` says the app still wants sound: without one for 0.6 s it falls silent, so a closed or stuck app never leaves
// sound running. CLOCK gives a line every 10 ms while the sound output runs, and at least every second:
//   HEARD PLAYING LENGTH AT TRACK       seconds, 1 or 0, seconds, the time in ns when HEARD was true, the N now loaded
// AT uses the same clock as Blood's `Clock.now`. PARENT is the app: when it
// is gone, so is this. A line the app has no room for is left out.
//
// Every start, stop, jump and change of track is faded over 8 ms, so none of them clicks.
#include <AudioToolbox/AudioToolbox.h>
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <mach/mach_time.h>
#include <poll.h>
#include <signal.h>
#include <spawn.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

enum { RATE = 48000, FADE = RATE / 125 };
typedef struct { const uint8_t *map; size_t size; const uint8_t *pcm; int64_t frames; int bits; long name; } Track;

static Track empty;
static Track *cur = &empty;             // audio thread, or the main thread while the output is stopped
static _Atomic(Track *) next = NULL;    // a track to change to
static _Atomic(Track *) old = NULL;     // the one it took the place of, for the main thread to let go
static _Atomic int64_t jump = -1;       // where to go next, or -1
static _Atomic bool wanted = false;     // the person wants sound
static int64_t pos = 0;                 // audio thread: the next frame to play
static float gain = 0;                  // audio thread: 0 silent, 1 full
// What the audio thread last did, read by the main thread: frame `at_pos` is heard at host time `at_host`.
static _Atomic uint32_t turn;
static _Atomic int64_t at_pos, at_len;
static _Atomic uint64_t at_host;
static _Atomic bool sounding;
static _Atomic long at_name;
static double ticks_per_s;
static double late;                     // from the buffer to the ear

static float sample(const Track *t, int64_t f, int ch) {
    if (f < 0 || f >= t->frames) return 0;
    const uint8_t *p = t->pcm + (f * 2 + ch) * (t->bits / 8);
    if (t->bits == 16) return (float)(int16_t)(p[0] | p[1] << 8) / 32768.0f;
    return (float)((int32_t)((uint32_t)p[0] << 8 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 24) >> 8) / 8388608.0f;
}
// Takes the waiting track. The last one must have been collected first, or it waits another turn.
static void change(void) {
    if (!atomic_load(&next) || atomic_load(&old)) return;
    Track *n = atomic_exchange(&next, NULL);
    atomic_store(&old, cur);
    cur = n;
}
static void note(int64_t first, uint64_t host, bool on) {
    atomic_fetch_add(&turn, 1);
    atomic_store(&at_pos, first); atomic_store(&at_len, cur->frames); atomic_store(&at_host, host);
    atomic_store(&at_name, cur->name); atomic_store(&sounding, on);
    atomic_fetch_add(&turn, 1);
}
static OSStatus render(void *ctx, AudioUnitRenderActionFlags *flags, const AudioTimeStamp *when, UInt32 bus, UInt32 n, AudioBufferList *io) {
    (void)ctx; (void)bus; (void)flags;
    float *l = io->mBuffers[0].mData, *r = io->mBuffers[1].mData;
    memset(l, 0, n * sizeof *l); memset(r, 0, n * sizeof *r);
    bool on = atomic_load(&wanted);
    int64_t to = atomic_load(&jump), first = pos;
    UInt32 from = 0;
    for (UInt32 i = 0; i < n; i++) {
        if ((to >= 0 || atomic_load(&next)) && gain <= 0) {
            change();
            if (to >= 0) { pos = to; int64_t seen = to; atomic_compare_exchange_strong(&jump, &seen, -1); to = -1; first = pos; from = i; }
        }
        bool leave = to >= 0 || atomic_load(&next) || !on || pos >= cur->frames;
        if (leave && gain <= 0) { if (!on || pos >= cur->frames) break; }
        gain = leave ? fmaxf(gain - 1.0f / FADE, 0) : fminf(gain + 1.0f / FADE, 1);
        l[i] = sample(cur, pos, 0) * gain;
        r[i] = sample(cur, pos, 1) * gain;
        pos++;
    }
    uint64_t host = when->mFlags & kAudioTimeStampHostTimeValid ? when->mHostTime : mach_absolute_time();
    note(first, host + (uint64_t)(from / (double)RATE * ticks_per_s), on && pos < cur->frames);
#ifdef TAP
    // For tests: keeps what would be heard in a file, and stays silent.
    static FILE *tap;
    if (!tap) tap = fopen(getenv("TAP"), "wb");
    for (UInt32 i = 0; i < n; i++) { fwrite(&l[i], 4, 1, tap); fwrite(&r[i], 4, 1, tap); l[i] = r[i] = 0; }
#endif
    return noErr;
}
// Only what the app itself writes: 48 kHz stereo, 16 or 24 bits.
static uint32_t le32(const uint8_t *p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }
static Track *open_track(const char *path, long name) {
    int fd = open(path, O_RDONLY);
    struct stat st;
    if (fd < 0) return NULL;
    if (fstat(fd, &st) || st.st_size < 44) { close(fd); return NULL; }
    size_t size = (size_t)st.st_size;
    const uint8_t *m = mmap(NULL, size, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (m == MAP_FAILED) return NULL;
    // The audio thread must never wait for the disk.
    madvise((void *)m, size, MADV_WILLNEED);
    int bits = 0;
    for (size_t i = 12; i + 8 <= size;) {
        size_t len = le32(m + i + 4), body = i + 8;
        if (!memcmp(m + i, "fmt ", 4) && body + 16 <= size && m[body + 2] == 2 && le32(m + body + 4) == RATE && (m[body + 14] == 16 || m[body + 14] == 24)) bits = m[body + 14];
        if (!memcmp(m + i, "data", 4) && bits) {
            Track *t = malloc(sizeof *t);
            if (len > size - body) len = size - body;
            *t = (Track){ m, size, m + body, (int64_t)(len / (size_t)(bits / 4)), bits, name };
            return t;
        }
        i = body + len + (len & 1);
    }
    munmap((void *)m, size);
    return NULL;
}
static void let_go(Track *t) { if (t && t != &empty) { munmap((void *)t->map, t->size); free(t); } }
// Headphones, wireless ones above all, play what they are given a good while later. The device knows by how much.
static double device_delay(AudioUnit unit) {
    AudioDeviceID dev = 0;
    UInt32 size = sizeof dev, a = 0, b = 0;
    if (AudioUnitGetProperty(unit, kAudioOutputUnitProperty_CurrentDevice, kAudioUnitScope_Global, 0, &dev, &size)) return 0;
    AudioObjectPropertyAddress q = { kAudioDevicePropertyLatency, kAudioDevicePropertyScopeOutput, 0 };
    size = sizeof a; AudioObjectGetPropertyData(dev, &q, 0, NULL, &size, &a);
    AudioStreamID streams[16];
    q.mSelector = kAudioDevicePropertyStreams; size = sizeof streams;
    if (!AudioObjectGetPropertyData(dev, &q, 0, NULL, &size, streams) && size >= sizeof streams[0]) {
        q = (AudioObjectPropertyAddress){ kAudioStreamPropertyLatency, kAudioObjectPropertyScopeGlobal, 0 };
        size = sizeof b; AudioObjectGetPropertyData(streams[0], &q, 0, NULL, &size, &b);
    }
    Float64 rate = RATE;
    q = (AudioObjectPropertyAddress){ kAudioDevicePropertyNominalSampleRate, kAudioObjectPropertyScopeGlobal, 0 };
    size = sizeof rate; AudioObjectGetPropertyData(dev, &q, 0, NULL, &size, &rate);
    return rate > 0 ? (a + b) / rate : 0;
}
extern char **environ;
static void run(char *script) {
    posix_spawnattr_t how;
    pid_t pid;
    char *args[] = { "sh", script, NULL };
    posix_spawnattr_init(&how);
    posix_spawnattr_setflags(&how, POSIX_SPAWN_CLOEXEC_DEFAULT | POSIX_SPAWN_SETPGROUP);
    posix_spawn_file_actions_t files;
    posix_spawn_file_actions_init(&files);
    for (int fd = 0; fd < 3; fd++) posix_spawn_file_actions_addopen(&files, fd, "/dev/null", O_RDWR, 0);
    posix_spawn(&pid, "/bin/sh", &files, &how, args, environ);
    posix_spawn_file_actions_destroy(&files);
    posix_spawnattr_destroy(&how);
}
static uint64_t now_ns(void) { return clock_gettime_nsec_np(CLOCK_UPTIME_RAW); }
static bool alive = true;
static uint64_t asked;                  // when the app last wanted sound
static bool warm = false;
static void order(char *line) {
    char *arg = strchr(line, ' ');
    if (arg) *arg++ = 0;
    if (!strcmp(line, "load") && arg) {
        char *path = strchr(arg, ' ');
        Track *t = path ? open_track(path + 1, atol(arg)) : NULL;
        if (!t) return;
        if (cur == &empty && !atomic_load(&next)) warm = true;
        let_go(atomic_exchange(&next, t));
    } else if (!strcmp(line, "play") && arg) { atomic_store(&jump, (int64_t)(fmax(atof(arg), 0) * RATE)); atomic_store(&wanted, true); asked = now_ns(); }
    else if (!strcmp(line, "on")) asked = now_ns();
    else if (!strcmp(line, "pause")) atomic_store(&wanted, false);
    else if (!strcmp(line, "run") && arg) run(arg);
    else if (!strcmp(line, "quit")) alive = false;
}
static void tell(int fd) {
    int64_t p, len; uint64_t h; uint32_t a; long name; bool on;
    do { a = atomic_load(&turn); p = atomic_load(&at_pos); len = atomic_load(&at_len); h = atomic_load(&at_host); name = atomic_load(&at_name); on = atomic_load(&sounding); } while (a & 1 || a != atomic_load(&turn));
    int64_t to = atomic_load(&jump);
    double end = len / (double)RATE, s = p / (double)RATE;
    uint64_t t = now_ns();
    if (to >= 0) s = to / (double)RATE;
    else if (on) s += ((double)mach_absolute_time() - (double)h) / ticks_per_s - late;
    s = s < 0 ? 0 : s > end ? end : s;
    bool playing = atomic_load(&wanted) && on && to < 0;
    char out[96];
    int n = snprintf(out, sizeof out, "%012.6f %d %012.6f %020llu %012ld\n", s, playing, end, t, name);
    (void)!write(fd, out, (size_t)n);
}
int main(int argc, char **argv) {
    if (argc < 3) { fputs("usage: player ORDERS CLOCK [PARENT]\n", stderr); return 2; }
    pid_t parent = argc > 3 ? (pid_t)atoi(argv[3]) : 0;
    mach_timebase_info_data_t tb;
    mach_timebase_info(&tb);
    ticks_per_s = 1e9 * tb.denom / tb.numer;
    signal(SIGCHLD, SIG_IGN);           // finished scripts need no collecting
    unlink(argv[1]); unlink(argv[2]);
    if (mkfifo(argv[2], 0600) || mkfifo(argv[1], 0600)) return 1;
    // Open both ways: then neither pipe breaks because nobody has the other side open yet.
    int in_fd = open(argv[1], O_RDWR | O_NONBLOCK), clock_fd = open(argv[2], O_RDWR | O_NONBLOCK);
    if (in_fd < 0 || clock_fd < 0) return 1;
    AudioComponentDescription want = { .componentType = kAudioUnitType_Output, .componentSubType = kAudioUnitSubType_DefaultOutput, .componentManufacturer = kAudioUnitManufacturer_Apple };
    AudioComponent c = AudioComponentFindNext(NULL, &want);
    AudioUnit unit = NULL;
    AudioStreamBasicDescription f = { RATE, kAudioFormatLinearPCM, kAudioFormatFlagIsFloat | kAudioFormatFlagIsPacked | kAudioFormatFlagIsNonInterleaved, 4, 1, 4, 2, 32, 0 };
    AURenderCallbackStruct cb = { render, NULL };
    bool ready = c && !AudioComponentInstanceNew(c, &unit)
        && !AudioUnitSetProperty(unit, kAudioUnitProperty_StreamFormat, kAudioUnitScope_Input, 0, &f, sizeof f)
        && !AudioUnitSetProperty(unit, kAudioUnitProperty_SetRenderCallback, kAudioUnitScope_Input, 0, &cb, sizeof cb)
        && !AudioUnitInitialize(unit);
    bool running = false;
    int idle = 0;
    char buf[8192];
    size_t have = 0;
    for (int64_t n = 0; alive && ready; n++) {
        struct pollfd in = { in_fd, POLLIN, 0 };
        if (poll(&in, 1, running ? 10 : 1000) > 0) {
            ssize_t got = read(in_fd, buf + have, sizeof buf - have);
            if (got > 0) have += (size_t)got;
            for (char *nl; (nl = memchr(buf, '\n', have));) {
                *nl = 0;
                order(buf);
                have -= (size_t)(nl + 1 - buf);
                memmove(buf, nl + 1, have);
            }
            if (have == sizeof buf) have = 0;
        }
        if (parent && kill(parent, 0) && errno == ESRCH) break;
        if (atomic_load(&wanted) && now_ns() > asked + 600000000ull) atomic_store(&wanted, false);
        // The output runs only while there is something to hear, so the Mac can sleep. The first start wakes the sound
        // system, half a second on some Macs: the first track does that before it is needed.
        if (!running) {
            change();
            int64_t to = atomic_exchange(&jump, -1);
            if (to >= 0) pos = to;
            gain = 0;
            note(pos, mach_absolute_time(), false);
            if (atomic_load(&wanted) || warm) {
                warm = false;
                late = device_delay(unit);
                running = !AudioOutputUnitStart(unit);
                idle = 0;
                if (!running) atomic_store(&wanted, false);
            }
        }
        let_go(atomic_exchange(&old, NULL));
        if (running && n % 100 == 0) late = device_delay(unit);
        idle = atomic_load(&sounding) || atomic_load(&wanted) ? 0 : idle + 1;
        if (running && idle > 100) { AudioOutputUnitStop(unit); running = false; }
        tell(clock_fd);
    }
    if (unit) AudioOutputUnitStop(unit);
    unlink(argv[1]); unlink(argv[2]);
    return ready ? 0 : 1;
}
