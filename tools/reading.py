"""How Bangla and Hindi are read: python3 tools/reading.py. Needs nothing but Python, because files/indic.py is only rules."""
import pathlib, sys, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "files"))
sys.dont_write_bytecode = True
import indic

WORDS = """আপনার apnaɾ|রান্নাঘরে ɾannaɡʰɔɾe|তাজা taʤa|তুলসী tulʃi|আমরা amɾa|প্রতিদিন pɾotidin|সকালে ʃɔkale|খাবার kʰabaɾ|তৈরি toiɾi|করি koɾi|শুধু ʃudʰu|মাত্র matɾo
টাকায় ʈakaj|করুন koɾun|বাংলাদেশের baŋladeʃeɾ|সেরা ʃeɾa|কফি kofi|ঢাকায় ɖʰakaj|চাঁদ ʧãd|বিজ্ঞান biɡɡæn|আত্মা atta|দেখা dækʰa|ঝড় ʤʰɔɽ|ঘর ɡʰɔɾ|খাওয়া kʰaowa|ছবি ʧʰobi
গরম ɡɔɾom|কলম kɔlom|খবর kʰɔboɾ|সহজ ʃɔhoʤ|দরকার dɔɾkaɾ|করবেন koɾben|করতে koɾte|বলতে bolte|করা kɔɾa|বিশ্ব biʃʃo|প্রথম pɾotʰom|ব্যবহার bæbohaɾ|জন্ম ʤɔnmo
দুঃখ dukkʰo|পরীক্ষা poɾikkʰa|স্কুল skul|স্টার sʈaɾ|সুন্দর ʃundoɾ|পছন্দ pɔʧʰondo|ভালোবাসা bʰalobaʃa|মানুষ manuʃ|সময় ʃɔmoj|ছাড় ʧʰaɽ|বছর bɔʧʰoɾ|শহর ʃɔhoɾ
প্রিয় pɾijo|বন্ধু bondʰu|অনেক ɔnek|স্বপ্ন ʃɔpno|কেমন kæmon|একটু ekʈu|ব্যবসার bæbʃaɾ|এখন ækʰon"""
bad = []


def same(what, got, want):
    if unicodedata.normalize("NFD", got) != unicodedata.normalize("NFD", want):
        bad.append(f"{what}: {got} instead of {want}")


for pair in WORDS.replace("\n", "|").split("|"):
    word, want = pair.split()
    same(word, indic.bn_word(indic.one_form(word)), want)
same("price", indic.spell("মাত্র ৳৪৯৯, ২৫% ছাড়!", "bn"), indic.one_form("মাত্র চারশো নিরানব্বই টাকা, পঁচিশ শতাংশ ছাড়!"))
same("price said twice", indic.spell("৳৪৯৯ টাকায়", "bn"), indic.one_form("চারশো নিরানব্বই টাকায়"))
same("decimal", indic.spell("2.5", "bn"), "দুই দশমিক পাঁচ")
same("lakh", indic.spell("1,25,000", "bn"), "এক লাখ পঁচিশ হাজার")
same("telephone", indic.spell("01712345678", "bn").split()[0], "শূন্য")
same("rupees", indic.spell("₹1,499 में 25%।", "hi"), "1499 रुपये में 25 प्रतिशत.")
same("full stop", indic.spell("এক। দুই।", "bn"), "এক. দুই.")
same("language", "".join(map(indic.language, ("বাংলা app", "हिन्दी", "English"))), "bnhi")
same("in Hindi letters", " ".join(s for _, s in indic.in_hindi("আমরা app।", lambda e: e)), "आमरा app.")
said = indic.sounds("মাত্র ৪৯৯ টাকা", "bn", None, lambda e: e)
same("words kept", " ".join(w for w, _ in said), "মাত্র ৪৯৯ টাকা")
print("\n".join(bad) if bad else "Bangla and Hindi are read right.")
sys.exit(bool(bad))
