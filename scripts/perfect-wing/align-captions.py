from pathlib import Path
import json,re,subprocess,difflib,hashlib
from vosk import Model,KaldiRecognizer,SetLogLevel
R=Path(__file__).resolve().parents[2];P=R/'public/perfect-wing';SetLogLevel(-1);model=Model(str(R/'work/perfect-wing/asr/vosk-model-small-en-us-0.15'))
groups=[['PERFECT WINGS','FOR ANYONE.','SO WHY','DID EVERYONE','LEAVE WITH','THE SAME ONE?'],['THEN WANGDOO','RECEIVED A MESSAGE','FROM SOMEONE','WHO HAD','LOST THEIRS.'],['THEY CAME','TO HELP.'],['LUCKILY,',"HE'D LEARNED",'TO USE','HIS SCOUT WING.'],['THE SCAN','FOUND WHAT','THE DOOR','WAS HIDING.'],['BUT THE STATION',"WASN'T LOOKING",'FOR PEOPLE.'],['IT WAS LOOKING','FOR WINGS.'],['SOMEONE HAD','ALREADY TAKEN','HIS WING.'],['THE WARNING','WAS CLEAR.',"DON'T LET",'IT CHOOSE.'],['THE CLAMP','CAUGHT HIS WING.','HIS EXPLORER','REACHED THE CONTROLS.'],["WE'VE FOUND",'YOUR PERFECT MATCH.'],['REPLACEMENT READY.'],['LOSE HIS WING...','OR RISK','A BOOST',"HE'D NEVER MASTERED?"],['EVERY UNIQUE WING','BECAME THE SAME','GRAY ANSWER.'],['A PLACE...','FOR WANGDOO.'],["WE'VE BEEN",'WAITING FOR YOU.']]
def words(s):return re.findall(r"[a-z]+(?:'[a-z]+)?",s.lower())
def norm(s):return s.lower().replace("'",'').rstrip('s')
timing=json.loads((P/'voice-timing.json').read_text());captions=[];evidence=[]
for cue,phrases in zip(timing,groups):
 original=words(cue['text']);assert words(' '.join(phrases))==original
 expanded=[];spans=[]
 for w in original:
  start=len(expanded);expanded.extend(['one','do']if w=='wangdoo'else[w]);spans.append((start,len(expanded)))
 raw=subprocess.check_output(['/usr/bin/ffmpeg','-v','error','-i',str(P/cue['file']),'-ac','1','-ar','16000','-f','s16le','pipe:1'])
 rec=KaldiRecognizer(model,16000,json.dumps([' '.join(expanded),'[unk]']));rec.SetWords(True);rec.AcceptWaveform(raw);result=json.loads(rec.FinalResult());recognized=result.get('result',[]);matches={}
 for a,b,n in difflib.SequenceMatcher(a=[norm(x)for x in expanded],b=[norm(x['word'])for x in recognized],autojunk=False).get_matching_blocks():
  for j in range(n):matches[a+j]=(recognized[b+j]['start'],recognized[b+j]['end'])
 duration=cue['end']-cue['at'];positions=[]
 for i,w in enumerate(expanded):
  if i in matches:positions.append(matches[i]);continue
  left=max([j for j in matches if j<i],default=-1);right=min([j for j in matches if j>i],default=len(expanded));a=matches[left][1]if left>=0 else 0;b=matches[right][0]if right<len(expanded)else duration
  weights=[max(2,len(expanded[j]))for j in range(left+1,right)];total=sum(weights);prefix=sum(weights[:i-left-1]);length=max(.02,b-a);positions.append((a+length*prefix/total,a+length*(prefix+max(2,len(w)))/total))
 wordtimes=[(min(positions[j][0]for j in range(a,b)),max(positions[j][1]for j in range(a,b)))for a,b in spans]
 index=0
 for phrase in phrases:
  n=len(words(phrase));start=wordtimes[index][0];end=wordtimes[index+n-1][1];index+=n
  captions.append({'at':round(cue['at']+max(0,start-.025),4),'end':round(min(cue['end']+.06,cue['at']+end+.08),4),'text':phrase,'role':cue['role'],'cueFile':cue['file']})
 evidence.append({'voiceFile':cue['file'],'voiceSHA256':cue['sha256'],'expectedExpandedTokens':expanded,'actualASRWords':recognized,'matchedTokenCount':len(matches),'expandedTokenCount':len(expanded),'interpolatedTokenIndices':[i for i in range(len(expanded))if i not in matches],'properNamePronunciationMapping':'Wangdoo alignment uses two phonetic tokens; displayed name remains Wangdoo.'})
for i in range(len(captions)-1):
 if captions[i+1]['at']<captions[i]['end']:captions[i]['end']=captions[i+1]['at']
assert all(1<=len(words(c['text']))<=4 and c['at']<c['end']for c in captions)
(P/'captions.json').write_text(json.dumps(captions,indent=2)+'\n');(P/'caption-alignment.json').write_text(json.dumps({'method':'Grammar-assisted local Vosk timestamps from actual complete generated WAVs; expected cue grammar is used, not independent transcript validation; interpolations are recorded if needed','model':'vosk-model-small-en-us-0.15','source':'https://alphacephei.com/vosk/models','modelLicense':'Apache-2.0','humanAudioListening':False,'cues':evidence},indent=2)+'\n')
def stamp(t):
 n=round(t*1000);return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'
(P/'captions.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(c['at'])} --> {stamp(c['end'])}\n{c['text']}"for i,c in enumerate(captions))+'\n')
print(json.dumps({'captionSegments':len(captions),'matchedTokens':sum(x['matchedTokenCount']for x in evidence),'totalExpandedTokens':sum(x['expandedTokenCount']for x in evidence),'maximumWordsPerSegment':max(len(words(c['text']))for c in captions)},indent=2))
