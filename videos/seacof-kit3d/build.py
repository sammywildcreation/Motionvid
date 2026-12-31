"""Writes each film's HyperFrames project (titles, end card, audio) over its pre-rendered 3D plate."""
import json, shutil
from pathlib import Path
V = Path(__file__).resolve().parent.parent; NAVY, WHITE, YEL = "#0b2550", "#ffffff", "#f7c744"
# title: start, end, top px, font px, colour, lines
FILMS = {
 "seacof-onetap": dict(name="Seacof: One Tap", dur=19.4, bg=NAVY, titles=[(0.1, 1.7, 200, 100, NAVY, ["Watch what", "one tap does."]), (3.05, 4.4, 1355, 128, NAVY, ["Online orders."]), (4.7, 6.45, 1355, 176, NAVY, ["Kitchens."]), (6.95, 8.45, 1355, 190, WHITE, ["Shops."]), (8.75, 10.7, 1430, 138, YEL, ["Warehouses."])],
   end=dict(at=13.95, logo="white", top=290, px=116, col=WHITE, lines=["Big things start", "with one tap."], pill="Shop packaging now", pbg=YEL, pcol=NAVY, url="seacofpackaging.co.uk", ucol=WHITE)),
 "seacof-logo-out": dict(name="Seacof: Your Logo Wants Out", dur=22.8, bg="#0a8a81", titles=[(12.35, 14.6, 1440, 104, WHITE, ["Now that’s a logo."], NAVY), (15.5, 18.0, 275, 98, NAVY, ["Boxes. Bags. Cups.", "Even the tape."])],
   end=dict(at=18.55, logo="navy", top=290, px=108, col=NAVY, lines=["Send your logo.", "Get a quote."], pill="seacofpackaging.co.uk", pbg=NAVY, pcol=WHITE, url="Custom print by quotation. Minimum usually 50.", ucol=NAVY)),
 "seacof-thin-air": dict(name="Seacof: Thin Air", dur=21.0, bg="#f0e7d6", titles=[(0.12, 2.25, 215, 94, NAVY, ["There are 3 products", "in this shot."]), (2.45, 3.75, 240, 124, NAVY, ["Can’t see them?"]), (4.0, 8.2, 225, 130, NAVY, ["So wrap them."])] + [(round(a + 0.08, 2), round(a + 0.88, 2), 215 if w == "Cake." else 250, 180, NAVY, [w]) for a, w in ((8.85, "Lunch."), (9.95, "Coffee."), (11.05, "Clothes."), (12.15, "Cake."))] + [(13.4, 15.2, 215, 94, NAVY, ["You make it.", "We help you pack it."])],
   end=dict(at=15.65, logo="navy", top=290, px=128, col=NAVY, lines=["Be seen.", "Get wrapped."], pill="Shop packaging now", pbg=NAVY, pcol=WHITE, url="seacofpackaging.co.uk", ucol=NAVY)),
 "seacof-packing-beat": dict(name="Seacof: Packing Beat", dur=21.0, bg=YEL, titles=[(0.08, 1.7, 275, 116, NAVY, ["This box", "is the kick."]), (2.06, 3.7, 275, 116, WHITE, ["This tape", "is the snare."]), (4.06, 5.7, 275, 116, WHITE, ["Bubble wrap?", "Hi-hats."], None, NAVY), (6.06, 7.7, 275, 116, NAVY, ["And the cups", "play the tune."]), (8.06, 9.72, 275, 112, NAVY, ["Now turn it up."]), (12.06, 13.7, 275, 190, WHITE, ["Pack it."]), (14.06, 15.9, 275, 94, WHITE, ["That’s the sound", "of orders going out."])],
   end=dict(at=16.5, logo="white", top=290, px=140, col=WHITE, lines=["Get the", "full kit."], pill="Shop packaging now", pbg=YEL, pcol=NAVY, url="seacofpackaging.co.uk", ucol=WHITE)),
 "seacof-runaway-roll": dict(name="Seacof: Runaway Roll", dur=21.2, bg="#efe6d5", titles=[(0.06, 1.72, 275, 112, NAVY, ["We’re running", "out of wrap."]), (2.36, 3.4, 275, 124, WHITE, ["No. Literally."]), (3.7, 5.75, 275, 116, WHITE, ["Stop that roll!"], None, NAVY), (6.4, 8.95, 275, 108, NAVY, ["At least it’s", "doing its job."]), (10.3, 11.35, 275, 112, NAVY, ["And… we’re out."]), (11.75, 14.45, 275, 108, WHITE, ["Quick. Get more."]), (15.05, 16.9, 275, 108, NAVY, ["Now we’re", "rolling."])],
   end=dict(at=17.2, logo="navy", top=290, px=122, col=NAVY, lines=["Don’t run out.", "Stock up."], pill="Shop packaging now", pbg=NAVY, pcol=WHITE, url="seacofpackaging.co.uk", ucol=NAVY)),
 "seacof-the-fold": dict(name="Seacof: The Fold", dur=22.4, bg=YEL, titles=[(0.06, 2.3, 275, 98, NAVY, ["This is", "somebody’s lunch."]), (3.42, 4.6, 275, 124, WHITE, ["Their coffee."]), (5.5, 6.75, 275, 116, NAVY, ["Somebody’s", "big launch."]), (7.62, 8.95, 275, 116, NAVY, ["Somebody’s", "birthday."]), (9.72, 10.55, 275, 124, NAVY, ["And this one?"]), (11.35, 12.65, 275, 108, NAVY, ["This one’s yours."]), (12.95, 14.4, 275, 90, NAVY, ["Put your name on it."]), (15.35, 17.0, 275, 116, WHITE, ["Then do it", "500 times."], None, NAVY)],
   end=dict(at=18.75, logo="navy", top=290, px=140, col=NAVY, lines=["What will", "yours be?"], pill="Shop packaging now", pbg=NAVY, pcol=WHITE, url="seacofpackaging.co.uk", ucol=NAVY)),
 "seacof-one-basket": dict(name="Seacof: One Basket", dur=21.6, bg="#087c74", titles=[(0.28, 1.5, 275, 124, WHITE, ["That won’t fit."]), (2.02, 2.68, 275, 124, WHITE, ["…Never mind."]), (2.84, 3.6, 275, 160, NAVY, ["Bags."]), (3.76, 4.54, 275, 124, WHITE, ["Bubble wrap."]), (4.7, 5.46, 275, 160, NAVY, ["Tape."]), (5.62, 6.4, 275, 160, WHITE, ["Cups."]), (6.46, 7.52, 275, 150, WHITE, ["All of it."], None, NAVY), (7.95, 9.5, 275, 124, WHITE, ["And there’s", "still room."], None, NAVY), (10.4, 12.4, 275, 112, NAVY, ["One shop."]), (12.65, 14.1, 275, 112, NAVY, ["One order."])],
   end=dict(at=17.75, logo="white", top=290, px=138, col=WHITE, lines=["One basket.", "Sorted."], pill="Shop packaging now", pbg=YEL, pcol=NAVY, url="seacofpackaging.co.uk", ucol=WHITE)),
 "seacof-the-refill": dict(name="Seacof: The Refill", dur=23.0, bg="#f1bd33", titles=[(0.05, 1.9, 275, 118, WHITE, ["Orders", "flying out?"], None, NAVY), (2.2, 4.1, 275, 118, WHITE, ["So is your", "packaging."], None, NAVY), (5.26, 6.38, 275, 180, NAVY, ["Hello?"]), (5.64, 6.38, 478, 104, NAVY, ["hello?"]), (5.93, 6.38, 604, 60, NAVY, ["hello?"]), (6.8, 8.1, 275, 124, NAVY, ["Time for", "a refill."], None, YEL), (11.3, 11.98, 275, 170, WHITE, ["Boxes."], None, NAVY), (12.2, 12.8, 275, 170, WHITE, ["Tape."], None, NAVY), (12.95, 13.55, 275, 170, WHITE, ["Cups."], None, NAVY), (13.7, 14.6, 275, 116, WHITE, ["Mailing bags."], None, NAVY), (15.05, 16.8, 275, 118, WHITE, ["One order.", "Fully stocked."], None, NAVY)],
   end=dict(at=18.0, logo="navy", top=290, px=126, col=NAVY, lines=["Running low?", "Refill."], pill="Shop packaging now", pbg=NAVY, pcol=WHITE, url="seacofpackaging.co.uk", ucol=NAVY)),
 "seacof-size-up": dict(name="Seacof: One Size Up", dur=17.4, bg=YEL, loop=16.7, titles=[(0.75, 1.72, 170, 330, NAVY, ["S"]), (2.42, 3.45, 130, 330, NAVY, ["M"]), (4.7, 5.8, 150, 330, NAVY, ["L"]), (6.8, 7.85, 130, 330, NAVY, ["XL"]), (10.75, 11.95, 200, 200, NAVY, ["XXXXXL"])],
   end=dict(at=12.1, out=16.45, logo="navy", top=290, px=90, col=NAVY, lines=["However big you get."], pill="seacofpackaging.co.uk", pbg=NAVY, pcol=WHITE, url="All your packaging in one place.", ucol=NAVY)),
}
for f, c in FILMS.items():
    d = V / f; (d / "assets/fonts").mkdir(parents=True, exist_ok=True); (d / "assets/vendor").mkdir(exist_ok=True); (d / "renders").mkdir(exist_ok=True); E = c["end"]
    for x in ("archivo-latin-900-normal", "dm-sans-latin-600-normal"): shutil.copy(V / f"seacof-ad/assets/fonts/{x}.woff2", d / "assets/fonts")
    shutil.copy(V / "seacof-without/assets/vendor/gsap.min.js", d / "assets/vendor"); shutil.copy(V / ("seacof-ad/assets/logo-white.svg" if E["logo"] == "white" else "seacof-without/assets/logo.svg"), d / "assets/brand.svg")
    for x in ("hyperframes.json", "CLAUDE.md", "AGENTS.md"): shutil.copy(V / "kdp-pack-ad" / x, d)
    (d / "package.json").write_text((V / "kdp-pack-ad/package.json").read_text().replace("kdp-pack-ad", f)); (d / "meta.json").write_text(json.dumps(dict(id=f, name=f, createdAt="2026-12-30T21:00:00.000Z")) + "\n")
    dur = c["dur"]; html, js = [], []; ln = lambda ls: "".join(f'<span class="ln"><span class="in">{l}</span></span>' for l in ls)
    for i, (a, z, top, px, col, ls, *tp) in enumerate(c["titles"]):
        if tp and tp[0]:  # printed on a strip of packing tape that unrolls across the frame
            html.append(f'<div id="t{i}" class="clip tapewrap" data-start="{a}" data-duration="{round(z - a + 0.35, 2)}" data-track-index="{2 + i % 2}" style="top:{top}px"><div class="strip" style="background:{tp[0]};color:{col};font-size:{px}px">{ls[0]}</div></div>')
            js.append(f'tl.fromTo("#t{i} .strip",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.45,ease:"power3.inOut"}},{a});tl.to("#t{i} .strip",{{clipPath:"inset(0% 0% 0% 100%)",duration:0.3,ease:"power3.in"}},{z});'); continue
        html.append(f'<div id="t{i}" class="clip title" data-start="{a}" data-duration="{round(z - a + 0.3, 2)}" data-track-index="{2 + i % 2}" style="top:{top}px;font-size:{px}px;color:{col}">{ln(ls).replace(chr(60) + "span class=" + chr(34) + "in", chr(60) + "span style=" + chr(34) + f"background:{tp[1]};padding:0 0.18em 0.06em" + chr(34) + " class=" + chr(34) + "in") if len(tp) > 1 else ln(ls)}</div>')
        js.append(f'tl.fromTo("#t{i} .in",{{yPercent:112,rotation:3}},{{yPercent:0,rotation:0,duration:0.42,ease:"back.out(1.5)",stagger:0.07}},{a});tl.to("#t{i} .in",{{yPercent:-114,duration:0.26,ease:"power3.in",stagger:0.03}},{z});')
    a = E["at"]; o = E.get("out"); L = round((o + 0.3 if o else dur) - a, 2)
    html.append(f'<div id="end" class="clip" data-start="{a}" data-duration="{L}" data-track-index="4"><img id="brand" src="assets/brand.svg" alt="Seacof Packaging" /><div id="et" class="title" style="top:{E["top"]}px;font-size:{E["px"]}px;color:{E["col"]}">{ln(E["lines"])}</div><div id="pill" style="background:{E["pbg"]};color:{E["pcol"]}">{E["pill"]}</div><div id="url" style="color:{E["ucol"]}">{E["url"]}</div></div>')
    js.append(f'tl.fromTo("#brand",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:0.45,ease:"power3.out"}},{a + 0.15});tl.fromTo("#et .in",{{yPercent:112,rotation:3}},{{yPercent:0,rotation:0,duration:0.5,ease:"back.out(1.4)",stagger:0.12}},{a + 0.05});tl.fromTo("#pill",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.45,ease:"back.out(2)"}},{a + 0.9});tl.fromTo("#url",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{a + 1.15});tl.to("#pill",{{scale:0.94,duration:0.1,ease:"power2.in"}},{a + 2.3});tl.to("#pill",{{scale:1,duration:0.35,ease:"back.out(3)"}},{a + 2.4});')
    if o: js.append(f'tl.to("#end",{{opacity:0,duration:0.25,ease:"power2.in"}},{o});')
    if c.get("loop"): html.append(f'<img id="first" class="clip" src="assets/first.jpg" alt="" data-start="{c["loop"]}" data-duration="{round(dur - c["loop"], 2)}" data-track-index="1" />'); js.append(f'tl.fromTo("#first",{{opacity:0}},{{opacity:1,duration:0.55,ease:"power1.inOut"}},{c["loop"]});')
    (d / "index.html").write_text(f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>{c["name"]}</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Archivo"; src: url("assets/fonts/archivo-latin-900-normal.woff2") format("woff2"); font-weight: 900; }}
      @font-face {{ font-family: "DM Sans"; src: url("assets/fonts/dm-sans-latin-600-normal.woff2") format("woff2"); font-weight: 600; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body, #root {{ width: 1080px; height: 1920px; overflow: hidden; background: {c["bg"]}; }}
      #root {{ position: relative; font-family: "Archivo", sans-serif; font-weight: 900; }}
      #plate, #first, #end {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
      .title {{ position: absolute; left: 0; width: 1080px; text-align: center; letter-spacing: -0.035em; line-height: 1.04; }}
      .tapewrap {{ position: absolute; left: 0; width: 1080px; height: 260px; }}
      .strip {{ position: absolute; left: -60px; top: 40px; width: 1200px; height: 176px; line-height: 168px; text-align: center; letter-spacing: -0.035em; transform: rotate(-3deg); }}
      .ln {{ display: block; overflow: hidden; padding: 0.04em 0 0.14em; margin-bottom: -0.12em; }}
      .in {{ display: inline-block; transform-origin: 0% 100%; }}
      #brand {{ position: absolute; left: 385px; top: 185px; width: 310px; height: 86px; }}
      #pill {{ position: absolute; left: 160px; top: {E['top'] + 24 + round(E['px'] * 1.1 * len(E['lines']))}px; width: 760px; height: 112px; border-radius: 56px; font-size: 54px; line-height: 108px; text-align: center; letter-spacing: -0.02em; }}
      #url {{ position: absolute; left: 60px; top: {E['top'] + 156 + round(E['px'] * 1.1 * len(E['lines']))}px; width: 960px; text-align: center; font-family: "DM Sans", sans-serif; font-weight: 600; font-size: {46 if len(E["url"]) < 30 else 38}px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-fps="30" data-width="1080" data-height="1920">
      <video id="plate" class="clip" src="assets/plate.mp4" muted playsinline data-start="0" data-duration="{dur}" data-track-index="0"></video>
      {chr(10).join("      " + h for h in html).strip()}
      <audio id="mix" src="assets/audio/mix.m4a" data-start="0" data-duration="{dur}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + j for j in js).strip()}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
''')
