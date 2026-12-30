"""Refresh the radar data snapshot from its existing source repository."""
import json
from pathlib import Path
from urllib.request import Request, urlopen

BASE_URL = 'https://raw.githubusercontent.com/hope0719/ai-pick/main/'
RADAR_DIR = Path(__file__).resolve().parents[1] / 'ai-pick'
TARGET = RADAR_DIR / 'data.json'
# 前端脚本与样式也需随源仓库同步，否则数据更新后仍会用旧版渲染逻辑（如链接清洗/高度上限）
ASSETS = ('app.js', 'style.css')


def fetch(name, limit=10_000_000):
    request = Request(BASE_URL + name, headers={'User-Agent': 'Token-FBI-data-sync'})
    with urlopen(request, timeout=30) as response:
        raw = response.read(limit + 1)
    if not raw or len(raw) > limit:
        raise ValueError(f'Invalid or oversized radar asset: {name}')
    return raw


def main():
    raw = fetch('data.json')
    data = json.loads(raw)
    activities = data.get('activities')
    if not isinstance(activities, list) or not activities:
        raise ValueError('Missing or empty radar activities; keeping existing snapshot')
    if any(not isinstance(item, dict) or not item.get('id') or not item.get('title') for item in activities):
        raise ValueError('Invalid activity records; keeping existing snapshot')
    previous = json.loads(TARGET.read_text())
    if len(activities) < len(previous['activities']) * 0.5:
        raise ValueError('Radar count fell by over 50%; manual review required')
    if data != previous:
        temp = TARGET.with_suffix('.tmp')
        temp.write_bytes(raw)
        temp.replace(TARGET)
        print(f"Updated radar snapshot: {len(activities)} activities")
    else:
        print('Radar data unchanged')
    for name in ASSETS:
        asset = fetch(name, 2_000_000)
        dest = RADAR_DIR / name
        if dest.read_bytes() != asset:
            temp = dest.with_suffix('.tmp')
            temp.write_bytes(asset)
            temp.replace(dest)
            print(f'Updated radar asset: {name}')


if __name__ == '__main__':
    main()
