"""Build public/index.html for the Lydigital / Bloom Instagram reel (1080×1920, 30 fps).

Footage (made by prep_footage.py): phone-main.mp4 0–29.0 s, desk-sparkle.mp4 29.0–31.6 s,
phone-reprise.mp4 31.6–36.6 s under the price card, then the animated logo end card to 43.0 s.
Captions: groups timed to the voiceover's speech chunks (silencedetect -38 dB), words lit in turn.
Usage: python3 build_composition.py <project dir>
"""
import html
import json
import sys

P = sys.argv[1]
DUR = 43.0

# (start, end, text) — boundaries from the pauses in the voiceover
GROUPS = [
    (1.50, 2.30, "Íme a Bloom,"),
    (2.42, 4.25, "egy weboldalsablon szépségszalonoknak."),
    (4.45, 5.45, "Elegáns, nőies,"),
    (5.45, 7.25, "és azonnal személyes hangulatot teremt."),
    (7.62, 8.75, "A ferde futószalag"),
    (8.75, 10.05, "sorolja a szolgáltatásokat."),
    (10.30, 11.75, "A kezelések íves kártyákon,"),
    (11.75, 13.45, "egy pillantásra átláthatók."),
    (13.58, 15.15, "Az árlista a kedvencem:"),
    (15.28, 16.45, "unalmas táblázat helyett"),
    (16.45, 17.80, "lapozható kártyapakli."),
    (17.93, 19.65, "Jön a személyes bemutatkozás"),
    (19.85, 21.40, "és a vendégvélemények helye."),
    (21.48, 23.45, "A végén időpontkérő űrlap,"),
    (23.50, 24.55, "ahol a vendég a kezelést"),
    (24.55, 25.50, "is kiválaszthatja."),
    (25.58, 27.25, "A menüből egyetlen koppintással"),
    (27.25, 28.95, "bármelyik részre ugorhatsz."),
    (29.12, 30.20, "És figyeld a kurzort"),
    (30.20, 31.30, "követő apró csillogást!"),
    (31.50, 32.40, "Ha tetszik,"),
    (32.52, 33.55, "a te szalonodra szabom"),
    (33.55, 34.70, "70 ezer forintért,"),
    (34.90, 36.42, "a te szövegeiddel beállítva."),
    (36.75, 38.45, "A demót a bio linkben megtalálod."),
    (38.70, 40.30, "Ha érdekel, írj nyugodtan."),
]

T_DESK, T_REPRISE, T_END = 29.0, 31.6, 36.6


def word_times(g0, g1, words):
    """Spread the group's speech time over its words by letter count."""
    span = (g1 - g0) * 0.92
    w = [max(2, len(x.strip(",.:!?"))) + 1 for x in words]
    tot, t, out = sum(w), g0, []
    for k in w:
        out.append(round(t, 3))
        t += span * k / tot
    return out


caps, cap_js = [], []
for i, (g0, g1, text) in enumerate(GROUPS):
    words = text.split()
    spans = "".join(f'<span class="w" id="c{i}w{j}">{html.escape(x)}</span> ' for j, x in enumerate(words)).strip()
    s = round(g0 - 0.08, 3)
    d = round(g1 - s + (0.12 if i + 1 < len(GROUPS) and GROUPS[i + 1][0] - g1 > 0.1 else 0.0), 3)
    caps.append(f'<div id="cap{i}" class="clip cap" data-track-kind="captions" data-start="{s}" data-duration="{d}" data-track-index="9">'
                f'<div class="pill" id="cp{i}"><span class="bub">{spans}</span></div></div>')
    cap_js.append({"i": i, "s": s, "e": round(s + d, 3), "wt": word_times(g0, g1, words)})

