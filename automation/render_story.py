"""Storyboard v2/v3 renderer: Light Workshop neo-brutalist cards, topic-specific SVG icons, kinetic beats."""
from __future__ import annotations
import html,json,re,shutil
from .common import ROOT,config,write_json
from .story_contract import validate_story

def e(v):return html.escape(str(v),quote=True)

def role_icon(label,value=''):
    text=(label+' '+value).lower()
    if re.search(r'buyer|user|client|browser|shopper|thread|customer|app|request',text):
        return ('<svg width="34" height="30" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<rect x="2" y="2" width="30" height="24" rx="4" fill="#F7F8F0" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M2 9H32" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="7" cy="5.5" r="1.5" fill="#EC6042"/><circle cx="12" cy="5.5" r="1.5" fill="#F9D66B"/></svg>')
    if re.search(r'db|database|table|row|seat|stock|inventory|storage|record|shard|sql|ledger',text):
        return ('<svg width="30" height="32" viewBox="0 0 30 32" fill="none" data-layout-ignore>'
                '<ellipse cx="15" cy="7" rx="12" ry="4.5" fill="#F9D66B" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M3 7V25C3 27.5 8.4 29.5 15 29.5C21.6 29.5 27 27.5 27 25V7" fill="#F7F8F0" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M3 16C3 18.5 8.4 20.5 15 20.5C21.6 20.5 27 18.5 27 16" stroke="#18332C" stroke-width="2.5"/></svg>')
    if re.search(r'lock|lease|fenc|token|cas|guard|policy|auth|isolat|serial|conflict|block|gate|condition',text):
        return ('<svg width="28" height="32" viewBox="0 0 28 32" fill="none" data-layout-ignore>'
                '<path d="M7 13V9C7 5.1 10.1 2 14 2C17.9 2 21 5.1 21 9V13" stroke="#18332C" stroke-width="2.8" stroke-linecap="round"/>'
                '<rect x="3" y="13" width="22" height="16" rx="4" fill="#F9D66B" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="14" cy="21" r="2.5" fill="#18332C"/></svg>')
    if re.search(r'cache|edge|cdn|redis|mem|buffer|hit',text):
        return ('<svg width="28" height="32" viewBox="0 0 28 32" fill="none" data-layout-ignore>'
                '<path d="M16 2L4 17H14L12 30L24 14H14L16 2Z" fill="#F9D66B" stroke="#18332C" stroke-width="2.5" stroke-linejoin="round"/></svg>')
    if re.search(r'queue|backlog|broker|log|event|task|retry|attempt|abort',text):
        return ('<svg width="34" height="30" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<rect x="3" y="4" width="28" height="6" rx="2" fill="#B4D5BD" stroke="#18332C" stroke-width="2.2"/>'
                '<rect x="3" y="12" width="28" height="6" rx="2" fill="#F9D66B" stroke="#18332C" stroke-width="2.2"/>'
                '<rect x="3" y="20" width="28" height="6" rx="2" fill="#F3BCAB" stroke="#18332C" stroke-width="2.2"/></svg>')
    if re.search(r'rout|proxy|gateway|balanc|select|coord|aggregat',text):
        return ('<svg width="34" height="30" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<circle cx="7" cy="15" r="4" fill="#F9D66B" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="27" cy="7" r="4" fill="#B4D5BD" stroke="#18332C" stroke-width="2.5"/>'
                '<circle cx="27" cy="23" r="4" fill="#B4D5BD" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M11 15H17L23 8M17 15L23 22" stroke="#18332C" stroke-width="2.5" stroke-linecap="round"/></svg>')
    if re.search(r'stale|fail|abort|conflict|error|block|miss|overwrit|mismatch|dead',text):
        return ('<svg width="32" height="30" viewBox="0 0 32 30" fill="none" data-layout-ignore>'
                '<path d="M16 3L30 27H2L16 3Z" fill="#EC6042" stroke="#18332C" stroke-width="2.5" stroke-linejoin="round"/>'
                '<path d="M16 11V18" stroke="#F7F8F0" stroke-width="2.8" stroke-linecap="round"/><circle cx="16" cy="22.5" r="1.6" fill="#F7F8F0"/></svg>')
    if re.search(r'result|success|winner|commit|valid|hit|open|done|ok\b',text):
        return ('<svg width="32" height="32" viewBox="0 0 32 32" fill="none" data-layout-ignore>'
                '<circle cx="16" cy="16" r="13" fill="#B4D5BD" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M10 16.5L14 20.5L22.5 11.5" stroke="#18332C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    if re.search(r'update|write|set\b|query|scan|lookup|read|mutat',text):
        return ('<svg width="32" height="30" viewBox="0 0 32 30" fill="none" data-layout-ignore>'
                '<rect x="3" y="4" width="20" height="22" rx="4" fill="#F7F8F0" stroke="#18332C" stroke-width="2.5"/>'
                '<path d="M8 11H18M8 17H15" stroke="#18332C" stroke-width="2.4" stroke-linecap="round"/>'
                '<path d="M20 15H29M25 11L29 15L25 19" stroke="#EC6042" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    if re.search(r'leader|primary|master|writer',text):
        return ('<svg width="34" height="30" viewBox="0 0 34 30" fill="none" data-layout-ignore>'
                '<path d="M4 23L7 8L17 16L27 8L30 23H4Z" fill="#F9D66B" stroke="#18332C" stroke-width="2.5" stroke-linejoin="round"/>'
                '<rect x="4" y="24" width="26" height="4" rx="1.5" fill="#18332C"/></svg>')
    return ('<svg width="30" height="32" viewBox="0 0 30 32" fill="none" data-layout-ignore>'
            '<rect x="3" y="2" width="24" height="28" rx="4" fill="#F7F8F0" stroke="#18332C" stroke-width="2.5"/>'
            '<rect x="7" y="7" width="16" height="5" rx="1.5" fill="#B4D5BD" stroke="#18332C" stroke-width="1.8"/>'
            '<rect x="7" y="15" width="16" height="5" rx="1.5" fill="#F9D66B" stroke="#18332C" stroke-width="1.8"/>'
            '<circle cx="10" cy="25" r="1.8" fill="#EC6042"/><path d="M15 25H22" stroke="#18332C" stroke-width="2.2" stroke-linecap="round"/></svg>')

CSS='''
@font-face{font-family:Inter;src:url(assets/inter400.woff2);font-weight:400}@font-face{font-family:Inter;src:url(assets/inter700.woff2);font-weight:700}@font-face{font-family:Inter;src:url(assets/inter900.woff2);font-weight:900}
*{box-sizing:border-box}#root{position:absolute;inset:0;overflow:hidden;color:#18332C;font-family:Inter,sans-serif}.ground{position:absolute;inset:0;background:#EAF0E6}.module{position:absolute;left:115px;top:176px;display:inline-flex;align-items:center;gap:10px;padding:7px 14px;border:3px solid #18332C;border-radius:8px;background:#F7F8F0;box-shadow:4px 4px 0 #18332C;font:700 22px Inter;letter-spacing:.4px}.title{position:absolute;left:115px;top:240px;width:790px;margin:0;font:900 68px/1.06 Inter;letter-spacing:-2.3px}.example{position:absolute;left:115px;top:418px;font:700 28px Inter;color:#416D5B}.stage{position:absolute;left:115px;top:490px;width:790px;height:660px}.wires{position:absolute;inset:0;width:790px;height:580px}.wire{stroke:#416D5B;stroke-width:8;stroke-linecap:round;fill:none}.rail{stroke:#8AA898;stroke-width:4;stroke-dasharray:8 8;fill:none}.faint{opacity:.22}.endpoint{position:absolute;width:202px;height:224px;border:4px solid #18332C;border-radius:16px;background:#F7F8F0;box-shadow:6px 6px 0 #18332C;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:12px 10px;text-align:center;gap:6px;overflow-wrap:anywhere}.endpoint strong{font:700 24px/1.12 Inter}.endpoint small{font:400 22px/1.14 Inter;color:#27443B}.payload{position:absolute;left:0;top:0;width:92px;height:46px;padding:0 8px;border:3px solid #18332C;border-radius:9px;background:#F9D66B;box-shadow:4px 4px 0 #18332C;font:900 16px/1 Inter;display:flex;align-items:center;justify-content:center;white-space:nowrap;z-index:5}.barrier{position:absolute;width:12px;height:310px;background:#EC6042;transform-origin:50% 100%;border:3px solid #18332C;border-radius:4px;z-index:4}.lane-label{position:absolute;left:0;font:700 31px Inter}.lane-reason{position:absolute;left:120px;font:400 25px Inter}.arrival{position:absolute;left:420px;width:360px;font:700 31px/1.14 Inter;color:#18332C;opacity:0}.note{position:absolute;left:115px;top:1115px;width:790px;font:700 31px/1.2 Inter}.cap{position:absolute;left:115px;top:1310px;width:790px;font:700 45px/1.2 Inter;opacity:0;visibility:hidden;overflow:visible}.cap span{background:#18332C;color:#F7F8F0;padding:5px 11px;border-radius:4px;box-decoration-break:clone;-webkit-box-decoration-break:clone}.check{position:absolute;left:0;width:790px;border:4px solid #18332C;border-radius:14px;background:#F7F8F0;box-shadow:6px 6px 0 #18332C;padding:22px 24px 22px 86px;font:700 33px/1.18 Inter}.check b{position:absolute;left:18px;top:18px;width:50px;height:50px;border:3px solid #18332C;border-radius:10px;background:#B4D5BD;color:#18332C;font:900 26px/44px Inter;text-align:center}.work{position:absolute;width:38px;height:38px;border:3px solid #18332C;background:#F9D66B;box-shadow:3px 3px 0 #18332C;border-radius:6px}.stamp{position:absolute;left:0;top:585px;display:inline-block;max-width:790px;padding:12px 18px;border:3px solid #18332C;border-radius:10px;background:#F9D66B;box-shadow:4px 4px 0 #18332C;font:700 28px/1.18 Inter;color:#18332C;opacity:0}.scan-box{position:absolute;left:175px;top:58px;width:595px;height:434px;border:4px solid #18332C;border-radius:14px;background:#F7F8F0;box-shadow:7px 7px 0 #18332C}.outcome-banner{position:absolute;left:115px;top:1120px;width:790px;padding:16px 22px;border:4px solid #18332C;border-radius:14px;background:#F9D66B;box-shadow:6px 6px 0 #18332C;font:900 35px/1.15 Inter;color:#18332C;opacity:0}
'''

def build_story(lesson,content,audio,project):
    story=validate_story(content);assets=project/'assets';assets.mkdir(parents=True,exist_ok=True);folder=project/'compositions';folder.mkdir(exist_ok=True)
    for source,name in [('node_modules/gsap/dist/gsap.min.js','gsap.min.js'),*[(f'node_modules/@fontsource/inter/files/inter-latin-{w}-normal.woff2',f'inter{w}.woff2') for w in [400,700,900]],('automation/assets/bed.mp3','bed.mp3'),('automation/assets/pop.mp3','pop.mp3')]:shutil.copy2(ROOT/source,assets/name)
    hosts=[];evidence=[];opening_motion=None;pop_cues=[2.4]
    for scene in audio['scenes']:
        i=scene['index'];sid=f'story-{i}';duration=scene['duration'];action=scene['action'];anim=[]
        new_opening=story['version']==3 and i==0
        if new_opening and duration<3.1:raise ValueError('Opening narration must leave time for the demonstrated result')
        body=[f'<div class="ground"></div><div class="module">{e(lesson["series_title"].upper())} · LESSON {lesson["number"]:02}</div><h1 class="title">{e(scene["title"])}</h1><div class="example">{e(story["example"])}</div>']
        visual=[]
        if new_opening:
            body=[f'<div class="ground"></div><div class="module">BEYOND LOCALHOST · #{lesson["number"]:02}</div><h1 class="title">{e(scene["title"])}</h1>']
        else:
            body=[f'<div class="ground"></div><div class="module">{e(lesson["series_title"].upper())} · LESSON {lesson["number"]:02}</div><h1 class="title">{e(scene["title"])}</h1><div class="example">{e(story["example"])}</div>']
        def packet(name,points,start,length=.9,visible=True,color='#F9D66B',initial=False):
            nonlocal opening_motion
            text_color='#18332C'
            if new_opening:
                initial=True;visible=True;color='#6B4EFF';text_color='#F7F8F0'
                opening_motion={'color':[107,78,255],'points':[[x+115,y+490] for x,y in points],'start':start,'length':length,'ease':'linear'}
            pid=f'{sid}-{name}';x,y=points[0]
            visual.append(f'<div id="{pid}" class="payload" style="background:{color};color:{text_color};opacity:{1 if initial else 0};left:{x-46}px;top:{y-23}px">{e(story["opening"]["subject"])}</div>')
            anim.append(f'tl.to("#{pid}",{{opacity:1,duration:.08}},{start:.3f});')
            step=length/max(1,len(points)-1)
            for n,(u,v) in enumerate(points[1:]):anim.append(f'tl.to("#{pid}",{{x:{u-x},y:{v-y},duration:{step:.3f},ease:"{"none" if new_opening else "power2.inOut"}"}},{start+n*step:.3f});')
            if not visible:anim.append(f'tl.to("#{pid}",{{opacity:0,duration:.15}},{start+length:.3f});')
        if action=='compare':
            opening=story['opening'];result_at=opening['result_at']
            if duration<3.1:raise ValueError('Opening narration must leave time for the demonstrated result')
            for lane,y in enumerate([145,415]):
                label=opening['before_label'] if lane==0 else opening['after_label'];reason=opening['before_reason'] if lane==0 else opening['after_reason'];outcome=opening['before_result'] if lane==0 else opening['after_result']
                visual.append(f'<div class="lane-label" style="top:{y-100}px">{e(label)}</div><svg class="wires" data-layout-ignore><path class="wire" d="M30,{y} H750" style="stroke:{"#8AA898" if lane else "#ADB9AC"}"/></svg><div class="lane-reason" style="top:{y+40}px">{e(reason)}</div><div id="{sid}-result-{lane}" class="arrival" style="top:{y+85}px">{e(outcome)}</div>')
                if lane==0:
                    visual.append(f'<div id="{sid}-gate" class="barrier" style="left:375px;top:{y-115}px;height:120px"></div>')
                    packet('slow',[(65,y),(330,y)],.2,1.1,color='#F3BCAB',initial=True)
                else:packet('arriving',[(65,y),(690,y)],.2,2.05,color='#F9D66B',initial=True)
                anim.append(f'tl.to("#{sid}-result-{lane}",{{opacity:1,duration:.12}},{result_at:.3f});')
            evidence.append({'scene':i,'action':action,'result_at':2.4,'proof':'one packet stops at the physical boundary; the other reaches its endpoint'})
        elif action=='checklist':
            for j,line in enumerate(story['takeaway']):
                cid=f'{sid}-check-{j}'
                visual.append(f'<div id="{cid}" class="check" style="top:{30+j*168}px;opacity:{"1" if j==0 else "0"}"><b>0{j+1}</b>{e(line)}</div>')
                if j>0:anim.append(f'tl.fromTo("#{cid}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.28,ease:"power2.out"}},{min(duration-1.2,j*1.15):.3f});')
            if story['version']==2:visual.append(f'<div class="stamp" style="opacity:1">Use the same request. Check one stage at a time.</div>')
            else:
                visual.append(f'<div id="{sid}-save-pill" class="stamp" style="background:#B4D5BD;top:{60+len(story["takeaway"])*168}px">Save this checklist for your next debug</div>')
                anim.append(f'tl.to("#{sid}-save-pill",{{opacity:1,duration:.25}},{min(duration-0.8,len(story["takeaway"])*1.15):.3f});')
            pop_cues.append(round(scene['start']+1.15,3))
            evidence.append({'scene':i,'action':action,'checks':story['takeaway']})
        else:
            three_node=action not in ['fanout','select','replicate','cache-hit','cache-miss']
            card_w=188 if action=='block' else (178 if not three_node else 204)
            card_h=202 if not three_node else 226
            if action=='block':points=[(95,180),(435,180),(695,180)]
            elif three_node:points=[(102,180),(395,180),(688,180)]
            elif action in ['fanout','select','replicate']:points=[(90,265),(368,265),(695,112),(695,425)]
            else:points=[(90,265),(395,112),(395,425),(700,265)]
            edges=[(0,1),(1,2)]
            if action in ['fanout','select','replicate']:edges=[(0,1),(1,2),(1,3)]
            elif action in ['cache-hit','cache-miss']:edges=[(0,1),(1,3),(1,2),(2,3)]
            if action=='scan':
                visual.append(f'<div class="lane-label" style="top:0">{e(scene["nodes"][0]["label"])} · {e(scene["nodes"][1]["label"])}</div>')
                visual.append('<div class="scan-box" data-layout-ignore></div>')
                for row in range(7):
                    target=row==6
                    shade='#B4D5BD' if target else '#F7F8F0'
                    label_html=f'<strong>{e(scene["nodes"][2]["label"])}</strong><span>{e(scene["nodes"][2]["value"])}</span>' if target else f'<span>ENTRY 0{row+1}</span><span style="color:#416D5B;font-weight:500">{e(scene["nodes"][1]["label"])}</span>'
                    rid=f'{sid}-row-{row}'
                    visual.append(f'<div id="{rid}" style="position:absolute;left:195px;top:{74+row*58}px;width:555px;height:46px;border:3px solid #18332C;border-radius:8px;background:{shade};padding:6px 14px;font:700 22px/1.2 Inter;display:flex;align-items:center;justify-content:space-between">{label_html}</div>')
                    if not target:anim.append(f'tl.to("#{rid}",{{backgroundColor:"#F9D66B",duration:.12}},{.2+row*.24:.3f});tl.to("#{rid}",{{backgroundColor:"#F7F8F0",duration:.12}},{.42+row*.24:.3f});')
                    else:anim.append(f'tl.to("#{rid}",{{backgroundColor:"#F3BCAB",scale:1.02,duration:.16}},2.20);')
                packet('scan',[(100,88),(100,436)],.2,2.0)
            else:
                svg='<svg class="wires" data-layout-ignore>'
                for j,(a,b) in enumerate(edges):
                    x,y=points[a];u,v=points[b];faint=(action=='block' and j==1) or (action=='cache-hit' and j>=2)
                    svg+=f'<path id="{sid}-edge-{j}" class="wire {"faint" if faint else ""}" d="M{x},{y} L{u},{v}"/>'
                if three_node:
                    rail_y=405
                    for j,(cx,cy) in enumerate(points):
                        bottom_y=cy+(128 if (story['version']==3 and action=='lookup' and j==1) else card_h//2)
                        svg+=f'<path class="rail {"faint" if (action=="block" and j==2) else ""}" d="M{cx},{bottom_y} L{cx},{rail_y}"/>'
                    if action=='block':
                        svg+=f'<path class="rail" d="M{points[0][0]},{rail_y} L295,{rail_y}"/><path class="rail faint" d="M305,{rail_y} L{points[2][0]},{rail_y}"/>'
                    else:
                        svg+=f'<path class="rail" d="M{points[0][0]},{rail_y} L{points[-1][0]},{rail_y}"/>'
                visual.append(svg+'</svg>')
                for j,(node,(x,y)) in enumerate(zip(scene['nodes'],points)):
                    tone={'cyan':'#F9D66B','green':'#B4D5BD','red':'#F3BCAB','muted':'#F7F8F0'}[node['tone']]
                    eid=f'{sid}-endpoint-{j}'
                    if story['version']==3 and action=='lookup' and j==1:
                        visual.append(f'<div id="{eid}" class="endpoint" style="left:{x-card_w//2}px;top:{y-128}px;width:{card_w}px;height:256px;background:{tone};justify-content:flex-start;padding-top:12px"><strong style="font-size:22px">{e(node["label"])}</strong><div style="margin-top:8px;border-bottom:2px solid #658676;font:400 18px Inter;width:100%">earlier entries</div><div style="padding:8px 0;background:#B4D5BD;font:700 20px Inter;width:100%;border-radius:6px">matching entry</div><div style="border-top:2px solid #658676;font:400 18px Inter;width:100%">later entries</div></div>')
                    else:
                        icon=role_icon(node['label'],node['value'])
                        visual.append(f'<div id="{eid}" class="endpoint" style="left:{x-card_w//2}px;top:{y-card_h//2}px;width:{card_w}px;height:{card_h}px;background:{tone}">{icon}<strong>{e(node["label"])}</strong><small>{e(node["value"])}</small></div>')
                    if not new_opening and j>0:
                        anim.append(f'tl.fromTo("#{eid}",{{scale:.94}},{{scale:1,duration:.24,ease:"power2.out"}},{j*.18:.2f});')
                if action=='block':
                    visual.append(f'<div class="barrier" style="left:295px;top:120px"></div>')
                    packet('blocked',[(95,405),(250,405)],.4,1.5,color='#F3BCAB')
                elif action=='queue':
                    for j in range(4):
                        visual.append(f'<div id="{sid}-work-{j}" class="work" style="left:{298+j*50}px;top:16px;opacity:0"></div>')
                        anim.append(f'tl.to("#{sid}-work-{j}",{{opacity:1,duration:.15}},{.4+j*.25:.3f});')
                    anim.append(f'tl.to("#{sid}-work-0",{{x:240,y:0,opacity:0,duration:1.1,ease:"{"none" if new_opening else "power2.inOut"}"}},2);')
                    packet('produced',[(100,405),(395,405)],.25,.9,visible=False)
                elif action in ['fanout','select','replicate']:
                    packet('request',[(220,265),(232,265)],.4,.8,visible=False)
                    for j,ty in ([(2,155)] if action=='select' else [(2,155),(3,375)]):
                        packet(f'branch-{j}',[(495,220 if j==2 else 310),(565,ty)],1.35,.9,visible=False,color='#B4D5BD')
                        if action=='fanout':packet(f'return-{j}',[(565,ty),(495,220 if j==2 else 310)],2.6,.9,visible=False)
                    if action=='fanout':packet('combined',[(232,265),(215,265)],3.7,.8,visible=False,color='#B4D5BD')
                elif action in ['cache-hit','cache-miss']:
                    path=[(215,210),(265,165)]+([(395,232),(395,302),(525,365),(575,320)] if action=='cache-miss' else [(525,165),(575,210)])
                    packet('data',path,.4,2.5,visible=False,color='#B4D5BD')
                elif action=='retry':
                    track=[(102,405),(395,405),(688,405)]
                    packet('attempt-1',[track[0],track[1],track[0]],.4,1.7,visible=False,color='#F3BCAB')
                    packet('attempt-2',track,2.6,2.0,visible=False,color='#B4D5BD')
                else:
                    packet('routed',[(102,405),(395,405),(688,405)],.4,2.0,visible=False,color='#B4D5BD')
            if not new_opening:
                visual.append(f'<div id="{sid}-stamp" class="stamp">{e(scene["note"])}</div>');anim.append(f'tl.to("#{sid}-stamp",{{opacity:1,duration:.2}},{min(duration-1.2,2.2):.2f});')
                pop_cues.append(round(scene['start']+min(1.9,duration*.45),3))
            evidence.append({'scene':i,'action':action,'edges':edges,'example':story['example']})
        body.append('<div class="stage">'+''.join(visual)+'</div>')
        if new_opening:
            outcome=story['opening']['outcome']
            body.append(f'<div id="{sid}-outcome" class="outcome-banner">{e(outcome)}</div>')
            anim.append(f'tl.fromTo("#{sid}-outcome",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.2,ease:"power2.out"}},2.4);')
        if action=='compare':body.append(f'<div class="note">{e(scene["note"])}</div>')
        text=f'<template><style>{CSS}</style><div id="root" data-composition-id="{sid}" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920">'+''.join(body)+'</div><script>(()=>{const tl=gsap.timeline({paused:true});'+''.join(anim)+f'window.__timelines["{sid}"]=tl;}})();</script></template>'
        (folder/f'{sid}.html').write_text(text)
        hosts.append(f'<div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{scene["start"]}" data-duration="{duration}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')
    groups=audio.get('caption_groups');duration=audio['duration']
    if not groups:raise ValueError('Measured short captions required')
    captions=[];anim=[];srt=[]
    def stamp(t):
        ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
    for j,g in enumerate(groups):
        begin=max(.12,g['start']);end=g['start']+g['duration'];cid=f'caption-{j}'
        captions.append(f'<div id="{cid}" class="cap"><span>{e(g["text"])}</span></div>');anim.append(f'tl.set("#{cid}",{{visibility:"visible",opacity:1}},{begin:.4f});tl.set("#{cid}",{{visibility:"hidden",opacity:0}},{end:.4f});');srt.append(f'{j+1}\n{stamp(begin)} --> {stamp(end)}\n{g["text"]}\n')
    (folder/'captions.html').write_text(f'<template><style>{CSS}</style><div id="root" data-composition-id="captions" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920">'+''.join(captions)+'</div><script>(()=>{const tl=gsap.timeline({paused:true});'+''.join(anim)+'window.__timelines["captions"]=tl;})();</script></template>')
    hosts.append(f'<div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{duration}" data-track-index="2" data-track-kind="captions" style="z-index:20" data-width="1080" data-height="1920"></div>')
    for clip in audio['clips']:hosts.append(f'<audio id="{e(clip["id"])}" class="clip" src="{e(clip["src"])}" data-start="{clip["start"]}" data-duration="{clip["duration"]}" data-track-index="3" data-volume="1"></audio>')
    start=0;j=0
    while start<duration:
        length=min(58.64,duration-start);hosts.append(f'<audio id="bed-{j}" class="clip" src="assets/bed.mp3" data-start="{start}" data-duration="{length}" data-track-index="4" data-volume="0.09" data-fade-in="0.2" data-fade-out="{min(1.2,length/2)}"></audio>');start+=length;j+=1
    for p_idx,cue in enumerate(pop_cues):
        if cue+0.7<=duration:
            hosts.append(f'<audio id="payoff-pop-{p_idx}" class="clip" src="assets/pop.mp3" data-start="{cue}" data-duration="0.7" data-track-index="{5+p_idx}" data-volume="{0.12 if p_idx==0 else 0.08}"></audio>')
    (project/'index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(lesson["title"])}</title><script src="assets/gsap.min.js"></script><style>html,body{{margin:0;background:#EAF0E6;overflow:hidden}}#root{{position:relative;width:100%;height:100%;background:#EAF0E6;overflow:hidden}}.clip{{position:absolute;inset:0}}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920" data-fps="30">'+''.join(hosts)+'</div><script>window.__timelines["main"]=gsap.timeline({paused:true});</script></body></html>')
    (project/'captions.srt').write_text('\n'.join(srt));write_json(project/'story-evidence.json',{'contract':story['version'],'format':story.get('format','legacy-compare'),'opening_result_seconds':2.4,'opening_motion':opening_motion,'scenes':evidence})
    write_json(project/'hyperframes.json',{'paths':{'assets':'assets'},'creativePolicy':config().get('creative_policy_version')})
    (project/'SCRIPT.md').write_text('# '+lesson['title']+'\n\n'+'\n\n'.join(s['narration'] for s in content['scenes']))
    (project/'STORYBOARD.md').write_text('# '+story.get('format','legacy-compare')+' · One example: '+story['example']+'\n\n'+'\n\n'.join(f'{s["start"]:.2f}s · {s["action"]} · {s["title"]}\n{s["narration"]}' for s in audio['scenes']))
    (project/'SPEC.md').write_text('1080×1920 at 30fps. Light workshop, dark series cover, configured English voice. Opening consequence: 2.4s.\n\nBANNED: repeated problem setup, arbitrary card grids, decorative/disconnected arrows, fabricated benchmarks.\n')
    return project
