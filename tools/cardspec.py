"""Build a Posts card's video from its stored compact spec (card.spec), so a card can be rebuilt from the card alone.

Compact spec (what Penny stores on the card):
  scenes = [[kicker, [head lines], [body lines], [bubble lines], [cast]], ...]   bubble i is said by cast[i % len(cast)]
  memes_rel = [{"scene": k, "at": s, "kind": ..., ...}]  (seconds from that scene's start)  or  memes = [{"t": story s, ...}]
  bgs = {"0": "ROOM-01", ...}, threeway = {"<scene>": {...}}, plus every daily.py key (cold_open, hook, music, positions, ...)
Scenes are timed by tools/pacing.py. Head line 1 is white, line 2+ lime.

    python3 tools/cardspec.py <spec.json> <out.mp4> <cover.jpg> [a|b]
No numbers live here: every figure is in the spec and comes from a Theo fact sheet."""
import sys, os, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pacing

POSE = {"theo": ["nod", "brow"], "penny": ["jump", "point", "wave"], "ada": ["thumbs", "spin"], "kit": ["nod"], "roz": ["brow"]}
INK, LIME = "#F2F2EE", "#C8F03C"

def expand(C):
    S = copy.deepcopy(C)
    sc = []
    for i, s in enumerate(C["scenes"]):
        kick, heads, body, says, cast = s[:5]
        hl = s[5] if len(s) > 5 else -1
        hs = [(h, INK if j == 0 else LIME) for j, h in enumerate(heads)]
        bl = [(0, 0, cast[j % len(cast)], ln, POSE.get(cast[j % len(cast)], ["nod"])[(i + j) % len(POSE.get(cast[j % len(cast)], ["nod"]))]) for j, ln in enumerate(says)]
        sc.append((0, 0, kick, hs, body, bl, cast, hl))
    S["scenes"] = sc
    vis = {int(k): tuple(v) for k, v in (C.get("vis") or {}).items()}
    pacing.pace(S, vis)
    for key in ("bgs", "threeway", "charts", "cast_h", "cast_x"):
        if C.get(key): S[key] = {int(k): v for k, v in C[key].items()}
    if C.get("memes_rel"):
        S["memes"] = []
        for m in C["memes_rel"]:
            m = dict(m); k = m.pop("scene"); at = m.pop("at"); t0, t1 = S["scenes"][k][0], S["scenes"][k][1]
            m["t"] = round(min(t0 + at, t1 - m.get("dur", 1.5)), 2); S["memes"].append(m)
    S.setdefault("bpm", 112); S.setdefault("root", 55); S.setdefault("seed", 1); S.setdefault("mel", 0); S.setdefault("chart", "climb")
    if C.get("b_heads"): S["b"] = {"hook": [(h, INK if j == 0 else LIME) for j, h in enumerate(C["b_heads"])]}
    return S

if __name__ == "__main__":
    import daily
    C = json.load(open(sys.argv[1])); S = expand(C)
    print(json.dumps([(round(s[0], 1), round(s[1], 1), s[2]) for s in S["scenes"]]), S["end"], [(m["kind"], m["t"]) for m in S.get("memes", [])])
    print(daily.build(S, sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "a", workdir=os.path.dirname(os.path.abspath(sys.argv[2]))))
