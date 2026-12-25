# Release

Back to [[Claude Viewer]]

## v1.0

- Published on 2026-12-25 from commit `d737825`
- Contains `helper.py`, which was identical to the one in the repo when checked that day
- The app itself (`.fap`) is not attached to the release

The notes currently say:

> Tested on MacOS
> NOT tested on Linux, Windows

## Wording to use after testing

After the Linux checks:

> Tested on macOS and Linux (Arch)
> NOT tested on Windows

After the Windows checks:

> Tested on macOS, Linux (Arch) and Windows

If no code changes, editing the v1.0 notes is enough. If the code changes, make a new version:

- [ ] Update `VERSION` in `helper.py`
- [ ] Update `fap_version` in `application.fam`
- [ ] Add the changes to `changelog.md`
- [ ] Attach the new `helper.py` to the release under the same name, because the README links to it

## Going public

The README and the app send people to the GitHub page. While the repo is private, they get a 404.

- [ ] Finish [[Testing]]
- [ ] Update the release notes
- [x] Decide whether this vault should be public: yes, it is in the repo
- [ ] Make the repo public
- [ ] Open the download link in a private browser window to check that it works
