"""Refresh public portfolio data, using only unauthenticated endpoints."""
import re, json, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter

def read(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return response.read()

def github(path):
    return json.loads(read('https://api.github.com/'+path))

posts = ET.fromstring(read('https://codespeed.tistory.com/rss')).findall('./channel/item')
data = {'posts': [[item.findtext('title'),item.findtext('link')] for item in posts
                  if item.findtext('link','').startswith('https://codespeed.tistory.com/')][:4]}
repos = github('users/rigizer/repos?per_page=100&sort=pushed')
own = [repo for repo in repos if not repo['fork']]
data['languages'] = Counter(r['language'] for r in own if r['language']).most_common(5)
data['repos'] = {r['name']:[r['stargazers_count'],r['forks_count']] for r in own
                 if r['name'] in ('galaxybook3go-ubuntu','notepad','nds-subway','codespeed','kiosk-bp','LMS-X','cobalt_coffee')}
for path in ('potatohyun/CAR-BORN',):
    repo = github('repos/'+path)
    data['repos'][repo['name']] = [repo['stargazers_count'],repo['forks_count']]
data['release'] = github('repos/rigizer/galaxybook3go-ubuntu/releases/latest')['tag_name']
data['commits'] = [[c['sha'][:7],c['commit']['message'].splitlines()[0]] for c in github('repos/rigizer/galaxybook3go-ubuntu/commits?per_page=3')]
def calendar(html):
    return dict(sorted(re.findall(r'data-date="([0-9-]+)"[^>]*data-level="([0-4])"', html)))
try:
    data['calendar'] = calendar(read('https://github.com/users/rigizer/contributions').decode())
    if not data['calendar']:
        raise ValueError('Calendar unavailable')
except (OSError, ValueError):
    data['calendar'] = json.loads(Path('activity.json').read_text()).get('calendar', {})
assert data['posts'] and data['repos']
Path('activity.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
