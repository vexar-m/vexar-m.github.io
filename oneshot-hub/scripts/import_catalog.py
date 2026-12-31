import json, re, collections, os
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
root=Path(__file__).resolve().parent.parent
private_root=Path(os.environ.get('ONESHOT_PRIVATE_DIR', root.parent.parent/'website-private-backup-2026-12-31'))
archive=next(private_root.glob('ChatExport*/ChatExport*/messages.html')).parent
source=json.loads((private_root/'oneshot_mods.json').read_text(encoding='utf-8-sig'))
class Export(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True); self.posts={}; self.current=None; self.depth=0; self.textdepth=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs); classes=a.get('class','').split()
  if tag=='div' and 'message' in classes:
   m=re.fullmatch(r'message(\d+)',a.get('id',''))
   self.current=self.posts.setdefault(int(m[1]),{'images':[],'text':[],'date':None,'links':[]}) if m and 'default' in classes else None; self.depth=0; self.textdepth=0
  if self.current is None:return
  if tag=='div':
   self.depth+=1
   if 'text' in classes and not self.textdepth:self.textdepth=self.depth
   if 'date' in classes:self.current['date']=a.get('title')
  if tag=='a':
   href=a.get('href','')
   if 'photo_wrap' in classes:self.current['images'].append(href)
   elif self.textdepth and href.startswith(('https://','http://')):self.current['links'].append(href)
  if self.textdepth and tag in ('br','blockquote','p'):self.current['text'].append('\n')
 def handle_endtag(self,tag):
  if self.current is not None and tag=='div':
   if self.depth==self.textdepth:self.textdepth=0
   self.depth-=1
   if self.depth==0:self.current=None
 def handle_data(self,data):
  if self.current is not None and self.textdepth:self.current['text'].append(data)
p=Export();p.feed((archive/'messages.html').read_text(encoding='utf-8'))

import shutil, hashlib, datetime, argparse

def clean_text(value):
 return re.sub(r'https?://\S+', '', value).strip()
def date_for(post):
 try:return datetime.datetime.strptime(post['date'], '%d.%m.%Y %H:%M:%S UTC%z').isoformat()
 except (ValueError,TypeError,KeyError):return None
def public_link(link):
 u=urlparse(link['url']); h=(u.hostname or '').lower()
 return u.scheme in ('http','https') and bool(h) and not any(h==x or h.endswith('.'+x) for x in ('t.me','telegram.me','telegram.org','discord.com','discord.gg','x.com','twitter.com','vk.com','vk.ru','reddit.com','t.co'))
items=[]; matched=[]; missing=[]; duplicates=[]; hidden=0; copied={}; incomplete=[]; ids=set()
for raw in source['items']:
 m=dict(raw); id=m['id']; assert id not in ids, f'Duplicate ID {id}'; ids.add(id)
 post=p.posts.get(id); assert post, f'No publication {id}'
 assert date_for(post)==m['published_at'], f'Date mismatch {id}'
 m.pop('source_post',None)
 full=''.join(post['text']).strip(); full=re.split(r'\n[\s]*[=]{4,}|\n[\s]*[😀©]\s*\[?Предложка|\n\s*#',full,maxsplit=1)[0].strip()
 # Keep only prose before source link section; archive IDs establish identity.
 full=re.split(r'\n\s*🔗',full,maxsplit=1)[0].strip()
 m['publication_details']=clean_text(full)
 for field,label in [('author','Автор'),('version','Версия'),('platforms','Платформа'),('language','Язык'),('status','Статус')]:
  if not m.get(field):
   found=re.search(r'(?im)^\s*[•—-]?\s*'+label+r'\s*:\s*([^\n]+)',full)
   if found:m[field]=found.group(1).strip()
 m['compatibility']=None
 evidence=re.search(r'(?i)(?:модификация|мод|патч)\s+для\s+(?:игры\s+)?(?:OneShot\s*)?(2016|2014)(?:\s*года)?',m.get('description') or '')
 if evidence:m['compatibility']='OneShot '+evidence.group(1)
 # Explicit editions in the source title or description (reviewed publication IDs).
 editions={21:'OneShot Freeware (2014)',164:'OneShot: World Machine Edition',166:'OneShot Freeware (2014)',189:'OneShot Freeware (2014)',358:'OneShot 2016',411:'OneShot: World Machine Edition',453:'OneShot (Steam)',464:'OneShot: World Machine Edition'}
 if id in editions:m['compatibility']=editions[id]
 m['images']=[]
 for rel in post['images']:
  path=(archive/rel).resolve(); assert path.is_relative_to(archive.resolve())
  if not path.is_file():continue
  digest=hashlib.sha256(path.read_bytes()).hexdigest()
  if digest not in copied:
   name=f'{id}-{len(m["images"])+1}{path.suffix.lower()}'; shutil.copy2(path,root/'public/assets/covers'/name); copied[digest]='assets/covers/'+name
  m['images'].append(copied[digest])
 (matched if m['images'] else missing).append(id)
 seen=set(); links=[]
 for link in raw['links']:
  if not public_link(link):hidden+=1;continue
  key=link['url']
  if key in seen:
   duplicates.append({'id':id,'url':key})
   existing=next(x for x in links if x['url']==key)
   if link['label'] not in existing['label']:existing['label']+=' · '+link['label']
   continue
  seen.add(key);links.append(link)
 m['links']=links
 m['updates']=[]
 for update in raw.get('updates',[]):
  u={k:v for k,v in update.items() if not k.endswith('source_post')}; post_id=int(update['source_post'].rsplit('/',1)[1]); u['date']=date_for(p.posts.get(post_id,{}));m['updates'].append(u)
 if id==326:
  new=re.search(r'Что нового:\s*([\s\S]+)',full)
  if new:m['updates'].append({'version':m['version'],'date':m['published_at'],'note':new.group(1).strip()})
 m['updated_at']=max([m['published_at']]+[u['date'] for u in m['updates'] if u.get('date')])
 if not m.get('version') or not (m.get('author') or m.get('developer') or m.get('team')) or not m.get('compatibility'):incomplete.append(id)
 items.append(m)
# Preserve both publication IDs for confirmed repeat releases, link their history.
for left,right in [(303,310),(282,326)]:
 a,b=(next(x for x in items if x['id']==i) for i in (left,right)); a['related_ids']=[right]; b['related_ids']=[left]
 a['updates'].append({'version':b['version'],'date':b['published_at'],'note':'Повторная публикация: '+b['title'],'relatedPublication':True})
 a['updated_at']=max(a['updated_at'],b['published_at'])
report={'processed':len(items),'archive_messages':len(p.posts),'archive_image_files':sum(1 for x in archive.rglob('*') if x.suffix.lower() in ('.jpg','.png','.jpeg','.webp')),'matched_covers':len(matched),'unique_images':len(copied),'missing_images':missing,'duplicate_links':duplicates,'repeat_publications':[[303,310],[282,326]],'incomplete_records':len(incomplete),'excluded_social_links':hidden,'source_records_preserved':len(items)==source['metadata']['total'],'records_without_cover':len(missing),'missing_fields':{field:sum(not m.get(field) for m in items) for field in ('author','version','compatibility','description','platforms')}}
(root/'public/assets/catalog.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
(root/'import-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
