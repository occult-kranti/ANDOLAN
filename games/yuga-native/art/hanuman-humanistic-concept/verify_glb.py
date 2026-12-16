#!/usr/bin/env python3
"""Read a local GLB's schema metadata. This is not an importer or full glTF validator."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

JSON_CHUNK = 0x4E4F534A
BIN_CHUNK = 0x004E4942

def inspect(path, max_triangles=None, require_skin=False):
    with path.open('rb') as stream:
        size = path.stat().st_size
        header = stream.read(12)
        if len(header) != 12:
            raise ValueError('truncated header')
        magic, version, expected = struct.unpack('<4sII', header)
        if magic != b'glTF' or version != 2 or size != expected:
            raise ValueError('not a complete GLB v2 file')
        raw = stream.read(8)
        if len(raw) != 8:
            raise ValueError('missing JSON chunk')
        length, kind = struct.unpack('<II', raw)
        if kind != JSON_CHUNK or length % 4 or length > min(16<<20, size-20):
            raise ValueError('invalid or oversized JSON chunk')
        meta = json.loads(stream.read(length))
        bins = 0
        while stream.tell() < size:
            raw = stream.read(8)
            if len(raw) != 8:
                raise ValueError('truncated chunk header')
            length, kind = struct.unpack('<II', raw)
            if length % 4 or length > size-stream.tell() or kind == JSON_CHUNK:
                raise ValueError('invalid GLB chunk')
            if kind == BIN_CHUNK:
                bins += 1
            stream.seek(length, 1)
        if bins > 1:
            raise ValueError('multiple binary chunks')
        stream.seek(0)
        sha = hashlib.file_digest(stream, 'sha256').hexdigest()

    problems = []
    meshes = meta.get('meshes', [])
    nodes = meta.get('nodes', [])
    skins = meta.get('skins', [])
    accessors = meta.get('accessors', [])
    triangles = 0
    skinned = set()
    unsupported = []
    if not meshes:
        problems.append('no mesh data')
    for i, mesh in enumerate(meshes):
        for j, primitive in enumerate(mesh.get('primitives', [])):
            attrs = primitive.get('attributes', {})
            mode = primitive.get('mode', 4)
            ai = primitive.get('indices', attrs.get('POSITION'))
            if type(ai) is not int or not 0 <= ai < len(accessors):
                problems.append(f'mesh {i} primitive {j}: invalid index/position accessor')
                continue
            count = accessors[ai].get('count')
            if type(count) is not int or count < 1:
                problems.append(f'mesh {i} primitive {j}: invalid accessor count')
                continue
            if mode == 4:
                if count % 3:
                    problems.append(f'mesh {i} primitive {j}: TRIANGLES count not divisible by 3')
                triangles += count // 3
            elif mode in (5, 6):
                triangles += max(0, count-2)
            else:
                unsupported.append([i, j, mode])
            if attrs.keys() >= {'JOINTS_0', 'WEIGHTS_0'}:
                skinned.add(i)
    bound = [n for n in nodes if n.get('mesh') in skinned and type(n.get('skin')) is int
             and 0 <= n['skin'] < len(skins) and skins[n['skin']].get('joints')]
    externals = [entry['uri'] for key in ('images','buffers') for entry in meta.get(key, [])
                 if isinstance(entry.get('uri'),str) and not entry['uri'].startswith('data:')]
    if externals:
        problems.append('external resources: package is not self-contained')
    if require_skin and not bound:
        problems.append('no node binds weighted mesh to populated skin')
    if max_triangles is not None and triangles > max_triangles:
        problems.append(f'unique-mesh triangle budget exceeded: {triangles} > {max_triangles}')
    if unsupported:
        problems.append('non-triangle primitives present')
    return dict(asset=path.name, bytes=size, sha256=sha, meshes=len(meshes),
                triangles_unique_meshes=triangles, skinned_nodes=len(bound), skins=len(skins),
                animations=[a.get('name') for a in meta.get('animations', [])],
                external_resource_count=len(externals), issues=problems,
                note='Metadata only: not instanced scene throughput, deformation, texture quality, or engine acceptance.')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--max-triangles', type=int)
    parser.add_argument('--require-skin', action='store_true')
    args = parser.parse_args()
    if args.max_triangles is not None and args.max_triangles <= 0:
        parser.error('--max-triangles must be positive')
    try:
        report = inspect(args.file, args.max_triangles, args.require_skin)
    except (OSError, TypeError, ValueError, AttributeError, KeyError) as exc:
        print(json.dumps({'asset':args.file.name,'issues':[str(exc)]}, indent=2))
        return 2
    print(json.dumps(report, indent=2))
    return int(bool(report['issues']))

if __name__ == '__main__':
    raise SystemExit(main())
