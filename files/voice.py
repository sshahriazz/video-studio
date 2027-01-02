"""Voice worker. Reads one JSON request per line, writes one JSON reply per line.

`voice.py serve SOCKET` stays open for a few minutes after its last request, so the next line does not wait for the
models again. It leaves by itself: after a quiet time, when the app is gone, when the Mac runs short of memory, or when
told {"cmd": "quit"}."""
import contextlib, json, os, re, select, socket, sys, threading, time, warnings

warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf
sys.dont_write_bytecode = True  # a file more inside the app would break its signature
import indic

SR = 24000
MOST = 4 << 30  # it ends itself above this much memory, as every command of the app does
_pipes, _writers, _chat = {}, {}, None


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


def writer(lang):
    """Writes words of a language as sounds, with espeak-ng."""
    if lang not in _writers:
        from misaki import espeak
        if lang == "en":
            class Token:
                pass
            e = espeak.EspeakFallback(british=False)

            def write(text):
                t = Token()
                t.text = text
                return e(t)[0] or ""
        else:
            e = espeak.EspeakG2P(language=lang)
            write = lambda text: e(text)[0]
        _writers[lang] = write
    return _writers[lang]


def say_indic(text, voice, speed, lang):
    """Bangla and Hindi in the Fast voice: the sounds come from indic.py, and the voice tells how long it stays on each."""
    import torch
    pipe = kokoro(voice)
    m, pack = pipe.model, pipe.load_voice(asset(f"voices/{voice}.pt"))
    audio, words, base = [], [], 0.0
    for part in pieces(text, 220):
        said = indic.sounds(part, lang, writer("hi"), writer("en"))
        ps = " ".join(s for _, s in said)[:500]
        if not ps.strip():
            continue
        o = m(ps, pack[len(ps) - 1], speed, return_output=True)
        # One time for each sound the voice knows, with one more at both ends. A frame is a fortieth of a second.
        ends, at, i = [], float(o.pred_dur[0]) / 40, 1
        for c in ps:
            if c in m.vocab:
                at += float(o.pred_dur[i]) / 40
                i += 1
            ends.append(at)
        k = 0
        for w, s in said:
            if s and k + len(s) <= len(ends):
                n = len(s.rstrip(".,!?;:…— "))
                words.append([w, base + (ends[k - 1] if k else float(o.pred_dur[0]) / 40), base + ends[k + max(n, 1) - 1]])
            else:
                words.append([w, None, None])
            k += len(s) + 1
        audio.append(o.audio.numpy())
        base += len(audio[-1]) / SR
    if not audio:
        raise ValueError("The voice engine returned no sound for this line.")
    return np.concatenate(audio), SR, fill(words, base)


def say_fast(text, voice, speed):
    """Kokoro gives word times for English, Bangla and Hindi; other languages return none."""
    lang = indic.language(text) or ("hi" if voice[0] == "h" else "")
    if lang:
        return say_indic(text, voice, speed, lang)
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


class Words:
    """Text as the numbers that Chatterbox reads, and which written word each number belongs to."""

    def __init__(self, file):
        from tokenizers import Tokenizer
        self.t = Tokenizer.from_file(str(file))

    def read(self, said, lang):
        """`said` is [(written word, how it is spoken)]. A number outside every word belongs to the one before."""
        import unicodedata
        text, owner = f"[{lang}]", []
        owner += [0] * len(text)
        for n, (_, s) in enumerate(said):
            s = unicodedata.normalize("NFKD", s.lower()).replace(" ", "[SPACE]") + ("[SPACE]" if n + 1 < len(said) else "")
            text += s
            owner += [n] * len(s)
        e = self.t.encode(text)
        return e.ids, [owner[a] for a, _ in e.offsets]


