#!/usr/bin/env python3
"""Read the sent TikTok posts and their metrics from Buffer into stats.json. Needs BUFFER_API_KEY.
The repository is public, so only figures that are visible on TikTok anyway are written."""
import json, os
from publish import gql
PUBLIC = ('view', 'like', 'reaction', 'comment', 'share', 'save', 'engagement')
def main():
    org = gql('query { account { organizations { id } } }')['account']['organizations'][0]['id']
    channels = gql('query($i: ChannelsInput!) { channels(input: $i) { id service } }', {'i': {'organizationId': org}})['channels']
    tiktok = next(c['id'] for c in channels if c['service'] == 'tiktok')
    q = ('query($i: PostsInput!, $a: String) { posts(first: 50, after: $a, input: $i) { edges { node '
         '{ id text dueAt metrics { type value unit } metricsUpdatedAt } } pageInfo { endCursor hasNextPage } } }')
    old = json.load(open('stats.json')) if os.path.exists('stats.json') else {}
    after, kinds = None, set()
    while True:
        r = gql(q, {'i': {'organizationId': org, 'filter': {'status': ['sent'], 'channelIds': [tiktok]}}, 'a': after})['posts']
        for e in r['edges']:
            n = e['node']
            m = {x['type']: x['value'] for x in n.get('metrics') or []}
            kinds |= set(m)
            old[n['id']] = {'date': n['dueAt'], 'titre': (n['text'] or '').split('\n')[0], 'maj': n['metricsUpdatedAt'],
                            'metrics': {k: v for k, v in m.items() if any(p in k.lower() for p in PUBLIC) and 'time' not in k.lower()}}
        if not r['pageInfo']['hasNextPage']:
            break
        after = r['pageInfo']['endCursor']
    json.dump(old, open('stats.json', 'w'), ensure_ascii=False, indent=1)
    print(len(old), 'videos; metric types offered:', ', '.join(sorted(kinds)) or 'none')
if __name__ == '__main__':
    main()
