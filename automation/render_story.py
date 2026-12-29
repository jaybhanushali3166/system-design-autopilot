"""Storyboard v2/v3/viral renderer: Light Workshop notebook grid, multi-layout diagrams, cheat sheet end card, SFX & kinetic captions."""
from __future__ import annotations
import html,json,re,shutil
from .common import ROOT,config,write_json
from .story_contract import validate_story

def e(v):return html.escape(str(v),quote=True)

def role_icon(label,value='',size=46):
    text=(label+' '+value).lower()
    if re.search(r'stale|fail|abort|conflict|error|block|miss|overwrit|mismatch|dead|crash|poison',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 32 30" fill="none" data-layout-ignore>'
                '<path d="M16 3L30 27H2L16 3Z" fill="#EC6042" stroke="#18332C" stroke-width="2.5" stroke-linejoin="round"/>'
                '<path d="M16 11V18" stroke="#F7F8F0" stroke-width="2.8" stroke-linecap="round"/><circle cx="16" cy="22.5" r="1.6" fill="#F7F8F0"/></svg>')
    if re.search(r'buyer|user|client|browser|shopper|thread|customer|app|request|pay',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<rect x="2" y="2" width="30" height="24" rx="4" fill="#F7F8F0" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M2 9H32" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="7" cy="5.5" r="1.6" fill="#EC6042"/><circle cx="12.5" cy="5.5" r="1.6" fill="#F9D66B"/></svg>')
    if re.search(r'db|database|table|row|seat|stock|inventory|storage|record|shard|sql|ledger|postgres|outbox',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 30 32" fill="none" data-layout-ignore>'
                '<ellipse cx="15" cy="7" rx="12" ry="4.5" fill="#F9D66B" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M3 7V25C3 27.5 8.4 29.5 15 29.5C21.6 29.5 27 27.5 27 25V7" fill="#F7F8F0" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M3 16C3 18.5 8.4 20.5 15 20.5C21.6 20.5 27 18.5 27 16" stroke="#18332C" stroke-width="2.5"/></svg>')
    if re.search(r'lock|lease|fenc|token|cas|guard|policy|auth|isolat|serial|gate|condition|idempoten|ack',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 28 32" fill="none" data-layout-ignore>'
                '<path d="M7 13V9C7 5.1 10.1 2 14 2C17.9 2 21 5.1 21 9V13" stroke="#18332C" stroke-width="2.8" stroke-linecap="round"/>'
                '<rect x="3" y="13" width="22" height="16" rx="4" fill="#F9D66B" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="14" cy="21" r="2.5" fill="#18332C"/></svg>')
    if re.search(r'cache|edge|cdn|redis|mem|buffer',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 28 32" fill="none" data-layout-ignore>'
                '<path d="M16 2L4 17H14L12 30L24 14H14L16 2Z" fill="#F9D66B" stroke="#18332C" stroke-width="2.5" stroke-linejoin="round"/></svg>')
    if re.search(r'queue|backlog|broker|log|event|task|retry|attempt|dlq|kafka|stream|offset',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<rect x="3" y="4" width="28" height="6" rx="2" fill="#B4D5BD" stroke="#18332C" stroke-width="2.2"/>'
                '<rect x="3" y="12" width="28" height="6" rx="2" fill="#F9D66B" stroke="#18332C" stroke-width="2.2"/>'
                '<rect x="3" y="20" width="28" height="6" rx="2" fill="#F3BCAB" stroke="#18332C" stroke-width="2.2"/></svg>')
    if re.search(r'rout|proxy|gateway|balanc|select|coord|aggregat|orchestr|saga',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<circle cx="7" cy="15" r="4" fill="#F9D66B" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="27" cy="7" r="4" fill="#B4D5BD" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="27" cy="23" r="4" fill="#B4D5BD" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M11 15H17L23 8M17 15L23 22" stroke="#18332C" stroke-width="2.5" stroke-linecap="round"/></svg>')
    if re.search(r'result|success|winner|commit|valid|hit|open|done|ok\b|refund|repair|compensat',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" fill="none" data-layout-ignore>'
                '<circle cx="16" cy="16" r="13" fill="#B4D5BD" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M10 16.5L14 20.5L22.5 11.5" stroke="#18332C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    if re.search(r'leader|primary|master|writer',text):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<path d="M4 23L7 8L17 16L27 8L30 23H4Z" fill="#F9D66B" stroke="#18332C" stroke-width="2.5" stroke-linejoin="round"/>'
                '<rect x="4" y="24" width="26" height="4" rx="1.5" fill="#18332C"/></svg>')
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 30 32" fill="none" data-layout-ignore>'
            '<rect x="3" y="2" width="24" height="28" rx="4" fill="#F7F8F0" stroke="#18332C" stroke-width="2.5"/>'
            '<rect x="7" y="7" width="16" height="5" rx="1.5" fill="#B4D5BD" stroke="#18332C" stroke-width="1.8"/>'
            '<rect x="7" y="15" width="16" height="5" rx="1.5" fill="#F9D66B" stroke="#18332C" stroke-width="1.8"/>'
            '<circle cx="10" cy="25" r="1.8" fill="#EC6042"/><path d="M15 25H22" stroke="#18332C" stroke-width="2.2" stroke-linecap="round"/></svg>')

CSS='''
@font-face{font-family:Inter;src:url(assets/inter400.woff2);font-weight:400}@font-face{font-family:Inter;src:url(assets/inter700.woff2);font-weight:700}@font-face{font-family:Inter;src:url(assets/inter900.woff2);font-weight:900}
*{box-sizing:border-box}#root{position:absolute;inset:0;overflow:hidden;color:#18332C;font-family:Inter,sans-serif}
.ground{position:absolute;inset:0;background-color:#EAF0E6;background-image:radial-gradient(#C2D0C2 1.6px,transparent 1.6px);background-size:34px 34px}
.prog-track{position:absolute;left:115px;top:128px;width:790px;height:10px;border:2px solid #18332C;border-radius:6px;background:#F7F8F0;overflow:hidden}
.prog-fill{height:100%;background:#EC6042;transform-origin:left center}
.module{position:absolute;left:115px;top:162px;display:inline-flex;align-items:center;gap:10px;padding:8px 16px;border:3px solid #18332C;border-radius:10px;background:#F7F8F0;box-shadow:4px 4px 0 #18332C;font:900 22px Inter;letter-spacing:.5px}
.module-dot{width:11px;height:11px;border-radius:50%;background:#EC6042;border:2px solid #18332C}
.title{position:absolute;left:115px;top:224px;width:850px;margin:0;font:900 72px/1.04 Inter;letter-spacing:-2.6px}
.example{position:absolute;left:115px;top:410px;display:inline-block;padding:6px 14px;border:2.5px solid #18332C;border-radius:8px;background:#B4D5BD;font:700 24px Inter;color:#18332C}
.stage{position:absolute;left:115px;top:490px;width:850px;height:590px}
.wires{position:absolute;inset:0;width:850px;height:580px}
.wire{stroke:#416D5B;stroke-width:9;stroke-linecap:round;fill:none}
.rail{stroke:#8AA898;stroke-width:4;stroke-dasharray:8 8;fill:none}
.faint{opacity:.22}
.endpoint{position:absolute;width:214px;height:242px;border:4px solid #18332C;border-radius:18px;background:#F7F8F0;box-shadow:7px 7px 0 #18332C;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:12px;text-align:center;gap:8px;overflow-wrap:anywhere}
.endpoint strong{font:900 25px/1.12 Inter}.endpoint small{font:700 22px/1.14 Inter;color:#27443B}
.battle{position:absolute;width:380px;height:220px;border:4px solid #18332C;border-radius:18px;box-shadow:7px 7px 0 #18332C;padding:16px 20px;display:flex;flex-direction:column;justify-content:center;gap:8px;overflow-wrap:anywhere}
.battle strong{font:900 28px/1.12 Inter}.battle small{font:700 24px/1.16 Inter;color:#27443B}
.payload{position:absolute;left:0;top:0;width:102px;height:48px;padding:0 10px;border:3px solid #18332C;border-radius:10px;background:#F9D66B;box-shadow:4px 4px 0 #18332C;font:900 17px/1 Inter;display:flex;align-items:center;justify-content:center;white-space:nowrap;z-index:5}
.barrier{position:absolute;width:16px;height:330px;background:repeating-linear-gradient(45deg,#EC6042,#EC6042 12px,#F9D66B 12px,#F9D66B 24px);transform-origin:50% 0%;border:3px solid #18332C;border-radius:6px;z-index:4}
.lane-label{position:absolute;left:0;font:900 32px Inter}.lane-reason{position:absolute;left:120px;font:700 25px Inter}.arrival{position:absolute;left:420px;width:360px;font:900 31px/1.14 Inter;color:#18332C;opacity:0}.note{position:absolute;left:115px;top:1100px;width:850px;font:700 30px/1.2 Inter}
.cap{position:absolute;left:95px;top:1205px;width:890px;text-align:center;font:900 48px/1.2 Inter;letter-spacing:-1px;opacity:0;visibility:hidden;overflow:visible}
.cap span{background:#18332C;color:#F7F8F0;padding:8px 16px;border-radius:10px;border:3px solid #18332C;box-shadow:5px 5px 0 #F9D66B;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.cheat-card{position:absolute;left:0;top:10px;width:850px;border:4px solid #18332C;border-radius:18px;background:#F7F8F0;box-shadow:8px 8px 0 #18332C;overflow:hidden}
.cheat-head{background:#18332C;color:#F9D66B;padding:16px 24px;font:900 26px Inter;letter-spacing:.6px}
.check{position:relative;margin:20px 24px;border:3px solid #18332C;border-radius:12px;background:#EAF0E6;padding:20px 20px 20px 84px;font:700 31px/1.18 Inter}
.check b{position:absolute;left:16px;top:16px;width:50px;height:50px;border:3px solid #18332C;border-radius:10px;background:#B4D5BD;color:#18332C;font:900 25px/44px Inter;text-align:center}
.work{position:absolute;width:44px;height:40px;border:3px solid #18332C;background:#F9D66B;box-shadow:3px 3px 0 #18332C;border-radius:7px}
.stamp{position:absolute;left:0;top:520px;display:inline-block;max-width:850px;padding:12px 20px;border:3.5px solid #18332C;border-radius:12px;background:#F9D66B;box-shadow:5px 5px 0 #18332C;font:900 28px/1.16 Inter;color:#18332C;opacity:0}
.scan-box{position:absolute;left:175px;top:58px;width:650px;height:434px;border:4px solid #18332C;border-radius:16px;background:#F7F8F0;box-shadow:7px 7px 0 #18332C}
.outcome-banner{position:absolute;left:115px;top:1090px;width:850px;padding:16px 24px;border:4px solid #18332C;border-radius:14px;background:#F9D66B;box-shadow:6px 6px 0 #18332C;font:900 34px/1.15 Inter;color:#18332C;opacity:0}
.footer-tag{position:absolute;left:115px;top:1415px;width:850px;text-align:center;font:700 22px Inter;color:#416D5B;letter-spacing:.4px}
'''

def build_story(lesson,content,audio,project):
    story=validate_story(content);assets=project/'assets';assets.mkdir(parents=True,exist_ok=True);folder=project/'compositions';folder.mkdir(exist_ok=True)
    for source,name in [('node_modules/gsap/dist/gsap.min.js','gsap.min.js'),*[(f'node_modules/@fontsource/inter/files/inter-latin-{w}-normal.woff2',f'inter{w}.woff2') for w in [400,700,900]],('automation/assets/bed.mp3','bed.mp3'),('automation/assets/pop.mp3','pop.mp3'),('automation/assets/hit.mp3','hit.mp3')]:shutil.copy2(ROOT/source,assets/name)
    hosts=[];evidence=[];opening_motion=None;sfx_cues=[(2.4,'hit.mp3' if audio['scenes'][0]['action'] in ['block','scan'] else 'pop.mp3',0.14)]
    total_dur=max(1.0,audio['duration'])
    for scene in audio['scenes']:
        i=scene['index'];sid=f'story-{i}';duration=scene['duration'];action=scene['action'];anim=[]
        new_opening=story['version']==3 and i==0
        if new_opening and duration<3.1:raise ValueError('Opening narration must leave time for the demonstrated result')
        p0=scene['start']/total_dur;p1=(scene['start']+duration)/total_dur
        prog_html=f'<div class="prog-track" data-layout-ignore><div id="{sid}-prog" class="prog-fill"></div></div>'
        anim.append(f'tl.fromTo("#{sid}-prog",{{scaleX:{p0:.4f}}},{{scaleX:{p1:.4f},duration:{duration:.3f},ease:"none"}},0);')
        badge=f'BEYOND LOCALHOST · #{lesson["number"]:02}' if new_opening else f'{lesson["series_title"].upper()} · LESSON {lesson["number"]:02}'
        body=[f'<div class="ground"></div>{prog_html}<div class="module"><span class="module-dot" data-layout-ignore></span>{e(badge)}</div><h1 class="title">{e(scene["title"])}</h1>']
        if not new_opening:body.append(f'<div class="example">{e(story["example"])}</div>')
        visual=[]
        def packet(name,points,start,length=.9,visible=True,color='#F9D66B',initial=False):
            nonlocal opening_motion
            text_color='#18332C'
            if new_opening:
                initial=True;visible=True;color='#6B4EFF';text_color='#F7F8F0'
                opening_motion={'color':[107,78,255],'points':[[x+115,y+490] for x,y in points],'start':start,'length':length,'ease':'linear'}
            pid=f'{sid}-{name}';x,y=points[0]
            visual.append(f'<div id="{pid}" class="payload" style="background:{color};color:{text_color};opacity:{1 if initial else 0};left:{x-51}px;top:{y-24}px">{e(story["opening"]["subject"])}</div>')
            anim.append(f'tl.to("#{pid}",{{opacity:1,duration:.08}},{start:.3f});')
            step=length/max(1,len(points)-1)
            for n,(u,v) in enumerate(points[1:]):anim.append(f'tl.to("#{pid}",{{x:{u-x},y:{v-y},duration:{step:.3f},ease:"{"none" if new_opening else "power2.inOut"}"}},{start+n*step:.3f});')
            if not visible:anim.append(f'tl.to("#{pid}",{{opacity:0,duration:.15}},{start+length:.3f});')
        if action=='compare':
            opening=story['opening'];result_at=opening['result_at']
            if duration<3.1:raise ValueError('Opening narration must leave time for the demonstrated result')
            for lane,y in enumerate([145,415]):
                label=opening['before_label'] if lane==0 else opening['after_label'];reason=opening['before_reason'] if lane==0 else opening['after_reason'];outcome=opening['before_result'] if lane==0 else opening['after_result']
                visual.append(f'<div class="lane-label" style="top:{y-100}px">{e(label)}</div><svg class="wires" data-layout-ignore><path class="wire" d="M30,{y} H790" style="stroke:{"#416D5B" if lane else "#ADB9AC"}"/></svg><div class="lane-reason" style="top:{y+40}px">{e(reason)}</div><div id="{sid}-result-{lane}" class="arrival" style="top:{y+85}px">{e(outcome)}</div>')
                if lane==0:
                    visual.append(f'<div id="{sid}-gate" class="barrier" style="left:395px;top:{y-115}px;height:125px"></div>')
                    packet('slow',[(65,y),(345,y)],.2,1.1,color='#F3BCAB',initial=True)
                else:packet('arriving',[(65,y),(720,y)],.2,2.05,color='#F9D66B',initial=True)
                anim.append(f'tl.to("#{sid}-result-{lane}",{{opacity:1,duration:.12}},{result_at:.3f});')
            evidence.append({'scene':i,'action':action,'result_at':2.4,'proof':'one packet stops at the physical boundary; the other reaches its endpoint'})
        elif action=='checklist':
            cards=''
            for j,line in enumerate(story['takeaway']):
                cid=f'{sid}-check-{j}'
                cards+=f'<div id="{cid}" class="check" style="opacity:{"1" if j==0 else "0"}"><b>0{j+1}</b>{e(line)}</div>'
                if j>0:anim.append(f'tl.fromTo("#{cid}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.24,ease:"power2.out"}},{min(duration-1.2,j*1.05):.3f});')
            if story['version']==2:
                visual.append(cards+'<div class="stamp" style="opacity:1;top:490px">Use the same request. Check one stage at a time.</div>')
            else:
                visual.append(f'<div class="cheat-card"><div class="cheat-head">SYSTEM DESIGN CHEAT SHEET · #{lesson["number"]:02}</div>{cards}</div>')
                visual.append(f'<div id="{sid}-save-pill" class="stamp" style="background:#B4D5BD;top:495px">Save this checklist for your next interview or outage</div>')
                anim.append(f'tl.to("#{sid}-save-pill",{{opacity:1,duration:.22}},{min(duration-0.8,len(story["takeaway"])*1.05):.3f});')
            sfx_cues.append((round(scene['start']+1.05,3),'pop.mp3',0.1))
            evidence.append({'scene':i,'action':action,'checks':story['takeaway']})
        else:
            three_node=action not in ['fanout','select','replicate','cache-hit','cache-miss']
            is_battle=(not new_opening and action=='select')
            card_w=196 if action=='block' else (186 if not three_node else 214)
            card_h=204 if not three_node else 242
            if action=='block':points=[(105,190),(455,190),(745,190)]
            elif three_node:points=[(107,190),(425,190),(743,190)]
            elif is_battle:points=[(165,112),(685,112),(210,382),(640,382)]
            elif action in ['fanout','replicate']:points=[(95,250),(395,250),(745,112),(745,388)]
            else:points=[(95,250),(425,112),(425,388),(755,250)]
            edges=[(0,1),(1,2)]
            if is_battle:edges=[(0,1),(1,2),(1,3)]
            elif action in ['fanout','select','replicate']:edges=[(0,1),(1,2),(1,3)]
            elif action in ['cache-hit','cache-miss']:edges=[(0,1),(1,3),(1,2),(2,3)]
            if action=='scan':
                visual.append(f'<div class="lane-label" style="top:0">{e(scene["nodes"][0]["label"])} · {e(scene["nodes"][1]["label"])}</div>')
                visual.append('<div class="scan-box" data-layout-ignore></div>')
                for row in range(7):
                    target=row==6
                    shade='#B4D5BD' if target else '#F7F8F0'
                    label_html=f'<strong>{e(scene["nodes"][2]["label"])}</strong><span>{e(scene["nodes"][2]["value"])}</span>' if target else f'<span>ROW 0{row+1}</span><span style="color:#416D5B;font-weight:500">{e(scene["nodes"][1]["label"])}</span>'
                    rid=f'{sid}-row-{row}'
                    visual.append(f'<div id="{rid}" style="position:absolute;left:195px;top:{74+row*58}px;width:610px;height:46px;border:3px solid #18332C;border-radius:8px;background:{shade};padding:6px 16px;font:700 22px/1.2 Inter;display:flex;align-items:center;justify-content:space-between">{label_html}</div>')
                    if not target:anim.append(f'tl.to("#{rid}",{{backgroundColor:"#F9D66B",duration:.1}},{.2+row*.22:.3f});tl.to("#{rid}",{{backgroundColor:"#F7F8F0",duration:.1}},{.4+row*.22:.3f});')
                    else:anim.append(f'tl.to("#{rid}",{{backgroundColor:"#F3BCAB",scale:1.02,duration:.16}},2.15);')
                packet('scan',[(100,88),(100,436)],.2,2.0)
            else:
                svg='<svg class="wires" data-layout-ignore>'
                for j,(a,b) in enumerate(edges):
                    x,y=points[a];u,v=points[b];faint=(action=='block' and j==1) or (action=='cache-hit' and j>=2) or (is_battle and j==2)
                    if is_battle or action in ['fanout','replicate']:
                        mx=(x+u)/2;d=f'M{x},{y} C{mx},{y} {mx},{v} {u},{v}'
                    else:d=f'M{x},{y} L{u},{v}'
                    svg+=f'<path id="{sid}-edge-{j}" class="wire {"faint" if faint else ""}" d="{d}"/>'
                if action=='retry' and not new_opening:
                    svg+=f'<path class="rail" d="M{points[0][0]},58 Q{points[1][0]},-12 {points[2][0]},58"/>'
                if three_node and not is_battle:
                    rail_y=405
                    for j,(cx,cy) in enumerate(points):
                        bottom_y=cy+(128 if (story['version']==3 and action=='lookup' and j==1) else card_h//2)
                        svg+=f'<path class="rail {"faint" if (action=="block" and j==2) else ""}" d="M{cx},{bottom_y} L{cx},{rail_y}"/>'
                    if action=='block':
                        svg+=f'<path class="rail" d="M{points[0][0]},{rail_y} L310,{rail_y}"/><path class="rail faint" d="M326,{rail_y} L{points[2][0]},{rail_y}"/>'
                    else:
                        svg+=f'<path class="rail" d="M{points[0][0]},{rail_y} L{points[-1][0]},{rail_y}"/>'
                visual.append(svg+'</svg>')
                for j,(node,(x,y)) in enumerate(zip(scene['nodes'],points)):
                    tone={'cyan':'#F9D66B','green':'#B4D5BD','red':'#F3BCAB','muted':'#F7F8F0'}[node['tone']]
                    eid=f'{sid}-endpoint-{j}'
                    if is_battle and j>=2:
                        tag='CHOSEN FIX' if j==2 else 'ALTERNATIVE'
                        tag_bg='#B4D5BD' if j==2 else '#F3BCAB'
                        visual.append(f'<div id="{eid}" class="battle" style="left:{x-190}px;top:{y-110}px;background:{tone}"><div style="display:flex;align-items:center;gap:12px">{role_icon(node["label"],node["value"],40)}<span style="padding:4px 10px;border:2px solid #18332C;border-radius:6px;background:{tag_bg};font:900 18px Inter">{tag}</span></div><strong>{e(node["label"])}</strong><small>{e(node["value"])}</small></div>')
                    elif story['version']==3 and action=='lookup' and j==1:
                        visual.append(f'<div id="{eid}" class="endpoint" style="left:{x-card_w//2}px;top:{y-128}px;width:{card_w}px;height:256px;background:{tone};justify-content:flex-start;padding-top:12px"><strong style="font-size:23px">{e(node["label"])}</strong><div style="margin-top:8px;border-bottom:2px solid #658676;font:400 19px Inter;width:100%">earlier entries</div><div style="padding:8px 0;background:#B4D5BD;font:700 21px Inter;width:100%;border-radius:6px">matching entry</div><div style="border-top:2px solid #658676;font:400 19px Inter;width:100%">later entries</div></div>')
                    else:
                        icon=role_icon(node['label'],node['value'],48)
                        visual.append(f'<div id="{eid}" class="endpoint" style="left:{x-card_w//2}px;top:{y-card_h//2}px;width:{card_w}px;height:{card_h}px;background:{tone}">{icon}<strong>{e(node["label"])}</strong><small>{e(node["value"])}</small></div>')
                    if not new_opening and j>0:
                        anim.append(f'tl.fromTo("#{eid}",{{scale:.94}},{{scale:1,duration:.22,ease:"power2.out"}},{j*.16:.2f});')
                if action=='block':
                    visual.append(f'<div id="{sid}-wall" class="barrier" style="left:315px;top:95px"></div>')
                    anim.append(f'tl.fromTo("#{sid}-wall",{{scaleY:.3}},{{scaleY:1,duration:.28,ease:"power2.out"}},.95);')
                    packet('blocked',[(100,405),(255,405)],.4,1.5,color='#F3BCAB')
                elif action=='queue':
                    for j in range(4):
                        visual.append(f'<div id="{sid}-work-{j}" class="work" style="left:{306+j*54}px;top:14px;opacity:0"></div>')
                        anim.append(f'tl.to("#{sid}-work-{j}",{{opacity:1,duration:.14}},{.35+j*.22:.3f});')
                    anim.append(f'tl.to("#{sid}-work-0",{{x:240,y:0,opacity:0,duration:1.0,ease:"{"none" if new_opening else "power2.inOut"}"}},1.8);')
                    packet('produced',[(107,405),(425,405)],.25,.9,visible=False)
                elif is_battle:
                    packet('request',[(165,112),(685,112)],.35,.8,visible=False)
                    packet('branch-2',[(685,112),(210,382)],1.25,.95,visible=False,color='#B4D5BD')
                elif action in ['fanout','select','replicate']:
                    packet('request',[(235,250),(265,250)],.35,.75,visible=False)
                    for j,ty in ([(2,155)] if action=='select' else [(2,155),(3,345)]):
                        packet(f'branch-{j}',[(530,220 if j==2 else 280),(605,ty)],1.2,.85,visible=False,color='#B4D5BD')
                        if action=='fanout':packet(f'return-{j}',[(605,ty),(530,220 if j==2 else 280)],2.3,.85,visible=False)
                    if action=='fanout':packet('combined',[(265,250),(225,250)],3.3,.75,visible=False,color='#B4D5BD')
                elif action in ['cache-hit','cache-miss']:
                    path=[(225,210),(295,165)]+([(425,232),(425,302),(565,355),(615,310)] if action=='cache-miss' else [(565,165),(615,210)])
                    packet('data',path,.35,2.2,visible=False,color='#B4D5BD')
                elif action=='retry':
                    track=[(107,405),(425,405),(743,405)]
                    packet('attempt-1',[track[0],track[1],track[0]],.35,1.5,visible=False,color='#F3BCAB')
                    packet('attempt-2',track,2.1,1.7,visible=False,color='#B4D5BD')
                else:
                    packet('routed',[(107,405),(425,405),(743,405)],.4,1.9,visible=False,color='#B4D5BD')
            if not new_opening:
                visual.append(f'<div id="{sid}-stamp" class="stamp">{e(scene["note"])}</div>');anim.append(f'tl.to("#{sid}-stamp",{{opacity:1,duration:.18}},{min(duration-1.1,1.8):.2f});')
                sfx_cues.append((round(scene['start']+min(1.6,duration*.45),3),'hit.mp3' if action in ['block','retry'] else 'pop.mp3',0.09))
            evidence.append({'scene':i,'action':action,'edges':edges,'example':story['example']})
        body.append('<div class="stage">'+''.join(visual)+'</div>')
        if new_opening:
            outcome=story['opening']['outcome']
            body.append(f'<div id="{sid}-outcome" class="outcome-banner">{e(outcome)}</div>')
            anim.append(f'tl.fromTo("#{sid}-outcome",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.2,ease:"power2.out"}},2.4);')
        if action=='compare':body.append(f'<div class="note">{e(scene["note"])}</div>')
        body.append(f'<div class="footer-tag" data-layout-ignore>@beyond.localhost · SYSTEM DESIGN #{lesson["number"]:02}</div>')
        text=f'<template><style>{CSS}</style><div id="root" data-composition-id="{sid}" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920">'+''.join(body)+'</div><script>(()=>{const tl=gsap.timeline({paused:true});'+''.join(anim)+f'window.__timelines["{sid}"]=tl;}})();</script></template>'
        (folder/f'{sid}.html').write_text(text)
        hosts.append(f'<div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{scene["start"]}" data-duration="{duration}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')
    groups=audio.get('caption_groups');duration=audio['duration']
    if not groups:raise ValueError('Measured short captions required')
    captions=[];anim=[];srt=[]
    def stamp(t):
        ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
    for j,g in enumerate(groups):
        begin=max(.08,g['start']);end=g['start']+g['duration'];cid=f'caption-{j}'
        captions.append(f'<div id="{cid}" class="cap"><span>{e(g["text"])}</span></div>');anim.append(f'tl.set("#{cid}",{{visibility:"visible",opacity:1}},{begin:.4f});tl.fromTo("#{cid}",{{scale:.94}},{{scale:1,duration:.1,ease:"power2.out"}},{begin:.4f});tl.set("#{cid}",{{visibility:"hidden",opacity:0}},{end:.4f});');srt.append(f'{j+1}\n{stamp(begin)} --> {stamp(end)}\n{g["text"]}\n')
    (folder/'captions.html').write_text(f'<template><style>{CSS}</style><div id="root" data-composition-id="captions" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920">'+''.join(captions)+'</div><script>(()=>{const tl=gsap.timeline({paused:true});'+''.join(anim)+'window.__timelines["captions"]=tl;})();</script></template>')
    hosts.append(f'<div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{duration}" data-track-index="2" data-track-kind="captions" style="z-index:20" data-width="1080" data-height="1920"></div>')
    for clip in audio['clips']:hosts.append(f'<audio id="{e(clip["id"])}" class="clip" src="{e(clip["src"])}" data-start="{clip["start"]}" data-duration="{clip["duration"]}" data-track-index="3" data-volume="1"></audio>')
    start=0;j=0
    while start<duration:
        length=min(58.64,duration-start);hosts.append(f'<audio id="bed-{j}" class="clip" src="assets/bed.mp3" data-start="{start}" data-duration="{length}" data-track-index="4" data-volume="0.09" data-fade-in="0.2" data-fade-out="{min(1.2,length/2)}"></audio>');start+=length;j+=1
    for p_idx,(cue,sfx_file,vol) in enumerate(sfx_cues):
        if cue+0.7<=duration:
            hosts.append(f'<audio id="sfx-{p_idx}" class="clip" src="assets/{sfx_file}" data-start="{cue}" data-duration="0.6" data-track-index="{5+p_idx}" data-volume="{vol}"></audio>')
    (project/'index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(lesson["title"])}</title><script src="assets/gsap.min.js"></script><style>html,body{{margin:0;background:#EAF0E6;overflow:hidden}}#root{{position:relative;width:100%;height:100%;background:#EAF0E6;overflow:hidden}}.clip{{position:absolute;inset:0}}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920" data-fps="30">'+''.join(hosts)+'</div><script>window.__timelines["main"]=gsap.timeline({paused:true});</script></body></html>')
    (project/'captions.srt').write_text('\n'.join(srt));write_json(project/'story-evidence.json',{'contract':story['version'],'format':story.get('format','legacy-compare'),'opening_result_seconds':2.4,'opening_motion':opening_motion,'scenes':evidence})
    write_json(project/'hyperframes.json',{'paths':{'assets':'assets'},'creativePolicy':config().get('creative_policy_version')})
    (project/'SCRIPT.md').write_text('# '+lesson['title']+'\n\n'+'\n\n'.join(s['narration'] for s in content['scenes']))
    (project/'STORYBOARD.md').write_text('# '+story.get('format','legacy-compare')+' · One example: '+story['example']+'\n\n'+'\n\n'.join(f'{s["start"]:.2f}s · {s["action"]} · {s["title"]}\n{s["narration"]}' for s in audio['scenes']))
    (project/'SPEC.md').write_text('1080×1920 at 30fps. Light workshop, dark series cover, configured English voice. Opening consequence: 2.4s.\n\nBANNED: repeated problem setup, arbitrary card grids, decorative/disconnected arrows, fabricated benchmarks.\n')
    return project
