# Josh Espi system configs

## Untrap for YouTube

Settings for [Untrap](https://untrap.app/), a YouTube distraction blocker.

To restore: open Untrap settings and use the import string in `untrapForYoutubeSettings.txt`.

## Bookmarks

Browser bookmarks managed via TOML. Edit `bookmarks/bookmarks.toml`, 
then run:

### if Python is installed

```bash
cd bookmarks && python3 bookmarks_build.py
```

Requires Python 3.11+. Import the generated `bookmarks_import.html` into any browser via its bookmarks settings.

### if Docker is installed

```powershell
docker run --rm -v "c:\Users\joshe\Documents\joshespi-configs\bookmarks:/work" -w /work python:3.11-alpine python3 bookmarks_build.py
```

## Claude Code skills

Personal skills (`espi-commit`, `espi-review`) packaged as the `espi-skills` plugin in `claude-skills/`, published through this repo's marketplace (`.claude-plugin/marketplace.json`).

To install, run inside Claude Code:

```
/plugin marketplace add joshespi/joshespi-configs
/plugin install espi-skills@joshespi
```

Skills are then available as `/espi-skills:espi-commit` and `/espi-skills:espi-review`. Pull updates with `/plugin marketplace update joshespi`. Bump `version` in `claude-skills/.claude-plugin/plugin.json` when releasing changes.

These skills call `caveman-commit`, `caveman-review`, and `simplify`, so install caveman too ([JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman)).

Manual alternative: copy each folder in `claude-skills/skills/` into `~/.claude/skills/`. Don't do both: if the plugin is installed, delete `~/.claude/skills/espi-*` so each skill loads only once.
