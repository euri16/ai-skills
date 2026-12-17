<!-- One paragraph: what changes and why. -->

- [ ] Each plugin this changes has a new version in `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`, with its entry in `CHANGELOG.md`
- [ ] `claude plugin validate --strict .` and `python3 .github/scripts/check-plugins.py origin/main` pass
- [ ] The changed skills were tried on a real case
