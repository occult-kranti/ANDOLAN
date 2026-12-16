# YUGA — Hanuman character art handoff

![Humanistic Vanara concept, neutral full-body pose](hanuman-humanistic-concept.png)

- **Humanistic concept:** generated full-body PNG, designed as an art reference and a single-view image-to-3D input. It is not a 3D model or a rendered Unity frame.
- **Rigged look-development:** two Blender/Cycles previews and a split offline ZIP containing the editable Blender file, source, and production guide. The look-development uses the previous YUGA rig, not a reconstruction of this new concept PNG.
- **Original sculpt study:** a separate editable, stylized, unrigged Blender study.
- **Paused:** no animation reference sheets were generated, no Unity project was changed, and no existing hero was replaced.

## Downloads

- [Concept PNG](hanuman-humanistic-concept.png)
- [Existing-rig portrait](YUGA-Hanuman-Rig-Portrait.png) · [full-body render](YUGA-Hanuman-Rig-Full.png)
- [Rigged ZIP part 1](downloads/YUGA-Hanuman-Rigged-Lookdev-and-Guide.zip.part01) · [part 2](downloads/YUGA-Hanuman-Rigged-Lookdev-and-Guide.zip.part02)
- [Original sculpt ZIP](downloads/YUGA-Hanuman-Original-Study.zip)
- [Production guide and pinned source credits](PRODUCTION-GUIDE.md)

Run the following from the `downloads` directory after downloading both raw part files. Join the bytes in order before opening the ZIP:

```sh
cat YUGA-Hanuman-Rigged-Lookdev-and-Guide.zip.part01 YUGA-Hanuman-Rigged-Lookdev-and-Guide.zip.part02 > YUGA-Hanuman-Rigged-Lookdev-and-Guide.zip
sha256sum -c SHA256SUMS.txt
```

On Windows Command Prompt, use `copy /b part1+part2 output.zip`, replacing the placeholders with the listed filenames.

## Image-to-3D handoff

If approved later, use the neutral concept plus matching clean side and back images as separate inputs. [Meshy Multi-View](https://www.meshy.ai/tutorials/multi-view-image-to-3d) is a quick hosted option; [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) is a local candidate with stage-dependent VRAM and its own model license. Use GLB into Blender, clean topology and textures, bind a skeleton (with separate tail and cloth controls), then export an FBX to Unity and validate the body Avatar and custom animation channels separately. No concept image was uploaded to an external mesh generator.

The guide and JSON receipts distinguish rig preservation, original-GLB smoke tests, and untested game integration. 
