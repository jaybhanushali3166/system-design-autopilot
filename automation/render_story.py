"""Storyboard v2: one physical carrier, explicit paths, consequences before three seconds."""
from __future__ import annotations
import html,json,shutil
from .common import ROOT,config,write_json
from .story_contract import validate_story

def e(v):return html.escape(str(v),quote=True)
CSS='''
@font-face{font-family:Inter;src:url(assets/inter400.woff2);font-weight:400}@font-face{font-family:Inter;src:url(assets/inter700.woff2);font-weight:700}@font-face{font-family:Inter;src:url(assets/inter900.woff2);font-weight:900}
*{box-sizing:border-box}#root{position:absolute;inset:0;overflow:hidden;color:#18332C;font-family:Inter,sans-serif}.ground{position:absolute;inset:0;background:#EAF0E6}.module{position:absolute;left:115px;top:190px;font:700 25px Inter}.title{position:absolute;left:115px;top:250px;width:790px;margin:0;font:900 70px/1.08 Inter;letter-spacing:-2px}.example{position:absolute;left:115px;top:425px;font:700 29px Inter;color:#416D5B}.stage{position:absolute;left:115px;top:490px;width:790px;height:660px}.wires{position:absolute;inset:0;width:790px;height:580px}.wire{stroke:#658676;stroke-width:7;fill:none}.rail{stroke:#8AA898;stroke-width:4;stroke-dasharray:8 8;fill:none}.faint{opacity:.22}.endpoint{position:absolute;width:200px;height:210px;border:3px solid #18332C;border-radius:12px;background:#F7F8F0;display:flex;flex-direction:column;justify-content:center;padding:10px;text-align:center;gap:7px;overflow-wrap:anywhere}.endpoint strong{font:700 26px/1.15 Inter}.endpoint small{font:400 26px/1.13 Inter}.payload{position:absolute;left:0;top:0;width:86px;height:42px;padding:0 6px;border:3px solid #18332C;border-radius:8px;background:#F9D66B;font:700 15px/1 Inter;display:flex;align-items:center;justify-content:center;white-space:nowrap;z-index:5}.barrier{position:absolute;width:10px;height:310px;background:#EC6042;transform-origin:50% 100%;border:2px solid #18332C;z-index:4}.lane-label{position:absolute;left:0;font:700 31px Inter}.lane-reason{position:absolute;left:120px;font:400 25px Inter}.arrival{position:absolute;left:420px;width:360px;font:700 31px/1.14 Inter;color:#18332C;opacity:0}.note{position:absolute;left:115px;top:1115px;width:790px;font:700 31px/1.2 Inter}.cap{position:absolute;left:115px;top:1310px;width:790px;font:700 45px/1.2 Inter;opacity:0;visibility:hidden;overflow:visible}.cap span{background:#18332C;color:#F7F8F0;padding:4px 9px;box-decoration-break:clone;-webkit-box-decoration-break:clone}.check{position:absolute;left:0;width:790px;border-bottom:3px solid #8AA898;padding:17px 10px 22px 64px;font:700 35px/1.15 Inter}.check b{position:absolute;left:7px;top:20px;color:#416D5B;font:900 28px Inter}.work{position:absolute;width:38px;height:38px;border:3px solid #18332C;background:#F9D66B;border-radius:5px}.stamp{position:absolute;left:0;top:605px;font:700 31px Inter;color:#416D5B;opacity:0}
'''

