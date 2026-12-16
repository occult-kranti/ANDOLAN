from copy import deepcopy
import json
from pathlib import Path
import struct
import tempfile
import unittest

from verify_glb import inspect

BASE = {'asset':{'version':'2.0'}, 'accessors':[{'count':3}], 'nodes':[{'mesh':0}],
        'meshes':[{'primitives':[{'attributes':{'POSITION':0}}]}]}

class MetadataGate(unittest.TestCase):
    def check(self, meta, **options):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'fixture.glb'
            data=json.dumps(meta).encode('utf-8')
            data += b' ' * (-len(data)%4)
            p.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 20+len(data), len(data), 0x4E4F534A)+data)
            return inspect(p, **options)

    def test_triangle(self):
        self.assertEqual(self.check(BASE)['triangles_unique_meshes'], 1)
        self.assertFalse(self.check(BASE)['issues'])
    def test_static_fails_strict_skin(self):
        self.assertIn('no node binds weighted mesh to populated skin', self.check(BASE, require_skin=True)['issues'])
    def test_skin_binding(self):
        meta=deepcopy(BASE)
        meta['nodes'][0]['skin']=0
        meta['nodes'].append({'name':'hips'})
        meta['skins']=[{'joints':[1]}]
        meta['meshes'][0]['primitives'][0]['attributes'].update(JOINTS_0=0,WEIGHTS_0=0)
        self.assertEqual(self.check(meta, require_skin=True)['skinned_nodes'],1)
    def test_external(self):
        meta=deepcopy(BASE)
        meta['images']=[{'uri':'separate.png'}]
        self.assertTrue(self.check(meta)['issues'])
    def test_budget(self):
        meta=deepcopy(BASE)
        meta['accessors'][0]['count']=9
        self.assertTrue(self.check(meta,max_triangles=2)['issues'])
    def test_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.glb'
            p.write_bytes(b'glTF')
            with self.assertRaises(ValueError):
                inspect(p)
if __name__ == '__main__':
    unittest.main()
