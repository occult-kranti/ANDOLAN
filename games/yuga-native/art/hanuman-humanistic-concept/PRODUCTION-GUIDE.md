# YUGA Hanuman: realistic character production handoff

**Goal:** a respectful, believable Vanara hero with the silhouette and controls YUGA already has. Separate the studio sculpt from the runtime asset. Do not overwrite the existing Hanuman or migrate Rama's rig.

## 1. Art direction

- **Face:** shorten and soften the muzzle without losing the Vanara profile. Build eyelids and tearline around the eyeball, let the mouth seam follow a real jaw, and keep the ears readable from the side. Use skin breakup at three scales: large hue changes, a roughness map, and restrained micro-normal detail. Avoid waxy skin or a generic gorilla silhouette.
- **Groom:** swept copper mane, shorter directional cheek fur, broken hairline, a few long flyaways and distinct facial hair zones. Keep the tilak readable. Use separate density and length controls, and inspect the silhouette against both a dark and a bright background.
- **Dress and identity:** a white/red tilak, red textile, aged gold and darker engraved pieces, and ruby accents. Use subdued ornament at distance so the face still reads. Keep a long expressive tail and the established gada prop as separate authored assets.
- **Three reviews:** eye-level portrait (expression), true side and back (muzzle, silhouette and tail), and YUGA play camera (readability). Compare flat neutral and game lighting. No beauty pass can unlock runtime acceptance.