def build_story(lesson,content,audio,project):
    story=validate_story(content);assets=project/'assets';assets.mkdir(parents=True,exist_ok=True);folder=project/'compositions';folder.mkdir(exist_ok=True)
    for source,name in [('node_modules/gsap/dist/gsap.min.js','gsap.min.js'),*[(f'node_modules/@fontsource/inter/files/inter-latin-{w}-normal.woff2',f'inter{w}.woff2') for w in [400,700,900]],('automation/assets/bed.mp3','bed.mp3'),('automation/assets/pop.mp3','pop.mp3')]:shutil.copy2(ROOT/source,assets/name)
    hosts=[];evidence=[];opening_motion=None
    for scene in audio['scenes']:
        i=scene['index'];sid=f'story-{i}';duration=scene['duration'];action=scene['action'];anim=[]
        new_opening=story['version']==3 and i==0
        if new_opening and duration<3.1:raise ValueError('Opening narration must leave time for the demonstrated result')
        body=[f'<div class="ground"></div><div class="module">{e(lesson["series_title"].upper())} · LESSON {lesson["number"]:02}</div><h1 class="title">{e(scene["title"])}</h1><div class="example">{e(story["example"])}</div>']
        visual=[]
        if new_opening:
            body=[f'<div class="ground"></div><div class="module">BEYOND LOCALHOST</div><h1 class="title">{e(scene["title"])}</h1>']
        def packet(name,points,start,length=.9,visible=True,color='#F9D66B',initial=False):
            nonlocal opening_motion
            if new_opening:
                initial=True;visible=True;color='#6B4EFF'
                opening_motion={'color':[107,78,255],'points':[[x+115,y+490] for x,y in points],'start':start,'length':length,'ease':'linear'}
            pid=f'{sid}-{name}';x,y=points[0]
            visual.append(f'<div id="{pid}" class="payload" style="background:{color};opacity:{1 if initial else 0};left:{x-43}px;top:{y-21}px">{e(story["opening"]["subject"])}</div>')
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
            for j,line in enumerate(story['takeaway']):visual.append(f'<div class="check" style="top:{70+j*160}px"><b>0{j+1}</b>{e(line)}</div>')
            if story['version']==2:visual.append(f'<div class="stamp" style="opacity:1">Use the same request. Check one stage at a time.</div>')
            evidence.append({'scene':i,'action':action,'checks':story['takeaway']})
        else:
            three_node=action not in ['fanout','select','replicate','cache-hit','cache-miss']
            card_w=186 if action=='block' else (170 if not three_node else 200)
            card_h=190 if not three_node else 210
            if action=='block':points=[(95,185),(435,185),(695,185)]
            elif three_node:points=[(100,185),(395,185),(690,185)]
            elif action in ['fanout','select','replicate']:points=[(85,265),(365,265),(700,110),(700,425)]
            else:points=[(85,265),(395,110),(395,425),(705,265)]
            edges=[(0,1),(1,2)]
            if action in ['fanout','select','replicate']:edges=[(0,1),(1,2),(1,3)]
            elif action in ['cache-hit','cache-miss']:edges=[(0,1),(1,3),(1,2),(2,3)]
            svg='<svg class="wires" data-layout-ignore>'
            for j,(a,b) in enumerate(edges):
                x,y=points[a];u,v=points[b];faint=(action=='block' and j==1) or (action=='cache-hit' and j>=2)
                svg+=f'<path id="{sid}-edge-{j}" class="wire {"faint" if faint else ""}" d="M{x},{y} L{u},{v}"/>'
            if three_node and action!='scan':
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
                if story['version']==3 and action=='lookup' and j==1:
                    visual.append(f'<div id="{sid}-endpoint-{j}" class="endpoint" style="left:{x-card_w//2}px;top:{y-128}px;width:{card_w}px;height:256px;background:{tone};justify-content:flex-start;padding-top:14px"><strong style="font-size:23px">{e(node["label"])}</strong><div style="margin-top:10px;border-bottom:2px solid #658676;font:400 20px Inter">earlier entries</div><div style="padding:10px 0;background:#B4D5BD;font:700 22px Inter">matching entry</div><div style="border-top:2px solid #658676;font:400 20px Inter">later entries</div></div>')
                    continue
                visual.append(f'<div id="{sid}-endpoint-{j}" class="endpoint" style="left:{x-card_w//2}px;top:{y-card_h//2}px;width:{card_w}px;height:{card_h}px;background:{tone}"><strong>{e(node["label"])}</strong><small>{e(node["value"])}</small></div>')
            if action=='scan':
                visual=[f'<div class="lane-label" style="top:0">{e(scene["nodes"][0]["label"])}</div>']
                for row in range(8):
                    shade='#B4D5BD' if row==6 else '#F7F8F0'
                    visual.append(f'<div style="position:absolute;left:190px;top:{65+row*58}px;width:550px;height:47px;border:2px solid #18332C;background:{shade};padding:7px 16px;font:700 25px Inter">{e(scene["nodes"][2]["label"]) if row==6 else "ROW"}</div>')
                packet('scan',[(100,88),(100,436)],.2,2.0)
            elif action=='block':
                visual.append(f'<div class="barrier" style="left:295px;top:120px"></div>')
                packet('blocked',[(95,405),(250,405)],.5,1.4,color='#F3BCAB')
            elif action=='queue':
                for j in range(4):
                    visual.append(f'<div id="{sid}-work-{j}" class="work" style="left:{298+j*50}px;top:24px;opacity:0"></div>')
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
                track=[(100,405),(395,405),(690,405)]
                packet('attempt-1',[track[0],track[1],track[0]],.4,1.7,visible=False,color='#F3BCAB')
                packet('attempt-2',track,2.6,2.0,visible=False,color='#B4D5BD')
            else:
                packet('routed',[(100,405),(395,405),(690,405)],.4,2.0,visible=False,color='#B4D5BD')
            if not new_opening:
                visual.append(f'<div id="{sid}-stamp" class="stamp">{e(scene["note"])}</div>');anim.append(f'tl.to("#{sid}-stamp",{{opacity:1,duration:.2}},3);')
            evidence.append({'scene':i,'action':action,'edges':edges,'example':story['example']})
        body.append('<div class="stage">'+''.join(visual)+'</div>')
        if new_opening:
            outcome=story['opening']['outcome']
            body.append(f'<div id="{sid}-outcome" style="position:absolute;left:115px;top:1140px;width:790px;font:700 40px/1.15 Inter;opacity:0">{e(outcome)}</div>')
            anim.append(f'tl.to("#{sid}-outcome",{{opacity:1,duration:.12}},2.4);')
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
    hosts.append('<audio id="payoff-pop" class="clip" src="assets/pop.mp3" data-start="2.4" data-duration="0.7" data-track-index="5" data-volume="0.12"></audio>')
    (project/'index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(lesson["title"])}</title><script src="assets/gsap.min.js"></script><style>html,body{{margin:0;background:#EAF0E6;overflow:hidden}}#root{{position:relative;width:100%;height:100%;background:#EAF0E6;overflow:hidden}}.clip{{position:absolute;inset:0}}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920" data-fps="30">'+''.join(hosts)+'</div><script>window.__timelines["main"]=gsap.timeline({paused:true});</script></body></html>')
    (project/'captions.srt').write_text('\n'.join(srt));write_json(project/'story-evidence.json',{'contract':story['version'],'format':story.get('format','legacy-compare'),'opening_result_seconds':2.4,'opening_motion':opening_motion,'scenes':evidence})
    write_json(project/'hyperframes.json',{'paths':{'assets':'assets'},'creativePolicy':config().get('creative_policy_version')})
    (project/'SCRIPT.md').write_text('# '+lesson['title']+'\n\n'+'\n\n'.join(s['narration'] for s in content['scenes']))
    (project/'STORYBOARD.md').write_text('# '+story.get('format','legacy-compare')+' · One example: '+story['example']+'\n\n'+'\n\n'.join(f'{s["start"]:.2f}s · {s["action"]} · {s["title"]}\n{s["narration"]}' for s in audio['scenes']))
    (project/'SPEC.md').write_text('1080×1920 at 30fps. Light workshop, dark series cover, configured English voice. Opening consequence: 2.4s.\n\nBANNED: repeated problem setup, arbitrary card grids, decorative/disconnected arrows, fabricated benchmarks.\n')
    return project
