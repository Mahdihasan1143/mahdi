import json
OUT="/home/user/mahdi/videos/top10-skills/index.html"
items=[("HyperFrames","heygen-com/hyperframes",82865,"#c6e26b"),
("OpenMontage","OpenMontageInc/OpenMontage",79694,"#ff7a59"),
("Video Shotcraft","Vincentwei1021/video-shotcraft",18766,"#f49ac1"),
("Remotion Skills","remotion-dev/skills",6867,"#ffa94d"),
("FFmpeg Skill","kajisho5/ffmpeg-skill",5119,"#f06bf0"),
("Anything2Explainer","Vincentwei1021/anything2explainer",3230,"#ffd43b"),
("Animated Shorts","mromidev/claude-animated-shorts",2957,"#63e6be"),
("Herk Edit Kit","nateherkai/herk-edit-kit",2754,"#74c0fc"),
("Video Talkcraft","Vincentwei1021/video-talkcraft",2274,"#dee2e6"),
("Bang Motion","bangtutorial/bang-motion",2053,"#b197fc")]
MAX=items[0][2]; HOOK=2.6; STEP=1.5; LIST=HOOK+STEP*10; END=LIST+4.6
bn=str.maketrans("0123456789","০১২৩৪৫৬৭৮৯")
cards=[];js=[]
for k in range(10):
    rank=10-k; name,repo,stars,col=items[rank-1]; t=round(HOOK+STEP*k,2); cid=f"c{rank}"
    frac=stars/MAX
    cards.append(f'''
    <div id="{cid}" class="clip card" data-start="{t}" data-duration="{STEP}" data-track-index="1">
      <div class="in" id="{cid}-in">
        <div class="rank">#{rank}<span class="rankbn">{str(rank).translate(bn)}</span></div>
        <div class="row"><div class="badge" style="background:{col}">{name[0]}</div>
          <div><div class="name">{name}</div><div class="repo">{repo}</div></div></div>
        <div class="stars"><span class="st">★</span> <span id="{cid}-n">0</span></div>
        <div class="track"><div class="bar" id="{cid}-bar" style="background:{col}"></div></div>
        <div class="prog">{rank} / 10</div>
      </div>
    </div>''')
    js.append(f'''  tl.fromTo("#{cid}-in",{{y:70,opacity:0}},{{y:0,opacity:1,duration:0.32,ease:"power3.out"}},{t});
  (function(){{const o={{v:0}};tl.to(o,{{v:{stars},duration:0.95,ease:"power2.out",onUpdate:()=>{{document.getElementById("{cid}-n").textContent=fmt(o.v)}}}},{t+0.1:.2f});}})();
  tl.fromTo("#{cid}-bar",{{scaleX:0}},{{scaleX:{max(frac,0.02):.4f},duration:0.95,ease:"power2.out"}},{t+0.1:.2f});
  tl.fromTo("#{cid} .rank",{{scale:1.25}},{{scale:1,duration:0.4,ease:"power3.out"}},{t});
  tl.to("#{cid}-in",{{y:-15,opacity:0,duration:0.2,ease:"power2.in"}},{t+STEP-0.24:.2f});''')
rows=[]
for i,(name,repo,stars,col) in enumerate(items):
    r=i+1; hl=' hl' if r==1 else ''
    rows.append(f'''        <div class="lrow{hl}" id="r{r}"><div class="lr">{r}</div><div class="badge sm" style="background:{col}">{name[0]}</div><div class="lname">{name}</div><div class="lst">★ {stars:,}</div></div>''')
    js.append(f'  tl.fromTo("#r{r}",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"power3.out"}},{LIST+0.35+0.07*(10-r):.2f});')