Reference studies: the [Met’s Chola Hanuman](https://www.metmuseum.org/art/collection/search/38945), [National Museums Scotland’s Hanuman guide](https://www.nms.ac.uk/discover-catalogue/the-god-hanuman-a-symbol-of-bravery-and-service), and [UMMA’s standing Hanuman](https://umma.umich.edu/objects/hanuman-standing-in-anjali-mudra-part-of-a-rama-shrine-1979-2-55/) are visual/curatorial references only. Do not redistribute museum photography or assume museum images, third-party meshes, texture packs, or capture extracts share the software’s license.

## 2. Open-source tool chain

| Stage | Tool and what to do |
| --- | --- |
| Authoring | Blender Sculpt and manual retopology. Work on a versioned copy, keep eyes, jaw, cuffs, garment, prop and tail editable. Use MPFB only if starting a new anthropomorphic body; [core assets are CC0](https://www.makehumancommunity.org/about/license.html), but community assets have their own licenses. Don't replace a functional YUGA bind mesh merely to use an add-on. |
| Groom | Blender Hair Curves on a UV-stable scalp; use short cheek groom and longer head guides separately. [Interpolate Curves](https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/hair/generation/interpolate_hair_curves.html) for the portrait. Author skinned cards or mesh tufts for runtime and verify roots at the mane, jaw and ears; do not expect Blender curves to round-trip as a GLB groom. |
| Materials | Use Blender/Cycles bakes or [Material Maker](https://materialmaker.org/) for roughness, weave and engraving. Bake selected high-to-low normals; use sRGB for base color, non-color for packed masks/normal data. Check cloth at distance and metal scratches under one soft and one hard light. Pack only textures with verified shipping rights. |
| Rig and animation | Preserve YUGA's existing deform skeleton, bind pose, action names and hand socket. Rigify can help a separate Blender control rig, but a Rigify rig is not a compatible replacement. Test eyelid and jaw poses, finger closure around the prop, tail bends and foot contact on the original actions. |
| Export/import | Bake GPU-friendly PBR and export only mesh/skin/runtime clips to GLB. Run the [Khronos validator](https://github.com/KhronosGroup/glTF-Validator), then inspect the [Godot 4.6 importer](https://docs.godotengine.org/en/4.6/tutorials/assets_pipeline/importing_3d_scenes/index.html). Use a Godot [BoneMap](https://docs.godotengine.org/en/4.6/tutorials/assets_pipeline/retargeting_3d_skeletons.html) only for an explicit retarget, with matching rests and independently verified custom tail bones. |
| Package | Save .blend, asset/license register, source pin, exports, render preset and explicit test status. Keep texture sources/lossless bakes separate from compressed delivery maps. Include recorded game-camera tests, not only screenshots. |

## 3. YUGA branch and compatibility

- [Pinned editable studio and art handoff](https://github.com/occult-kranti/ANDOLAN/blob/a35493d67cf5111d7da2ff9eea6c58ed3499aeca/games/yuga-native/art/hanuman-hero-finish/HANDOFF.md) and [facial rebuild QA](https://github.com/occult-kranti/ANDOLAN/blob/a35493d67cf5111d7da2ff9eea6c58ed3499aeca/games/yuga-native/art/hanuman-build-qa-2026/README.md): the documented Hanuman trial baseline has **167 joints, 11 gameplay clips and 143,432 triangles**. These are compatibility evidence, not an optimization target. Record exact mesh, skin, joint order, inverse-bind and clip evidence when replacing anything. The handoff maps glTF (x,y,z) to Blender (x,−z,y) in metres; validate export orientation and root placement rather than applying an extra conversion blindly.
- [Immutable prior studio archive](https://github.com/occult-kranti/ANDOLAN/tree/ecd4eb58f069c602bb81f8c56b74f39c0e1a0e34) and [native production branch snapshot](https://github.com/occult-kranti/ANDOLAN/tree/82b1a4d310f1ea1068f23d068102b61a033b110f) have different purposes. The Rama studio rig is not a Hanuman acceptance baseline. Don't claim a drop-in native Hanuman without a scene test on that branch.
- For the earlier Rust/Wasm trial, the existing held-out gate is a separate build using the candidate GLB. From the matching trial branch root:

```bash
python3 games/yuga-rust/tools/build_web.py --hanuman-model <candidate.glb> --output /tmp/yuga-hanuman-preview
node games/yuga-rust/tools/test_hanuman_release.mjs --zip /tmp/yuga-hanuman-preview/yuga-rust-confluence.zip --hanuman-model <candidate.glb>
```

Run these only after verifying that the candidate was built for the existing Hanuman rig. An art-only look-development asset should not replace the release GLB.

## 4. Donna/YUGA production protocol

1. **Art lead** pins source commit and source hash, writes the shot card and signs off front, side, back and game-size silhouette. Existing style/religious references are input evidence, not ownership rights.
2. **Technical artist** keeps editable sculpt and a separate runtime collection, exports a candidate in a fresh folder, records inputs and versions, and runs the checks. No automatic skill may run a received Blender script in the live editor.
3. **Animation QA** checks bind/retarget, two clip endpoints plus mid-motion, idle and fast movement, body/garment intersections, tail, foot contact, and hand/prop socket. Keep authored audio/animation cue IDs in a checked sidecar or engine event tracks; animation scrubbing is not proof that cues fire.
4. **Runtime QA** measures triangle counts, skinning/texture budget, frame time, aliasing and memory on the target hardware; capture both first-person view and third-person silhouette where applicable. Record baseline/candidate on the same scene and camera. Select LOD budgets after measurement, not with a generic AAA triangle number.
5. **Release owner** signs off the art, deformation, performance and license receipts separately. Save an explicit rollback to the previous GLB. No automated publication from a beauty render.

### Local metadata check

```bash
python -m unittest -v
python verify_glb.py <candidate.glb> --require-skin --max-triangles <team-approved-budget>
```

The script checks the GLB container, local packaging, triangle metadata and whether a node binds a weighted mesh to a populated skin. It cannot establish that weights, resting joints, morphs, shader look, clip behavior or performance are correct. Totals count unique mesh primitives, not duplicated scene instances. Use the full Khronos validator and target-engine tests after this quick gate.

## 5. Reproduce the pinned-rig look-dev

Use the [pinned YUGA studio Blender file](https://raw.githubusercontent.com/occult-kranti/ANDOLAN/a35493d67cf5111d7da2ff9eea6c58ed3499aeca/games/yuga-native/art/hanuman-hero-finish/blender/hanuman.blend). Its downloaded SHA-256 was `f0fc5798d7cfec0afc2ae084b8b8f5a76950ad94bcc1ec9f89fbc24f5952e7b0`. The script rejects any other source and refuses to overwrite a finished output. Run in a fresh, private workspace.

```bash
blender -b --factory-startup --disable-autoexec /path/to/hanuman.blend \
  --python-exit-code 1 --python yuga_baseline_lookdev.py -- \
  --out ./lookdev-v1 --samples 72 --size 720 --render both
```

The new scene hides the original stage for this render, adds an editable camera and light rig, and assigns copied portrait shaders to the character. It does not alter rig rest, topology or action data. No prerendered museum image or third-party texture was added. Automatic script execution is disabled; the named Python script is still explicitly executed, so inspect it before running.
 
**Verification of the handoff tooling.** Six standalone Python controls passed. A separate one-bone, 12-triangle Blender 4.3.2 witness was exported, passed the metadata gate, and instantiated in Godot 4.7.2 with one Skeleton3D and one mesh. The actual pinned Hanuman GLB was downloaded and passed the metadata gate: 143,432 triangles, one skinned node, eleven named animations and no external resource URIs. The pinned original Hanuman GLB also instantiated in a separate Godot 4.7.2 project: 167 bones, one mesh and all 11 clip names. At 0.33 seconds, idle, run and tail_sweep changed 10, 24 and 41 local bone transforms respectively. See the included receipt and GDScript smoke checks; this does not prove gameplay or playback on the project's pinned Godot version. It is not a GLB export of the new portrait-only shader scene.

### Compare with the pinned source

Run the included `verify_rig_preservation.py` in Blender background mode with the original file path, candidate file path and JSON output path after `--`. It compares hashes of geometry and vertex weights, polygon indices, rest-bone hierarchy/matrices, and action channel key coordinates. This is stronger than matching file counts, but it does not compare every modifier parameter or show deformed motion. For Godot, copy the official pinned original GLB to `godot-smoke/Hanuman.glb`, run `godot --headless --editor --path godot-smoke --import`, then `godot --headless --path godot-smoke -s res://check.gd` and again with `res://pose.gd`.

## 6. Review verdict

This delivery is a first look-development pass, not an ultra-realistic final hero. The current mesh has a deliberately stylized muzzle, painted facial lines, and thick geometry-based locks. Lighting and micro-normal detail improve the material read, but don't change those silhouette choices. For the next visual pass I would re-sculpt the lids, lips and muzzle in profile, then replace the chunky mane silhouette with graded strand guides and runtime cards. Do that on a duplicate without changing the tested body/rig, and publish a new game asset only after its deformation, skinning, and gameplay receipts pass.
