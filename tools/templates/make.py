"""Writes files/templates.json, and a finished example video of every template.

    python3 tools/templates/make.py                     writes files/templates.json
    python3 tools/templates/make.py --examples FOLDER   also makes a project per template in FOLDER, filled with sample facts

A template is a project whose words have [Fact] in them. `facts` lists what the person is asked for: the name, what to write,
and the sample used in the example video and the preview. Nothing from the samples gets into a person's own video.
"""
import json, re, sys, pathlib, shutil
here = pathlib.Path(__file__).resolve().parent
root = here.parent.parent

def brand(background, text, accent, ground, font="Bricolage Grotesque", body="DM Sans"):
    return {"background": background, "text": text, "accent": accent, "font": font, "bodyFont": body, "logo": "", "ground": ground}
def scene(id, layout, say="", tone="", media="", items=None, data=None, duration=None, transition=None, **text):
    s = {"id": id, "layout": layout, "say": say, "media": media, "text": text}
    if tone: s["tone"] = tone
    if items: s["items"] = items
    if data: s["data"] = data
    if duration: s["duration"] = duration
    if transition: s["transition"] = transition
    return s

templates = [
 dict(id="offer", group="Sell", title="Limited offer", about="A sale with an end date",
  facts=[("Discount", "How much they save", "30% off"), ("Product", "What is on sale", "Desk plants"), ("Benefit", "Why they want it, in a few words", "Hard to kill, easy to love"),
         ("Price", "The price now", "$19"), ("Included 1", "First thing they get", "Ceramic pot"), ("Included 2", "Second thing", "Care card"), ("Included 3", "Third thing", "Free delivery"),
         ("End", "The last day", "Sunday"), ("Contact", "Website or phone", "yourshop.com")],
  brand=brand("#ffd23f", "#1b1a17", "#d7263d", "rays"), voice="af_bella", transition="slide", captions={"style": "box"}, pictures={"product": "plants.jpg"},
  scenes=[
   scene("hook", "words", "[Product]. [Discount], until [End].", tone="accent", title="[Discount] [Product]", highlight="[Discount]"),
   scene("product", "product", "[Benefit]. Now only [Price].", title="[Product]", subtitle="[Benefit]", price="[Price]"),
   scene("included", "steps", "What you get: [Included 1], [Included 2], and [Included 3].", title="What you get", items=["[Included 1] | | gift", "[Included 2] | | heart", "[Included 3] | | check"]),
   scene("end", "words", "But only until [End].", tone="ink", title="Ends [End]", highlight="[End]"),
   scene("action", "cta", "Order yours today.", title="Get yours today", button="Order now", contact="[Contact]", duration=2.8)]),

 dict(id="before-after", group="Build trust", title="Before and after", about="Show the change, then how you did it",
  facts=[("Result", "What changed, in a few words", "Same kitchen, better photo"), ("Service", "What you do", "Photo editing for listings"), ("Step 1", "What the customer does first", "Send your photos"), ("Step 2", "What you do", "We fix light and lines"),
         ("Step 3", "How it ends", "Ready to publish"), ("Time", "How long it takes", "24 hours"), ("Contact", "Website or phone", "yourstudio.com")],
  brand=brand("#f3efe6", "#14231f", "#0b7a5e", "rings"), voice="am_michael", transition="wipe", captions={"style": "box"}, pictures={"hook": "kitchen.jpg"}, before={"hook": "kitchen-before.jpg"},
  scenes=[
   scene("hook", "before-after", "Look at this. [Result].", title="[Result]", before="Before", after="After", duration=5),
   scene("service", "words", "That is [Service].", tone="accent", title="[Service]"),
   scene("steps", "steps", "[Step 1]. [Step 2]. [Step 3].", title="How it works", items=["[Step 1]", "[Step 2]", "[Step 3]"]),
   scene("time", "numbers", "All of it in [Time].", tone="ink", items=["[Time] | from start to finish"]),
   scene("action", "cta", "Send us yours.", title="Your turn", button="Get started", contact="[Contact]", duration=2.8)]),

 dict(id="myth", group="Get followers", title="Myth or fact", about="Three things people believe, and the truth",
  facts=[("Topic", "What it is about", "Coffee"), ("Myth 1", "Something people wrongly believe", "Dark roast has more caffeine"), ("Truth 1", "What is true", "Light and dark are about the same"),
         ("Myth 2", "Another wrong belief", "Beans belong in the fridge"), ("Truth 2", "What is true", "They pick up damp and smells"), ("Fact", "Something surprising that is true", "Coffee beans are seeds"), ("Why", "A few words about it", "They grow inside a small fruit"), ("Page", "Your name on social media", "@yourcafe")],
  brand=brand("#2b1055", "#fff4fb", "#ff5fa2", "dots"), voice="am_fenrir", transition="rise", captions={"style": "plain"},
  scenes=[
   scene("hook", "words", "[Topic]. Myth, or fact?", tone="accent", title="[Topic] myth or fact?", highlight="fact?"),
   scene("one", "verdict", "[Myth 1]. Myth! [Truth 1].", title="[Myth 1]", stamp="Myth", subtitle="[Truth 1]"),
   scene("two", "verdict", "[Myth 2]. Myth! [Truth 2].", title="[Myth 2]", stamp="Myth", subtitle="[Truth 2]"),
   scene("three", "verdict", "[Fact]. Fact! [Why].", title="[Fact]", stamp="Fact", subtitle="[Why]"),
   scene("action", "cta", "How many did you know? Follow for more.", title="How many did you know?", button="Follow for more", contact="[Page]", duration=2.8)]),

 dict(id="dish", group="Local business", title="Dish of the week", about="A plate, what is in it, where to eat it",
  facts=[("Dish", "Its name", "Mushroom pappardelle"), ("Part 1", "Something good in it", "Fresh pasta"), ("Part 2", "Another", "Crispy sage"), ("Part 3", "One more", "Wild mushrooms"), ("Price", "What it costs", "$17"),
         ("Place", "The restaurant", "Your restaurant"), ("Address", "Street and number", "12 Harbour Street"), ("Hours", "When it is open", "Every day, 12 to 22")],
  brand=brand("#1d2b1f", "#fbf3e1", "#f2a33a", "", font="Gloock"), voice="bf_emma", transition="fade", captions={"style": "plain"}, pictures={"hook": "pasta.jpg", "parts": "pasta.jpg", "price": "pasta.jpg"},
  scenes=[
   scene("hook", "words", "This week: [Dish].", title="[Dish]", subtitle="This week only"),
   scene("parts", "labels", "[Part 1], [Part 2], and [Part 3].", title="What is in it", items=["[Part 1] | 26 | 33", "[Part 2] | 76 | 42", "[Part 3] | 42 | 58"]),
   scene("price", "product", "All of that for [Price].", title="[Dish]", price="[Price]"),
   scene("place", "place", "Find us at [Address]. [Hours].", title="[Place]", address="[Address]", hours="[Hours]")]),

 dict(id="results", group="Agency", title="Monthly results", about="What happened this month, in numbers a client enjoys",
  facts=[("Client", "Who it is for", "Harbour Bikes"), ("Month", "Which month", "May"), ("Measure", "What the chart counts", "Website visits"), ("Growth", "The change", "+64%"), ("Month 1", "First month and its number", "Feb | 5200"), ("Month 2", "Second", "Mar | 6100"), ("Month 3", "Third", "Apr | 6900"), ("Month 4", "This month", "May | 8500"),
         ("Number 1", "A result and what it is", "312 | new enquiries"), ("Number 2", "Another", "48 | bike rentals booked"), ("Number 3", "One more", "4.8 | average review"), ("Next 1", "First plan for next month", "Two new landing pages"), ("Next 2", "Second plan", "Weekly short videos"), ("Next 3", "Third plan", "Ask riders for reviews"), ("Agency", "Your name", "Your agency")],
  brand=brand("#0d1526", "#f2f6ff", "#b8f34a", "grid"), voice="af_heart", transition="slide", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "[Client], here is your [Month].", tone="accent", title="[Client] in [Month]", highlight="[Month]"),
   scene("chart", "chart", "[Measure]: [Growth].", title="[Measure]", number="[Growth]", items=["[Month 1]", "[Month 2]", "[Month 3]", "[Month 4]"], duration=5),
   scene("numbers", "numbers", "And what came out of it.", title="What came of it", items=["[Number 1]", "[Number 2]", "[Number 3]"], duration=4.5),
   scene("next", "steps", "Next: [Next 1]. [Next 2]. And [Next 3].", title="Next month", items=["[Next 1]", "[Next 2]", "[Next 3]"]),
   scene("end", "cta", "Questions? Just reply.", tone="ink", title="Questions? Just reply", contact="[Agency]", duration=2.8)]),

 dict(id="explainer", group="Explain", title="Explainer", about="The problem, your answer, how it works",
  facts=[("Problem", "What goes wrong today", "Missed calls are missed bookings"), ("Answer", "What you offer", "Your own booking page"), ("In short", "How it helps, in a few words", "Customers book while you work"), ("Screen", "What the screen is called", "Book a visit"), ("Screen 1", "A line on it and a detail", "Haircut | 45 min"), ("Screen 2", "Another", "Tuesday 14:30 | Free"), ("Screen 3", "One more", "Reminder | Sent the day before"),
         ("Screen button", "The button on it", "Confirm"), ("Step 1", "How to start", "Add your services"), ("Step 2", "Then", "Share the link"), ("Step 3", "And last", "Watch the calendar fill"), ("Contact", "Website or phone", "yourcompany.com")],
  brand=brand("#eaf0ff", "#131a3a", "#3d5afe", "blobs"), voice="af_heart", transition="slide", captions={"style": "box"},
  scenes=[
   scene("problem", "words", "[Problem].", tone="ink", title="[Problem]"),
   scene("answer", "idea", "There is a better way. [Answer].", title="[Answer]", icon="bulb"),
   scene("look", "phone", "[In short].", title="[In short]", screen="[Screen]", button="[Screen button]", items=["[Screen 1] | check", "[Screen 2] | calendar", "[Screen 3] | bell"], duration=5),
   scene("steps", "steps", "[Step 1]. [Step 2]. And [Step 3].", title="Three steps", items=["[Step 1]", "[Step 2]", "[Step 3]"]),
   scene("action", "cta", "Try it today.", tone="accent", title="Try it today", button="Get started", contact="[Contact]", duration=2.8)]),

 dict(id="loop-offer", group="Loop", title="Offer loop", about="Plays round and round, for ads and shop screens", loop=True,
  facts=[("Offer", "Two or three words", "2 for 1"), ("Product", "What it is for", "Ramen Monday"), ("Terms", "When, or for whom", "Every Monday"), ("Price", "What it costs", "$14")],
  brand=brand("#e4331d", "#fff1dc", "#ffc83a", "stripes"), voice="af_bella", transition="slide", captions={"on": False}, pictures={"product": "ramen.jpg"},
  scenes=[
   scene("offer", "rows", title="[Offer]", subtitle="[Terms]", rows="[Product]", duration=4),
   scene("product", "product", title="[Product]", price="[Price]", duration=4)]),
]

