# Images

Pixel-art images and animations for LED matrix and other displays.

## Conventions

- One folder per size, named `WIDTHxHEIGHT`, e.g. `16x16/`.
- Same file names in every size folder, so configs can select the size with a substitution.
- File names are unique across all images, e.g. `palm-tree` rather than a second `tree`.
- `<name>.gif`: animation with a black background, no transparency and 500 ms per frame.
- `<name>.png`: static icon (first frame) with a transparent background.
- Pure black (`#000000`) is reserved for the background.
  Use near-black (e.g. `#030303`) for dark details that must stay solid.
- Avoid black for subject colours: it is invisible on LEDs. Use dark navy or similar instead.

## Images

| Name    | Icon                                                        | Animation                                                        | Frames |
| ------- | ----------------------------------------------------------- | ---------------------------------------------------------------- | -----: |
| elf     | <img src="16x16/elf.png" alt="elf icon" width="40">         | <img src="16x16/elf.gif" alt="elf animation" width="40">         |      4 |
| penguin | <img src="16x16/penguin.png" alt="penguin icon" width="40"> | <img src="16x16/penguin.gif" alt="penguin animation" width="40"> |      4 |
| santa   | <img src="16x16/santa.png" alt="santa icon" width="40">     | <img src="16x16/santa.gif" alt="santa animation" width="40">     |      6 |
| snowman | <img src="16x16/snowman.png" alt="snowman icon" width="40"> | <img src="16x16/snowman.gif" alt="snowman animation" width="40"> |      4 |
| tree    | <img src="16x16/tree.png" alt="tree icon" width="40">       | <img src="16x16/tree.gif" alt="tree animation" width="40">       |      6 |

Sizes: 8x8, 16x16, 20x20, 32x32.
The 8x8 versions are simplified.

## Usage

### ESPHome

ESPHome ignores GIF frame times: advance frames with an `interval`.
Paths are relative to the config, or to the package file that declares them.

```yaml
image:
 - platform: file
   id: icon_tree
   file: ../../images/16x16/tree.png
   type: RGB
   transparency: alpha_channel
 - platform: animation
   id: anim_tree
   file: ../../images/16x16/tree.gif
   type: RGB

interval:
 - interval: 500ms
   then:
    - animation.next_frame: anim_tree
```

### WLED

Upload the GIF via the "Files" page (`.../edit`)
and use the Image effect on a segment named after the file.

## Regenerate

All images are drawn in code by `generate.py`:

```sh
uv run images/generate.py
```
