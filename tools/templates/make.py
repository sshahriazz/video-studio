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
def scene(id, layout, say="", tone="", media="", items=None, data=None, duration=None, transition=None, fx=None, objects=None, other=None, **text):
    s = {"id": id, "layout": layout, "say": say, "media": media, "text": text}
    if tone: s["tone"] = tone
    if items: s["items"] = items
    if data: s["data"] = data
    if duration: s["duration"] = duration
    if transition: s["transition"] = transition
    if fx: s["fx"] = fx
    if objects: s["objects"] = objects
    if other: s["in"] = other  # what differs in another format
    return s

# What is added to a scene besides its layout. `behind` puts it beneath the words.
def thing(id, type, x=0, y=0, **k): return {"id": id, "type": type, "x": x, "y": y, **k}
def shape(id, kind, x, y, w, color="accent", **k): return thing(id, "shape", x, y, shape=kind, w=w, color=color, **k)
def words(id, text, x, y, size, **k): return thing(id, "text", x, y, text=text, size=size, **k)
def icon(id, kind, x, y, w, color="accent", **k): return thing(id, "icon", x, y, shape=kind, w=w, color=color, **k)
def line(id, points, **k): return thing(id, "line", points=points, **k)
def pieces(kind, amount, color, **k): return thing(kind, "pieces", shape=kind, amount=amount, color=color, **k)
def number(n, color="accent", part=16): return words("number", str(n), 0, -4, 112, color=f"{color}/{part}", behind=True, arrive="zoom", by="all", stay="float", stayMuch=0.5)
def beside(x, y, *ids): return {"16:9": {"objects": {i: {"x": x, "y": y} for i in ids}}}
def under(y=19, color="accent", **k): return line("under", [[-32, y], [-12, y - 2.5], [10, y + 1], [32, y - 2.5]], wide=1.5, bend=True, color=color, arrive="draw", arriveAt=0.7, arriveLen=0.7, **k)
# A drawn arrow to the button of the last scene. The button is narrower in the wider formats.
def arrow(color="accent"): return line("arrow", [[-40, 19], [-44, 8], [-30, 1]], wide=1.3, bend=True, ends="arrow", color=color, arrive="draw", arriveAt=0.9, arriveLen=0.6)
ARROW = {"1:1": {"objects": {"arrow": {"points": [[-36, 24], [-38, 12], [-26, 5]]}}}, "4:5": {"objects": {"arrow": {"points": [[-38, 22], [-41, 10], [-29, 3]]}}}, "16:9": {"objects": {"arrow": {"points": [[-22, 24], [-24, 12], [-14, 5]]}}}}
COMIC = {"color": "linear(180, #fff06a, #ff9f1a)", "outline": [{"color": "#1a1a1a", "wide": 0.6}], "depth": 1.6, "depthTurn": 140, "depthColor": "#1a1a1a"}
CHROME = {"color": "linear(180, #ffffff 0%, #9fb4c8 45%, #2b3a4a 50%, #dfe9f2 62%, #ffffff 100%)", "shine": 0.7}

