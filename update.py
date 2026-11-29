"""Refresh counts for the fixed 100-channel roster using YouTube Data API v3.
Set YOUTUBE_API_KEY in environment; never commit it to the repository.
"""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

path = Path(__file__).with_name('data.json')
data = json.loads(path.read_text(encoding='utf-8'))
key = os.environ.get('YOUTUBE_API_KEY')
if not key:
    raise SystemExit('YOUTUBE_API_KEY is not set. No changes made.')
channels = data['channels']
ids = [c['id'] for c in channels]
if len(ids) != 100 or len(set(ids)) != 100:
    raise SystemExit('Expected 100 unique channel IDs; no changes made.')
results = {}
for offset in range(0, len(ids), 50):
    params = urlencode({'part': 'snippet,statistics', 'id': ','.join(ids[offset:offset+50]), 'maxResults': 50, 'key': key})
    with urlopen('https://www.googleapis.com/youtube/v3/channels?' + params, timeout=30) as response:
        payload = json.load(response)
    results.update({item['id']: item for item in payload.get('items', [])})
if len(results) < 95:
    raise SystemExit(f'Only {len(results)} channels returned; refusing incomplete update.')
for c in channels:
    item = results.get(c['id'])
    if not item:
        continue
    stats = item.get('statistics', {})
    if stats.get('hiddenSubscriberCount') or 'subscriberCount' not in stats:
        continue  # Retain previous count if hidden.
    c['name'] = item['snippet'].get('title', c['name'])
    thumbnails = item['snippet'].get('thumbnails', {})
    c['avatar'] = (thumbnails.get('medium') or thumbnails.get('default') or {}).get('url', c['avatar'])
    c['subscribers'] = int(stats['subscriberCount'])
data['updated'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f"Updated {len(results)} channels at {data['updated']}")
