# Эффекты

Explosion01_5x5.tga, Explosion02_5x5.tga — Unity Labs Paris, «Free VFX image sequences and flipbooks», лицензия CC0 (https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks). 25 кадров 5×5, 1024×1024, BGRA. Используются для взрывов РПГ/ракетницы и вспышек выстрела. Трассеры и искры — процедурная текстура в коде.

## Weapons (weapons.dat, 0.33)
- Pistol_1, AssaultRifle_3, Shotgun_ShortStock — Quaternius, Ultimate Gun Pack (July 2019), CC0. https://opengameart.org/content/low-poly-guns-pack
- blaster-l (РПГ), blaster-g (плазма), blaster-m (ракетница) — Kenney, Blaster Kit 2.1, CC0. https://kenney.nl/assets/blaster-kit
- Baked by tools/bake_weapons.py (Blender): triangles grouped by colour, barrel along +X.

## Material textures (textures.dat, 0.34)
ambientCG, CC0 (https://ambientcg.com): Wood066 (стойка, столы), Bricks090 (стена за стойкой), Leather026 (диваны), MetalPlates006 (фермы), Concrete034, Fabric045. 1K JPG, уменьшены до 512, запекание — tools/bake_textures.py.