templates = [
 dict(id="offer", group="Sell", title="Limited offer", about="A sale with an end date",
  facts=[("Discount", "How much they save", "30% off"), ("Product", "What is on sale", "Desk plants"), ("Benefit", "Why they want it, in a few words", "Hard to kill, easy to love"),
         ("Price", "The price now", "$19"), ("Included 1", "First thing they get", "Ceramic pot"), ("Included 2", "Second thing", "Care card"), ("Included 3", "Third thing", "Free delivery"),
         ("End", "The last day", "Sunday"), ("Contact", "Website or phone", "yourshop.com")],
  brand=brand("#ffd23f", "#1b1a17", "#d7263d", "rays", font="Titan One", body="Poppins"), voice="af_bella", transition="slide", captions={"style": "box"}, pictures={"product": "plants.jpg"},
  scenes=[
   scene("hook", "words", "[Product]. [Discount], until [End].", tone="accent", title="[Discount] [Product]", fx={"text.title": {**COMIC, "arrive": "bounce", "stay": "beat", "stayMuch": 0.35}}, objects=[shape("bang", "burst", 0, -4, 118, "#ffffff/18", sides=18, behind=True, stay="spin", stayLen=24)]),
   scene("product", "product", "[Benefit]. Now only [Price].", title="[Product]", subtitle="[Benefit]", price="[Price]", fx={"text.title": {"color": "accent", "outline": [{"color": "#ffffff", "wide": 1}], "shadow": 0.4}}, objects=[pieces("sparkles", 16, "#ffffff", size=5)]),
   scene("included", "steps", "What you get: [Included 1], [Included 2], and [Included 3].", title="What you get", items=["[Included 1] | | gift", "[Included 2] | | heart", "[Included 3] | | check"], fx={"text.title": {"depth": 1.4, "depthTurn": 135, "depthColor": "accent", "color": "#ffffff", "outline": [{"color": "text", "wide": 0.5}]}}),
   scene("end", "words", "But only until [End].", tone="ink", title="Ends [End]", fx={"text.title": {"color": "linear(180, #ffe14d, #ff7a1a)", "glow": 0.5, "glowColor": "#ff5a1a", "stay": "pulse", "stayMuch": 0.6}}, objects=[icon("tick", "clock", 0, -3, 112, color="#ffffff/12", behind=True, arrive="draw", arriveLen=1, stay="swing", stayMuch=0.6)]),
   scene("action", "cta", "Order yours today.", title="Get yours today", button="Order now", contact="[Contact]", duration=2.8, fx={"text.title": {"color": "#ffffff", "outline": [{"color": "text", "wide": 0.6}], "depth": 1.4, "depthTurn": 140, "depthColor": "accent"}}, objects=[arrow("text"), pieces("confetti", 46, "accent, #ffffff, #1b1a17", size=4, behind=True)], other=ARROW)]),

 dict(id="before-after", group="Build trust", title="Before and after", about="Show the change, then how you did it",
  facts=[("Result", "What changed, in a few words", "Same kitchen, better photo"), ("Service", "What you do", "Photo editing for listings"), ("Step 1", "What the customer does first", "Send your photos"), ("Step 2", "What you do", "We fix light and lines"),
         ("Step 3", "How it ends", "Ready to publish"), ("Time", "How long it takes", "24 hours"), ("Contact", "Website or phone", "yourstudio.com")],
  brand=brand("#f3efe6", "#14231f", "#0b7a5e", "rings", font="Archivo Black"), voice="am_michael", transition="wipe", captions={"style": "box"}, pictures={"hook": "kitchen.jpg"}, before={"hook": "kitchen-before.jpg"},
  scenes=[
   scene("hook", "before-after", "Look at this. [Result].", title="[Result]", before="Before", after="After", duration=5, fx={"text.title": {"color": "#ffffff", "outline": [{"color": "#14231f", "wide": 0.5}], "depth": 1.2, "depthTurn": 135, "depthColor": "#14231f"}}, objects=[{**pieces("sparkles", 20, "#ffffff, #d9fff1", size=5), "from": 2.4}]),
   scene("service", "words", "That is [Service].", tone="accent", title="[Service]", fx={"text.title": {"depth": 14, "depthTurn": 135, "depthColor": "#08604a", "arrive": "swing"}}),
   scene("steps", "steps", "[Step 1]. [Step 2]. [Step 3].", title="How it works", items=["[Step 1] | | photo", "[Step 2] | | bulb", "[Step 3] | | check"], fx={"text.title": {"color": "accent"}}),
   scene("time", "numbers", "All of it in [Time].", tone="ink", items=["[Time] | from start to finish"], objects=[icon("clock", "clock", 18, 20, 92, color="accent/45", behind=True, arrive="draw", arriveLen=1.1, stay="wiggle", stayMuch=0.3)]),
   scene("action", "cta", "Send us yours.", title="Your turn", button="Get started", contact="[Contact]", duration=2.8, fx={"text.title": {"color": "linear(100, #0b7a5e, #14b88a)", "arrive": "blur"}}, objects=[arrow(), shape("spark", "sparkle", 34, -22, 13, "#14b88a", arrive="pop", arriveAt=0.5, stay="pulse"), shape("spark-2", "sparkle", -36, -28, 8, arrive="pop", arriveAt=0.7, stay="pulse", stayLen=1.4)], other=ARROW)]),

 dict(id="myth", group="Get followers", title="Myth or fact", about="Three things people believe, and the truth",
  facts=[("Topic", "What it is about", "Coffee"), ("Myth 1", "Something people wrongly believe", "Dark roast has more caffeine"), ("Truth 1", "What is true", "Light and dark are about the same"),
         ("Myth 2", "Another wrong belief", "Beans belong in the fridge"), ("Truth 2", "What is true", "They pick up damp and smells"), ("Fact", "Something surprising that is true", "Coffee beans are seeds"), ("Why", "A few words about it", "They grow inside a small fruit"), ("Page", "Your name on social media", "@yourcafe")],
  brand=brand("#2b1055", "#fff4fb", "#ff5fa2", "dots", font="Bangers", body="Poppins"), voice="am_fenrir", transition="rise", captions={"style": "brand"},
  scenes=[
   scene("hook", "words", "[Topic]. Myth, or fact?", tone="accent", title="[Topic] myth or fact?", fx={"text.title": {"color": "dots(1.6, #ffe14d, #ff9f1a)", "outline": [{"color": "#2b1055", "wide": 0.7}], "depth": 1.8, "depthTurn": 140, "depthColor": "#2b1055", "arrive": "pop"}}, objects=[words("q", "?", 0, -4, 150, color="#ffffff/22", behind=True, turn=10, stay="swing")]),
   scene("one", "verdict", "[Myth 1]. Myth! [Truth 1].", title="[Myth 1]", stamp="Myth", subtitle="[Truth 1]", objects=[shape("pow", "burst", 29, -40, 30, "#ffe14d", sides=14, behind=True, arrive="spin", stay="wiggle"), words("n1", "1", 29, -41.5, 13, color="#2b1055", turn=8, arrive="pop", arriveAt=0.2)], other=beside(34, -26, "pow", "n1")),
   scene("two", "verdict", "[Myth 2]. Myth! [Truth 2].", title="[Myth 2]", stamp="Myth", subtitle="[Truth 2]", objects=[shape("pow", "burst", 29, -40, 30, "#5ce1e6", sides=14, behind=True, arrive="spin", stay="wiggle"), words("n2", "2", 29, -41.5, 13, color="#2b1055", turn=8, arrive="pop", arriveAt=0.2)], other=beside(34, -26, "pow", "n2")),
   scene("three", "verdict", "[Fact]. Fact! [Why].", title="[Fact]", stamp="Fact", subtitle="[Why]", objects=[shape("pow", "burst", 29, -40, 30, "#9be15d", sides=14, behind=True, arrive="spin", stay="wiggle"), words("n3", "3", 29, -41.5, 13, color="#2b1055", turn=8, arrive="pop", arriveAt=0.2), pieces("sparkles", 22, "#ffe14d, #ffffff", size=5)], other=beside(34, -26, "pow", "n3")),
   scene("action", "cta", "How many did you know? Follow for more.", title="How many did you know?", button="Follow for more", contact="[Page]", duration=2.8, fx={"text.title": {"color": "linear(180, #fff06a, #ff8ac2)", "outline": [{"color": "#2b1055", "wide": 0.5}], "depth": 1.4, "depthTurn": 140, "depthColor": "accent"}}, objects=[arrow("#ffe14d")], other=ARROW)]),

 dict(id="dish", group="Local business", title="Dish of the week", about="A plate, what is in it, where to eat it",
  facts=[("Dish", "Its name", "Mushroom pappardelle"), ("Part 1", "Something good in it", "Fresh pasta"), ("Part 2", "Another", "Crispy sage"), ("Part 3", "One more", "Wild mushrooms"), ("Price", "What it costs", "$17"),
         ("Place", "The restaurant", "Your restaurant"), ("Address", "Street and number", "12 Harbour Street"), ("Hours", "When it is open", "Every day, 12 to 22")],
  brand=brand("#1d2b1f", "#fbf3e1", "#f2a33a", "", font="Gloock"), voice="bf_emma", transition="fade", captions={"style": "word"}, pictures={"hook": "pasta.jpg", "parts": "pasta.jpg", "price": "pasta.jpg"},
  scenes=[
   scene("hook", "title", "This week: [Dish].", title="[Dish]", fx={"text.title": {"color": "#fff6d8", "outline": [{"color": "#1d2b1f", "wide": 0.35}], "depth": 1.2, "depthTurn": 135, "depthColor": "#1d2b1f", "shadow": 0.8, "arrive": "blur", "by": "letters"}}, objects=[shape("seal", "flower", 27, -33, 33, "accent", arrive="spin", stay="spin", stayLen=18), words("round", "This week", 27, -33, 7, w=22, color="#1d2b1f", turn=-10, by="all", arrive="pop", arriveAt=0.3)], other={f: {"objects": {"seal": {"x": x, "y": -37, "w": 25}, "round": {"x": x, "y": -37, "size": 5.4}}} for f, x in (("1:1", 36), ("4:5", 33))}),
   scene("parts", "labels", "[Part 1], [Part 2], and [Part 3].", title="What is in it", items=["[Part 1] | 26 | 33", "[Part 2] | 76 | 42", "[Part 3] | 42 | 58"], fx={"text.title": {"shadow": 1}}),
   scene("price", "product", "All of that for [Price].", title="[Dish]", price="[Price]", fx={"text.title": {"color": "linear(180, #fff6d8, #f2a33a)"}}, objects=[pieces("sparkles", 16, "accent, #fff6d8", size=4)]),
   scene("place", "place", "Find us at [Address]. [Hours].", title="[Place]", address="[Address]", hours="[Hours]")]),

 dict(id="results", group="Agency", title="Monthly results", about="What happened this month, in numbers a client enjoys",
  facts=[("Client", "Who it is for", "Harbour Bikes"), ("Month", "Which month", "May"), ("Measure", "What the chart counts", "Website visits"), ("Growth", "The change", "+64%"), ("Month 1", "First month and its number", "Feb | 5200"), ("Month 2", "Second", "Mar | 6100"), ("Month 3", "Third", "Apr | 6900"), ("Month 4", "This month", "May | 8500"),
         ("Number 1", "A result and what it is", "312 | new enquiries"), ("Number 2", "Another", "48 | bike rentals booked"), ("Number 3", "One more", "4.8 | average review"), ("Next 1", "First plan for next month", "Two new landing pages"), ("Next 2", "Second plan", "Weekly short videos"), ("Next 3", "Third plan", "Ask riders for reviews"), ("Agency", "Your name", "Your agency")],
  brand=brand("#0d1526", "#f2f6ff", "#b8f34a", "grid", font="Righteous", body="Poppins"), voice="af_heart", transition="slide", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "[Client], here is your [Month].", tone="accent", title="[Client] in [Month]", fx={"text.title": {"depth": 12, "depthTurn": 135, "depthColor": "#86bd24", "arrive": "swing"}}, objects=[icon("rise", "up", 0, -4, 124, color="#0d1526/10", behind=True, arrive="draw", arriveLen=1.2, stay="float")]),
   scene("chart", "chart", "[Measure]: [Growth].", title="[Measure]", number="[Growth]", items=["[Month 1]", "[Month 2]", "[Month 3]", "[Month 4]"], duration=5, fx={"text.number": {"color": "linear(100, #b8f34a, #4de0c8)", "glow": 0.45, "glowColor": "accent"}}),
   scene("numbers", "numbers", "And what came out of it.", title="What came of it", items=["[Number 1]", "[Number 2]", "[Number 3]"], duration=4.5, objects=[pieces("bubbles", 16, "accent/30", size=6, behind=True)]),
   scene("next", "steps", "Next: [Next 1]. [Next 2]. And [Next 3].", title="Next month", items=["[Next 1]", "[Next 2]", "[Next 3]"], fx={"text.title": {"color": "linear(100, #b8f34a, #4de0c8)"}}),
   scene("end", "cta", "Questions? Just reply.", tone="ink", title="Questions? Just reply", contact="[Agency]", duration=2.8, objects=[icon("talk", "chat", 0, -2, 104, color="accent/45", behind=True, arrive="draw", arriveLen=0.9, stay="wiggle", stayMuch=0.3)])]),

 dict(id="explainer", group="Explain", title="Explainer", about="The problem, your answer, how it works",
  facts=[("Problem", "What goes wrong today", "Missed calls are missed bookings"), ("Answer", "What you offer", "Your own booking page"), ("In short", "How it helps, in a few words", "Customers book while you work"), ("Screen", "What the screen is called", "Book a visit"), ("Screen 1", "A line on it and a detail", "Haircut | 45 min"), ("Screen 2", "Another", "Tuesday 14:30 | Free"), ("Screen 3", "One more", "Reminder | Sent the day before"),
         ("Screen button", "The button on it", "Confirm"), ("Step 1", "How to start", "Add your services"), ("Step 2", "Then", "Share the link"), ("Step 3", "And last", "Watch the calendar fill"), ("Contact", "Website or phone", "yourcompany.com")],
  brand=brand("#eaf0ff", "#131a3a", "#3d5afe", "blobs", font="Poppins", body="Poppins"), voice="af_heart", transition="slide", captions={"style": "box"},
  scenes=[
   scene("problem", "words", "[Problem].", tone="ink", title="[Problem]", fx={"text.title": {"glitch": 0.45}}, objects=[icon("worry", "phone", 0, -4, 108, color="#ff6b6b/30", behind=True, arrive="draw", arriveLen=1, stay="wiggle", stayMuch=1.2, stayLen=0.9)]),
   scene("answer", "idea", "There is a better way. [Answer].", title="[Answer]", icon="bulb", fx={"text.title": {"color": "linear(100, #3d5afe, #a23dfe)"}}, objects=[pieces("sparkles", 20, "#3d5afe, #ffb02e", size=5, behind=True)]),
   scene("look", "phone", "[In short].", title="[In short]", screen="[Screen]", button="[Screen button]", items=["[Screen 1] | check", "[Screen 2] | calendar", "[Screen 3] | bell"], duration=5, fx={"text.title": {"color": "linear(100, #3d5afe, #a23dfe)"}}),
   scene("steps", "steps", "[Step 1]. [Step 2]. And [Step 3].", title="Three steps", items=["[Step 1]", "[Step 2]", "[Step 3]"]),
   scene("action", "cta", "Try it today.", tone="accent", title="Try it today", button="Get started", contact="[Contact]", duration=2.8, fx={"text.title": {"depth": 10, "depthTurn": 135, "depthColor": "#2b41cf", "arrive": "bounce"}}, objects=[arrow("#ffe14d"), pieces("confetti", 40, "#ffe14d, #ffffff, #ff7ab8", size=4, behind=True)], other=ARROW)]),

 dict(id="loop-offer", group="Loop", title="Offer loop", about="Plays round and round, for ads and shop screens", loop=True,
  facts=[("Offer", "Two or three words", "2 for 1"), ("Product", "What it is for", "Ramen Monday"), ("Terms", "When, or for whom", "Every Monday"), ("Price", "What it costs", "$14")],
  brand=brand("#e4331d", "#fff1dc", "#ffc83a", "stripes", font="Bangers", body="Poppins"), voice="af_bella", transition="slide", captions={"on": False}, pictures={"product": "ramen.jpg"},
  scenes=[
   scene("offer", "rows", title="[Offer]", subtitle="[Terms]", rows="[Product]", duration=4, fx={"text.title": {"stay": "beat", "stayMuch": 0.7, "stayLen": 1}}),
   scene("product", "product", title="[Product]", price="[Price]", duration=4, fx={"text.title": {"color": "linear(180, #fff06a, #ffb01a)", "outline": [{"color": "#5c0f06", "wide": 0.5}], "depth": 2, "depthTurn": 140, "depthColor": "#5c0f06", "stay": "wave", "stayMuch": 0.5, "stayLen": 2}}, objects=[shape("rays", "burst", 0, -12, 150, "#ffc83a/35", sides=24, behind=True, stay="spin", stayLen=24)])]),

 dict(id="launch", group="Sell", title="Product launch", about="Build it up, then show it",
  facts=[("Product", "Its name", "Nook lamp"), ("Tagline", "What makes it special, in a few words", "Light that bends to you"), ("Feature 1", "A reason to want it", "Moves in every direction"), ("Feature 2", "Another", "Warm or cool light"), ("Feature 3", "One more", "Folds flat"),
         ("Date", "When it is out", "12 May"), ("Contact", "Website or phone", "yourshop.com")],
  brand=brand("#0b0f1e", "#f4f7ff", "#7cf5d0", "rings", font="Righteous", body="Poppins"), voice="am_michael", transition="zoom", captions={"style": "box"}, pictures={"reveal": "lamp.jpg"},
  scenes=[
   scene("hook", "words", "Something new is coming.", title="Something new is coming", fx={"text.title": CHROME}, objects=[pieces("sparkles", 26, "accent, #ffffff", size=4, behind=True)]),
   scene("reveal", "product", "Meet the [Product]. [Tagline].", title="[Product]", subtitle="[Tagline]", objects=[pieces("burst", 70, "accent, #ffffff, #ff7ab8", size=4, w=60, h=60, y=-16)]),
   scene("features", "steps", "[Feature 1]. [Feature 2]. And [Feature 3].", title="Why you will love it", items=["[Feature 1] | | star", "[Feature 2] | | bulb", "[Feature 3] | | check"]),
   scene("date", "words", "Out on [Date].", tone="accent", title="Out [Date]", highlight="[Date]"),
   scene("action", "cta", "Be the first to have it.", title="Be the first", button="Notify me", contact="[Contact]", duration=2.8)]),

 dict(id="showcase", group="Sell", title="Product showcase", about="One product from every side",
  facts=[("Product", "Its name", "Monstera"), ("Line", "One sentence about it", "The plant that forgives you"), ("Part 1", "Something good about it", "Big glossy leaves"), ("Part 2", "Another", "Clay pot included"), ("Part 3", "One more", "Grows two metres"), ("Price", "What it costs", "$45"), ("Contact", "Website or phone", "yourshop.com")],
  brand=brand("#f3f6ec", "#15301f", "#e86a33", "blobs", font="Abril Fatface"), voice="bf_emma", transition="slide", captions={"style": "box"}, pictures={"hook": "greenroom.jpg", "parts": "greenroom.jpg", "price": "greenroom.jpg"},
  scenes=[
   scene("hook", "media", "[Product]. [Line].", title="[Product]", subtitle="[Line]", objects=[shape("badge", "flower", 27, -31, 30, stay="spin", stayLen=14, arrive="pop"), words("new", "New in", 27, -31, 5.4, color="#ffffff", turn=-8, arrive="pop", by="all", arriveAt=0.2)]),
   scene("parts", "labels", "[Part 1]. [Part 2]. [Part 3].", title="Look closer", items=["[Part 1] | 45 | 30", "[Part 2] | 48 | 57", "[Part 3] | 70 | 42"]),
   scene("price", "product", "Yours for [Price].", title="[Product]", price="[Price]"),
   scene("action", "cta", "Order it today.", tone="accent", title="Bring it home", button="Order now", contact="[Contact]", duration=2.8)]),

 dict(id="plans", group="Sell", title="Choose a plan", about="Your prices next to each other, and which to pick",
  facts=[("Question", "What the viewer wonders", "Which plan fits you?"), ("Plan 1", "Name, price and what they get", "Start | $9 | One website"), ("Plan 2", "The one most people need", "Grow | $19 | Five websites"), ("Plan 3", "The largest one", "Studio | $49 | No limit"), ("Best", "The name of the plan to pick", "Grow"), ("Reason", "Why that one", "Most teams never need more"), ("Contact", "Website or phone", "yourcompany.com")],
  brand=brand("#f5f3ff", "#1e1548", "#6d3df5", "dots", font="Poppins", body="Poppins"), voice="af_heart", transition="slide", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "[Question]", tone="accent", title="[Question]", objects=[icon("ask", "bulb", 0, -2, 96, color="#ffffff/22", behind=True, arrive="draw", arriveLen=1.1, stay="wiggle", stayMuch=0.3)]),
   scene("plans", "plans", "Here are all of them.", title="Side by side", best="[Best]", items=["[Plan 1]", "[Plan 2]", "[Plan 3]"], duration=5),
   scene("pick", "idea", "Most people pick [Best]. [Reason].", title="Pick [Best]", subtitle="[Reason]", icon="check"),
   scene("action", "cta", "Start today.", tone="ink", title="Start today", button="Choose your plan", contact="[Contact]", duration=2.8)]),

 dict(id="review", group="Build trust", title="Customer review", about="One happy customer, in their own words",
  facts=[("Quote", "What they said", "They answered in an hour and fixed it the same day."), ("Customer", "Who said it", "Mara, Lisbon"), ("Result", "What came of it", "Booked again within a week"), ("Business", "Your name", "Your business"), ("Contact", "Website or phone", "yourbusiness.com")],
  brand=brand("#fff6ee", "#3a1420", "#e0476b", "", font="Instrument Serif"), voice="af_bella", transition="fade", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "This made our day.", tone="accent", title="This made our day", highlight="our day", objects=[pieces("hearts", 20, "#ffffff, #ffd1dc", size=6, behind=True)]),
   scene("quote", "quote", "[Quote]", quote="[Quote]", author="[Customer]", stars="5"),
   scene("result", "words", "And then? [Result].", title="[Result]", objects=[line("under", [[-30, 21], [-10, 18.5], [12, 22], [30, 18.5]], wide=1.4, bend=True, color="accent", arrive="draw", arriveAt=0.6, arriveLen=0.8)]),
   scene("action", "cta", "Your turn. [Business].", tone="ink", title="Your turn", button="Talk to us", contact="[Contact]", duration=2.8)]),

 dict(id="case", group="Build trust", title="Case study", about="The problem, what you did, and the numbers",
  facts=[("Client", "Who it was for", "Harbour Bikes"), ("Problem", "What was wrong", "Nobody found their website"), ("Did 1", "First thing you did", "Rewrote every page"), ("Did 2", "Second", "Filmed short videos"), ("Did 3", "Third", "Answered each review"), ("Number 1", "A result and what it is", "+64% | more visitors"), ("Number 2", "Another", "312 | new enquiries"), ("Contact", "Website or phone", "youragency.com")],
  brand=brand("#10231d", "#eefaf3", "#ffb02e", "grid", font="Archivo Black"), voice="am_michael", transition="wipe", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "[Client] had a problem.", title="[Client] had a problem", highlight="problem", fx={"text.title": {"glitch": 0.5}}),
   scene("problem", "words", "[Problem].", tone="ink", title="[Problem]", subtitle="Before", objects=[icon("lost", "search", 0, -4, 112, color="#10231d/6", behind=True, arrive="draw", arriveLen=1, stay="swing")]),
   scene("did", "steps", "So we did three things. [Did 1]. [Did 2]. [Did 3].", title="What we did", items=["[Did 1]", "[Did 2]", "[Did 3]"]),
   scene("numbers", "numbers", "And this is what happened.", tone="accent", title="What happened", items=["[Number 1]", "[Number 2]"], duration=4, objects=[pieces("bubbles", 18, "#ffffff/40", size=5, behind=True)]),
   scene("action", "cta", "Want the same?", title="Want the same?", button="Let us talk", contact="[Contact]", duration=2.8)]),

 dict(id="why", group="Build trust", title="Why us", about="Three good reasons, and proof",
  facts=[("Business", "Your name", "Harbour Dental"), ("Reason 1", "A reason to pick you", "Open until nine"), ("Reason 2", "Another", "No waiting room"), ("Reason 3", "One more", "You know the price first"), ("Proof", "A number and what it is", "1200 | happy patients"), ("Contact", "Website or phone", "yourbusiness.com")],
  brand=brand("#e9f7ff", "#06283d", "#0aa2c0", "rings", font="Titan One", body="Poppins"), voice="af_heart", transition="rise", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "Why [Business]?", tone="accent", title="Why [Business]?", highlight="Why", objects=[shape("blob", "blob", -34, -38, 26, "#ffffff/25", behind=True, stay="float"), shape("blob-2", "blob", 36, 38, 34, "#ffffff/20", behind=True, stay="float", stayLen=3.4)]),
   scene("one", "idea", "One. [Reason 1].", title="[Reason 1]", icon="clock"),
   scene("two", "idea", "Two. [Reason 2].", title="[Reason 2]", icon="heart", tone="ink"),
   scene("three", "idea", "Three. [Reason 3].", title="[Reason 3]", icon="check"),
   scene("proof", "numbers", "Ask the others.", tone="accent", items=["[Proof]"], duration=3),
   scene("action", "cta", "Come and see.", title="Come and see", button="Book a visit", contact="[Contact]", duration=2.8)]),

 dict(id="tips", group="Get followers", title="Three tips", about="Quick, useful, easy to save",
  facts=[("Topic", "What the tips are about", "better coffee at home"), ("Tip 1", "The first tip", "Grind it just before"), ("Tip 2", "The second", "Use water off the boil"), ("Tip 3", "The best one", "Weigh your beans"), ("Page", "Your name on social media", "@yourcafe")],
  brand=brand("#ff5d3b", "#1b0f0a", "#ffe14d", "", font="Anton", body="Poppins"), voice="am_fenrir", transition="slide", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "Three tips for [Topic].", title="3 tips for [Topic]", highlight="3 tips", objects=[shape("sun", "burst", 0, 0, 120, "#ff7a52", sides=26, stay="spin", stayLen=30, behind=True)]),
   scene("one", "words", "One. [Tip 1].", tone="ink", title="[Tip 1]", objects=[number(1, "#ffffff", 7)]),
   scene("two", "words", "Two. [Tip 2].", tone="accent", title="[Tip 2]", objects=[number(2, "text")]),
   scene("three", "words", "And three. [Tip 3].", tone="ink", title="[Tip 3]", objects=[number(3, "#ffffff", 7), pieces("sparkles", 18, "accent, #ffffff", size=4, behind=True)]),
   scene("action", "cta", "Save this, and follow for more.", title="Save this for later", button="Follow for more", contact="[Page]", duration=2.8, objects=[pieces("hearts", 22, "accent, #ffffff", size=6, behind=True)])]),

 dict(id="mistakes", group="Get followers", title="Common mistakes", about="What people get wrong, and what to do instead",
  facts=[("Topic", "What it is about", "house plants"), ("Mistake 1", "Something people do wrong", "Watering every day"), ("Fix 1", "What to do instead", "Wait until the soil is dry"), ("Mistake 2", "Another mistake", "Hiding them in a dark corner"), ("Fix 2", "What to do instead", "Put them near a window"), ("Mistake 3", "One more", "Throwing out a bare plant"), ("Fix 3", "What to do instead", "Cut it back and wait"), ("Page", "Your name on social media", "@yourshop")],
  brand=brand("#fdf3d8", "#222018", "#d62f2f", "stripes", font="Permanent Marker", body="Poppins"), voice="af_bella", transition="cut", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "Three mistakes with [Topic].", tone="accent", title="3 mistakes with [Topic]", fx={"text.title": {"wobble": 0.5, "color": "#ffffff", "outline": [{"color": "#222018", "wide": 0.5}]}}, objects=[icon("no", "cross", 0, -4, 128, color="#222018/25", behind=True, arrive="draw", arriveLen=0.8)]),
   scene("one", "verdict", "[Mistake 1]. [Fix 1].", title="[Mistake 1]", stamp="Wrong", subtitle="[Fix 1]", data={"answer": "no"}, objects=[words("n1", "1", -35, -42, 20, color="accent", wobble=0.5, arrive="pop", turn=-8)], other={**beside(-35, -24, "n1"), "1:1": {"objects": {"n1": {"x": -36, "y": -32}}}}),
   scene("two", "verdict", "[Mistake 2]. [Fix 2].", title="[Mistake 2]", stamp="Wrong", subtitle="[Fix 2]", data={"answer": "no"}, objects=[words("n2", "2", -35, -42, 20, color="accent", wobble=0.5, arrive="pop", turn=-8)], other={**beside(-35, -24, "n2"), "1:1": {"objects": {"n2": {"x": -36, "y": -32}}}}),
   scene("three", "verdict", "[Mistake 3]. [Fix 3].", title="[Mistake 3]", stamp="Wrong", subtitle="[Fix 3]", data={"answer": "no"}, objects=[words("n3", "3", -35, -42, 20, color="accent", wobble=0.5, arrive="pop", turn=-8)], other={**beside(-35, -24, "n3"), "1:1": {"objects": {"n3": {"x": -36, "y": -32}}}}),
   scene("action", "cta", "Which one was you? Follow for more.", tone="ink", title="Which one was you?", button="Follow for more", contact="[Page]", duration=2.8, fx={"text.title": {"wobble": 0.4, "color": "#ffe14d"}}, objects=[{**arrow("#ffe14d"), "wobble": 0.4}], other=ARROW)]),

 dict(id="answer", group="Get followers", title="Question and answer", about="A question people really ask, answered fast",
  facts=[("Question", "The question", "Do I need a permit for a shed?"), ("Answer", "The short answer", "Usually not"), ("Because", "Why", "Small ones are exempt"), ("Example", "An example", "Under 10 m\u00b2 and not near the road"), ("Page", "Your name on social media", "@yourcompany")],
  brand=brand("#dff5e1", "#0e2a1a", "#1fab54", "", font="Poppins", body="Poppins"), voice="am_michael", transition="rise", captions={"style": "box"},
  scenes=[
   scene("question", "media", "[Question]", title="", objects=[shape("bubble", "bubble", 0, -8, 86, "#ffffff", h=58, corner=7, arrive="pop", shadow=0.3), words("ask", "[Question]", 0, -11, 8.4, w=72, color="#0e2a1a", arrive="rise", arriveAt=0.25), icon("who", "user", -33, 19, 16, arrive="draw", arriveAt=0.4, arriveLen=0.7)]),
   scene("answer", "words", "[Answer].", tone="accent", title="[Answer]"),
   scene("because", "idea", "[Because].", title="[Because]", icon="bulb"),
   scene("example", "words", "For example: [Example].", tone="ink", title="[Example]", subtitle="For example"),
   scene("action", "cta", "Ask me the next one.", title="Ask me the next one", button="Write a comment", contact="[Page]", duration=2.8)]),

 dict(id="tour", group="Local business", title="Property tour", about="Walk through a home in twenty seconds",
  facts=[("Headline", "What it is, in a few words", "Bright flat by the park"), ("Room 1", "The best room", "Living room with oak floor"), ("Room 2", "Another", "A corner for your plants"), ("Room 3", "One more", "New kitchen"), ("Fact 1", "A number and what it is", "84 | square metres"), ("Fact 2", "Another", "3 | rooms"), ("Price", "What it costs", "$1,850 a month"), ("Address", "Street or area", "Park Street 8"), ("Contact", "Website or phone", "youragency.com")],
  brand=brand("#f4efe8", "#20262b", "#b0793a", "", font="Instrument Serif"), voice="bf_emma", transition="fade", captions={"style": "box"}, pictures={"hook": "livingroom.jpg", "one": "livingroom.jpg", "two": "greenroom.jpg", "three": "kitchen.jpg"},
  scenes=[
   scene("hook", "title", "[Headline].", title="[Headline]", subtitle="[Address]", fx={"text.title": {"shadow": 1, "arrive": "blur"}}, objects=[line("frame", [[-43, -44], [43, -44], [43, 44], [-43, 44], [-43, -44]], wide=0.5, color="#f4efe8", arrive="draw", arriveLen=1.6), icon("key", "home", 0, -28, 17, color="#f4efe8", arrive="draw", arriveAt=0.3, arriveLen=1)], other={f: {"objects": {"key": {"y": -3, "w": w, "color": "#f4efe8/25", "behind": True}}} for f, w in (("1:1", 78), ("4:5", 88), ("16:9", 78))}),
   scene("one", "media", "[Room 1].", title="[Room 1]", fx={"text.title": {"shadow": 1}}, objects=[shape("tag", "pill", -28, -38, 26, "#f4efe8", h=9, arrive="left"), words("room", "1 of 3", -28, -38, 4.4, face="bold", color="#20262b", by="all", arrive="left")]),
   scene("two", "media", "[Room 2].", title="[Room 2]", fx={"text.title": {"shadow": 1}}, objects=[shape("tag", "pill", -28, -38, 26, "#f4efe8", h=9, arrive="left"), words("room", "2 of 3", -28, -38, 4.4, face="bold", color="#20262b", by="all", arrive="left")]),
   scene("three", "media", "[Room 3].", title="[Room 3]", fx={"text.title": {"shadow": 1}}, objects=[shape("tag", "pill", -28, -38, 26, "#f4efe8", h=9, arrive="left"), words("room", "3 of 3", -28, -38, 4.4, face="bold", color="#20262b", by="all", arrive="left")]),
   scene("numbers", "numbers", "All of it for [Price].", title="[Price]", items=["[Fact 1]", "[Fact 2]"], duration=3.6, fx={"text.title": {"color": "linear(100, #b0793a, #e0b070)"}}, objects=[icon("house", "home", 20, 20, 96, color="accent/22", behind=True, arrive="draw", arriveLen=1.4)]),
   scene("action", "cta", "Come and have a look.", tone="ink", title="Come and have a look", button="Book a viewing", contact="[Contact]", duration=2.8, fx={"text.title": {"color": "linear(180, #fff3d6, #d9a25a)"}}, objects=[arrow()], other=ARROW)]),

 dict(id="event", group="Local business", title="Event invite", about="What, when, where, and why to come",
  facts=[("Event", "Its name", "Night Market"), ("Date", "When", "Friday 20:00"), ("Act 1", "Something to look forward to", "Live music"), ("Act 2", "Another", "Street food"), ("Act 3", "One more", "Open until late"), ("Place", "Where", "Old harbour hall"), ("Address", "Street and number", "12 Harbour Street"), ("Tickets", "What it costs", "Free entry")],
  brand=brand("#12061f", "#fff2fb", "#ff3fa4", "rays", font="Archivo Black", body="Poppins"), voice="am_fenrir", transition="zoom", captions={"style": "box"}, pictures={"hook": "concert.jpg"},
  scenes=[
   scene("hook", "title", "[Event]. [Date].", title="[Event]", subtitle="[Date]", fx={"text.title": {"font": "Monoton", "color": "#ffe6f6", "outline": [{"color": "#ff3fa4", "wide": 0.25}], "glow": 0.7, "glowColor": "#ff3fa4"}}),
   scene("acts", "steps", "[Act 1]. [Act 2]. [Act 3].", title="Tonight", items=["[Act 1] | | star", "[Act 2] | | cup", "[Act 3] | | clock"]),
   scene("free", "words", "[Tickets].", tone="accent", title="[Tickets]", objects=[pieces("confetti", 60, "#ffffff, #ffe14d, #12061f", size=4)]),
   scene("place", "place", "See you at [Place].", title="[Place]", address="[Address]", hours="[Date]")]),

 dict(id="opening", group="Local business", title="Opening day", about="We are open, and here is a reason to come",
  facts=[("Business", "Its name", "Corner Coffee"), ("Date", "The day it opens", "Saturday"), ("Offer", "A treat for the first guests", "Your first cup is free"), ("Address", "Street and number", "4 Mill Lane"), ("Hours", "When it is open", "Every day, 7 to 18")],
  brand=brand("#3b1f14", "#fff4e4", "#ffb347", "", font="Pacifico", body="Poppins"), voice="af_bella", transition="rise", captions={"style": "box"}, pictures={"hook": "cafe.jpg", "offer": "coffee.jpg"},
  scenes=[
   scene("hook", "title", "[Business] opens on [Date]!", title="[Business]", subtitle="Opens [Date]", objects=[pieces("confetti", 70, "accent, #ffffff, #ff6f59, #6fd3c7", size=4)]),
   scene("open", "words", "We are open!", tone="accent", title="We are open!", fx={"text.title": {"stay": "wave", "stayMuch": 0.6}}),
   scene("offer", "title", "On the first day: [Offer].", title="[Offer]", subtitle="On the first day"),
   scene("place", "place", "Find us at [Address].", title="[Business]", address="[Address]", hours="[Hours]")]),

 dict(id="service", group="Agency", title="Service explainer", about="What you do, for whom, and what it costs",
  facts=[("Service", "What you offer", "Short videos, every week"), ("Problem", "Who needs it", "No time to post?"), ("Get 1", "What they get", "Eight videos a month"), ("Get 2", "Another", "Scripts and captions"), ("Get 3", "One more", "Posted for you"), ("Price", "What it costs", "From $490"), ("Contact", "Website or phone", "youragency.com")],
  brand=brand("#16123a", "#f6f4ff", "#ffcf3f", "blobs", font="Archivo Black", body="Poppins"), voice="af_heart", transition="slide", captions={"style": "brand"},
  scenes=[
   scene("problem", "words", "[Problem]", title="[Problem]", fx={"text.title": {"slant": 12, "streak": 2.2, "streakTurn": 90, "arrive": "right"}}, objects=[icon("late", "clock", 0, -4, 110, color="accent/16", behind=True, arrive="draw", arriveLen=1, stay="spin", stayLen=8)]),
   scene("service", "idea", "We make that easy. [Service].", tone="accent", title="[Service]", icon="play", objects=[shape("s1", "star", -36, -34, 14, "#16123a", arrive="spin", stay="spin", stayLen=9), shape("s2", "star", 37, 22, 9, "#ffffff", arrive="spin", arriveAt=0.3, stay="spin", stayLen=7)]),
   scene("get", "list", "This is what you get. [Get 1]. [Get 2]. [Get 3].", title="What you get", items=["[Get 1]", "[Get 2]", "[Get 3]"], fx={"text.title": {"color": "linear(100, #ffcf3f, #ff7ab8)"}}),
   scene("price", "offer", "[Price].", title="All of it", price="[Price]", duration=3, fx={"text.price": {"color": "linear(180, #fff3a8, #ffb01a)", "glow": 0.4, "glowColor": "accent"}}, objects=[shape("sun", "burst", 0, 0, 120, "accent/12", sides=20, behind=True, stay="spin", stayLen=30), pieces("sparkles", 20, "accent, #ffffff", size=5)]),
   scene("action", "cta", "Shall we talk?", title="Shall we talk?", button="Book a call", contact="[Contact]", duration=2.8, fx={"text.title": {"color": "linear(100, #ffcf3f, #ff7ab8)"}}, objects=[arrow("#ff7ab8")], other=ARROW)]),

 dict(id="hiring", group="Agency", title="We are hiring", about="A job ad people watch to the end",
  facts=[("Role", "Who you look for", "Video editor"), ("Company", "Your name", "Your studio"), ("Perk 1", "A reason to join", "Four-day week"), ("Perk 2", "Another", "Work from anywhere"), ("Perk 3", "One more", "Your own projects"), ("Place", "Where", "Remote or Lisbon"), ("Contact", "Where to apply", "yourstudio.com/jobs")],
  brand=brand("#ffe600", "#111111", "#ff3b1f", "stripes", font="Anton", body="Poppins"), voice="am_michael", transition="slide", captions={"style": "box"},
  scenes=[
   scene("hook", "rows", "We are hiring!", title="Join us", subtitle="[Company]", rows="We are hiring", duration=2.6),
   scene("role", "words", "We look for a [Role].", tone="ink", title="[Role] wanted", highlight="wanted"),
   scene("perks", "steps", "[Perk 1]. [Perk 2]. [Perk 3].", title="What you get", items=["[Perk 1] | | calendar", "[Perk 2] | | globe", "[Perk 3] | | heart"]),
   scene("place", "words", "[Place].", tone="accent", title="[Place]", objects=[icon("pin", "pin", 0, -4, 100, color="#ffffff/28", behind=True, arrive="draw", arriveLen=1, stay="float", stayMuch=0.5)]),
   scene("action", "cta", "Is it you? Apply today.", title="Is it you?", button="Apply today", contact="[Contact]", duration=2.8)]),

 dict(id="news", group="Agency", title="Announcement", about="One piece of news for clients, said clearly",
  facts=[("News", "The news, in a few words", "We moved to a bigger studio"), ("Detail", "What it means for them", "Same team, twice the space"), ("Date", "From when", "1 June"), ("Change 1", "What is new", "Two film sets"), ("Change 2", "What else", "Parking at the door"), ("Agency", "Your name", "Your agency"), ("Contact", "Website or phone", "youragency.com")],
  brand=brand("#f6f2e8", "#1a1a1a", "#1f4bd8", "", font="Abril Fatface", body="Poppins"), voice="bf_emma", transition="wipe", captions={"style": "box"},
  scenes=[
   scene("hook", "media", "News from [Agency].", title="", objects=[shape("paper", "box", 0, -2, 84, "#ffffff", h=100, turn=-3, arrive="spin", shadow=0.5), words("top", "[Agency]", 0, -22, 4.6, face="bold", color="#1a1a1a", turn=-3, arrive="fade", arriveAt=0.4), line("rule", [[-34, -18], [34, -20]], wide=0.5, color="#1a1a1a", arrive="draw", arriveAt=0.4), words("news", "News", 0, -7, 27, color="#1a1a1a", turn=-3, arrive="pop", by="letters", arriveAt=0.5), shape("stamp", "burst", 24, 15, 26, arrive="zoom", arriveAt=0.9, stay="spin", stayLen=20), words("day", "[Date]", 24, 15, 4.6, face="bold", w=20, color="#ffffff", turn=10, arrive="zoom", by="all", arriveAt=1.0)], duration=3,
         other={"1:1": {"objects": {"top": {"y": -25}, "paper": {"h": 90}}}, "16:9": {"objects": {"top": {"y": -25}, "paper": {"w": 150, "h": 90}}}}),
   scene("news", "words", "[News].", tone="accent", title="[News]"),
   scene("detail", "list", "[Detail]. [Change 1], and [Change 2].", title="[Detail]", items=["[Change 1]", "[Change 2]"]),
   scene("action", "cta", "From [Date]. Come and see us.", tone="ink", title="From [Date]", button="Come and see us", contact="[Contact]", duration=3)]),

 dict(id="howto", group="Explain", title="How to, in three steps", about="Show how something is done, one step at a time",
  facts=[("Task", "What they will be able to do", "repot a plant"), ("Step 1", "The first step", "Loosen the old soil"), ("Step 2", "The second", "Set it in a wider pot"), ("Step 3", "The last", "Water it once, then wait"), ("Result", "What they have then", "Happy for two more years"), ("Page", "Your name on social media", "@yourshop")],
  brand=brand("#fff8e7", "#23312a", "#2f8f5b", "", font="Caveat Brush", body="Poppins"), voice="af_heart", transition="slide", captions={"style": "box"}, pictures={"hook": "greenroom.jpg"},
  scenes=[
   scene("hook", "title", "How to [Task].", title="How to [Task]", subtitle="In three steps"),
   scene("one", "words", "First: [Step 1].", title="[Step 1]", objects=[number(1, "text")]),
   scene("two", "words", "Then: [Step 2].", tone="accent", title="[Step 2]", objects=[number(2, "text")]),
   scene("three", "words", "And last: [Step 3].", title="[Step 3]", objects=[number(3, "text")]),
   scene("result", "idea", "That is it. [Result].", tone="ink", title="[Result]", icon="check", objects=[pieces("confetti", 40, "accent, #ffd05a, #ffffff", size=4)]),
   scene("action", "cta", "Save this for later.", title="Save this for later", button="Follow for more", contact="[Page]", duration=2.8)]),

 dict(id="walkthrough", group="Explain", title="App walkthrough", about="Show your app or website and what it does",
  facts=[("App", "Its name", "Tablebook"), ("Promise", "What it does for them", "A table in ten seconds"), ("Address", "The web address", "tablebook.com"), ("Row 1", "Something on the screen and a detail", "Tonight, 19:30 | 2 seats"), ("Row 2", "Another", "Window table | Free"), ("Button", "The button on the screen", "Book it"), ("Point 1", "A thing it does well", "No phone calls"), ("Point 2", "Another", "Change it any time")],
  brand=brand("#0e1b3d", "#eef3ff", "#4d8dff", "grid", font="Poppins", body="Poppins"), voice="af_heart", transition="slide", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "[Promise]. This is [App].", tone="accent", title="[Promise]", subtitle="[App]", fx={"text.title": {"depth": 12, "depthTurn": 135, "depthColor": "#2f68d8", "arrive": "swing"}}, objects=[shape("fast", "bolt", 0, -4, 120, "#ffffff/16", behind=True, arrive="zoom", stay="float")]),
   scene("web", "browser", "Open [App] on the web.", title="On your computer", address="[Address]", screen="[App]", button="[Button]", items=["[Row 1] | calendar", "[Row 2] | check"], duration=4, fx={"text.title": {"color": "linear(100, #7fb0ff, #7cf5d0)"}}),
   scene("phone", "phone", "Or on your phone.", title="On your phone", screen="[App]", button="[Button]", items=["[Row 1] | calendar", "[Row 2] | check"], duration=4, fx={"text.title": {"color": "linear(100, #7fb0ff, #7cf5d0)"}}, objects=[pieces("sparkles", 18, "#7cf5d0, #ffffff", size=5, behind=True)]),
   scene("points", "list", "[Point 1]. [Point 2].", title="Why people stay", items=["[Point 1]", "[Point 2]"], objects=[icon("love", "heart", 20, 22, 84, color="accent/25", behind=True, arrive="draw", arriveLen=1.2, stay="beat")]),
   scene("action", "cta", "Try it now.", title="Try it now", button="[Button]", contact="[Address]", duration=2.8, fx={"text.title": {"color": "linear(100, #7fb0ff, #7cf5d0)", "glow": 0.35, "glowColor": "accent"}}, objects=[arrow("#7cf5d0")], other=ARROW)]),

 dict(id="whatis", group="Explain", title="What is it?", about="A hard word made easy in twenty seconds",
  facts=[("Term", "The word to explain", "compound interest"), ("Plain", "What it means, in plain words", "Your interest earns interest"), ("Like", "What it is like", "A snowball rolling downhill"), ("Start", "A starting number and what it is", "$100 | in year one"), ("End", "A later number and what it is", "$673 | in year twenty"), ("So", "Why it matters to them", "Start early, even small"), ("Page", "Your name on social media", "@yourbank")],
  brand=brand("#ffe8d6", "#2a1a3e", "#7b2cbf", "dots", font="Bricolage Grotesque", body="Poppins"), voice="am_michael", transition="rise", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "What is [Term]?", tone="accent", title="What is [Term]?", highlight="What is", objects=[words("q", "?", 0, -4, 130, color="#ffffff/16", turn=10, behind=True, stay="swing")]),
   scene("plain", "words", "In plain words: [Plain].", title="[Plain]", subtitle="In plain words"),
   scene("like", "idea", "It is like this: [Like].", tone="ink", title="[Like]", icon="chart"),
   scene("numbers", "numbers", "Look at the numbers.", title="For example", items=["[Start]", "[End]"], duration=3.6),
   scene("so", "words", "So: [So].", tone="accent", title="[So]"),
   scene("action", "cta", "More like this every week.", title="More like this", button="Follow for more", contact="[Page]", duration=2.8)]),

 dict(id="figures", group="Explain", title="The numbers", about="A few figures that tell a story",
  facts=[("Topic", "What the numbers are about", "Cycling in our city"), ("Number 1", "A figure and what it is", "42% | ride every week"), ("Number 2", "Another", "3 | new bridges"), ("Measure", "What the bars count", "Riders a day"), ("Bar 1", "A name and its number", "2021 | 8200"), ("Bar 2", "Second", "2022 | 9900"), ("Bar 3", "Third", "2023 | 12100"), ("Bar 4", "The one that counts", "2024 | 15400"), ("Meaning", "What it means", "Nearly twice as many"), ("Source", "Where the numbers are from", "City traffic count")],
  brand=brand("#06302b", "#eafff6", "#c6ff3d", "", font="Space Mono", body="Poppins"), voice="bf_emma", transition="wipe", captions={"style": "box"},
  scenes=[
   scene("hook", "words", "[Topic], in numbers.", title="[Topic]", subtitle="In numbers", objects=[pieces("bubbles", 24, "accent/35", size=6, behind=True)]),
   scene("numbers", "numbers", "Look at this.", title="Today", items=["[Number 1]", "[Number 2]"], duration=4),
   scene("chart", "chart", "[Measure].", title="[Measure]", items=["[Bar 1]", "[Bar 2]", "[Bar 3]", "[Bar 4]"], subtitle="[Source]", duration=4.5),
   scene("meaning", "words", "[Meaning].", tone="accent", title="[Meaning]", duration=3)]),

 dict(id="loop-product", group="Loop", title="Product loop", about="One product turning in the light, without an end", loop=True,
  facts=[("Product", "Its name", "Nook lamp"), ("Line", "A few words", "Light that bends to you"), ("Price", "What it costs", "$89")],
  brand=brand("#dfe7ee", "#101820", "#ff6b35", "rings", font="Righteous", body="Poppins"), voice="af_bella", transition="fade", captions={"on": False}, pictures={"picture": "lamp.jpg", "price": "lamp.jpg"},
  scenes=[
   scene("picture", "media", title="[Product]", subtitle="[Line]", duration=4),
   scene("price", "product", title="[Product]", price="[Price]", duration=4, objects=[pieces("sparkles", 18, "accent, #ffffff", size=4)])]),

 dict(id="loop-quote", group="Loop", title="Quote loop", about="A line worth reading twice", loop=True,
  facts=[("Line", "The words. Put *stars* round the ones that matter", "Small steps *still* get you there"), ("Author", "Who said it, or your name", "@yourpage")],
  brand=brand("#1c1033", "#fff7ea", "#ffb86b", "blobs", font="Instrument Serif", body="Poppins"), voice="af_heart", transition="fade", captions={"on": False},
  scenes=[
   scene("quote", "media", title="", duration=8, objects=[shape("sun", "circle", 0, 0, 92, "radial(#ff7a59, #7b2cbf 70%, #1c1033)", stay="pulse", stayMuch=0.5, stayLen=4), words("mark", "\u201c", 0, -27, 40, color="#ffffff/35", stay="float", stayLen=4), words("line", "[Line]", 0, 0, 14.5, w=78, mark="#ffe98a", stay="wave", stayMuch=0.25, stayLen=4), words("author", "[Author]", 0, 24, 4.4, face="bold", color="#fff7ea/80")])]),

 dict(id="loop-name", group="Loop", title="Name loop", about="Your name or logo in the light, for screens and endings", loop=True,
  facts=[("Name", "Your name", "Harbour"), ("Line", "What you do", "Coffee and bread")],
  brand=brand("#07090f", "#ffffff", "#5ce1e6", "", font="Righteous", body="Poppins"), voice="af_heart", transition="fade", captions={"on": False},
  scenes=[
   scene("name", "media", title="", duration=8, objects=[shape("halo", "circle", 0, -3, 78, "radial(#7b5cff/70, #7b5cff/0 70%)", stay="pulse", stayMuch=1.4, stayLen=4, behind=True), shape("ring", "circle", 0, -3, 80, "corners(#5ce1e6, #7b5cff, #ff5fa2, #ffd05a)", hole=0.95, stay="spin", stayLen=8), shape("dot1", "circle", 0, -3, 90, "corners(#5ce1e6/60, #7b5cff/10, #ff5fa2/60, #ffd05a/10)", hole=0.985, stay="spin", stayLen=4), words("name", "[Name]", 0, -5, 15, w=62, color="#ffffff", stay="float", stayMuch=0.4, stayLen=4), words("line", "[Line]", 0, 7, 3.8, face="bold", w=58, color="accent", spacing=0.12, caps="upper")])]),

 dict(id="loop-words", group="Loop", title="Word loop", about="Only words, large and in motion", loop=True,
  facts=[("Word 1", "First word or two", "Slow down"), ("Word 2", "Second", "Look up"), ("Word 3", "Third", "Breathe")],
  brand=brand("#ffffff", "#0a0a0a", "#2b5cff", "", font="Archivo Black", body="Poppins"), voice="af_heart", transition="slide", captions={"on": False},
  scenes=[
   scene("one", "words", title="[Word 1]", duration=2, objects=[shape("dot", "circle", 0, 0, 92, "#2b5cff/20", behind=True, becomes="star", becomesAt=0.7, becomesLen=0.7, stay="beat", stayLen=1)]),
   scene("two", "words", tone="accent", title="[Word 2]", duration=2, objects=[shape("up", "arrow", 0, 0, 92, "#ffffff/18", behind=True, turn=-90, stay="float", stayMuch=2, stayLen=1)]),
   scene("three", "words", tone="ink", title="[Word 3]", duration=2, fx={"text.title": {"stay": "pulse", "stayLen": 2}}, objects=[shape("air", "flower", 0, 0, 92, "#ffffff/7", behind=True, hole=0.5, stay="pulse", stayMuch=2, stayLen=2)])]),
]