def chatterbox(voice, lang):
    """Chatterbox in the memory the Mac can spare. Its own loader holds every weight twice and ends above 4 GB.

    One model speaks all languages. Only the large speech model goes to the graphics card, in half precision. Everything
    else stays on the processor and is read straight from its file, which takes no memory of its own. On the graphics
    card each weight above 10 MB would make PyTorch set aside another gigabyte."""
    import copy, torch
    from pathlib import Path
    from safetensors.torch import load_file
    light_imports()
    from chatterbox.models.s3gen import S3Gen
    from chatterbox.models.t3 import T3
    from chatterbox.models.t3.modules.t3_config import T3Config
    from chatterbox.models.voice_encoder import VoiceEncoder
    from chatterbox.tts import ChatterboxTTS
    at = Path(os.environ["EXPRESSIVE_DIR"])
    with lean():
        ve, t3, gen = VoiceEncoder(), T3(T3Config.multilingual()), S3Gen()
        ve.load_state_dict(load_file(at / "ve.safetensors"))
        t3.load_state_dict(load_file(at / "t3_mtl23ls_v3.safetensors"))
        gen.load_state_dict(load_file(at / "s3gen.safetensors"), strict=False)
    m = ChatterboxTTS(t3.eval(), gen.eval(), ve.eval(), Words(at / "grapheme_mtl_merged_expanded_v1.json"), "cpu")
    timbre(m, voice, lang)
    big = t3.tfmr
    for x in big.parameters():
        x.requires_grad_(False)
    if torch.backends.mps.is_available():
        for x in big.parameters():  # one at a time; tables such as the positions keep full precision
            x.data = x.data.to("mps", torch.float16)
        big.to("mps")
    # Three places in the model look at the letter being said. They show when a line is done, and when each word is.
    m.looks = [None] * len(LOOKS)
    for n, (layer, head) in enumerate(LOOKS):
        part = big.layers[layer].self_attn
        part.config = copy.copy(part.config)
        part.config._attn_implementation = "eager"

        def causal(mod, a, k):
            x = k.get("hidden_states", a[0] if a else None)
            if k.get("attention_mask") is None and x.shape[1] > 1:
                size = x.shape[1]
                k = {**k, "attention_mask": torch.full((size, size), torch.finfo(x.dtype).min, dtype=x.dtype, device=x.device).triu(1)[None, None]}
            return a, k

        def seen(mod, a, out, n=n, head=head):
            m.looks[n] = out[1][0, head].float().cpu()
        part.register_forward_pre_hook(causal, with_kwargs=True)
        part.register_forward_hook(seen)
    give_back()
    return m


LOOKS = [(12, 15), (13, 11), (9, 2)]
# How a line is performed: how strong the feeling is, how closely it keeps to the voice, and how freely it varies.
TONES = {"calm": (0.3, 0.5, 0.6), "natural": (0.5, 0.5, 0.7), "lively": (0.65, 0.4, 0.8), "dramatic": (0.95, 0.3, 0.85)}


