"""Voice and music worker. Reads one JSON request per line, writes one JSON reply per line.

`voice.py serve SOCKET` stays open for a few minutes after its last request, so the next line does not wait for the
models again. It leaves by itself: after a quiet time, when the app is gone, when the Mac runs short of memory, or when
told {"cmd": "quit"}."""
import contextlib, json, os, re, select, socket, sys, threading, time, warnings

warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf

SR = 24000
MOST = 4 << 30  # it ends itself above this much memory, as every command of the app does
_pipes, _chat, _align = {}, None, None


@contextlib.contextmanager
def lean():
    """Loads a model straight from its file. Normally PyTorch first fills it with random numbers, then holds it twice."""
    import torch
    from transformers.modeling_utils import PreTrainedModel
    init, load, put, fill_in = torch.nn.init, torch.load, torch.nn.Module.load_state_dict, PreTrainedModel.init_weights
    names = [n for n in dir(init) if n.endswith(("uniform_", "normal_", "orthogonal_")) and not n.startswith("_")]
    kept = {n: getattr(init, n) for n in names}
    try:
        for n in names:
            setattr(init, n, lambda t, *a, **k: t)
        PreTrainedModel.init_weights = lambda m: None
        torch.load = lambda f, *a, **k: load(f, *a, **{**k, "mmap": isinstance(f, (str, os.PathLike)), "map_location": "cpu"})
        torch.nn.Module.load_state_dict = lambda m, s, strict=True, assign=True: put(m, s, strict=strict, assign=True)
        yield
    finally:
        torch.load, torch.nn.Module.load_state_dict, PreTrainedModel.init_weights = load, put, fill_in
        for n in names:
            setattr(init, n, kept[n])


def plain(m):
    """Works out the weights that are kept in two parts once, not again for every line. The numbers are the same."""
    import torch
    with torch.no_grad():
        for x in m.modules():
            for h in list(x._forward_pre_hooks.values()):
                if type(h).__name__ == "WeightNorm":
                    torch.nn.utils.remove_weight_norm(x, h.name)
    return m


def light_imports():
    """transformers brings in sklearn and pandas for things that are not used here. That is half a second."""
    if "transformers" not in sys.modules:
        sys.modules["sklearn"] = None
        import transformers.generation.candidate_generator
        del sys.modules["sklearn"]


def asset(name):
    """A file of the voice, from this Mac. Only a voice that was never used is fetched."""
    from huggingface_hub import hf_hub_download
    try:
        return hf_hub_download("hexgrad/Kokoro-82M", name, local_files_only=True)
    except Exception:
        return hf_hub_download("hexgrad/Kokoro-82M", name)


