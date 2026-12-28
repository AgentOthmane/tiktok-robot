# Programme un carrousel validé dans Buffer. Usage : envoyer.py <post> <commit de la branche carrousel-images>
import json, sys, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from publish import gql

post, sha = sys.argv[1], sys.argv[2]
p = json.load(open(f"carrousel/posts/{post}.json", encoding="utf-8"))
due = datetime.strptime(p["publish_at"], "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("Europe/Paris")).astimezone(timezone.utc)
if due <= datetime.now(timezone.utc):
    sys.exit(f"Créneau déjà passé : {p['publish_at']}")
repo = "AgentOthmane/tiktok-robot"
urls = [f"https://raw.githubusercontent.com/{repo}/{sha}/{post}/slide-{i:02d}.jpg" for i in range(1, 11)]
for u in urls:
    urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=60)

org = gql('query { account { organizations { id } } }')['account']['organizations'][0]['id']
channels = gql('query($i: ChannelsInput!) { channels(input: $i) { id service } }', {'i': {'organizationId': org}})['channels']
tiktok = next(c['id'] for c in channels if c['service'] == 'tiktok')

# jamais deux fois : aucun autre post TikTok au même horaire
q = ('query($i: PostsInput!, $a: String) { posts(first: 50, after: $a, input: $i) { edges { node { id dueAt } } '
     'pageInfo { endCursor hasNextPage } } }')
after = None
while True:
    r = gql(q, {'i': {'organizationId': org, 'filter': {'status': ['scheduled', 'sent'], 'channelIds': [tiktok]}}, 'a': after})['posts']
    for e in r['edges']:
        d = e['node']['dueAt']
        if d and abs((datetime.fromisoformat(d.replace('Z', '+00:00')) - due).total_seconds()) < 60:
            sys.exit(f"Un post existe déjà à cet horaire ({p['publish_at']}) : rien n'est envoyé.")
    if not r['pageInfo']['hasNextPage']:
        break
    after = r['pageInfo']['endCursor']

m = ('mutation($i: CreatePostInput!) { createPost(input: $i) { ... on PostActionSuccess { post { id dueAt assets { mimeType } } } '
     '... on MutationError { message } } }')
r = gql(m, {'i': {
    'text': p['caption'], 'channelId': tiktok, 'schedulingType': 'automatic', 'mode': 'customScheduled',
    'dueAt': due.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
    'assets': [{'image': {'url': u}} for u in urls],
    'metadata': {'tiktok': {'title': p['caption'].split('\n')[0][:90]}},
}})['createPost']
if 'post' not in r:
    sys.exit("Refus de Buffer : " + r.get('message', str(r)))
print("Programmé", p['publish_at'], "Paris :", r['post']['id'], len(r['post']['assets']), "images")
