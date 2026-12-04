"""Rework the reference-style ASS captions into a more kinetic typography pass."""
import re
src=open('speaker_reference_text.ass',encoding='utf-8').read()
head,events=src.split('[Events]',1)
lines=events.splitlines();out=[]
variants={
 'بيفــرق':['بيفرق','بيفـرق','بيفــرق','بيفــــرق'],
 'بتطمنك':['بتطمنك','بتطمـنك','بتطمــنك','بتطمــــنك'],
 'تستاهل':['تستاهل','تسـتاهل','تســتاهل','تســــتاهل'],
 'سيلا تون':['سيلا تون','سيـلا تون','سيــلا تون','سيــــلا تون'],
 'سمعية':['سمعية','سمـعية','سمــعية','سمــــعية'],
 'الأصوات':['الأصوات','الأصـوات','الأصــوات','الأصــــوات']}
def sec(t):
 h,m,s=t.split(':');return int(h)*3600+int(m)*60+float(s)
def stamp(t):
 n=round(t*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
for line in lines:
 if not line.startswith('Dialogue:'):out.append(line);continue
 fields=line.split(',',9);text=fields[9];match=next((k for k in variants if text.endswith(k)),None)
 if match and fields[3]=='Key':
  start,end=sec(fields[1]),sec(fields[2]);tag=text[:-len(match)]
  # Give the extended letter four successive forms before settling.
  for i,v in enumerate(variants[match]):
   a=start+i*.08;b=start+(i+1)*.08 if i<3 else end
   if a>=end:break
   new=fields.copy();new[1]=stamp(a);new[2]=stamp(min(end,b))
   new[9]=tag.replace('\\fad(100,90)','\\fad(35,40)')+v
   out.append(','.join(new))
 else:out.append(line)
# Motion graphic accent extends beneath key words, with endpoint diamond.
for a,b in [(0.38,2),(2.36,3.35),(3.66,5),(5.23,6.45),(6.71,8),(8.38,10)]:
 out.append(f'Dialogue: 0,{stamp(a)},{stamp(b)},Small,,0,0,0,,{{\\an7\\pos(1320,595)\\fad(100,100)\\c&HC4B500&\\bord0\\shad0\\fscx0\\t(0,400,\\fscx100)\\frz-2\\t(0,400,\\frz0)\\p1}}m 0 0 l 255 0 255 5 0 5{{\\p0}}')
 out.append(f'Dialogue: 0,{stamp(a+.32)},{stamp(b)},Small,,0,0,0,,{{\\an5\\pos(1595,597)\\fad(100,100)\\c&HC4B500&\\bord0\\shad0\\p1}}m 0 -9 l 9 0 0 9 -9 0{{\\p0}}')
open('speaker_kinetic_reference.ass','w',encoding='utf-8').write(head+'[Events]'+'\n'.join(out)+'\n')