def kokoro(voice):
    lang = voice[0]
    if lang not in _pipes:
        light_imports()
        from kokoro import KModel, KPipeline
        with lean():
            m = _pipes.get("model") or plain(KModel("hexgrad/Kokoro-82M", asset("config.json"), asset("kokoro-v1_0.pth")).eval())
            _pipes["model"] = m
            _pipes[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M", model=m)
    return _pipes[lang]


def say_fast(text, voice, speed):
    """Kokoro gives word times for English; other languages return none."""
    audio, toks, base = [], [], 0.0
    for r in kokoro(voice)(text, voice=asset(f"voices/{voice}.pt"), speed=speed):
        a = r.audio.cpu().numpy() if hasattr(r.audio, "cpu") else np.asarray(r.audio)
        for t in getattr(r, "tokens", None) or []:
            if t.start_ts is not None and t.end_ts is not None:
                toks.append((t.text, base + t.start_ts, base + t.end_ts, bool(t.whitespace)))
            elif toks and re.match(r"^\W+$", t.text or ""):
                w = toks[-1]
                toks[-1] = (w[0] + t.text, w[1], w[2], bool(t.whitespace))
        audio.append(a)
        base += len(a) / SR
        if toks:
            toks[-1] = (*toks[-1][:3], True)
    if not audio:
        raise ValueError("The voice engine returned no sound for this line.")
    return np.concatenate(audio), SR, match(text, toks)


def match(text, toks):
    """Map engine tokens back onto the words as written, by character position."""
    if not toks:
        return []
    norm = lambda s: re.sub(r"[^\w]", "", s.lower())
    stream, times = "", []
    for w, s, e, _ in toks:
        n = norm(w)
        for i in range(len(n)):
            times.append((s + (e - s) * i / len(n), s + (e - s) * (i + 1) / len(n)))
        stream += n
    words, pos = [], 0
    for w in text.split():
        n = norm(w)
        i = stream.find(n, pos, pos + len(n) + 24) if n else -1
        if n and i >= 0:
            words.append([w, times[i][0], times[i + len(n) - 1][1]])
            pos = i + len(n)
        else:
            words.append([w, None, None])
    return fill(words, times[-1][1])


def fill(words, end):
    """Give words without a match an even share of the gap around them."""
    i = 0
    while i < len(words):
        if words[i][1] is None:
            j = i
            while j < len(words) and words[j][1] is None:
                j += 1
            a = words[i - 1][2] if i else 0.0
            b = words[j][1] if j < len(words) else max(end, a + 0.2 * (j - i))
            for k in range(i, j):
                words[k][1] = a + (b - a) * (k - i) / (j - i)
                words[k][2] = a + (b - a) * (k - i + 1) / (j - i)
            i = j
        i += 1
    return [dict(w=w, s=round(s, 3), e=round(max(e, s + 0.05), 3)) for w, s, e in words]


def chatterbox(voice):
    """Chatterbox in the memory the Mac can spare. Its own loader holds every weight twice and ends above 4 GB.

    Only the large speech model goes to the graphics card, in half precision. Everything else stays on the processor and
    is read straight from its file, which takes no memory of its own. On the graphics card each weight above 10 MB would
    make PyTorch set aside another gigabyte."""
    import torch
    from pathlib import Path
    from safetensors.torch import load_file
    light_imports()
    from chatterbox.models.s3gen import S3Gen
    from chatterbox.models.t3 import T3
    from chatterbox.models.tokenizers import EnTokenizer
    from chatterbox.models.voice_encoder import VoiceEncoder
    from chatterbox.tts import ChatterboxTTS
    at = Path(os.environ["EXPRESSIVE_DIR"])
    with lean():
        ve, t3, gen = VoiceEncoder(), T3(), S3Gen()
        ve.load_state_dict(load_file(at / "ve.safetensors"))
        t3.load_state_dict(load_file(at / "t3_cfg.safetensors"))
        gen.load_state_dict(load_file(at / "s3gen.safetensors"), strict=False)
    m = ChatterboxTTS(t3.eval(), gen.eval(), ve.eval(), EnTokenizer(str(at / "tokenizer.json")), "cpu")
    # A new voice is heard first, while the large model is not there yet.
    timbre(m, voice)
    if torch.backends.mps.is_available():
        big = t3.tfmr
        for x in big.parameters():  # one at a time; tables such as the positions keep full precision
            x.requires_grad_(False)
            x.data = x.data.to("mps", torch.float16)
        big.to("mps")

        def there(m, a, k):
            # The attention tables and the layers in between are never read, and without them it is faster.
            k = {**k, "inputs_embeds": k["inputs_embeds"].to("mps", torch.float16), "output_attentions": False, "output_hidden_states": False}
            if k.get("past_key_values") is None:
                k["past_key_values"] = roomy_cache(len(m.layers))
            return a, k

        def back(m, a, out):
            out.hidden_states = (out.last_hidden_state.float().cpu(),)
            return out
        big.register_forward_pre_hook(there, with_kwargs=True)
        big.register_forward_hook(back)
    give_back()
    return m


def roomy_cache(layers):
    """What the model remembers of the line so far, in tables with room to grow. The usual ones are made anew, a little
    larger, for every sound, and PyTorch keeps the old ones: a line of ten seconds then takes 14 GB."""
    import torch
    from transformers.cache_utils import DynamicCache, DynamicLayer

    class Roomy(DynamicLayer):
        def update(self, keys, values, *a, **k):
            if not self.is_initialized:
                self.lazy_initialization(keys, values)
                self.room = None
            n = self.get_seq_length()
            to = n + keys.shape[-2]
            if self.room is None or to > self.room[0].shape[-2]:
                old, size = self.room, (*keys.shape[:-2], to + 256, keys.shape[-1])
                self.room = [torch.empty(size, dtype=keys.dtype, device=keys.device) for _ in (0, 1)]
                for new, x in zip(self.room, old or ()):
                    new[..., :n, :] = x[..., :n, :]
            for kept, x in zip(self.room, (keys, values)):
                kept[..., n:to, :] = x
            self.keys, self.values = (x[..., :to, :] for x in self.room)
            return self.keys, self.values

    c = DynamicCache()
    c.layers = [Roomy() for _ in range(layers)]
    return c


def known(voice):
    from pathlib import Path
    return Path(os.environ["EXPRESSIVE_DIR"]) / "voices" / f"{voice}-1.pt"


def give_back():
    """Returns memory that is free but still held, by Python, by PyTorch and by the system's own store."""
    import ctypes, gc, torch
    gc.collect()
    if torch.backends.mps.is_available():
        torch.mps.empty_cache()
    ctypes.CDLL(None).malloc_zone_pressure_relief(None, ctypes.c_size_t(0))


def timbre(m, voice):
    """What Chatterbox has to know about a voice. Worked out once and kept, so a voice always sounds the same."""
    import tempfile
    from chatterbox.tts import Conditionals
    kept = known(voice)
    try:
        m.conds = Conditionals.load(kept)
        return
    except Exception:
        pass
    ref, _, _ = say_fast("Oh, I love this place! You have to see it for yourself. The water is so clear, the food is amazing, and honestly, I didn't want to come home. Let's plan something fun together, okay?", voice, 1.0)
    _pipes.clear()
    give_back()
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        sf.write(f.name, ref, SR, format="WAV")
        m.prepare_conditionals(f.name, exaggeration=0.65)
    kept.parent.mkdir(exist_ok=True)
    m.conds.save(kept.with_suffix(".new"))
    kept.with_suffix(".new").replace(kept)


def pieces(text, most=300):
    """Whole sentences together up to `most` letters. Chatterbox stops after 40 seconds, and a long piece takes more memory."""
    out = [""]
    for s in re.split(r"(?<=[.!?…])\s+", text.strip()):
        if out[-1] and len(out[-1]) + len(s) > most:
            out.append("")
        out[-1] = f"{out[-1]} {s}".strip()
    return out


def say_expressive(text, voice, seed):
    """Chatterbox performs the line in the timbre of a synthetic Kokoro voice, so nobody's voice is cloned."""
    global _chat
    import torch
    if _chat and _chat[1] != voice:
        if known(voice).exists():
            timbre(_chat[0], voice)
            _chat[1] = voice
        else:  # hearing a new voice and the large model do not fit together
            _chat = None
            give_back()
    if _chat is None:
        _chat = [chatterbox(voice), voice]
    m = _chat[0]
    torch.manual_seed(seed)
    parts = []
    for p in pieces(text):
        parts.append(m.generate(p, exaggeration=0.65, cfg_weight=0.4, temperature=0.8).squeeze().cpu().numpy())
        give_back()
    x = np.concatenate(parts)
    try:
        words = align(x, m.sr, text)
    except Exception as e:
        print("align:", e, file=sys.stderr)
        words = []
    return x, m.sr, words


def align(x, sr, text):
    global _align
    import torch, torchaudio
    if _align is None:
        b = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
        with lean():
            _align = (b.get_model(), b.get_labels())
    am, lab = _align
    y = torchaudio.functional.resample(torch.tensor(x, dtype=torch.float32)[None], sr, 16000)
    with torch.inference_mode():
        em = torch.log_softmax(am(y)[0], -1)
    ws = text.split()
    ch = [re.sub(r"[^A-Z']", "", w.upper().replace("’", "'")) for w in ws]
    tok = [lab.index(c) for c in "|".join(c for c in ch if c)]
    a, s = torchaudio.functional.forced_align(em, torch.tensor([tok]), blank=0)
    sp = torchaudio.functional.merge_tokens(a[0], s[0])
    r, i, out = y.shape[1] / em.shape[1] / 16000, 0, []
    for w, c in zip(ws, ch):
        if not c:
            out.append([w, None, None])
            continue
        out.append([w, float(sp[i].start * r), float(sp[i + len(c) - 1].end * r)])
        i += len(c) + 1
    return fill(out, len(x) / sr)


def trim(x, sr, words):
    """Drop silence at both ends, even out loudness, soften the edges."""
    n = sr // 100
    e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, max(1, len(x) - n), n)])
    on = np.flatnonzero(e > e.max() * 0.03)
    a, b = max(0, on[0] - 3) * n, min(len(x), (on[-1] + 14) * n)
    x = x[a:b].astype(np.float64)
    loud = x[np.abs(x) > 0.02]
    if len(loud):
        x *= 0.12 / np.sqrt(np.mean(loud ** 2))
    x *= min(1, 0.95 / max(1e-6, np.abs(x).max()))
    f = min(sr // 200, len(x) // 2)
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    d, dur = a / sr, len(x) / sr
    return x, [dict(w=w["w"], s=round(min(dur, max(0, w["s"] - d)), 3), e=round(min(dur, max(0.05, w["e"] - d)), 3)) for w in words]


def music(style, dur, out):
    """A small synthesised band: marimba, pad, bass and drums. Original, so nothing to license."""
    from scipy.signal import butter, sosfilt, fftconvolve
    R, rng = 44100, np.random.default_rng(7)
    up = style == "upbeat"
    B = 60 / (108 if up else 76)
    bars = int(np.ceil(dur / (4 * B) / 4) * 4)
    N = int(bars * 4 * B * R)
    T = lambda d: np.arange(int(d * R)) / R
    hz = lambda n: 440 * 2 ** ((n - 69) / 12)
    flt = lambda x, f, k: sosfilt(butter(2, f, k, fs=R, output="sos"), x)
    dry, wet = np.zeros((2, N)), np.zeros((2, N))

    def add(b, t, x, g, pan=0.0):
        i = int(t * R)
        x = x[:max(0, N - i)]
        b[0, i:i + len(x)] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414
        b[1, i:i + len(x)] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414

    def mar(n, d):
        t, f = T(d), hz(n)
        return (np.sin(2 * np.pi * f * t) * np.exp(-t * (5.5 if up else 2.6)) + .3 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 20)) * np.minimum(1, t / .003)

    def pad(ns, d):
        t, o = T(d), 0
        for n in ns:
            for det in (-.06, .02, .06):
                o = o + 2 * ((hz(n + det) * t + rng.random()) % 1) - 1
        return flt(o, 1300 if up else 900, "low") * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .2) / len(ns)

    def bass(n, d):
        t = T(d)
        return np.tanh(1.5 * (np.sin(2 * np.pi * hz(n) * t) + .3 * np.sin(4 * np.pi * hz(n) * t))) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03) * np.exp(-t * 1.5)

    t = T(.32)
    kick = np.sin(2 * np.pi * (48 * t + 2.7 * (1 - np.exp(-38 * t)))) * np.exp(-t * 11)
    t = T(.2)
    clap = flt(flt(rng.normal(size=len(t)), 900, "high"), 5200, "low") * np.exp(-t * 24) * .5
    t = T(.18)
    hat = flt(rng.normal(size=len(t)), 7500, "high") * np.exp(-t * 34)
    chords = [(50, [62, 66, 69, 73]), (45, [61, 64, 69, 73]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74])]
    riff = [(0, 2), (1.5, 3), (3, 1), (4, 2), (5.5, 3), (6.5, 1), (7, 2)] if up else [(0, 0), (2, 1), (4, 2), (6, 3)]
    for bar in range(bars):
        root, c = chords[bar % 4]
        t0, full = bar * 4 * B, up and bar >= 1
        add(wet, t0, pad([root + 12] + c[:3], 4 * B), .05 if up else .08)
        for st, ix in riff:
            add(wet, t0 + st * B / 2, mar(c[ix] + 12, .9 if up else 2.0), .1, .3)
        if not up:
            add(dry, t0, bass(root - 12, 3.6 * B), .16)
            continue
        for q in range(4):
            tq = t0 + q * B
            if full:
                add(dry, tq, kick, .5)
                add(dry, tq, bass(root - 12, B * .6), .2)
                add(dry, tq + .75 * B, bass(root - (0 if q % 2 else 12), B * .25), .15)
                for h in (.25, .5, .75):
                    add(dry, tq + h * B, hat, .08 if h == .5 else .045, .25)
                if q % 2:
                    add(dry, tq, clap, .3)
    ir = np.stack([flt(rng.normal(size=int(1.6 * R)), 300, "high") * np.exp(-T(1.6) * 4.2) for _ in (0, 1)])
    ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    x = dry + wet + .35 * np.stack([fftconvolve(wet[c], ir[c])[:N] for c in (0, 1)])
    x = np.tanh(x * .8 / np.abs(x).max() * 1.2)
    sf.write(out, (x * .85 / np.abs(x).max()).T, R, subtype="PCM_16")