def perform(m, said, lang, tone, steady=False):
    """Speaks one piece. Returns the sound and, for each word, when it is said. `steady` keeps it from wandering off."""
    import torch
    from chatterbox.models.s3tokenizer import drop_invalid_tokens
    from chatterbox.models.t3.inference.alignment_stream_analyzer import AlignmentStreamAnalyzer
    from chatterbox.models.t3.modules.cond_enc import T3Cond
    from transformers.generation.logits_process import MinPLogitsWarper, RepetitionPenaltyLogitsProcessor
    t3, hp, (feeling, close, free) = m.t3, m.t3.hp, TONES.get(tone, TONES["lively"])
    if steady:
        close, free = close + 0.2, free - 0.2
    big = t3.tfmr
    where = next(big.parameters())
    ids, owner = m.tokenizer.read(said, lang)
    ids = [hp.start_text_token, *ids, hp.stop_text_token]
    with torch.inference_mode():
        c = m.conds.t3
        cond = T3Cond(speaker_emb=c.speaker_emb, cond_prompt_speech_tokens=c.cond_prompt_speech_tokens, emotion_adv=feeling * torch.ones(1, 1, 1))
        start = torch.tensor([[hp.start_speech_token]])
        x, skip = t3.prepare_input_embeds(t3_cond=cond, text_tokens=torch.tensor([ids, ids]), speech_tokens=torch.cat([start, start]), cfg_weight=close)
        first = t3.speech_emb(start) + t3.speech_pos_emb.get_fixed_embedding(0)
        x = torch.cat([x, torch.cat([first, first])], dim=1)
        # The checks of Chatterbox itself, without the part that changes the whole model for each line.
        watch = AlignmentStreamAnalyzer.__new__(AlignmentStreamAnalyzer)
        watch.__dict__.update(text_tokens_slice=(skip, skip + len(ids)), eos_idx=hp.stop_speech_token, alignment=torch.zeros(0, len(ids)), curr_frame_pos=0,
                              text_position=0, started=False, started_at=None, complete=False, completed_at=None, generated_tokens=[], last_aligned_attns=m.looks)
        again, rare = RepetitionPenaltyLogitsProcessor(penalty=2.0), MinPLogitsWarper(min_p=0.05)
        kept, done = roomy_cache(len(big.layers)), start
        for i in range(1000):
            out = big(inputs_embeds=x.to(where.device, where.dtype), past_key_values=kept, use_cache=True, return_dict=True)
            both = t3.speech_head(out.last_hidden_state[:, -1].float().cpu())
            s = both[:1] + close * (both[:1] - both[1:])
            # Its own rule against repeats ends a line at any short pause, so it is not told the sounds. Half a second of one sound is a fault.
            s = watch.step(s)
            if i > 12 and len(set(done[0, -12:].tolist())) == 1:
                break
            s = rare(done, again(done, s) / free)
            new = torch.multinomial(torch.softmax(s, dim=-1), 1)
            done = torch.cat([done, new], dim=1)
            if new.item() == hp.stop_speech_token:
                break
            x = t3.speech_emb(new) + t3.speech_pos_emb.get_fixed_embedding(i + 1)
            x = torch.cat([x, x])
        del kept, out
        sounds = drop_invalid_tokens(done[0, 1:])
        sounds = sounds[sounds < 6561]
        wav, _ = m.s3gen.inference(speech_tokens=sounds, ref_dict=m.conds.gen)
        wav = wav.squeeze(0).numpy()
        words = when(watch.alignment[1:, 1:-1].numpy(), owner, [w for w, _ in said], len(wav) / m.sr)
        wav = nothing_after(wav, m.sr, words)
        wav = m.watermarker.apply_watermark(wav, sample_rate=m.sr)
    return wav, words


def nothing_after(x, sr, words):
    """Now and then Chatterbox goes on after the last word: a breath, or a word of its own. Cuts at the first pause in there."""
    at = next((w[1] for w in reversed(words) if w[1] is not None), None)
    if at is None:
        return x
    n = sr // 100
    loud = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, max(1, len(x) - n), n)])
    on, heard, quiet = loud > loud.max() * 0.04, 0, 0
    for i in range(int(at * 100), len(on)):
        heard, quiet = heard + on[i], 0 if on[i] else quiet + 1
        if heard > 8 and quiet >= 22:
            x = x[:(i - 12) * n]
            break
    for w in words:
        if w[2] is not None:
            w[2] = min(w[2], len(x) / sr)
    return x


def when(look, owner, words, dur):
    """The steadiest way through what the model looked at: it only goes forward, from the first letter to the last."""
    T, N = look.shape
    if T < 2 or N < 1:
        return [[w, None, None] for w in words]
    cost = -np.log(look / np.maximum(look.sum(1, keepdims=True), 1e-6) + 1e-3)
    best, came = np.full((T, N), np.inf), np.zeros((T, N), int)
    best[0, :3] = cost[0, :3]
    for i in range(1, T):
        for step in range(5):  # a sound may pass over silent letters
            old = np.full(N, np.inf)
            old[step:] = best[i - 1, : N - step] + (0.0 if step < 2 else 0.5 * step)
            better = old < best[i]
            best[i][better], came[i][better] = old[better], step
        best[i] += cost[i]
    at, path = int(best[-1].argmin()), []
    for i in range(T - 1, -1, -1):
        path.append(at)
        at -= came[i, at]
    path.reverse()
    frame, spans = dur / T, {}
    for i, n in enumerate(path):
        a, _ = spans.get(owner[n], (i, i))
        spans[owner[n]] = (a, i + 1)
    # It looks at a word about a tenth of a second before it says it.
    late = lambda s: min(s + 0.1, dur)
    return [[w, late(spans[n][0] * frame), late(spans[n][1] * frame)] if n in spans else [w, None, None] for n, w in enumerate(words)]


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


