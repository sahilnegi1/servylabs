# Design assets

[View the 26-character index](CTM-Character-Index.png) · [Read the character guide](characters/Character-Guide.md) · [Layer map](characters/Layer-Map.json)

Open `characters/index.html` locally to browse the cutouts and poses. The artwork keeps the source collection's original dimensions and filenames. In the layer map, a null layer has a corresponding render entry for an assembled figure or pose.

| Folder | Contents |
| --- | --- |
| [01-Characters](characters/01-Characters) | 22 assembled PNGs including the receptionist with the desk |
| [02-Poses](characters/02-Poses) | 39 extra poses, expressions and walking frames |
| [03-Layers](characters/03-Layers) | 105 separate parts and animation sheets |
| [04-Reconstructions](characters/04-Reconstructions) | 4 approximate full-length variants, numbered 23–26 |
| [scene](scene) | 25 office assets, room illustrations, props and source images |

Keep every transparent layer aligned to its original top-left corner. Cropping small overlays independently can move a mouth or blink out of position. In the homepage reception, the reader, visitor, clerk head and desk are positioned separately. See the `reception` template in [build.py](../build.py), then the `.room`, `.crew`, `.clerk`, `.reader` and `.visitor` rules in [office.css](../dist/office.css).

[original-paths.json](original-paths.json) maps 52 files from the original website bundle to their archived locations. Identical source PNGs are reused across the archive and the character guide. The public build uses optimized images from [dist/art](../dist/art).

The character collection comes from the Creative Thinks Media paper office reference supplied for this project. Keep attribution and provenance with the collection. Confirm rights for public use or replace the relevant artwork before commercial publication. The four reconstructed variants are identified separately in the guide.