def project(t):
    p = {"brief": "\n".join(f"{n}: " for n, _, _ in t["facts"]), "brand": t["brand"], "voice": {"engine": "fast", "name": t["voice"], "speed": 1}, "transition": t["transition"], "captions": t["captions"]}
    if t.get("loop"): p["loop"] = True
    p["scenes"] = t["scenes"]
    return p
def fill(v, facts):
    if isinstance(v, str): return re.sub(r"\[([^\]]+)\]", lambda m: facts[m.group(1)], v)
    if isinstance(v, list): return [fill(x, facts) for x in v]
    if isinstance(v, dict): return {k: fill(x, facts) for k, x in v.items()}
    return v
for t in templates:
    known = {n for n, _, _ in t["facts"]}
    used = set(re.findall(r"\[([A-Z][^\[\]\"{]*)\]", json.dumps(t["scenes"])))
    assert used == known, (t["id"], used ^ known)

out = [{"id": t["id"], "group": t["group"], "title": t["title"], "about": t["about"], "facts": [{"name": n, "ask": a, "sample": s} for n, a, s in t["facts"]], "project": project(t)} for t in templates]
(root / "files/templates.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(len(out), "templates")

if "--examples" in sys.argv:
    to = pathlib.Path(sys.argv[sys.argv.index("--examples") + 1])
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for t in templates:
        if only and t["id"] not in only: continue
        d = to / t["id"]
        (d / "assets").mkdir(parents=True, exist_ok=True)
        old = json.loads((d / "project.json").read_text()) if (d / "project.json").exists() else {}
        p = {"name": t["title"], "format": sys.argv[sys.argv.index("--format") + 1] if "--format" in sys.argv else "9:16", "fps": 30, **fill(project(t), {n: s for n, _, s in t["facts"]})}
        if "music" in old: p["music"] = old["music"]
        for s in p["scenes"]:
            for field, key in (("pictures", "media"), ("before", "before")):
                f = t.get(field, {}).get(s["id"])
                if not f: continue
                shutil.copy(here / "pictures" / f, d / "assets" / f)
                if key == "media": s["media"] = "assets/" + f
                else: s.setdefault("data", {})["before"] = "assets/" + f
        (d / "project.json").write_text(json.dumps(p, indent=1, ensure_ascii=False))
