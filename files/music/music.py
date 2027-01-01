"""Composes music and makes sound effects from a description, on this Mac, with Stable Audio 3.

`music.py get DIR` downloads the model into DIR, checks it and packs it smaller. `music.py make JSON` writes one WAV for
each file in `out`. The JSON also says `models`, `prompt`, `seconds`, `loop`, `voice`, `seed` and, for a sound effect,
`effect`. Both print `part 0.4 words` while they work. One part of the model is in memory at a time, and the program ends
when the music is written."""
import gc, hashlib, json, math, os, re, subprocess, sys, time, wave

import numpy as np
import mlx.core as mx
import mlx.nn as nn

from sa3 import sa3_pipeline as flow

RATE, HOP = 44100, 4096  # one step of the model is 4096 samples
AROUND = 64              # steps of a loop that the model sees again on both sides of it
LOUD, PEAK = -16.0, 0.84
FROM = "https://huggingface.co/stabilityai/stable-audio-3-optimized/resolve/30cb2644da54bfa63275d1bc7f1fa67fc718680f/"
PARTS = [  # name, bytes, SHA-256, what it becomes
    ("MLX/t5gemma_f16.npz", 567443068, "8deb20489f36d9aec539f26c9c67321f99bc5fe300d470435ed6e76be4f16bbd", "words.npz"),
    ("MLX/dit_medium_f16.npz", 2907300946, "f9e5647ea3225818657d47d47ae4b34afa29c0568206ca89566c1a758944a38e", "composer.safetensors"),
    ("MLX/same_l_decoder_f32.npz", 1704311976, "84924be2122d3a20fce443f40b782d9cd88e8e73707476326003ac47659a2287", "player.safetensors"),
]


def say(part, words):
    print(f"part {part:.3f} {words}", flush=True)


def let_go():
    gc.collect()
    mx.clear_cache()


# ---------- download

def fetch(name, size, file, tell):
    """Downloads one file. What is there already is kept, so a download that was stopped goes on."""
    have = lambda: os.path.getsize(file) if os.path.exists(file) else 0
    for _ in range(6):
        if have() >= size:
            break
        p = subprocess.Popen(["/usr/bin/curl", "-fsSL", "--retry", "4", "--speed-limit", "2000", "--speed-time", "60", "-C", "-", "-o", file, FROM + name], stderr=subprocess.PIPE, text=True)
        while p.poll() is None:
            tell(have() / size)
            time.sleep(1)
        why = p.stderr.read().strip()
    if have() != size:
        sys.exit(why or "The download broke off. Check the internet connection, then try again.")


