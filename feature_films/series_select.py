"""Select exactly one fresh episode using actual authorized YouTube history."""
import json,os,pathlib,datetime,hashlib,unicodedata,re
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
CHANNEL='UC-dHOGv4yiYqZBf4F_awq8A'
def key(s):
    return ''.join(c for c in unicodedata.normalize('NFC',s.split('|')[0]).casefold() if unicodedata.category(c)[0] in ('L','M','N'))
def script_key(s):
    rows=[(r['n'],unicodedata.normalize('NFC',r['si']).strip()) for sc in s['scenes'] for r in sc['rows']]
    return hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def same_plot(story, titles, used, folk):
    if story.get('folk_key') != 'andare-locked-door-well':
        return False
    # Older uploads can have a different title and no series markers.
    clues = ('ළිඳ','ලිඳ','ළිද','ලිද','දොර','ජබොස්','මං නැතෝ','මන් නැතෝ',
             'බිරිඳ','බිරිද','භාර්යාව','ගෙදර එන්න පරක්කු','well','lockeddoor','wife','linda','lindata')
    return any(key(clue) in title for title in titles | {key(v) for v in used | folk}
               for clue in clues)

def discover_public_domain():
    """Discover Aesop source titles for future adaptation; never auto-approve raw text."""
    import urllib.request
    url='https://www.gutenberg.org/cache/epub/11339/pg11339.txt'
    try:
        with urllib.request.urlopen(url,timeout=20) as response:
            raw=response.read(2000000).decode('utf-8-sig')
        body=raw.split('*** START OF')[1].split('*** END OF')[0]
        titles=list(dict.fromkeys(line.strip() for line in body.splitlines()
            if 8 <= len(line.strip()) <= 100 and line.strip().isupper()
            and line.strip().startswith('THE ') and not line.startswith(' ')))
        out=pathlib.Path('story_discovery');out.mkdir(exist_ok=True)
        (out/'jungle_sources.json').write_text(json.dumps(
            [{'title':t,'source':url,'series_approved':False} for t in titles],
            ensure_ascii=False,indent=2),encoding='utf-8')
        print('Public-domain source candidates:',len(titles),flush=True)
        for title in titles[:30]:print('Story candidate:',title)
    except Exception as exc:
        print('Story discovery unavailable:',type(exc).__name__,flush=True)

def main():
    kind=os.environ['FEATURE_KIND'];assert kind in ('andare','jungle')
    bank=json.loads(pathlib.Path('studio/feature_films/series_queue.json').read_text(encoding='utf-8'))[kind]
    assert len({s['id'] for s in bank})==len(bank)
    data=json.loads(os.environ['REAL_CARTOON_YOUTUBE_OAUTH_JSON'])
    assert data.pop('expected_channel_id')==CHANNEL
    cred=Credentials.from_authorized_user_info(data,['https://www.googleapis.com/auth/youtube.readonly','https://www.googleapis.com/auth/youtube.upload']);cred.refresh(Request())
    api=build('youtube','v3',credentials=cred,cache_discovery=False)
    items=api.channels().list(part='id,contentDetails',mine=True).execute()['items']
    assert len(items)==1 and items[0]['id']==CHANNEL
    playlist=items[0]['contentDetails']['relatedPlaylists']['uploads'];used=set();titles=set();scripts=set();folk=set()
    today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()
    count=0;per_kind=0;token=None;seen=set()
    while True:
        page=api.playlistItems().list(part='contentDetails',playlistId=playlist,maxResults=50,pageToken=token).execute()
        ids=[r['contentDetails']['videoId'] for r in page.get('items',[])]
        if ids:
            videos=api.videos().list(part='status,snippet',id=','.join(ids)).execute()['items']
            if {v['id'] for v in videos} != set(ids):
                raise RuntimeError('Incomplete YouTube history; refusing to select a story')
            for item in videos:
                sn=item['snippet'];lines=sn.get('description','').splitlines()
                titles.add(key(sn['title']))
                titles.add(key(sn['title'].replace('|',' ')))
                titles.update(key(part) for part in sn['title'].split('|') if len(key(part)) >= 6)
                for marker,dest in [('RealCartoonStory:',used),('RealCartoonScriptSHA256:',scripts),('RealCartoonFolk:',folk)]:
                    dest.update(x[len(marker):] for x in lines if x.startswith(marker))
                if item['status']['privacyStatus']=='public' and datetime.datetime.fromisoformat(sn['publishedAt'].replace('Z','+00:00')).astimezone(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()==today:
                    count+=1
                    if 'RealCartoonGenre:'+('andare' if kind=='andare' else 'animal') in lines:per_kind+=1
        token=page.get('nextPageToken')
        if not token:break
        assert token not in seen,'Incomplete history: no new publication'
        seen.add(token)
    test=os.environ.get('SERIES_TEST')=='1'
    if not test and (count>=2 or per_kind>=1):
        print('Daily quota already reached or this series already posted today');return
    eligible=[]
    for s in bank:
        assert re.fullmatch('[a-z0-9-]+',s['id'])
        if s.get('series_approved') is not True:continue
        if s['id'] in ('andare-folk-sugar','andare-sugar') or s.get('folk_key')=='andare-ate-kings-sugar':continue
        if kind=='andare' and any(word in key(s['title']) for word in ('සීනි','සිනී')):continue
        if kind=='andare':
            if s.get('story_type')!='traditional_folktale' or not s.get('sources') or not s.get('folk_key'):continue
            if s['folk_key'] in ('andare-lifting-stone','andare-king-turtle-riddle'):continue
            if s['folk_key'] in folk or same_plot(s,titles,used,folk):continue
        if s['id'] in used or script_key(s) in scripts:continue
        if any(key(t) in titles for t in [s['title'],*s.get('title_aliases',[])]):continue
        eligible.append(s)
    if not eligible:
        if kind=='jungle':discover_public_domain()
        print('No unused approved render-ready story; source discovery is not script approval');return
    s=eligible[0]
    out=pathlib.Path('selected');out.mkdir(exist_ok=True)
    (out/'series_selected.json').write_text(json.dumps({kind:s},ensure_ascii=False,indent=2),encoding='utf-8')
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('id='+s['id']+'\n')
    print('Selected',s['id'],'today published',count,flush=True)
if __name__=='__main__':main()
