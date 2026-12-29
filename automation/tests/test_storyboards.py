import copy,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from automation.common import ROOT
from automation.content import validate,generate,STORY_SCHEMA
from automation.storyboards import storyboard_plan
from automation.render_story import build_story
from automation.creative_review import inspect_mechanism_opening,CreativeReviewFailed,check_mechanism_language


def candidate():return json.loads((ROOT/'automation/lessons/lesson-12.approved.json').read_text())

class StoryboardTests(unittest.TestCase):
 def test_reviewed_next_reel_follows_curriculum_and_new_contract(self):
  c=candidate();self.assertEqual(validate(c)['story']['version'],3);self.assertTrue(check_mechanism_language(c))
  self.assertEqual(len(c['scenes']),7);self.assertEqual(len(c['story']['takeaway']),2)
 def test_opening_title_cannot_turn_into_a_dense_explanation(self):
  c=candidate();c['scenes'][0]['title']='This opening has far too many separate words'
  with self.assertRaisesRegex(ValueError,'six words'):validate(c)

 def test_action_feedback_identifies_the_beat_to_correct(self):
  c=candidate();c['scenes'][2]['action']='route';c['scenes'][2]['narration']='A collection of unrelated terms appears in this explanation.';c['scenes'][2]['note']='Unrelated labels.'
  with self.assertRaisesRegex(CreativeReviewFailed,'Scene 3: route'):check_mechanism_language(c)
 def test_distinct_planned_openers_and_legacy_boundary(self):
  self.assertIsNone(storyboard_plan({'id':'lesson-11'}))
  plans=[storyboard_plan({'id':f'lesson-{i}'}) for i in range(12,18)]
  self.assertEqual([p['format'] for p in plans],['debug','prediction','debug','tradeoff','prediction','tradeoff'])
  self.assertEqual([p['opening_action'] for p in plans[:3]],['scan','queue','block'])
  self.assertTrue(storyboard_plan({'id':'lesson-60','hook':'Bounded hook'}))
 def test_obsolete_opening_repetition_arity_and_excess_checks_fail(self):
  mutations=[lambda c:c['scenes'][0].update(action='compare'),lambda c:c['scenes'][1].update(narration=c['scenes'][0]['narration']),lambda c:c['scenes'][0]['nodes'].pop(),lambda c:c['story']['takeaway'].append('Check another unrelated thing here')]
  for mutate in mutations:
   with self.subTest(mutate=mutate):
    c=candidate();mutate(c)
    with self.assertRaises(ValueError):validate(c)
 @patch('automation.render_story.shutil.copy2')
 def test_renderer_varies_opening_geometry_and_preserves_short_captions(self,copy_asset):
  for action in ['scan','queue','block','lookup','route']:
   c=candidate();c['scenes'][0]['action']=action
   a={'scenes':[{**s,'index':i,'start':i*7,'duration':7} for i,s in enumerate(c['scenes'])],'duration':49,'caption_groups':[{'text':'Your order search','start':0,'duration':2}],'clips':[]}
   with TemporaryDirectory() as d:
    p=Path(d);build_story({'title':'Indexes','series_title':'Data','number':12},c,a,p)
    m=json.loads((p/'story-evidence.json').read_text());self.assertEqual(m['contract'],3);self.assertEqual(m['opening_motion']['color'],[107,78,255])
    html=(p/'compositions/story-0.html').read_text();self.assertNotIn('lane-reason',html.split('</style>')[1]);self.assertIn('Found after scanning rows',html)
    self.assertIn('class="cap"',(p/'compositions/captions.html').read_text())
 def test_generated_content_uses_the_selected_plan_and_schema(self):
  c=candidate();c['scenes'][0]['narration']='An overly long unreviewed opening sentence that should be replaced by our trusted editorial hook before any speech is generated.';response={'candidates':[{'content':{'parts':[{'text':json.dumps(c)}]}}]}
  with patch.dict('os.environ',{'GEMINI_API_KEY':'test-only'}),patch('automation.content.post',return_value=response) as post:
   result=generate({'id':'lesson-12'});self.assertEqual(result['story']['format'],'debug');self.assertEqual(result['scenes'][0]['narration'],storyboard_plan({'id':'lesson-12'})['hook'])
   payload=post.call_args.kwargs['payload'];self.assertEqual(payload['generationConfig']['responseJsonSchema']['properties']['scenes']['minItems'],7)
   self.assertIn('TRUSTED STORYBOARD PLAN',payload['contents'][0]['parts'][0]['text'])
   self.assertIn('failure or paradox',payload['contents'][0]['parts'][0]['text'])
   self.assertIn('Beat two must expose',payload['contents'][0]['parts'][0]['text'])
   variants=payload['generationConfig']['responseJsonSchema']['properties']['scenes']['items']['anyOf']
   selected=next(v for v in variants if 'select' in v['properties']['action']['enum'])
   self.assertEqual(selected['properties']['nodes']['minItems'],4)
   self.assertEqual(selected['properties']['nodes']['maxItems'],4)
  c['story']['format']='prediction';response['candidates'][0]['content']['parts'][0]['text']=json.dumps(c)
  with patch.dict('os.environ',{'GEMINI_API_KEY':'test-only'}),patch('automation.content.post',return_value=response):
   with self.assertRaisesRegex(ValueError,'selected storyboard'):generate({'id':'lesson-12'})
 def test_series_four_and_five_storyboards_satisfy_opening_and_action_rules(self):
  from automation.creative_review import MECHANISM_WORDS
  for i in range(18,30):
   plan=storyboard_plan({'id':f'lesson-{i}'})
   self.assertIn(plan['opening_action'],['scan','block','queue','route','lookup'])
   self.assertTrue(8<=len(plan['hook'].split())<=18)
   self.assertLessEqual(len(plan['example']),24)
   self.assertTrue(any(w in plan['hook'].lower() for w in MECHANISM_WORDS[plan['opening_action']]))
 def test_storyboard_fallback_provides_valid_opener_and_beat_count(self):
  plan=storyboard_plan({'id':'lesson-30'})
  self.assertIn(plan['opening_action'],['scan','block','queue','route','lookup'])
  self.assertEqual(plan['beat_count'],5)
  fallback=storyboard_plan({'id':'lesson-40'})
  self.assertEqual(fallback['beat_count'],5)
 def test_correction_feedback_reports_numeric_tokens_and_opening_word_count(self):
  from automation.content import correction_feedback
  c=candidate()
  c['scenes'][0]['narration']='This opening sentence intentionally uses far too many separate words when describing how repeated database requests cause 250ms latency delays across every user request.'
  feedback=correction_feedback(c,ValueError('Opening narration must reach the consequence in 8–18 words'))
  self.assertIn('tighten to 8–18 words',feedback)
  self.assertIn('250ms',feedback)
  c['story']['takeaway']=['Route reads to primary']
  feedback=correction_feedback(c,ValueError('Takeaway must state a concrete action'))
  self.assertIn('approved action verb',feedback)
 def test_series_five_endings_avoid_hyphenated_pairs_and_prompt_guides_terms(self):
  from automation.content import storyboard_prompt
  for i in range(25,30):
   plan=storyboard_plan({'id':f'lesson-{i}'})
   self.assertNotIn('-',plan['ending'])
  prompt=storyboard_prompt({'id':'lesson-25'},{'status':'unavailable'},storyboard_plan({'id':'lesson-25'}))
  self.assertIn('required physical terms',prompt)
  self.assertIn('NEVER choose action=retry',prompt)
  for i in range(29,36):
   plan=storyboard_plan({'id':f'lesson-{i}'})
   self.assertEqual(plan['beat_count'],5)
   self.assertIn(plan['opening_action'],['scan','block','queue','route','lookup'])
   self.assertTrue(8<=len(plan['hook'].split())<=18)
   self.assertNotIn('-',plan['ending'])

