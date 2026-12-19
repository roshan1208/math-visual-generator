"""Recount the stack only (pack.py's fcc_count, fixed index range) and update build/pack.json + pack.npz."""
import json, time
from pathlib import Path
import numpy as np
import pack
B = Path(__file__).parent / 'build'
res = json.loads((B / 'pack.json').read_text())
z = np.load(B / 'pack.npz')
t = time.time()
c, o, sites = pack.fcc_count(res['RS_earth_radii'])
vol = res['volume_ratio']
print('old', res['stack_count'], 'new', c, f'{c / vol:.4%}', 'offset', o, f'{time.time() - t:.0f} s')
res.update(stack_count=c, stack_fraction=c / vol, stack_offset=o.tolist())
(B / 'pack.json').write_text(json.dumps(res, indent=1))
np.savez_compressed(B / 'pack.npz', pour=z['pour'], stack=sites.astype(np.float32))