def whole(file, want):
    h = hashlib.sha256()
    with open(file, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest() == want


def pack(file, out):
    """The composer's numbers are kept in 8 bits and the player's in 16. The music stays the same, in half the memory."""
    small = {}
    big = mx.load(file)
    for k in list(big):
        v = big.pop(k)
        if k.startswith("cond."):
            small[k] = v.astype(mx.float32)
        elif "composer" in out and k.endswith(".weight") and v.ndim == 2 and v.shape[1] % 64 == 0:
            base = k[:-len("weight")]
            small[k], small[base + "scales"], small[base + "biases"] = mx.quantize(v.astype(mx.float16), 64, 8)
            mx.eval(small[k], small[base + "scales"], small[base + "biases"])
        else:
            small[k] = v.astype(mx.float16)
            mx.eval(small[k])
        del v
        mx.clear_cache()
    mx.save_safetensors(out.replace(".safetensors", ".part.safetensors"), small)
    os.replace(out.replace(".safetensors", ".part.safetensors"), out)


def get(folder):
    os.makedirs(folder, exist_ok=True)
    todo = [p for p in PARTS if not os.path.exists(f"{folder}/{p[3]}")]
    total, done = sum(p[1] for p in todo), 0
    for name, size, sha, out in todo:
        file = f"{folder}/{os.path.basename(name)}.download"
        tell = lambda p: say(.1 + .88 * (done + p * size) / total, f"Downloading the composer, {(done + p * size) / 1e9:.1f} of {total / 1e9:.1f} GB")
        fetch(name, size, file, tell)
        if not whole(file, sha):
            os.remove(file)
            sys.exit("The download was damaged on the way. Try again.")
        if out.endswith(".npz"):
            os.replace(file, f"{folder}/{out}")
        else:
            os.replace(file, file[:-len(".download")])
            pack(file[:-len(".download")], f"{folder}/{out}")
            os.remove(file[:-len(".download")])
        done += size


# ---------- composing

def describe(models, words, seconds, head):
    """The description as the composer wants it. The part that reads it is let go before the next one is loaded."""
    from sa3.t5gemma_mlx import T5Gemma
    t5 = T5Gemma.from_npz(f"{models}/words.npz")
    said, mask = t5.encode([words], max_len=256)
    clock = flow.SecondsTotalEmbedder(head["cond.seconds_total_weight"], head["cond.seconds_total_bias"])
    said = flow.apply_prompt_padding(said.astype(mx.float16), mask, head["cond.padding_embedding"].astype(mx.float16))
    length = clock(seconds).astype(mx.float16)
    cross = mx.concatenate([said, length], axis=1)
    mx.eval(cross, length)
    return cross, length[:, 0, :]


def composer(weights):
    from sa3.dit_mlx_medium import DiT
    dit = DiT(T_lat=1)
    nn.quantize(dit, 64, 8, class_predicate=lambda _, m: isinstance(m, nn.Linear) and m.weight.shape[-1] % 64 == 0)
    dit.load_weights([(k, v) for k, v in weights.items() if not k.startswith("cond.")], strict=False)
    mx.eval(dit.parameters())
    return dit


def compose(dit, cross, length, steps, seed, loop, tell):
    """Eight steps from noise to music. A loop is turned round by another amount at every step, and what comes before
    and after it is put beside it. So the composer never sees an edge, and the music has no start and no end."""
    at = flow.build_pingpong_schedule(8)
    key, turn = mx.random.key(seed), np.random.default_rng(seed)
    x = mx.random.normal((1, 256, steps), dtype=mx.float16, key=key)
    lap = min(steps, AROUND) if loop else 0
    for i in range(8):
        now, then = at[i].astype(mx.float16), at[i + 1].astype(mx.float16)
        by = int(turn.integers(steps)) if loop else 0
        y = mx.roll(x, by, axis=-1) if loop else x
        if loop:
            y = mx.concatenate([y[..., -lap:], y, y[..., :lap]], axis=-1)
        v = dit(y, now * mx.ones((1,), dtype=mx.float16), cross, length)
        if loop:
            v = mx.roll(v[..., lap:-lap], -by, axis=-1)
        x = x - now * v
        if i < 7:
            key, sub = mx.random.split(key)
            x = (1 - then) * x + then * mx.random.normal(x.shape, dtype=mx.float16, key=sub)
        mx.eval(x)
        tell((i + 1) / 8)
    return x


def play(player, x, loop):
    """The music as samples, a piece at a time to keep memory low. Each piece hears a little of its neighbours."""
    chunk, lap, around = 64, 8, 16
    if loop:
        x = mx.concatenate([x[..., -around:], x, x[..., :around]], axis=-1) if x.shape[-1] >= around else mx.tile(x, (1, 1, 3))
        around = around if x.shape[-1] > 3 * around else x.shape[-1] // 3
    steps, piece = x.shape[-1], chunk + 2 * lap
    if steps < piece:
        x = mx.concatenate([x, mx.repeat(x[..., -1:], piece - steps, axis=-1)], axis=-1)
    out, at, end = [], 0, x.shape[-1]
    while at < end:
        a = min(max(0, at - lap), end - piece)
        b = end if a + piece >= end else a + piece - lap
        y = flow.patched_decode(player(x[..., a:a + piece])[..., (at - a) * 16:(b - a) * 16]).astype(mx.float32)
        mx.eval(y)
        out.append(np.array(y[0]))
        at = b
    y = np.concatenate(out, axis=-1)[:, :steps * HOP]
    return y[:, around * HOP:-around * HOP] if loop else y


# ---------- finishing

def ear(f):
    """How loud the ear finds each frequency, as in ITU-R BS.1770."""
    z = np.exp(-2j * np.pi * f / 48000)
    shelf = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + 0.73248077421585 * z ** 2)
    low = (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + 0.99007225036621 * z ** 2)
    return np.abs(shelf * low)