def handle(m):
    if m["cmd"] == "hello":
        return {}
    if m["cmd"] == "load":  # the models only, so that the first line does not wait for them
        if m["engine"] != "expressive":
            kokoro(m["voice"])
        return {}
    if m["cmd"] == "warm":
        say_fast("Ready.", "af_heart", 1.0)
        return {}
    if m["cmd"] == "music":
        music(m["style"], m["dur"], m["out"])
        return {}
    if m["engine"] == "expressive":
        x, sr, words = say_expressive(m["text"], m["voice"], int(m["seed"]))
    else:
        x, sr, words = say_fast(m["text"], m["voice"], float(m["speed"]))
    x, words = trim(x, sr, words)
    sf.write(m["out"], x, sr, format="WAV", subtype="PCM_16")
    return {"dur": len(x) / sr, "words": words}


def get_expressive():
    """Download everything the expressive voice needs into its own folder."""
    from huggingface_hub import snapshot_download
    import torchaudio
    snapshot_download("ResembleAI/chatterbox", local_dir=os.environ["EXPRESSIVE_DIR"], allow_patterns=["ve.safetensors", "t3_cfg.safetensors", "s3gen.safetensors", "tokenizer.json", "conds.pt"])
    torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H.get_model()


if sys.argv[1:] == ["get-expressive"]:
    get_expressive()
    sys.exit()