doc = f"""<!DOCTYPE html>
<html lang="hu">
<head>
<meta charset="utf-8">
<title>Lydigital – Bloom reel</title>
<script src="vendor/gsap.min.js"></script>
<style>
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#FDE7CF}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Playfair Display",serif;
  --coral:#EE4E1E;--pink:#EC3F7C;--cream:#FFF8F1}}
#bg{{position:absolute;inset:0;background:radial-gradient(ellipse 900px 1300px at 50% 45%,#FEEEDC 0%,#FDE7CF 55%,#F9DABD 100%)}}
.card{{position:absolute;left:116px;top:77px;width:848px;height:1766px;object-fit:cover;border-radius:46px;
  box-shadow:0 30px 80px rgba(160,70,40,.28),0 0 0 6px rgba(255,255,255,.55)}}
#desk{{position:absolute;left:40px;top:540px;width:1000px;height:520px;object-fit:cover;border-radius:30px;
  box-shadow:0 30px 80px rgba(160,70,40,.30),0 0 0 6px rgba(255,255,255,.6)}}
#desk-tag{{position:absolute;left:0;width:1080px;top:420px;text-align:center}}
#desk-tag span{{display:inline-block;font:600 34px/1 Montserrat,sans-serif;letter-spacing:.12em;text-transform:uppercase;
  color:#C9431E;background:rgba(255,250,244,.92);padding:16px 30px;border-radius:40px}}
#dim{{position:absolute;inset:0;background:rgba(253,231,207,.55)}}
#price{{position:absolute;left:0;width:1080px;top:470px;text-align:center}}
#price .box{{display:inline-block;background:rgba(255,250,244,.97);border-radius:40px;padding:44px 76px 50px;
  box-shadow:0 30px 80px rgba(160,70,40,.25)}}
#price .eb{{font:600 30px/1 Montserrat,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#B9563A}}
#price .num{{font:700 150px/1.05 "Playfair Display",serif;margin-top:18px;display:inline-block;
  background:linear-gradient(90deg,var(--coral),var(--pink));-webkit-background-clip:text;background-clip:text;color:transparent}}
#price .sub{{font:500 italic 40px/1.3 "Playfair Display",serif;color:#7A3A2C;margin-top:12px}}
.logo{{position:absolute;left:0;top:150px;width:1080px;height:1080px}}
#url{{position:absolute;left:0;width:1080px;top:880px;text-align:center;font:600 34px/1 Montserrat,sans-serif;
  letter-spacing:.22em;color:#D9573A}}
.cap{{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}}
.pill{{position:absolute;left:90px;right:90px;bottom:680px;text-align:center}}
.pill .w{{display:inline-block;font:700 64px/1.22 "Playfair Display",serif;padding:0 2px;
  background:linear-gradient(90deg,var(--coral),var(--pink));-webkit-background-clip:text;background-clip:text;color:transparent;
  opacity:.32}}
.bub{{display:inline-block;background:rgba(255,250,244,.94);border-radius:34px;padding:16px 34px 20px;
  box-shadow:0 18px 50px rgba(150,60,30,.22)}}
</style>
</head>
<body>
<div id="root" data-composition-id="lydigital-reel" data-start="0" data-duration="{DUR}" data-fps="30" data-width="1080" data-height="1920">
<div id="bg"></div>
<video id="phone" class="clip card" src="phone-main.mp4" muted playsinline data-start="0" data-duration="{T_DESK}" data-media-start="0" data-track-index="1"></video>
<div id="desk-scene" class="clip" data-start="{T_DESK}" data-duration="{round(T_REPRISE - T_DESK, 3)}" data-track-index="2" style="position:absolute;inset:0">
  <div id="desk-tag"><span id="desk-tag-in">✦ asztali nézet ✦</span></div>
</div>
<video id="desk" class="clip" src="desk-sparkle.mp4" muted playsinline data-start="{T_DESK}" data-duration="{round(T_REPRISE - T_DESK, 3)}" data-media-start="0" data-track-index="3"></video>
<video id="reprise" class="clip card" src="phone-reprise.mp4" muted playsinline data-start="{T_REPRISE}" data-duration="{round(T_END - T_REPRISE, 3)}" data-media-start="0" data-track-index="1"></video>
<div id="price-scene" class="clip" data-start="{T_REPRISE}" data-duration="{round(T_END - T_REPRISE, 3)}" data-track-index="4" style="position:absolute;inset:0">
  <div id="dim"></div>
  <div id="price"><div class="box" id="price-box">
    <div class="eb">a te szalonodra szabva</div>
    <div class="num" id="price-num">70 000 Ft</div>
    <div class="sub">a te szövegeiddel beállítva</div>
  </div></div>
</div>
<div id="end-scene" class="clip" data-start="{T_END - 0.3}" data-duration="{round(DUR - T_END + 0.3, 3)}" data-track-index="5" style="position:absolute;inset:0">
  <div id="end-bg" style="position:absolute;inset:0;background:radial-gradient(ellipse 900px 1300px at 50% 45%,#FEEEDC 0%,#FDE7CF 55%,#F9DABD 100%)"></div>
  <img id="logo-word" class="logo" src="logo-word.png" alt="">
  <img id="logo-flower" class="logo" src="logo-flower.png" alt="">
  <div id="url">LYDIGITAL.HU</div>
</div>
{chr(10).join(caps)}
<audio id="vo" src="voice.wav" data-start="0" data-duration="41.1" data-track-index="10"></audio>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
const CAPS = {json.dumps(cap_js)};
const T_DESK={T_DESK}, T_REPRISE={T_REPRISE}, T_END={T_END}, DUR={DUR};

// opening: the phone card settles in from a slight zoom
tl.fromTo("#phone",{{scale:1.06}},{{scale:1,duration:1.2,ease:"power3.out"}},0);
// phone card leaves for the desktop insert
tl.to("#phone",{{scale:.94,opacity:0,duration:.25,ease:"power2.in"}},T_DESK-0.25);
// desktop insert: pop in, slow push-in, out
tl.fromTo("#desk",{{scale:.86,opacity:0}},{{scale:1,opacity:1,duration:.35,ease:"back.out(1.6)"}},T_DESK);
tl.to("#desk",{{scale:1.07,duration:2.0,ease:"none"}},T_DESK+.35);
tl.fromTo("#desk-tag-in",{{y:20,opacity:0}},{{y:0,opacity:1,duration:.3,ease:"power2.out"}},T_DESK+.1);
tl.to(["#desk","#desk-tag-in"],{{opacity:0,duration:.2}},T_REPRISE-0.2);
// reprise + price card
tl.fromTo("#reprise",{{scale:.94,opacity:0}},{{scale:1,opacity:1,duration:.35,ease:"power2.out"}},T_REPRISE);
tl.fromTo("#dim",{{opacity:0}},{{opacity:1,duration:.4}},T_REPRISE+.7);
tl.fromTo("#price-box",{{y:60,scale:.9,opacity:0}},{{y:0,scale:1,opacity:1,duration:.55,ease:"back.out(1.5)"}},32.45);
tl.fromTo("#price-num",{{scale:1}},{{scale:1.07,duration:.25,yoyo:true,repeat:1,ease:"power2.out"}},33.55);
tl.to(["#reprise","#price-box","#dim"],{{opacity:0,duration:.3,ease:"power2.in"}},T_END-0.3);
// end card: wordmark wipes in, the flower blooms, a slow breath to the end
tl.fromTo("#end-bg",{{opacity:0}},{{opacity:1,duration:.3}},T_END-0.3);
tl.fromTo("#logo-word",{{clipPath:"inset(0% 100% 0% 0%)",y:24}},{{clipPath:"inset(0% 0% 0% 0%)",y:0,duration:1.1,ease:"power3.inOut"}},T_END);
tl.fromTo("#logo-flower",{{scale:0,rotation:-25,opacity:0,transformOrigin:"78% 58%"}},{{scale:1,rotation:0,opacity:1,duration:1.0,ease:"back.out(1.7)"}},T_END+0.85);
tl.fromTo(".logo",{{scale:1}},{{scale:1.04,duration:DUR-T_END-1.9,ease:"sine.inOut",transformOrigin:"50% 55%"}},T_END+1.85);
tl.fromTo("#url",{{y:20,opacity:0}},{{y:0,opacity:1,duration:.5,ease:"power2.out"}},T_END+1.5);

// captions: group rises in, each word lights up as it is spoken
for (const c of CAPS) {{
  const pill = "#cp"+c.i;
  tl.fromTo(pill,{{y:22,opacity:0}},{{y:0,opacity:1,duration:.18,ease:"power2.out"}},c.s);
  c.wt.forEach((t,j)=>{{
    const w = "#c"+c.i+"w"+j;
    tl.fromTo(w,{{opacity:.32,scale:1}},{{opacity:1,scale:1.08,duration:.12,ease:"power2.out"}},t);
    tl.to(w,{{scale:1,duration:.18,ease:"power2.out"}},t+.14);
  }});
  tl.to(pill,{{opacity:0,duration:.1,ease:"power2.in"}},c.e-0.1);
  tl.set(pill,{{opacity:0}},c.e);
}}
window.__timelines = window.__timelines || {{}};
window.__timelines["lydigital-reel"] = tl;
</script>
</body>
</html>
"""
open(f"{P}/public/index.html", "w").write(doc)
json.dump([{"start": g0, "end": g1, "text": t} for g0, g1, t in GROUPS], open(f"{P}/transcript.json", "w"),
          ensure_ascii=False, indent=1)
print("ok", len(GROUPS), "caption groups")
