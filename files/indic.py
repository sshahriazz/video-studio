"""How Bangla and Hindi words sound, written in the letters that the voice learned.

The voice (Kokoro) knows sounds, not languages. It speaks as well as its sounds are written. For Hindi, espeak-ng writes
them and `hindi` repairs what the voice would misread. For Bangla, espeak-ng gets many everyday words wrong, so `bangla`
works them out here, from the spelling. Nothing here needs a model or the network."""
import re, unicodedata


def one_form(s):
    """Letters with a dot below have two spellings in Unicode. This is the one with a single sign."""
    s = unicodedata.normalize("NFC", s)
    return s.replace("\u09a1\u09bc", "\u09dc").replace("\u09a2\u09bc", "\u09dd").replace("\u09af\u09bc", "\u09df")


# ---------- numbers

BN_TO_99 = """শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয় দশ এগারো বারো তেরো চোদ্দো পনেরো ষোলো সতেরো আঠারো উনিশ কুড়ি একুশ বাইশ তেইশ
চব্বিশ পঁচিশ ছাব্বিশ সাতাশ আটাশ ঊনত্রিশ ত্রিশ একত্রিশ বত্রিশ তেত্রিশ চৌত্রিশ পঁয়ত্রিশ ছত্রিশ সাঁইত্রিশ আটত্রিশ ঊনচল্লিশ চল্লিশ একচল্লিশ
বিয়াল্লিশ তেতাল্লিশ চুয়াল্লিশ পঁয়তাল্লিশ ছেচল্লিশ সাতচল্লিশ আটচল্লিশ ঊনপঞ্চাশ পঞ্চাশ একান্ন বাহান্ন তিপ্পান্ন চুয়ান্ন পঞ্চান্ন ছাপ্পান্ন সাতান্ন
আটান্ন ঊনষাট ষাট একষট্টি বাষট্টি তেষট্টি চৌষট্টি পঁয়ষট্টি ছেষট্টি সাতষট্টি আটষট্টি ঊনসত্তর সত্তর একাত্তর বাহাত্তর তিয়াত্তর চুয়াত্তর পঁচাত্তর
ছিয়াত্তর সাতাত্তর আটাত্তর ঊনআশি আশি একাশি বিরাশি তিরাশি চুরাশি পঁচাশি ছিয়াশি সাতাশি অষ্টআশি ঊননব্বই নব্বই একানব্বই বিরানব্বই তিরানব্বই
চুরানব্বই পঁচানব্বই ছিয়ানব্বই সাতানব্বই আটানব্বই নিরানব্বই""".split()
BN_TO_99 = [one_form(w) for w in BN_TO_99]
assert len(BN_TO_99) == 100


