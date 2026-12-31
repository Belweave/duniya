# An app that people can start

Asked as: app, build my game, export, exe, executable, standalone, windows build, steam, install, distribute, dmg, build for windows, linux build, release my game

**Today that is a Mac and nothing else**, one with Apple silicon: no Windows, no Linux window, no console, no Steam. For everybody else there is a page: [page-for-friends.md](page-for-friends.md).

```sh
./duniya app
```

It makes `out/my-game.app`, about 9 MB, which needs neither the engine nor your folder, in half a minute, and tries it: it draws its first picture in an empty home, and says so. With a tape it also plays that, to the same end: `./duniya tape-save tapes/first.tape`,
`./duniya app --tape tapes/first.tape`.

**Its name and icon:** `app.json`, and `app/icon.png`, 1024 dots square. The identifier in `app.json` is how a Mac knows it from others: take one of your own, as `org.my-name.my-game`, and never change it.

**To give it to somebody:** pack it, so that it stays one thing, `ditto -c -k --keepParent out/my-game.app my-game.zip`. It is not signed for other Macs: whoever opens it is told that the developer cannot be verified, and has to allow it under System Settings, Privacy & Security, "Open Anyway".
To spare them that wants an account with Apple, 99 dollars a year, and Apple's own `codesign` and `notarytool`; the engine does not do it for you.

**What it leaves on their disk:** `run.txt`, what its last run said, 8 kB at most, and nothing else: no progress and no settings yet ([saving.md](saving.md)). When it stopped, that file has the reason: ask for it. A tape of their last minutes that plays again on your machine is one line: `KEPT.md` of the new game.

**An iPhone:** there is a way to build one (`pkg/phone` in the engine), tried on Apple's simulator alone, without sound, and by nobody with a phone in the hand. Android: none.

**What can go wrong:** each folder of models, pictures, faces and sounds wants a `credits.txt`: without it none is made. What works in `look` and not in the app is a fault of ours: tell us, with the tape.
