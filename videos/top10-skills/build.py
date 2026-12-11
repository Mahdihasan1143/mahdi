# Generates index.html for "Top 10 Claude video skills" (v2). Edit data/timing here, then: python3 build.py
import random, os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"index.html")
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
MAX=items[0][2]
bn=str.maketrans("0123456789","০১২৩৪৫৬৭৮৯")
# ---- timing (locked to the music: 125 bpm, beat = 0.48 s, first beat 0.095 s) ----
B=0.48; B0=0.095
HOOK=round(B0+3*B,3)                      # 1.535
slots={}; t=HOOK
for rank in range(10,1,-1):
    slots[rank]=(round(t,3),round(3*B,3)); t+=3*B   # every card = 3 beats
TEASE=(round(t,3),round(2*B,3)); t+=2*B   # 2 beats, over the music's break
slots[1]=(round(t,3),round(6*B,3)); t+=6*B   # #1 lands as the music comes back in
LIST=round(t,3); END=24.0
ONE=slots[1][0]
def card(rank):
    name,repo,stars,col=items[rank-1]; s,d=slots[rank]; cid=f"c{rank}"
    gold=' gold' if rank==1 else ''
    return f'''
      <div id="{cid}" class="clip card{gold}" data-start="{s}" data-duration="{d}" data-track-index="2">
        <div class="in" id="{cid}-in"><div class="push" id="{cid}-push">
          <div class="rankwrap"><div class="rank" id="{cid}-rank">#{rank}</div></div>
          <div class="rankbn bn">{rank if False else str(rank).translate(bn)} নম্বর</div>
          <div class="row"><div class="badge" id="{cid}-badge" style="background:{col}">{name[0]}</div>
            <div class="name" id="{cid}-name" style="font-size:{min(62, int(450/(0.6*len(name))))}px">{name}</div></div>
          <div class="repo" id="{cid}-repo">{repo}</div>
          <div class="stars" id="{cid}-stars"><span class="st">★</span> <span id="{cid}-n">0</span></div>
          <div class="track"><div class="bar" id="{cid}-bar" style="background:{col}"></div></div>
          <div class="dots">{''.join(f'<i class="{"on" if k>=rank else ""}"></i>' for k in range(10,0,-1))}</div>
        </div></div>
      </div>'''

def card_js(rank):
    name,repo,stars,col=items[rank-1]; s,d=slots[rank]; c=f"c{rank}"; frac=max(stars/MAX,0.025)
    cnt=1.3 if rank==1 else 0.9
    j=f'''
      tl.to("#bg",{{"--c1":"{col}",duration:0.5,ease:"power2.out"}},{s});
      tl.fromTo("#{c}-in",{{y:140,opacity:0}},{{y:0,opacity:1,duration:0.38,ease:"expo.out"}},{s});
      tl.fromTo("#{c}-push",{{scale:1}},{{scale:1.035,duration:{d},ease:"none"}},{s});
      tl.fromTo("#{c}-rank",{{yPercent:105}},{{yPercent:0,duration:0.42,ease:"expo.out"}},{s+0.04:.2f});
      tl.fromTo("#{c}-badge",{{scale:0,rotation:-25}},{{scale:1,rotation:0,duration:0.45,ease:"back.out(2.2)"}},{s+0.1:.2f});
      tl.fromTo("#{c}-name, #{c}-repo",{{x:40,opacity:0}},{{x:0,opacity:1,duration:0.35,stagger:0.06,ease:"power3.out"}},{s+0.14:.2f});
      (function(){{const o={{v:0}};tl.to(o,{{v:{stars},duration:{cnt},ease:"power3.out",onUpdate:()=>{{document.getElementById("{c}-n").textContent=fmt(o.v)}}}},{s+0.15:.2f});}})();
      tl.fromTo("#{c}-bar",{{scaleX:0}},{{scaleX:{frac:.4f},duration:{cnt},ease:"power3.out"}},{s+0.15:.2f});
      tl.fromTo("#{c}-stars",{{scale:1}},{{scale:1.07,duration:0.12,yoyo:true,repeat:1,ease:"power2.out"}},{s+0.15+cnt-0.1:.2f});'''
    if rank!=1:
        j+=f'''
      tl.to("#{c}-in",{{y:-36,opacity:0,duration:0.2,ease:"power2.in"}},{s+d-0.24:.2f});'''
    return j