def footprint():
    """The memory of this program as Activity Monitor shows it."""
    import ctypes
    b = (ctypes.c_uint64 * 40)()
    ctypes.CDLL("/usr/lib/libproc.dylib").proc_pid_rusage(os.getpid(), 2, b)
    return b[9]


def pressed():
    """True when macOS says that memory is short."""
    import ctypes
    v, n = ctypes.c_int(0), ctypes.c_size_t(4)
    ctypes.CDLL(None).sysctlbyname(b"kern.memorystatus_vm_pressure_level", ctypes.byref(v), ctypes.byref(n), None, 0)
    return v.value > 1


def serve(path):
    """Answers one caller at a time. The folder is the working folder, because a socket's path must be short."""
    import fcntl
    lock = open(path + ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return  # another one is open already
    with contextlib.suppress(OSError):
        os.remove(path)
    door = socket.socket(socket.AF_UNIX)
    door.bind(path)
    os.chmod(path, 0o600)
    door.listen(8)
    app, caller, last = 0, None, time.time()

    def leave(why=""):
        if why:
            print(why, file=sys.stderr, flush=True)
        with contextlib.suppress(OSError):
            os.remove(path)
        os._exit(0)

    def left_alone(c):
        """True when the one who asked has gone: its job was stopped."""
        try:
            return bool(select.select([c], [], [], 0)[0]) and c.recv(1, socket.MSG_PEEK) == b""
        except (OSError, ValueError):
            return False

    def eye():
        while True:
            time.sleep(1)
            if footprint() > MOST:
                leave("Stopped because the voice needed more than 4 GB of memory.")
            if app:
                try:
                    os.kill(app, 0)
                except OSError:
                    leave()
            c, idle = caller, time.time() - last
            if c:
                # A line cannot be broken off half way, so the program ends with it.
                if left_alone(c):
                    leave()
            # The Expressive models hold several GB, so they stay for a short time only.
            elif idle > (60 if _chat else 240) or (idle > 5 and pressed()):
                leave()

    threading.Thread(target=eye, daemon=True).start()
    while True:
        c, _ = door.accept()
        with contextlib.suppress(OSError), c, c.makefile("r") as lines:
            for line in lines:
                m = json.loads(line)
                if m["cmd"] == "quit":
                    leave()
                app, caller = m.get("app") or app, c
                r = answer(m)
                caller, last = None, time.time()
                c.sendall((json.dumps(r) + "\n").encode())
        caller, last = None, time.time()


def answer(m):
    t = time.time()
    try:
        r = handle(m)
    except Exception as e:
        import traceback
        traceback.print_exc()
        r = {"error": f"{type(e).__name__}: {e}"}
    return {"id": m.get("id", 0), "took": round(time.time() - t, 3), **r}


if sys.argv[1:2] == ["serve"]:
    serve(sys.argv[2])