def bn_number(n):
    """A whole number in Bangla words, counted in hundreds, thousands, lakh and crore."""
    if n < 100:
        return BN_TO_99[n]
    out = []
    for size, name in ((10 ** 7, "কোটি"), (10 ** 5, "লাখ"), (1000, "হাজার")):
        if n >= size:
            out += [bn_number(n // size), name]
            n %= size
    if n >= 100:
        out.append(BN_TO_99[n // 100] + "শো")
        n %= 100
    return " ".join(out + ([BN_TO_99[n]] if n else []))


def bn_digits(m):
    s = m[0].replace(",", "")
    whole, _, rest = s.partition(".")
    # A phone number or a code is read one digit at a time.
    said = " ".join(BN_TO_99[int(c)] for c in whole) if len(whole) > 9 or (len(whole) > 1 and whole[0] == "0") else bn_number(int(whole))
    return said + (" দশমিক " + " ".join(BN_TO_99[int(c)] for c in rest) if rest else "")


NUMBER = r"\d+(?:,\d+)*(?:\.\d+)?"


def spell(text, lang):
    """Signs and digits as words, and the full stop of these languages as one the voice knows."""
    t = one_form(text)
    t = t.translate({0x9e6 + i: str(i) for i in range(10)} | {0x966 + i: str(i) for i in range(10)})
    t = re.sub(r"\s*[।॥]", ".", t).replace("\u200c", "").replace("\u200d", "")
    taka, rupee, dollar, percent = ("টাকা", "রুপি", "ডলার", "শতাংশ") if lang == "bn" else ("टका", "रुपये", "डॉलर", "प्रतिशत")
    for sign, word in (("৳", taka), ("₹", rupee), (r"\$", dollar)):
        t = re.sub(rf"{sign}\s*({NUMBER})(?=\s*{word})", r"\1", t)  # ৳৪৯৯ টাকায়: once is enough
        t = re.sub(rf"{sign}\s*({NUMBER})", rf"\1 {word}", t)
    t = re.sub(rf"({NUMBER})\s*%", rf"\1 {percent}", t)
    t = t.replace("&", " এবং " if lang == "bn" else " और ")
    return re.sub(NUMBER, bn_digits, t) if lang == "bn" else re.sub(r"(?<=\d),(?=\d)", "", t)


# ---------- Bangla

CONS = dict(zip("কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহৎ", "k kʰ ɡ ɡʰ ŋ ʧ ʧʰ ʤ ʤʰ n ʈ ʈʰ ɖ ɖʰ n t tʰ d dʰ n p f b bʰ m ʤ ɾ l ʃ ʃ ʃ h t".split()))
CONS |= {"\u09dc": "ɽ", "\u09dd": "ɽʰ", "\u09df": "j"}
VOWEL = dict(zip("অআইঈউঊঋএঐওঔ", "ɔ a i i u u ɾi e oi o ou".split()))
SIGN = dict(zip("ািীুূৃেৈোৌ", "a i i u u ɾi e oi o ou".split()))

# Words that do not sound as they are written, and the beginnings of words whose vowel the rules cannot know.
BN_WORDS = {
    "এক": "æk", "একজন": "ækʤon", "একবার": "ækbaɾ", "একদম": "ækdom", "একসাথে": "ækʃatʰe", "একসঙ্গে": "ækʃoŋɡe", "একমাত্র": "ækmatɾo",
    "এত": "æto", "এতো": "æto", "এতটা": "ætoʈa", "যত": "ʤɔto", "তত": "tɔto", "কত": "kɔto", "শত": "ʃɔto", "মত": "mɔto", "মতো": "mɔto", "মতন": "mɔton",
    "বড়": "bɔɽo", "ছোট": "ʧʰoʈo", "ভাল": "bʰalo", "কাল": "kal", "আজ": "aʤ", "গত": "ɡɔto", "সব": "ʃɔb", "ঘন": "ɡʰɔno", "নব": "nɔbo", "দৃঢ়": "dɾiɽʰo",
    "কোন": "kon", "কোনো": "kono", "কোনও": "kono", "আরও": "aɾo", "আরো": "aɾo", "কখনো": "kɔkʰono", "কখনও": "kɔkʰono", "এখনো": "ækʰono", "এখনও": "ækʰono",
    "এখনই": "ækʰoni", "এখুনি": "ekʰuni", "আজই": "aʤi", "হল": "holo", "হলো": "holo", "হয়": "hɔj", "হয়ে": "hoje", "হয়েছে": "hojeʧʰe", "নয়": "nɔj", "ছিল": "ʧʰilo",
    "গেল": "ɡælo", "গেলো": "ɡælo", "গেছে": "ɡæʧʰe", "দেয়": "dæj", "নেয়": "næj", "যায়": "ʤaj", "দেন": "dæn", "নেন": "næn", "যেন": "ʤæno", "কেন": "kæno",
    "হচ্ছে": "hoʧʧʰe", "হবে": "hɔbe", "হতে": "hote", "হলে": "hole", "সহ": "ʃɔho", "নতুন": "notun", "মন": "mon", "বন": "bon", "জন": "ʤɔn", "ধন": "dʰon",
    "পরিষ্কার": "poɾiʃkaɾ", "ব্যবসা": "bæbʃa", "অভিজ্ঞতা": "obʰiɡɡota", "বাংলা": "baŋla", "বাংলাদেশ": "baŋladeʃ", "বাঙালি": "baŋali", "রং": "ɾɔŋ", "রঙ": "ɾɔŋ",
    "স্বাধীনতা": "ʃadʰinota", "আহ্বান": "aobʰan", "চিহ্ন": "ʧinno", "ব্রাহ্মণ": "bɾammon", "সন্ধ্যা": "ʃondʰa", "সন্ধ্যায়": "ʃondʰaj", "এবং": "eboŋ", "অ্যাপ": "æp",
    "বিনামূল্যে": "binamulle", "মূল্য": "mullo", "যোগাযোগ": "ʤoɡaʤoɡ", "অন্য": "onno", "জন্য": "ʤonno", "জন্যে": "ʤonne", "ধন্যবাদ": "dʰonnobad", "সত্যি": "ʃotti",
    "লক্ষ": "lokkʰo", "লক্ষ্মী": "lokkʰi", "উদ্বোধন": "udbodʰon", "উদ্বেগ": "udbeɡ", "ব্যক্তি": "bekti", "ব্যতিক্রম": "betikɾom", "ভাই": "bʰai", "ছয়": "ʧʰɔj",
    "এগারো": "æɡaɾo", "একান্ন": "ækanno", "একাত্তর": "ækattoɾ", "একাশি": "ækaʃi", "একানব্বই": "ækanobboi", "একষট্টি": "ækʃoʈʈi", "একচল্লিশ": "ækʧolliʃ",
    "ঊনআশি": "unoaʃi", "অষ্টআশি": "ɔʃʈoaʃi", "দশমিক": "dɔʃomik", "শতাংশ": "ʃɔtaŋʃo", "ডাউনলোড": "ɖaunloɖ", "অনলাইন": "ɔnlain", "অর্ডার": "ɔɾɖaɾ", "অফার": "ɔfaɾ",
}
BN_WORDS = {one_form(k): v for k, v in BN_WORDS.items()}
BN_STARTS = [(re.compile(one_form(a)), b) for a, b in (
    ("এখন", "ækʰon"), ("এমন", "æmon"), ("কেমন", "kæmon"), ("যেমন", "ʤæmon"), ("তেমন", "tæmon"), ("দেখা", "dækʰa"), ("দেখায়", "dækʰaj"), ("দেখতে", "dekʰte"),
    ("খেলা", "kʰæla"), ("মেলা", "mæla"), ("বেলা", "bæla"), ("ফেলা", "fæla"), ("ঠেলা", "ʈʰæla"), ("একট", "ekʈ"), ("রান্নাঘর", "ɾannaɡʰɔɾ"), ("ব্যবহ", "bæboh"), ("নির্ভর", "niɾbʰɔɾ"))]
# The o of these verbs: করব, বলবে, ধরতে. They are written like করা and বলা, which have another vowel.
BN_VERB = re.compile(one_form(r"^([কবধচপমনহসর])([রলড়]?)(ব|বে|বেন|বো|তে|তাম|লে|লেন|লাম|ছে|ছেন|ছি|ছিল|ছিলেন|ছিলাম|েছে|েছেন|েছি|েছিল|েছিলেন|ে)$"))
BN_ENDS = ("গুলোর", "গুলোতে", "গুলোকে", "গুলো", "গুলি", "দের", "টির", "টার", "টিকে", "টাকে", "খানা", "টি", "টা", "কে", "তে", "র", "ই", "ও", "ে", "ের")
# স before these is an s, as in স্টার, স্পষ্ট and স্নান
S_BEFORE = set("টঠতথপফকখনরল")


def units(w):
    """A word in pieces: [consonants, vowel, nasal]. The vowel is None where nothing is written, "" where it is silent."""
    out, i = [], 0
    while i < len(w):
        c = w[i]
        if c in VOWEL:
            i += 1
            if c == "অ" and w[i:i + 3] == "্যা":
                out.append([[], "æ", False])
                i += 3
            else:
                out.append([[], VOWEL[c], False])
        elif c in CONS:
            group = [c]
            i += 1
            while i + 1 < len(w) and w[i] == "্" and w[i + 1] in CONS:
                group.append(w[i + 1])
                i += 2
            vowel = None
            if i < len(w) and w[i] == "্":
                vowel, i = "", i + 1
            elif i < len(w) and w[i] in SIGN:
                vowel, i = SIGN[w[i]], i + 1
            out.append([group, vowel, False])
        elif c == "ঁ" and out:
            out[-1][2] = True
            i += 1
        elif c == "ং":
            out.append([["ং"], "", False])
            i += 1
        elif c == "ঃ":
            if i + 1 < len(w) and w[i + 1] in CONS:  # দুঃখ: the next sound is held
                out.append([["ঃ", w[i + 1]], "", False])
            i += 1
        else:
            i += 1
    return out


def cluster(g, first, nextv):
    """The sounds of consonants written together, whether the vowel after them is raised, and a vowel they bring."""
    if g == ["ং"]:
        return ["ŋ"], False, None
    if g[0] == "ঃ":
        return [CONS[g[1]][0]], False, None
    lead = []
    if g[0] == "র" and len(g) > 1:  # the hook above: it is said before the rest
        lead, g = ["ɾ"], g[1:]
        if g[-1] == "য" and len(g) > 1:
            g = g[:-1]
        elif g == ["য"]:
            return ["ɾ", "ʤ"], False, None
        return lead + cluster(g, True, nextv)[0], False, None
    brings, raised = None, False
    body = list(g)
    if len(body) > 1 and body[-1] == "য":
        body.pop()
        raised = True
        if body == ["হ"]:
            return (["ʤ"] if first else ["ʤ", "ʤʰ"]), True, None
        if first and nextv in ("a", None):
            brings = "æ"
        if not first and len(body) == 1 and body != ["র"]:
            s = CONS[body[0]]
            return [s[0], s], True, brings
    if body[:2] == ["ক", "ষ"]:
        return (["kʰ"] if first else ["k", "kʰ"]) + [CONS[c] for c in body[2:] if c not in "মব"], True, brings
    if body[:2] == ["জ", "ঞ"]:
        return (["ɡ"] if first else ["ɡ", "ɡ"]), True, "æ" if nextv == "a" else brings
    if body[:2] == ["ঙ", "গ"]:
        return ["ŋ", "ɡ"], raised, brings
    if body[0] == "হ" and len(body) > 1 and body[1] in "নণমল":
        s = CONS[body[1]]
        return ([s] if first else [s, s]), raised, brings
    if len(body) > 1 and body[-1] == "ব" and body[-2] not in "মব":
        rest = [CONS[c] for c in body[:-1]]
        if body[-2] == "হ":
            return (["h"] if first else ["b", "bʰ"]), raised, brings
        return (rest if first or len(rest) > 1 else [rest[0][0], rest[0]]), raised, brings
    if len(body) > 1 and body[-1] == "ম" and body[-2] in "শষসতদ":
        rest = [CONS[c] for c in body[:-1]]
        return (rest if first or len(rest) > 1 else [rest[0][0], rest[0]]), raised, brings
    out = []
    for i, c in enumerate(body):
        after = body[i + 1] if i + 1 < len(body) else ""
        out.append("s" if c in "স" and after and after in S_BEFORE else "s" if c == "শ" and after and after in "রলন" else CONS[c])
    return out, raised, brings


def bn_rules(w):
    """One Bangla word from its spelling."""
    u = units(w)
    n = len(u)
    sounds = []
    for i, (g, v, nasal) in enumerate(u):
        cs, raised, brings = cluster(g, i == 0, v) if g else ([], False, None)
        if g == ["\u09df"] and i and u[i - 1][1] == "o" and v in ("a", "e"):
            cs = ["w"]  # খাওয়া
        sounds.append([cs, brings if brings and v in ("a", None) else v, nasal, raised, v is None and not brings])
    has = lambda i: 0 <= i < n and sounds[i][1] not in ("",) and not (sounds[i][4] and sounds[i][1] is None and i in silent)
    silent = set()
    # The vowel that is not written is silent at the end, but not after two consonants or after হ.
    if n > 1 and sounds[-1][4]:
        g = u[-1][0]
        before = u[-2]
        if len(g) == 1 and g[0] != "হ" and before[1] != "" and before[1] not in ("ɾi", "oi", "ou") and not (g[0] == "\u09df" and before[1] == "i"):
            silent.add(n - 1)
    # Inside a word it falls away between two syllables: আপনার is ap-nar, দরকার is dor-kar.
    for i in range(n - 2, 0, -1):
        if sounds[i][4] and len(u[i][0]) == 1 and has(i - 1) and u[i - 1][1] != "" and has(i + 1) and len(u[i + 1][0]) == 1 and u[i][0][0] not in "হ\u09df":
            silent.add(i)
    out = []
    for i, (cs, v, nasal, raised, bare) in enumerate(sounds):
        if i in silent:
            v = ""
        elif v is None:
            after = next((sounds[j] for j in range(i + 1, n) if j not in silent and sounds[j][1] != ""), None)
            lifts = after and (after[1] in ("i", "u", "ɾi", "oi") or after[3])
            v = "o" if i > 0 or lifts or (len(cs) > 1 and u[i][0][:2] == ["প", "র"]) else "ɔ"
        elif v == "ɔ" and i + 1 < n and sounds[i + 1][1] in ("i", "u") and w[:3] not in ("অবি", "অনি", "অতু"):
            v = "o"
        out.append("".join(cs) + v + ("\u0303" if nasal and v else ""))
    return "".join(out)


def bn_word(w):
    if w in BN_WORDS:
        return BN_WORDS[w]
    for start, sound in BN_STARTS:
        m = start.match(w)
        if m:
            rest = w[m.end():]
            lead = SIGN.get(rest[:1], "")
            return sound + lead + bn_rules("আ" + (rest[1:] if lead else rest))[1:]
    m = BN_VERB.match(w)
    if m and (m[2] or m[1] == "হ"):
        s = bn_rules(w)
        return s.replace("ɔ", "o", 1)
    for end in BN_ENDS:  # the same word with an ending, such as বাংলাদেশের
        if w.endswith(end) and w[:-len(end)] in BN_WORDS:
            stem = BN_WORDS[w[:-len(end)]]
            tail = {"র": "ɾ", "ই": "i", "ও": "o", "ে": "e", "ের": "eɾ"}.get(end) or bn_rules(end)
            return stem + tail
    return bn_rules(w)


def stressed(s):
    """Bangla leans on the first syllable of a word."""
    m = re.search("[aeiouæɔ]", s)
    return s[:m.start()] + "ˈ" + s[m.start():] if m else s


def learned(s):
    """The voice learned these sounds from Hindi, where a and e are long and ड़ is written `r.`. It says them best that way."""
    return re.sub("([ae])(?!ː)", r"\1ː", s).replace("ɽʰ", "r.h").replace("ɽ", "r.")


SMALL = set(one_form("ও আর এবং বা যে না কি তো এই সেই তা কে এ সে ই জন্য থেকে দিয়ে করে হয়ে").split())


def bangla(text, english):
    def one(m):
        w = m[0]
        s = bn_word(w)
        return learned(s if w in SMALL else stressed(s))
    return mixed(text, r"[\u0980-\u09ff]+", one, english)


# ---------- both

def hindi(text, espeak, english):
    """espeak-ng writes Hindi the way the voice learned it, so its odd `r.` and `c` stay as they are."""
    return mixed(text, r"[\u0900-\u097f\d]+(?:\s+[\u0900-\u097f\d]+)*", lambda m: espeak(m[0]), english)


def mixed(text, letters, own, english):
    """Each stretch by the rules of its own language, with the signs between them kept."""
    out = []
    for m in re.finditer(rf"(?P<own>{letters})|(?P<en>[A-Za-z][A-Za-z'’\-]*(?:\s+[A-Za-z][A-Za-z'’\-]*)*)|(?P<sign>[.,!?;:…—])|(?P<dash>\s[-–]\s)|(?P<gap>\s+)", text):
        kind = m.lastgroup
        out.append(own(m) if kind == "own" else english(m[0]) if kind == "en" else m[0] if kind == "sign" else " — " if kind == "dash" else " ")
    return re.sub(r"\s+", " ", "".join(out)).strip()


def sounds(text, lang, espeak, english):
    """Each word as it is written, with its sounds: [("৪৯৯", "..."), ...]."""
    read = (lambda t: bangla(t, english)) if lang == "bn" else (lambda t: hindi(t, espeak, english))
    shown = text.split()
    whole = read(spell(text, lang)).split(" ")
    # A number is several spoken words, so each written word is also read by itself to see how many it takes.
    each = [[s for s in read(spell(w, lang)).split(" ") if s] for w in shown]
    if sum(map(len, each)) != len(whole):
        return [(w, " ".join(s)) for w, s in zip(shown, each)]
    out, i = [], 0
    for w, s in zip(shown, each):
        out.append((w, " ".join(whole[i:i + len(s)])))
        i += len(s)
    return out


# The sounds of Bangla in Hindi letters, each vowel first by itself and then after a consonant.
DEVA = dict(zip("k kʰ ɡ ɡʰ ŋ ʧ ʧʰ ʤ ʤʰ ʈ ʈʰ ɖ ɖʰ t tʰ d dʰ n p pʰ f b bʰ m ɾ l ʃ s h ɽ ɽʰ j w".split(), "क ख ग घ ङ च छ ज झ ट ठ ड ढ त थ द ध न प फ फ़ ब भ म र ल श स ह ड़ ढ़ य व".split()))
DEVA_VOWEL = {"a": "आा", "i": "इि", "u": "उु", "e": "एे", "o": "ओो", "ɔ": "ऑॉ", "æ": "ऐै"}


def deva(p):
    out, before = [], ""
    for t in re.findall(r"[kɡʧʤʈɖtdpbɽ]ʰ|.", p.replace("ˈ", ""), re.S):
        if t in DEVA:
            out.append(("्" if before == "c" else "") + DEVA[t])
            before = "c"
        elif t in DEVA_VOWEL:
            out.append(DEVA_VOWEL[t][before == "c"])
            before = "v"
        else:
            out.append("ँ" if t == "\u0303" else t)
            before = before if t == "\u0303" else ""
    s = re.sub("ङ्?", "ं", "".join(out))
    s = s[:2] + s[2:].replace("्", "")  # inside a word Hindi writes no joiner where a vowel is silent, and the voice reads it better so
    return re.sub(r"ि(?![\u0900-\u097f])", "ी", s)


def in_hindi(text, english):
    """Bangla for a voice that reads Hindi: [(written word, the same sounds in Hindi letters)]."""
    def one(w):
        return mixed(spell(w, "bn"), r"[\u0980-\u09ff]+", lambda m: deva(bn_word(m[0])), lambda e: e)
    return [(w, one(w)) for w in text.split()]


def spoken(text, lang):
    """Hindi words with the signs of prices and shares written out."""
    whole = spell(text, lang)
    each = [(w, spell(w, lang)) for w in text.split()]
    return each if " ".join(s for _, s in each).split() == whole.split() else [(w, w) for w in whole.split()]


def language(text):
    """`bn` or `hi` by the letters, or nothing."""
    bn, hi = len(re.findall(r"[\u0985-\u09b9]", text)), len(re.findall(r"[\u0904-\u0939]", text))
    return "bn" if bn and bn >= hi else "hi" if hi else ""