# confetti (seeded => deterministic)
rnd=random.Random(7); conf=[]; conf_js=[]
cols=["#c6e26b","#ffc940","#ff7a59","#74c0fc","#f49ac1","#ffffff"]
for i in range(46):
    w=rnd.choice([10,14,18]); h=rnd.choice([18,26,34])
    conf.append(f'<div class="cf" id="cf{i}" style="width:{w}px;height:{h}px;background:{rnd.choice(cols)}"></div>')
    ang=rnd.uniform(-3.0,0.1); dist=rnd.uniform(260,620)
    import math
    dx=math.cos(ang)*dist; dy=math.sin(ang)*dist
    conf_js.append(f'tl.fromTo("#cf{i}",{{x:0,y:0,rotation:0,opacity:1}},{{x:{dx:.0f},y:{dy:.0f},rotation:{rnd.uniform(-540,540):.0f},duration:0.7,ease:"expo.out"}},{ONE:.2f});'
                   f'tl.to("#cf{i}",{{y:"+={rnd.uniform(700,1100):.0f}",x:"+={rnd.uniform(-80,80):.0f}",rotation:"+={rnd.uniform(-360,360):.0f}",opacity:0,duration:{rnd.uniform(1.6,2.2):.2f},ease:"power1.in"}},{ONE+0.7:.2f});')

rows=[]; rows_js=[]
for i,(name,repo,stars,col) in enumerate(items):
    r=i+1; hl=' hl' if r==1 else ''; frac=max(stars/MAX,0.06)
    rows.append(f'''          <div class="lrow{hl}" id="r{r}"><div class="lbar" id="rb{r}" style="background:{col}"></div><div class="lr">{r}</div><div class="badge sm" style="background:{col}">{name[0]}</div><div class="lname">{name}</div><div class="lst">★ {stars:,}</div></div>''')
    rows_js.append(f'tl.fromTo("#r{r}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.35,ease:"power3.out"}},{LIST+0.3+0.06*i:.2f});'
                   f'tl.fromTo("#rb{r}",{{scaleX:0}},{{scaleX:{frac:.4f},duration:0.9,ease:"power3.out"}},{LIST+0.45+0.06*i:.2f});')

SFXLEN={"w1.mp3":1.0,"w2.mp3":1.0,"pop.mp3":0.5,"riser.mp3":1.5,"impact.mp3":2.5}
def a(id_,src,start,vol,dur=None):
    dur=dur or SFXLEN[src]; trk=8 if id_=="music" else (10 if id_=="impact" else 9)
    return f'<audio id="{id_}" class="clip" src="assets/audio/{src}" data-start="{start:.3f}" data-duration="{dur}" data-volume="{vol}" data-track-index="{trk}"></audio>'
aud=[a("music","music.mp3",0,0.6,END)]
k=0
for rank in range(10,1,-1):
    f,on=[("w1.mp3",0.431),("w2.mp3",0.025)][k%2]
    aud.append(a(f"wh{rank}",f,max(slots[rank][0]+0.033-on,0),0.45)); k+=1
aud.append(a("wh-list","w2.mp3",LIST+0.033-0.025,0.45))
aud.append(a("riser","riser.mp3",ONE-1.283,0.6))
aud.append(a("impact","impact.mp3",ONE+0.033-0.05,0.85))
aud.append(a("pop1","pop.mp3",LIST+1.9+0.033-0.05,0.6))

CROWN='<svg viewBox="0 0 100 70" width="150" height="105"><path d="M6 62 L12 16 L34 38 L50 6 L66 38 L88 16 L94 62 Z" fill="#ffc940" stroke="#b8860b" stroke-width="4" stroke-linejoin="round"/><circle cx="12" cy="14" r="7" fill="#ffc940"/><circle cx="50" cy="6" r="7" fill="#ffc940"/><circle cx="88" cy="14" r="7" fill="#ffc940"/></svg>'