def loudness(x):
    n = x.shape[-1]
    k = np.fft.irfft(np.fft.rfft(x) * ear(np.fft.rfftfreq(n, 1 / RATE)), n)
    size = min(n, int(.4 * RATE))
    sums = np.concatenate([[0], np.cumsum((k ** 2).sum(0))])
    at = np.arange(0, n - size + 1, RATE // 10)
    p = (sums[at + size] - sums[at]) / size
    p = p[p > 1e-7]
    if not len(p):
        return -70.0
    return -.691 + 10 * np.log10(p[p > p.mean() / 10].mean())


def hold(x, top, loop):
    """Keeps every peak below `top`. The gain falls before the peak arrives, so nothing crackles."""
    w = 221
    need = np.minimum(1, top / np.maximum(np.abs(x).max(0), 1e-9))
    if need.min() >= 1:
        return x
    mode = "wrap" if loop else "edge"
    need = np.pad(need, 2 * w, mode=mode)
    # The lowest gain within reach of each sample, by taking the lower of two ever larger neighbours.
    size, low = 1, need
    while size * 2 <= 2 * w + 1:
        low = np.minimum(low[:-size], low[size:])
        size *= 2
    rest = 2 * w + 1 - size
    low = np.minimum(low[:-rest], low[rest:]) if rest else low
    bell = np.hanning(2 * w + 3)[1:-1]
    bell /= bell.sum()
    n = 1 << math.ceil(math.log2(len(low) + len(bell)))
    soft = np.fft.irfft(np.fft.rfft(low, n) * np.fft.rfft(bell, n), n)[2 * w:2 * w + x.shape[-1]]
    return x * np.minimum(soft, 1)


def even(spec, f):
    """A gentle correction when a piece is far from the balance of released music: too much bass for a phone, or dull.
    Half of what is too much or too little goes, and never more than 4 dB."""
    power = (np.abs(spec) ** 2).sum(0)
    edges, usual = (20, 120, 500, 2000, 6000, 16000), (-4, -4, -8, -15, -21)
    share = [10 * np.log10(power[(f >= a) & (f < b)].sum() / power.sum() + 1e-9) for a, b in zip(edges, edges[1:])]
    off = [u - s for s, u in zip(share, usual)]
    db = [np.clip(np.sign(o) * max(0, abs(o) - 3) / 2, -4, 4) for o in off]
    return 10 ** (np.interp(np.log2(f), [np.log2(math.sqrt(a * b)) for a, b in zip(edges, edges[1:])], db) / 20)


def finish(x, seconds, loop, voice):
    """Takes out rumble, leaves room for a voice, fits the length, and brings every piece to the same loudness."""
    want, n = int(round(seconds * RATE)), x.shape[-1]
    spec, f = np.fft.rfft(x.astype(np.float64)), np.maximum(np.fft.rfftfreq(n, 1 / RATE), 1e-3)
    spec /= np.sqrt(1 + (28 / f) ** 8)
    spec *= even(spec, f)
    if voice:
        spec *= 10 ** (-2.5 / 20 * np.exp(-.5 * (np.log2(f / 2300) / .9) ** 2))
    if loop:
        # The loop becomes a hair faster or slower, to fit to the sample. It is less than anyone can hear.
        fit = np.zeros((2, want // 2 + 1), dtype=complex)
        m = min(fit.shape[1], spec.shape[1])
        fit[:, :m] = spec[:, :m]
        x = np.fft.irfft(fit, want) * (want / n)
        x = np.roll(x, -strongest(x), axis=-1)
    else:
        x = np.fft.irfft(spec, n)
        x = x[:, best_start(x, want):][:, :want]
        x = np.pad(x, ((0, 0), (0, want - x.shape[-1])))
        a, b = min(want // 4, 220), min(want // 4, int(.3 * RATE))
        x[:, :a] *= np.linspace(0, 1, a)
        x[:, want - b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    for _ in range(2):
        x = hold(x * 10 ** ((LOUD - loudness(x)) / 20), PEAK, loop)
    return x


def bare(x):
    """A sound effect without the silence round it, so that it is heard at the moment where it is put. A short one may be
    louder than music, and only its sharpest peaks are held back."""
    hop = RATE // 100
    level = np.sqrt((x[:, :x.shape[-1] // hop * hop] ** 2).mean(0).reshape(-1, hop).mean(1))
    heard = np.flatnonzero(level > level.max() / 200)
    if not len(heard) or level.max() < 1e-5:
        return x
    a, b = max(0, int(heard[0]) - 1) * hop, min(x.shape[-1], (int(heard[-1]) + 3) * hop)
    x = x[:, a:b].astype(np.float64)
    n = x.shape[-1]
    i, o = min(n // 4, 88), min(n // 3, int(.06 * RATE))
    x[:, :i] *= np.linspace(0, 1, i)
    x[:, n - o:] *= np.cos(np.linspace(0, np.pi / 2, o)) ** 2
    return hold(x * min(10 ** ((-14 - loudness(x)) / 20), 2 * PEAK / np.abs(x).max()), PEAK, False)


def best_start(x, want):
    """Which part of a longer piece to take: the one that rings out as the film ends, and that begins on a strong beat."""
    hop, spare = RATE // 10, x.shape[-1] - want
    if spare <= 0:
        return 0
    level = (x[:, :x.shape[-1] // hop * hop] ** 2).sum(0).reshape(-1, hop).mean(1)
    level = np.convolve(level, np.ones(4) / 4, "same")
    last = int(np.flatnonzero(level > np.median(level) / 8)[-1]) * hop  # the last moment that is not fading
    at = min(max(0, last + int(1.2 * RATE) - want), spare)
    a, b = max(0, at - RATE // 2), min(spare, at + RATE // 2)
    return min(spare, a + strongest(x[:, a:b + 2048])) if b - a > RATE // 4 else at


def strongest(x):
    """Where the strongest low beat begins. A loop starts there."""
    hop, size = 441, 2048
    m = x.mean(0)
    m = np.concatenate([m, m[:size]])
    f = np.fft.rfftfreq(size, 1 / RATE)
    s = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, size)[:x.shape[-1]:hop] * np.hanning(size)))
    low, all_ = np.log1p(20 * s[:, f < 160].sum(1)), np.log1p(20 * s).mean(1)
    rise = sum(np.maximum(q - np.roll(q, 3), 0) / max(1e-9, q.std()) for q in (low, all_))
    return max(0, int(rise.argmax()) * hop + size // 2 - hop * 2) % x.shape[-1]


def gap(x):
    """How far the quietest half second lies under the usual level, in dB. Less than 12 is the music's own breath."""
    n = RATE // 2
    level = 10 * np.log10((x[:, :x.shape[-1] // n * n] ** 2).sum(0).reshape(-1, n).mean(1) + 1e-9) if x.shape[-1] >= n else np.zeros(1)
    return max(0, float(np.median(level) - level.min()) - 12)


def write(path, x):
    with wave.open(path + ".new", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).round().astype("<i2").T.tobytes())
    os.replace(path + ".new", path)


def wording(m):
    """The description with what every piece needs. The tempo of a loop is moved a little, so that it holds whole bars."""
    words = m["prompt"].strip().rstrip(".,")
    if m.get("effect"):
        return words + ", sound effect"
    beat = re.search(r"(\d{2,3})\s*bpm", words, re.I)
    if m["loop"] and beat:
        bars = max(1, round(m["seconds"] * int(beat[1]) / 240))
        words = words.replace(beat[0], f"{round(bars * 240 / m['seconds'])} BPM")
    if "instrumental" not in words.lower():
        words += ", instrumental"
    return words + ", polished studio recording, clear warm mix, wide stereo"


def make(m):
    models, seconds, loop, out = m["models"], float(m["seconds"]), m["loop"], m["out"]
    # Now and then a loop ends and starts again half way. So one more is composed, and the one with the largest gap goes.
    seeds = [m["seed"] + i for i in range(len(out) + loop)]
    n = len(seeds)
    say(.02, "Reading the description")
    mx.set_cache_limit(256 << 20)
    weights = mx.load(f"{models}/composer.safetensors")
    # Somewhat longer than the film, because the piece ends where it likes. The best part of it is taken.
    effect = m.get("effect", False)
    extra = 0 if loop or effect else 6
    steps = max(8, round(seconds * RATE / HOP)) if loop else math.ceil((seconds + extra) * RATE / HOP)
    cross, length = describe(models, wording(m), min(seconds + 60, 380) if loop else seconds + extra, weights)
    let_go()
    dit = composer(weights)
    del weights
    ideas = []
    for i, seed in enumerate(seeds):
        ideas.append(compose(dit, cross, length, steps, seed, loop, lambda p: say(.06 + .54 * (i + p) / n, f"Composing {i + 1} of {n}" if n > 1 else "Composing")))
    del dit
    let_go()
    from sa3.same_l_decoder import load_model
    player = load_model(f"{models}/player.safetensors", dtype=mx.float16)
    made = []
    for i, x in enumerate(ideas):
        say(.62 + .38 * i / n, f"Finishing {i + 1} of {n}" if n > 1 else "Finishing")
        y = play(player, x, loop)
        made.append(bare(y) if effect else finish(y, seconds, loop, m["voice"]))
    made = sorted(made, key=gap)[:len(out)] if loop else made
    for file, x in zip(out, made):
        write(file, x)


if __name__ == "__main__":
    if sys.argv[1:2] == ["get"]:
        get(sys.argv[2])
    if sys.argv[1:2] == ["make"]:
        make(json.loads(sys.argv[2]))