html=f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Noto Sans Bengali"; src: url("assets/fonts/NotoSansBengali-Bold.woff2"); font-weight: 700; }}
      :root {{ --ground:#0b0d12; --card:#161a22; --ink:#ffffff; --muted:#8b93a7; --accent:#ff8a3d; --star:#ffc940;
        --font-display:"Inter","Noto Sans Bengali",sans-serif; --font-mono:"JetBrains Mono",monospace; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html,body {{ width:1080px; height:1920px; overflow:hidden; background:var(--ground); }}
      #root {{ width:100%; height:100%; position:relative; font-family:var(--font-display); color:var(--ink);
        background: radial-gradient(900px 900px at 50% 38%, #1b2030 0%, var(--ground) 70%); }}
      .bn {{ font-family:"Noto Sans Bengali",sans-serif; font-weight:700; }}
      #hook {{ position:absolute; left:120px; top:320px; width:760px; }}
      #hook .top {{ font-family:"Archivo Black"; font-size:210px; line-height:0.9; letter-spacing:-0.04em; }}
      #hook .top b {{ color:var(--accent); }}
      #hook .l2 {{ font-size:78px; font-weight:900; line-height:1.05; margin-top:30px; letter-spacing:-0.02em; }}
      #hook .l3 {{ font-size:78px; font-weight:900; color:var(--accent); line-height:1.05; letter-spacing:-0.02em; }}
      #hook .bnl {{ font-size:46px; color:#d0d5e2; margin-top:44px; }}
      #hook .src {{ font-family:var(--font-mono); font-size:30px; color:var(--muted); margin-top:40px; }}
      .card {{ position:absolute; left:120px; top:300px; width:760px; height:940px; }}
      .in {{ width:100%; height:100%; }}
      .rank {{ font-family:"Archivo Black"; font-size:230px; line-height:1; letter-spacing:-0.05em; transform-origin:left center; }}
      .rankbn {{ font-family:"Noto Sans Bengali"; font-size:64px; color:var(--muted); margin-left:24px; letter-spacing:0; vertical-align:top; }}
      .row {{ display:flex; align-items:center; gap:30px; margin-top:60px; }}
      .badge {{ width:120px; height:120px; border-radius:28px; color:#111; font-family:"Archivo Black"; font-size:64px;
        display:flex; align-items:center; justify-content:center; flex:none; }}
      .badge.sm {{ width:54px; height:54px; border-radius:14px; font-size:28px; }}
      .name {{ font-size:66px; font-weight:900; letter-spacing:-0.02em; line-height:1.05; }}
      .repo {{ font-family:var(--font-mono); font-size:28px; color:var(--muted); margin-top:10px; }}
      .stars {{ font-size:120px; font-weight:900; margin-top:80px; font-variant-numeric:tabular-nums; letter-spacing:-0.03em; }}
      .st {{ color:var(--star); font-size:100px; }}
      .track {{ width:660px; height:30px; border-radius:15px; background:#232838; margin-top:40px; overflow:hidden; }}
      .bar {{ width:100%; height:100%; border-radius:15px; transform-origin:left center; }}
      .prog {{ font-family:var(--font-mono); font-size:30px; color:var(--muted); margin-top:40px; }}
      #list {{ position:absolute; left:120px; top:300px; width:660px; }}
      #list .h {{ font-size:54px; font-weight:900; letter-spacing:-0.02em; }}
      #list .h span {{ color:var(--accent); }}
      #list .hs {{ font-family:var(--font-mono); font-size:28px; color:var(--muted); margin:10px 0 26px; }}
      .lrow {{ display:flex; align-items:center; gap:20px; height:62px; padding:0 18px; border-radius:14px; margin-bottom:6px; background:var(--card); }}
      .lrow.hl {{ background:linear-gradient(90deg,#3c4a1c,#1d2414); outline:3px solid #c6e26b; }}
      .lr {{ width:46px; font-size:34px; font-weight:900; text-align:right; font-variant-numeric:tabular-nums; }}
      .lname {{ flex:1; font-size:31px; font-weight:700; white-space:nowrap; overflow:hidden; }}
      .lst {{ font-size:30px; font-weight:900; font-variant-numeric:tabular-nums; }}
      #list .f {{ font-size:38px; margin-top:14px; color:#d0d5e2; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END:.2f}" data-width="1080" data-height="1920">
      <div id="hook" class="clip" data-start="0" data-duration="{HOOK}" data-track-index="0">
        <div class="in" id="hook-in">
          <div class="top">TOP <b>10</b></div>
          <div class="l2">Claude skills</div>
          <div class="l3">for making video</div>
          <div class="bnl bn">ভিডিও বানানোর সেরা ১০টা skill</div>
          <div class="src">ranked by GitHub ★</div>
        </div>
      </div>
{''.join(cards)}
      <div id="list" class="clip" data-start="{LIST:.2f}" data-duration="{END-LIST:.2f}" data-track-index="2">
        <div class="in" id="list-in">
          <div class="h">Top 10 <span>video skills</span></div>
          <div class="hs">GitHub ★ · as shown 11 Nov</div>
{chr(10).join(rows)}
          <div class="f bn" id="foot">সবগুলো ফ্রি · GitHub-এ আছে</div>
        </div>
      </div>
    </div>
    <script>
      const fmt = v => Math.round(v).toLocaleString("en-US");
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#hook .top", {{ scale: 1 }}, {{ scale: 1.06, duration: 2.3, ease: "none", transformOrigin: "left center" }}, 0);
      tl.to("#hook-in", {{ y: -80, opacity: 0, duration: 0.25, ease: "power2.in" }}, {HOOK-0.27:.2f});
{chr(10).join(js)}
      tl.fromTo("#list .h, #list .hs", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {LIST:.2f});
      tl.fromTo("#foot", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {LIST+1.4:.2f});
      tl.fromTo("#r1", {{ scale: 1 }}, {{ scale: 1.04, duration: 0.3, yoyo: true, repeat: 1, ease: "power2.inOut" }}, {LIST+1.6:.2f});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
open(OUT,"w").write(html); print("ok", END)