# The mood of the music each one asks for. A person presses Compose, and changes the words when they like.
MOODS = {"upbeat": "offer before-after why opening hiring howto", "trap": "myth loop-offer", "warm": "dish review tour", "corporate": "results case plans service news",
         "tech": "explainer launch walkthrough figures", "luxury": "showcase loop-product", "playful": "mistakes answer whatis", "energetic": "tips event loop-words", "calm": "loop-quote loop-name"}
said = dict(re.findall(r'Mood \{ id: "(\w+)", name: "[^"]+", words: "([^"]+)"', (root / "app/music.blood").read_text()))
def music(id): return said[next(m for m, all in MOODS.items() if id in all.split())]

def project(t):
    p = {"brief": "\n".join(f"{n}: " for n, _, _ in t["facts"]), "brand": t["brand"], "voice": {"engine": "fast", "name": t["voice"], "speed": 1}, "transition": t["transition"], "captions": t["captions"]}
    if t.get("loop"): p["loop"] = True
    p["music"] = {"about": music(t["id"])}
    p["scenes"] = t["scenes"]
    return p
def fill(v, facts):
    if isinstance(v, str): return re.sub(r"\[([^\]]+)\]", lambda m: facts[m.group(1)], v)
    if isinstance(v, list): return [fill(x, facts) for x in v]
    if isinstance(v, dict): return {k: fill(x, facts) for k, x in v.items()}
    return v
