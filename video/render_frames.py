import json, html, sys, datetime, os
d = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
picks = d["picks"][:3]; reg = d["regime"]; sent = d.get("market_sentiment", {})
date = datetime.date.fromisoformat(d["date"]).strftime("%a %d %b %Y")
state = reg["state"].upper()
color = {"RISK-ON":"#22c55e","NEUTRAL":"#eab308","RISK-OFF":"#ef4444"}.get(state,"#94a3b8")
CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;background:#0b0f14;color:#e6edf3;font-family:Inter,system-ui,sans-serif;padding:96px 72px;display:flex;flex-direction:column}}
.kicker{{font-size:32px;letter-spacing:.18em;color:#8b98a5;text-transform:uppercase}}
h1{{font-size:92px;line-height:1.02;margin-top:18px;font-weight:800}}
.date{{font-size:36px;color:#8b98a5;margin-top:14px}}
.regime{{margin-top:60px;border:4px solid {color};border-radius:28px;padding:40px}}
.pill{{display:inline-block;background:{color};color:#06100a;font-weight:800;font-size:44px;padding:14px 28px;border-radius:16px}}
.regime ul{{margin-top:30px;font-size:40px;line-height:1.5;color:#cbd5e1;list-style:none}}
.regime li:before{{content:"— ";color:{color}}}
.big{{margin-top:60px;font-size:40px;line-height:1.5;color:#a3b1c2}}
.rank{{font-size:36px;color:#38bdf8;letter-spacing:.14em;text-transform:uppercase;margin-top:60px}}
.sym{{font-size:120px;font-weight:800;line-height:1;margin-top:16px}}
.name{{font-size:40px;color:#8b98a5;margin-top:14px}}
.scorebox{{margin-top:56px;display:flex;align-items:baseline;gap:16px}} .score{{font-size:150px;font-weight:800;color:#38bdf8;line-height:1}} .score span{{font-size:44px;color:#8b98a5;font-weight:500}}
.bar{{height:22px;background:#1f2a37;border-radius:11px;margin-top:26px;overflow:hidden}} .bar i{{display:block;height:100%;background:linear-gradient(90deg,#38bdf8,#22c55e)}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:34px 40px;margin-top:64px;font-size:50px;font-weight:600}}
.grid b{{display:block;font-size:28px;color:#8b98a5;font-weight:500;letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px}}
.why{{margin-top:64px;font-size:38px;color:#cbd5e1;line-height:1.5;list-style:none}} .why li:before{{content:"✓ ";color:#22c55e}}
.foot{{margin-top:auto;font-size:30px;color:#8b98a5;line-height:1.45;border-top:1px solid #1f2a37;padding-top:30px}} .foot b{{color:#e6edf3}}
.stat{{margin-top:50px;background:#121922;border-radius:28px;padding:40px}} .stat .n{{font-size:110px;font-weight:800;color:#22c55e;line-height:1}} .stat .l{{font-size:34px;color:#8b98a5;margin-top:10px;line-height:1.4}}
"""
def page(body): return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
foot = '<div class="foot"><b>Rules-based screen, not a recommendation.</b> Scores from trend, momentum, relative strength, volume and headline tone. Do your own research.</div>'
frames = []
frames.append(page(f"""<div class="kicker">NIFTY 200 · pre-market screen</div><h1>Today's top 3 setups</h1><div class="date">{date} · {len(d['stocks'])} stocks scored before the bell</div>
<div class="regime"><span class="pill">{state} · {reg['exposure_pct']}% exposure</span><ul>{''.join(f'<li>{html.escape(n)}</li>' for n in reg['notes'][:4])}</ul></div>
<div class="big">Headline tone, last 7 days: <b style="color:#22c55e">{sent.get('pos',0)} positive</b> · <b style="color:#ef4444">{sent.get('neg',0)} negative</b> · {sent.get('neu',0)} neutral</div>{foot}"""))
for i,p in enumerate(picks,1):
    frames.append(page(f"""<div class="kicker">NIFTY 200 · pre-market screen · {date}</div><div class="rank">Setup #{i} of 3</div>
<div class="sym">{html.escape(p['symbol'].replace('.NS',''))}</div><div class="name">{html.escape(p['name'])}</div>
<div class="scorebox"><div class="score">{p['score']:.0f}<span>/100</span></div></div><div class="bar"><i style="width:{p['score']}%"></i></div>
<div class="grid"><div><b>Last close</b>₹{p['close']:,.1f}</div><div><b>Entry zone</b>₹{p['entry_low']:,.0f}–{p['entry_high']:,.0f}</div><div><b>2 ATR stop</b>₹{p['stop']:,.1f}</div><div><b>2R level</b>₹{p['target_2r']:,.1f}</div></div>
<ul class="why">{''.join(f'<li>{html.escape(w)}</li>' for w in p['why'][:4])}</ul>{foot}"""))
b = json.load(open("data/backtest.json")); pr = b.get("pick_rule", {}); e60 = (pr.get("excess_60d") or b["all"]["excess_60d"])
frames.append(page(f"""<div class="kicker">Does this screen actually work?</div><h1>The evidence, not the hype</h1><div class="date">Backtest {b['from'][:4]}–{b['to'][:4]} · {b['symbols']} stocks · {b['observations']:,} observations</div>
<div class="stat"><div class="n">{e60['hit_rate']:.0f}%</div><div class="l">of screened setups beat NIFTY 50 over the next 60 trading days</div></div>
<div class="stat"><div class="n">{e60['median']:+.1f}%</div><div class="l">median excess return vs the index over 60 days (mean {e60['mean']:+.1f}%)</div></div>
<div class="big">Edge is small and only shows up with a stop and position sizing. Full method and every day's brief are free on the dashboard. Link in bio.</div>{foot}"""))
for i,f in enumerate(frames): open(f"{out}/{i:02d}.html","w").write(f)
print(len(frames),"frames")