def known(voice, lang):
    from pathlib import Path
    return Path(os.environ["EXPRESSIVE_DIR"]) / "voices" / f"{voice}-{lang}-2.pt"


def give_back():
    """Returns memory that is free but still held, by Python, by PyTorch and by the system's own store."""
    import ctypes, gc, torch
    gc.collect()
    if torch.backends.mps.is_available():
        torch.mps.empty_cache()
    ctypes.CDLL(None).malloc_zone_pressure_relief(None, ctypes.c_size_t(0))


# What a voice says so that Chatterbox can get to know it, in the language it will speak.
HELLO = {
    "en": "Oh, I love this place! You have to see it for yourself. The water is so clear, the food is amazing, and honestly, I didn't want to come home. Let's plan something fun together, okay?",
    "hi": "वाह, यह जगह तो कमाल की है! आपको भी यहाँ ज़रूर आना चाहिए। पानी इतना साफ़ है, खाना इतना अच्छा है, और सच कहूँ, तो मेरा घर लौटने का मन ही नहीं था।",
    "bn": "বাহ, এই জায়গাটা সত্যিই দারুণ! আপনাকে এখানে আসতেই হবে। পানি এত পরিষ্কার, খাবার এত মজার, আর সত্যি বলতে, আমার বাড়ি ফিরতে ইচ্ছেই করছিল না।",
    "es": "¡Oh, me encanta este lugar! Tienes que verlo con tus propios ojos. El agua es clarísima, la comida es increíble y, sinceramente, no quería volver a casa.",
    "fr": "Oh, j'adore cet endroit ! Il faut que tu le voies de tes propres yeux. L'eau est si claire, la cuisine est incroyable et, franchement, je ne voulais pas rentrer.",
    "it": "Oh, adoro questo posto! Devi vederlo con i tuoi occhi. L'acqua è così limpida, il cibo è fantastico e, sinceramente, non volevo tornare a casa.",
    "pt": "Ah, eu adoro este lugar! Você precisa ver com os próprios olhos. A água é tão clara, a comida é incrível e, sinceramente, eu não queria voltar para casa.",
}


def learn(voice, lang):
    """What Chatterbox has to know about a voice. Worked out once and kept, so a voice always sounds the same."""
    import tempfile
    from pathlib import Path
    from safetensors.torch import load_file
    ref = say_fast(HELLO.get(lang, HELLO["en"]), voice, 1.0)[0]
    _pipes.clear()
    give_back()
    light_imports()
    from chatterbox.models.s3gen import S3Gen
    from chatterbox.models.t3.modules.t3_config import T3Config
    from chatterbox.models.voice_encoder import VoiceEncoder
    from chatterbox.tts import ChatterboxTTS
    at = Path(os.environ["EXPRESSIVE_DIR"])
    with lean():
        ve, gen = VoiceEncoder(), S3Gen()
        ve.load_state_dict(load_file(at / "ve.safetensors"))
        gen.load_state_dict(load_file(at / "s3gen.safetensors"), strict=False)

    class Large:  # only its measures are needed here
        hp = T3Config.multilingual()
    m = ChatterboxTTS(Large(), gen.eval(), ve.eval(), None, "cpu")
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        sf.write(f.name, ref, SR, format="WAV")
        m.prepare_conditionals(f.name, exaggeration=0.5)
    kept = known(voice, lang)
    kept.parent.mkdir(exist_ok=True)
    m.conds.save(kept.with_suffix(".new"))
    kept.with_suffix(".new").replace(kept)