def over(a, b):
    """What a scene has for another format, laid over the scene; a list of things is matched by their ids."""
    if not isinstance(b, dict): return b
    if isinstance(a, list): return [over(x, b[x["id"]]) if x.get("id") in b else x for x in a]
    return {**(a or {}), **{k: over((a or {}).get(k), v) for k, v in b.items()}}
def begun(s, format):
    other = dict(s.get("in", {}))
    mine = other.pop(format, None)
    if mine is None: return s
    s = over({k: v for k, v in s.items() if k != "in"}, mine)
    return {**s, "in": other} if other else s
for t in templates:
    known = {n for n, _, _ in t["facts"]}
    used = set(re.findall(r"\[([A-Z][^\[\]\"{]*)\]", json.dumps(t["scenes"], ensure_ascii=False)))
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
        p["scenes"] = [begun(s, p["format"]) for s in p["scenes"]]
        if "music" in old: p["music"] = old["music"]
        for s in p["scenes"]:
            for field, key in (("pictures", "media"), ("before", "before")):
                f = t.get(field, {}).get(s["id"])
                if not f: continue
                shutil.copy(here / "pictures" / f, d / "assets" / f)
                if key == "media": s["media"] = "assets/" + f
                else: s.setdefault("data", {})["before"] = "assets/" + f
        (d / "project.json").write_text(json.dumps(p, indent=1, ensure_ascii=False))
