"""Confirm existing publication IDs, never create new videos during verification."""
import os,sys,json,time
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from requests_toolbelt.multipart.encoder import MultipartEncoder
from cartoon_world_fb_publish import credentials,GraphError
CHANNEL='UC-dHOGv4yiYqZBf4F_awq8A'
def save(p,obj):
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def main(root):
    root=Path(root);v=json.loads((root/'verification.json').read_text())
    y=json.loads((root/'youtube_publication.json').read_text())
    f=json.loads((root/'facebook_publication.json').read_text())
    assert y['story_id']==f['story_id']==v['id'] and y['channel_id']==CHANNEL
    data=json.loads(os.environ['REAL_CARTOON_YOUTUBE_OAUTH_JSON']);assert data.pop('expected_channel_id')==CHANNEL
    c=Credentials.from_authorized_user_info(data,['https://www.googleapis.com/auth/youtube.readonly','https://www.googleapis.com/auth/youtube.upload']);c.refresh(Request())
    api=build('youtube','v3',credentials=c,cache_discovery=False)
    mine=api.channels().list(part='id',mine=True).execute()['items']
    assert len(mine)==1 and mine[0]['id']==CHANNEL
    g,page=credentials()
    result={'story_id':v['id']}
    for attempt in range(20):
        item=api.videos().list(part='status,snippet,processingDetails',id=y['video_id']).execute()['items']
        assert len(item)==1 and item[0]['snippet']['channelId']==CHANNEL
        item=item[0];assert 'RealCartoonStory:'+v['id'] in item['snippet']['description'].splitlines()
        ys=item['status'];yp=item.get('processingDetails',{}).get('processingStatus')
        result['youtube']={'video_id':y['video_id'],'url':y['url'],'privacy':ys.get('privacyStatus'),'upload_status':ys.get('uploadStatus'),'processing_status':yp,'kids':ys.get('selfDeclaredMadeForKids')}
        assert ys.get('selfDeclaredMadeForKids') is True
        fb=g.get(f['video_id'],fields='id,status,permalink_url,published')
        assert str(fb['id'])==f['video_id']
        st=fb.get('status',{});pub=st.get('publishing_phase',{}).get('status')
        ready=st.get('video_status')=='ready' and (fb.get('published') is True or pub=='complete')
        result['facebook']={'video_id':f['video_id'],'url':fb.get('permalink_url'),'state':'published' if ready else 'pending','status':st}
        yt_ready=ys.get('privacyStatus')=='public' and (yp=='succeeded' or ys.get('uploadStatus')=='processed')
        result['confirmed_public']=yt_ready and ready
        save(root/'social_verification.json',result)
        if ys.get('uploadStatus') in ('failed','rejected','deleted') or yp in ('failed','terminated') or st.get('video_status') in ('failed','error') or pub in ('failed','error'):
            raise RuntimeError('Processing failed for an existing video; inspect receipt, never reupload blindly')
        if result['confirmed_public']:break
        if attempt<19:time.sleep(15)
    if ready:
        try:
            with (root/'thumbnail.jpg').open('rb') as fp:
                enc=MultipartEncoder(fields={'source':('thumbnail.jpg',fp,'image/jpeg'),'is_preferred':'true'})
                result['facebook']['thumbnail_response']=g.request('POST',f['video_id']+'/thumbnails',data=enc,headers={'Content-Type':enc.content_type})
        except GraphError as e:result['facebook']['thumbnail_error']=str(e)
    save(root/'social_verification.json',result)
    print(json.dumps(result,ensure_ascii=False),flush=True)
    if not result['confirmed_public']:print('::warning::Processing pending; retain both existing video IDs for later status checks.')
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as fp:
            fp.write('\nBoth platforms processing and publication confirmed: '+str(result['confirmed_public'])+'\n')
if __name__=='__main__':main(sys.argv[1])
