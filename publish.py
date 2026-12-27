#!/usr/bin/env python3
"""Upload out/video.mp4 to Buffer and schedule it on TikTok. Needs BUFFER_API_KEY."""
import os, sys, json, base64, datetime as dt, urllib.request
from zoneinfo import ZoneInfo
SLOTS = [(9, 30), (12, 30), (19, 0)]          # Paris time
def next_slot(now, margin=20):
    paris = now.astimezone(ZoneInfo('Europe/Paris'))
    for day in (0, 1, 2):
        for h, m in SLOTS:
            t = (paris + dt.timedelta(days=day)).replace(hour=h, minute=m, second=0, microsecond=0)
            if t > paris + dt.timedelta(minutes=margin):
                return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
def cover_ms(script):
    """The cover is the last 0.2 s; take its time from the voice made in this build (durations vary)."""
    if os.path.exists('meta.json'):
        return int((json.load(open('meta.json'))[-1]['b'] - .1) * 1000)
    return script.get('cover_ms', 500)
def due_at(script):
    """script['publish_at'] = 'YYYY-MM-DD HH:MM' (Paris); next free slot if absent or already past."""
    now = dt.datetime.now(dt.timezone.utc)
    if script.get('publish_at'):
        t = dt.datetime.strptime(script['publish_at'], '%Y-%m-%d %H:%M').replace(tzinfo=ZoneInfo('Europe/Paris'))
        if t > now + dt.timedelta(minutes=5):
            return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    return next_slot(now)
def call(url, data, headers):
    req = urllib.request.Request(url, data=data, headers={'Authorization': 'Bearer ' + os.environ['BUFFER_API_KEY'],
                                 'User-Agent': 'tiktok-robot/1.0', **headers}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'Buffer {e.code}: {e.read()[:500]!r}')
def gql(query, variables=None):
    r = call('https://api.buffer.com', json.dumps({'query': query, 'variables': variables or {}}).encode(), {'Content-Type': 'application/json'})
    if r.get('errors'):
        sys.exit('Buffer: ' + json.dumps(r['errors'])[:500])
    return r['data']
def main(path='out/video.mp4', now_mode=False):
    script = json.load(open('script.json'))
    org = gql('query { account { organizations { id } } }')['account']['organizations'][0]['id']
    channels = gql('query($i: ChannelsInput!) { channels(input: $i) { id service name } }', {'i': {'organizationId': org}})['channels']
    tiktok = next((c for c in channels if c['service'] == 'tiktok'), None) or sys.exit('No TikTok channel connected in Buffer')
    b64 = lambda s: base64.b64encode(s.encode()).decode()
    body = open(path, 'rb').read()
    up = call('https://uploads.buffer.com/uploads', body, {
        'Tus-Resumable': '1.0.0', 'Content-Type': 'application/offset+octet-stream', 'Upload-Length': str(len(body)),
        'Upload-Metadata': f"filename {b64(script['slug'] + '.mp4')},organizationId {b64(org)}"})
    post = {'channelId': tiktok['id'], 'text': script['caption'], 'schedulingType': 'automatic',
            'assets': [{'video': {'id': up['id'], 'metadata': {'thumbnailOffset': cover_ms(script)}}}], 'metadata': {'tiktok': {'isAiGenerated': True}}}
    if now_mode:
        post['mode'] = 'shareNow'
    else:
        post.update(mode='customScheduled', dueAt=due_at(script))
    res = gql('mutation($i: CreatePostInput!) { createPost(input: $i) { ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }', {'i': post})['createPost']
    if 'message' in res:
        sys.exit('Buffer refused the post: ' + res['message'])
    print('Scheduled', res['post'])
if __name__ == '__main__':
    main(now_mode='--now' in sys.argv)