html=f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Noto Sans Bengali"; src: url("assets/fonts/NotoSansBengali-Bold.woff2"); font-weight: 700; }}
      :root {{ --ground:#07080d; --card:rgba(255,255,255,0.06); --ink:#fff; --muted:#9aa3b8; --accent:#ff8a3d; --star:#ffc940;
        --font-display:"Inter","Noto Sans Bengali",sans-serif; --font-mono:"JetBrains Mono",monospace; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html,body {{ width:1080px; height:1920px; overflow:hidden; background:var(--ground); }}
      #root {{ width:100%; height:100%; position:relative; font-family:var(--font-display); color:var(--ink); overflow:hidden; }}
      .bn {{ font-family:"Noto Sans Bengali",sans-serif; font-weight:700; }}
      #bg {{ --c1:#ff8a3d; position:absolute; inset:0; background:var(--ground); }}
      .blob {{ position:absolute; border-radius:50%; filter:blur(90px); }}
      #b1 {{ width:900px; height:900px; left:-200px; top:200px; background:radial-gradient(circle, var(--c1) 0%, transparent 65%); opacity:0.55; }}
      #b2 {{ width:800px; height:800px; left:420px; top:900px; background:radial-gradient(circle, #3b5bdb 0%, transparent 65%); opacity:0.45; }}
      #b3 {{ width:600px; height:600px; left:500px; top:-100px; background:radial-gradient(circle, #7048e8 0%, transparent 65%); opacity:0.35; }}
      #grid {{ position:absolute; left:0; top:-200px; width:1080px; height:2400px; opacity:0.13;
        background-image:linear-gradient(rgba(255,255,255,.5) 1px, transparent 1px),linear-gradient(90deg, rgba(255,255,255,.5) 1px, transparent 1px);
        background-size:90px 90px; }}
      #vig {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,.75) 100%); }}
      #hook {{ position:absolute; left:120px; top:345px; width:760px; }}
      #hook .top {{ font-family:"Archivo Black"; font-size:230px; line-height:0.88; letter-spacing:-0.045em; }}
      #hook .top b {{ color:var(--accent); display:inline-block; }}
      #hook .l2 {{ font-size:80px; font-weight:900; line-height:1.05; margin-top:34px; letter-spacing:-0.025em; }}
      #hook .l3 {{ font-size:80px; font-weight:900; color:var(--accent); line-height:1.05; letter-spacing:-0.025em; }}
      #hook .bnl {{ font-size:48px; color:#e3e7f1; margin-top:40px; }}
      #hook .src {{ display:inline-block; font-family:var(--font-mono); font-size:30px; color:#cfd5e4; margin-top:36px;
        padding:12px 22px; border:2px solid rgba(255,255,255,.25); border-radius:40px; }}
      .card {{ position:absolute; left:120px; top:330px; width:630px; height:940px; }}
      .in, .push {{ width:100%; height:100%; transform-origin:0% 50%; }}
      .rankwrap {{ overflow:hidden; height:230px; }}
      .rank {{ font-family:"Archivo Black"; font-size:240px; line-height:0.95; letter-spacing:-0.055em; }}
      .gold .rank {{ color:#c6e26b; text-shadow:0 0 60px rgba(198,226,107,.55); }}
      .rankbn {{ font-size:40px; color:var(--muted); margin-top:4px; }}
      .row {{ display:flex; align-items:center; gap:28px; margin-top:54px; }}
      .badge {{ width:118px; height:118px; border-radius:30px; color:#111; font-family:"Archivo Black"; font-size:62px;
        display:flex; align-items:center; justify-content:center; flex:none; box-shadow:0 14px 40px rgba(0,0,0,.45); }}
      .badge.sm {{ width:50px; height:50px; border-radius:13px; font-size:28px; box-shadow:none; position:relative; }}
      .name {{ white-space:nowrap; font-size:62px; font-weight:900; letter-spacing:-0.025em; line-height:1.05; }}
      .repo {{ font-family:var(--font-mono); font-size:28px; color:var(--muted); margin-top:20px; white-space:nowrap; }}
      .stars {{ font-size:124px; font-weight:900; margin-top:50px; font-variant-numeric:tabular-nums; letter-spacing:-0.035em; transform-origin:left center; }}
      .st {{ color:var(--star); font-size:104px; }}
      .track {{ width:620px; height:30px; border-radius:15px; background:rgba(255,255,255,.1); margin-top:36px; overflow:hidden; }}
      .bar {{ width:100%; height:100%; border-radius:15px; transform-origin:left center; }}
      .dots {{ display:flex; gap:12px; margin-top:40px; }}
      .dots i {{ width:44px; height:10px; border-radius:5px; background:rgba(255,255,255,.18); }}
      .dots i.on {{ background:#fff; }}
      #crown {{ position:absolute; left:420px; top:380px; }}
      #tease {{ position:absolute; left:120px; top:560px; width:660px; text-align:left; }}
      #tease .t1 {{ font-family:"Archivo Black"; font-size:110px; line-height:1; letter-spacing:-0.04em; }}
      #tease .t1 b {{ color:#c6e26b; }}
      #tease .t2 {{ font-size:52px; color:#e3e7f1; margin-top:30px; }}
      #flash {{ position:absolute; inset:0; background:#fff; }}
      #conf {{ position:absolute; left:400px; top:640px; width:0; height:0; }}
      .cf {{ position:absolute; border-radius:3px; }}
      #list {{ position:absolute; left:120px; top:300px; width:660px; }}
      #list .h {{ font-size:56px; font-weight:900; letter-spacing:-0.025em; }}
      #list .h span {{ color:var(--accent); }}
      #list .hs {{ font-family:var(--font-mono); font-size:28px; color:var(--muted); margin:8px 0 24px; }}
      .lrow {{ position:relative; display:flex; align-items:center; gap:18px; height:62px; padding:0 18px; border-radius:14px; margin-bottom:6px; background:var(--card); overflow:hidden; }}
      .lbar {{ position:absolute; left:0; top:0; bottom:0; width:100%; opacity:0.28; transform-origin:left center; }}
      .lrow.hl {{ outline:3px solid #c6e26b; box-shadow:0 0 40px rgba(198,226,107,.35); }}
      .lr {{ position:relative; width:44px; font-size:32px; font-weight:900; text-align:right; font-variant-numeric:tabular-nums; }}
      .lname {{ position:relative; flex:1; font-size:30px; font-weight:700; white-space:nowrap; }}
      .lst {{ position:relative; font-size:29px; font-weight:900; font-variant-numeric:tabular-nums; }}
      #list .f {{ font-size:40px; margin-top:18px; color:#fff; }}
      #list .f span {{ color:#c6e26b; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
      <div id="bg" class="clip" data-start="0" data-duration="{END}" data-track-index="0" data-layout-allow-overflow>
        <div class="blob" id="b1"></div><div class="blob" id="b2"></div><div class="blob" id="b3"></div>
        <div id="grid"></div><div id="vig"></div>
      </div>
      <div id="hook" class="clip" data-start="0" data-duration="{HOOK}" data-track-index="1">
        <div class="in" id="hook-in">
          <div class="top">TOP <b id="ten">10</b></div>
          <div class="l2">Claude skills</div>
          <div class="l3">for making video</div>
          <div class="bnl bn">ভিডিও বানানোর সেরা ১০টা skill</div>
          <div class="src">ranked by GitHub ★</div>
        </div>
      </div>
{''.join(card(r) for r in range(10,1,-1))}
      <div id="tease" class="clip" data-start="{TEASE[0]}" data-duration="{TEASE[1]}" data-track-index="3">
        <div class="in" id="tease-in"><div class="t1">And <b>#1</b><br/>is…</div><div class="t2 bn">আর এক নম্বরে…</div></div>
      </div>
{card(1)}
      <div id="crownclip" class="clip" data-start="{ONE}" data-duration="{slots[1][1]}" data-track-index="4"><div id="crown">{CROWN}</div></div>
      <div id="confclip" class="clip" data-start="{ONE}" data-duration="{slots[1][1]}" data-track-index="5" data-layout-allow-overflow><div id="conf">{''.join(conf)}</div></div>
      <div id="flashclip" class="clip" data-start="{ONE}" data-duration="0.6" data-track-index="6"><div id="flash"></div></div>
      <div id="list" class="clip" data-start="{LIST}" data-duration="{END-LIST:.2f}" data-track-index="2">
        <div class="in" id="list-in">
          <div class="h">Top 10 <span>video skills</span></div>
          <div class="hs">GitHub ★ · as shown 11 Nov</div>
{chr(10).join(rows)}
          <div class="f bn" id="foot">সবগুলো <span>ফ্রি</span> · GitHub-এ আছে</div>
        </div>
      </div>
      {chr(10).join("      "+x for x in aud)}
    </div>
    <script>
      const fmt = v => Math.round(v).toLocaleString("en-US");
      const tl = gsap.timeline({{ paused: true }});
      // ambient background drift (finite, spans the film)
      tl.fromTo("#b1",{{x:0,y:0}},{{x:260,y:-180,duration:{END},ease:"sine.inOut"}},0);
      tl.fromTo("#b2",{{x:0,y:0}},{{x:-300,y:-260,duration:{END},ease:"sine.inOut"}},0);
      tl.fromTo("#b3",{{x:0,y:0}},{{x:-200,y:260,duration:{END},ease:"sine.inOut"}},0);
      tl.fromTo("#grid",{{y:0}},{{y:180,duration:{END},ease:"none"}},0);
      // hook (fully visible on frame 0 = thumbnail)
      tl.fromTo("#hook .top",{{scale:1}},{{scale:1.05,duration:{HOOK},ease:"none",transformOrigin:"left center"}},0);
      tl.fromTo("#ten",{{rotation:0}},{{rotation:-6,duration:0.25,yoyo:true,repeat:1,ease:"power2.out"}},0.5);
      tl.to("#hook-in",{{y:-30,opacity:0,duration:0.18,ease:"power2.in"}},{HOOK-0.19:.2f});
{''.join(card_js(r) for r in range(10,1,-1))}
      // tease into #1
      tl.to("#bg",{{"--c1":"#111827",duration:0.4}},{TEASE[0]});
      tl.fromTo("#tease-in",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.16,ease:"power3.out"}},{TEASE[0]});
      tl.fromTo("#tease .t1",{{scale:1}},{{scale:1.12,duration:{TEASE[1]},ease:"power2.in",transformOrigin:"left center"}},{TEASE[0]});
      tl.fromTo("#tease-in",{{x:0}},{{x:6,duration:0.05,yoyo:true,repeat:9,ease:"none"}},{TEASE[0]+0.45:.2f});
{card_js(1)}
      tl.fromTo("#flash",{{opacity:0.9}},{{opacity:0,duration:0.55,ease:"power2.out"}},{ONE});
      tl.fromTo("#crown",{{y:-80,rotation:-20,scale:0.4,opacity:0}},{{y:0,rotation:14,scale:1,opacity:1,duration:0.55,ease:"back.out(2)"}},{ONE+0.2:.2f});
      {chr(10).join("      "+x for x in conf_js)}
      tl.to("#c1-in",{{y:-36,opacity:0,duration:0.22,ease:"power2.in"}},{LIST-0.24:.2f});
      tl.to("#crown",{{y:-60,opacity:0,duration:0.22,ease:"power2.in"}},{LIST-0.24:.2f});
      // final leaderboard
      tl.to("#bg",{{"--c1":"#ff8a3d",duration:0.6}},{LIST});
      tl.fromTo("#list .h, #list .hs",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"power3.out"}},{LIST});
      {chr(10).join("      "+x for x in rows_js)}
      tl.fromTo("#r1",{{scale:1}},{{scale:1.05,duration:0.25,yoyo:true,repeat:1,ease:"power2.inOut"}},{LIST+1.9:.2f});
      tl.fromTo("#foot",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{LIST+1.4:.2f});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
open(OUT,"w").write(html); print("ok END",END,"ONE",ONE,"LIST",LIST)