class MechanismPixelTests(unittest.TestCase):
 def frame(self,x,y):
  frame=bytearray(1080*1920*3)
  for row in range(y-15,y+15):
   start=(row*1080+x-20)*3;frame[start:start+120]=bytes([107,78,255])*40
  return bytes(frame)
 def test_encoded_geometry_is_checked_and_static_or_missing_carrier_fails(self):
  motion={'color':[107,78,255],'points':[[215,578],[215,926]],'start':.2,'length':2,'ease':'linear'}
  frames={0:self.frame(215,578),1.5:self.frame(215,804),3:self.frame(215,926)}
  self.assertEqual(inspect_mechanism_opening(frames,motion)['3']['y'],925.5)
  for bad in [{**frames,3:self.frame(215,578)},{**frames,0:bytes(1080*1920*3)}]:
   with self.assertRaises(CreativeReviewFailed):inspect_mechanism_opening(bad,motion)
 def test_rendered_layout_gate_rejects_text_occlusion_and_warnings(self):
  from automation.creative_review import verify_render_layout
  self.assertTrue(verify_render_layout({'ok':True,'browserSkipped':False,'layout':{'errorCount':0,'warningCount':0,'findings':[]}}))
  with self.assertRaisesRegex(CreativeReviewFailed,'text_occluded'):
   verify_render_layout({'ok':True,'browserSkipped':False,'layout':{'errorCount':0,'warningCount':0,'findings':[{'code':'text_occluded','selector':'#story-4-endpoint-2'}]}})
  with self.assertRaises(CreativeReviewFailed):
   verify_render_layout({'ok':True,'browserSkipped':False,'layout':{'errorCount':0,'warningCount':1,'findings':[]}})
  html=Path(ROOT/'automation/render_story.py').read_text()
  self.assertNotIn('data-layout-allow-overlap',html)
