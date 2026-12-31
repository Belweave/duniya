# bring

Where an `.fbx` of a game's folder becomes a GLB. One layer over [`props.Files`](../props/README.md): whoever asks for `props/cart.fbx` is given the GLB that
[`fbx`](../fbx/README.md) makes of it, with the pictures that lie beside it. Every other file is handed on as it is.

```blood
provide { props.Files.Folder(".") } { provide { bring.Fbx } { let _ = shelf.put(mut world.physics, "props/cart.fbx", props.Put { at })? } }
```

- **Who has it**: what one builds a game with (`duniya`, `walk`, `look-at`). A finished game has not: `pkg/ship`, `pkg/page` and `pkg/phone` pack what `bring.convert` makes, under the name
  the level has for it. So no app grows by a reader, and a tape of the workshop plays in the app, for both were given the same bytes.
- **Pictures**: an FBX names them by the path of the machine it was made on. The last parts of that are looked for beside the FBX, then its last part in `NAME.fbm`, `textures`, `tex`,
  `maps` and `images` there, and in `textures` beside the FBX's folder. Never higher.
- **A changed file**: the stamp of an FBX covers its pictures, so an open window takes a picture that was painted anew as it takes a model.

`bring.convert FILE.fbx OUT.glb` ([program/](program/src/convert.blood)) writes the file. `blood test pkg/bring` holds the FBX reader against Baku's scenes.