def timbre(m, voice, lang):
    from chatterbox.tts import Conditionals
    m.conds = Conditionals.load(known(voice, lang))


def pieces(text, most=300):
    """Whole sentences together up to `most` letters. Chatterbox stops after 40 seconds, and a long piece takes more memory."""
    out = [""]
    for s in re.split(r"(?<=[.!?…।])\s+", text.strip()):
        if out[-1] and len(out[-1]) + len(s) > most:
            out.append("")
        out[-1] = f"{out[-1]} {s}".strip()
    return out


LATIN = {"e": "es", "f": "fr", "i": "it", "p": "pt"}


def say_expressive(text, voice, seed, tone):
    """Chatterbox performs the line in the timbre of a synthetic Kokoro voice, so nobody's voice is cloned."""
    global _chat
    import torch
    lang = indic.language(text) or LATIN.get(voice[0], "en")
    who = (voice, lang)
    if not known(*who).exists():
        # A program of its own gets to know a new voice, and gives all its memory back. Both do not fit together.
        import subprocess
        _chat = None
        give_back()
        subprocess.run([sys.executable, "-u", os.path.abspath(__file__), "learn", *who], check=True, stdin=subprocess.DEVNULL, stdout=sys.stderr)
    if _chat and _chat[1] != who:
        timbre(_chat[0], *who)
        _chat[1] = who
    if _chat is None:
        _chat = [chatterbox(*who), who]
    m = _chat[0]
    torch.manual_seed(seed)
    parts, words, base = [], [], 0.0
    for p in pieces(text, 300 if lang == "en" else 180):
        # Chatterbox reads Hindi letters but not Bangla ones, so Bangla is written down in Hindi letters by its sound.
        p = re.sub(r"\s*[—–]\s*", ", ", p.replace("…", ",")).strip()
        p = p if p[-1:] in ".!?।" else p.rstrip(",;:") + "."
        said = indic.in_hindi(p, writer("en")) if lang == "bn" else indic.spoken(p, lang) if lang == "hi" else [(w, w) for w in p.split()]
        x, at = perform(m, said, "hi" if lang == "bn" else lang, tone, lang == "bn")
        parts.append(x)
        words += [[w, None if a is None else base + a, None if b is None else base + b] for w, a, b in at]
        base += len(x) / m.sr
        give_back()
    return np.concatenate(parts), m.sr, fill(words, base)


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
    if m["engine"] == "expressive":
        x, sr, words = say_expressive(m["text"], m["voice"], int(m["seed"]), m.get("tone") or "lively")
    else:
        x, sr, words = say_fast(m["text"], m["voice"], float(m["speed"]))
    x, words = trim(x, sr, words)
    sf.write(m["out"], x, sr, format="WAV", subtype="PCM_16")
    return {"dur": len(x) / sr, "words": words}


def get_expressive():
    """Download everything the expressive voice needs into its own folder."""
    from huggingface_hub import snapshot_download
    from pathlib import Path
    import shutil
    at = Path(os.environ["EXPRESSIVE_DIR"])
    # What the English-only voice of earlier versions needed. The model that is there now does all of it.
    for old in ("t3_cfg.safetensors", "tokenizer.json", "conds.pt"):
        (at / old).unlink(missing_ok=True)
    shutil.rmtree(at / "torch", ignore_errors=True)
    snapshot_download("ResembleAI/chatterbox", local_dir=os.environ["EXPRESSIVE_DIR"], allow_patterns=["ve.safetensors", "t3_mtl23ls_v3.safetensors", "s3gen.safetensors", "grapheme_mtl_merged_expanded_v1.json"])


if sys.argv[1:2] == ["learn"]:
    learn(*sys.argv[2:4])
    sys.exit()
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
    roomy = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") > 12e9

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
            # The others stay longer where there is room, because waking up takes longer than most lines.
            elif idle > (60 if _chat else 1200 if roomy else 240) or (idle > 5 and pressed()):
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
