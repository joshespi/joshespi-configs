# Josh Espi system configs

## Untrap for YouTube

Settings for [Untrap](https://untrap.app/), a YouTube distraction blocker.

Settings live as readable JSON in `untrap/settings.json`, so diffs show which toggles changed. Untrap itself imports and exports a base64 string; `untrap/encode.py` converts between the two (Python 3, no dependencies).

To restore, print the import string and paste it into Untrap's import box:

```bash
python3 untrap/encode.py
```

To save a new export from Untrap:

```bash
python3 untrap/encode.py --decode "<export string>"
```

## SponsorBlock

Settings for [SponsorBlock](https://sponsor.ajay.app/) in `sponsorblock/config.json`. To restore: SponsorBlock options → Backup/Restore → import the file.

To save a new export, run the script below instead of copying the file in. It strips `userID` (SponsorBlock's private login token) before writing `config.json`:

```bash
python3 sponsorblock/save.py <path to SponsorBlockConfig_*.json>
```

## Bookmarks

Browser bookmarks managed via TOML. Edit `bookmarks/bookmarks.toml`,
then run:

### if Python is installed

```bash
cd bookmarks && python3 bookmarks_build.py
```

Requires Python 3.11+. Import the generated `bookmarks_import.html` into any browser via its bookmarks settings.

### if Docker is installed

Run from the repo root:

```powershell
docker run --rm -v "${PWD}\bookmarks:/work" -w /work python:3.11-alpine python3 bookmarks_build.py
```

## Claude Code skills

Personal skills (one folder each in `claude-skills/skills/`) packaged as the `espi-skills` plugin in `claude-skills/`, published through this repo's marketplace (`.claude-plugin/marketplace.json`).

To install, run inside Claude Code:

```
/plugin marketplace add joshespi/joshespi-configs
/plugin install espi-skills@joshespi
```

Skills are then available as `/espi-skills:<name>`. Pull updates with `/plugin marketplace update joshespi`.

The espi skills use the caveman skills, so install caveman too ([JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman)). `espi-review` also calls `mattpocock-skills:code-review` (skipped if missing), and `espi-work-plan` uses `cavecrew-investigator` when installed.

Manual alternative: copy each folder in `claude-skills/skills/` into `~/.claude/skills/`. Don't do both: if the plugin is installed, delete `~/.claude/skills/espi-*` so each skill loads only once.
