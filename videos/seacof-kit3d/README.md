# Seacof 3D packaging kit

Shared by `seacof-onetap`, `seacof-logo-out` and `seacof-size-up`.

- `kit.js`: cartons, bags, cups, mailers, tape, pallets, phone, studio light (three.js).
- `shoot.cjs`: renders a film's `scene.js` to stills or to a video plate.
- `audio.py`: score, sound effects and voice mix, timed to the 3D action.
- `build.py`: writes each film's `index.html` (titles and end card).

Rebuild a film from `videos/`:

    node seacof-kit3d/shoot.cjs seacof-onetap --plate seacof-onetap/assets/plate.mp4
    python3 seacof-kit3d/audio.py seacof-onetap
    python3 seacof-kit3d/build.py
    cd seacof-onetap && npm run check && npm run render

Quick look at any moment: `node seacof-kit3d/shoot.cjs seacof-onetap --stills 2,5,13 --scale 0.4 --out /tmp/look`
