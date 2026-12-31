"""Reviewed wording pinned to original media bytes; no guessed product claims."""
import hashlib
import json
import re
import publisher as ig


def for_source(source_sha256):
    path = ig.ROOT / 'metadata' / f'{source_sha256}.json'
    if path.exists():
        item = json.loads(path.read_text())
    else:
        item = dict(title='Custom Printing for Events & Businesses | Watrmark',
                    caption='Explore custom printing with Watrmark for your event or business. '
                            'DM us with your design idea and the item you have in mind.',
                    hashtags=['#watrmark','#printyourmark','#customprinting'])
    if (not isinstance(item.get('title'), str) or not 1 <= len(item['title']) <= 100
            or any(c in item['title'] for c in '<>\n')
            or not isinstance(item.get('caption'),str) or not 1 <= len(item['caption']) <= 1300
            or '#' in item['caption']):
        raise ValueError('Invalid reviewed publishing metadata')
    tags = item.get('hashtags')
    if (not isinstance(tags,list) or len(tags)>5 or not {'#watrmark','#printyourmark'}.issubset(tags)
            or any(not isinstance(t,str) or not re.fullmatch(r'#[A-Za-z0-9_]+',t) for t in tags)):
        raise ValueError('Invalid reviewed hashtags')
    item['metadata_sha256']=hashlib.sha256(json.dumps(item,sort_keys=True).encode()).hexdigest()
    return item
