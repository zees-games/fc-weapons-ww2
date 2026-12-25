An optional weapons pack for [Fatal Contact](https://github.com/zees-games/game-fatal-contact) with weapons from World War 2. In progress.

## Work on it

| | |
| --- | --- |
| Add a weapon | [docs/adding-a-weapon.md](docs/adding-a-weapon.md) |
| Link the addons it needs | `tools/link_addons.sh` |
| Rebuild the shared tables | `python3 tools/build_tables.py` |
| Push gate, once per clone | `install -m 755 tools/pre-push.sh "$(git rev-parse --git-common-dir)/hooks/pre-push"` |
| Models, sounds and licences | [CREDITS.md](CREDITS.md) |
