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
old_counts = {c['id']: int(c['subscribers']) for c in channels}
old_updated = data.get('updated')
trends = data.get('trends', {})
new_updated = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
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
    new_count = int(stats['subscriberCount'])
    prior = old_counts.get(c['id'])
    if prior is not None and new_count != prior and old_updated:
        trends[c['id']] = {'before': prior, 'after': new_count, 'from': old_updated, 'to': new_updated}
    c['subscribers'] = new_count
data['updated'] = new_updated
# Keep trend records only briefly; never interpolate from an old change.
now = dt.datetime.now(dt.timezone.utc)
data['trends'] = {cid: trend for cid, trend in trends.items()
                  if cid in old_counts and int(trend.get('after', -1)) == next((int(c['subscribers']) for c in channels if c['id'] == cid), -2)
                  and 0 <= (now - dt.datetime.fromisoformat(trend['to'].replace('Z', '+00:00'))).total_seconds() <= 1800}
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f"Updated {len(results)} channels at {data['updated']}")
