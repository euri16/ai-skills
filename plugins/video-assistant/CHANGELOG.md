# Changelog

All notable changes to the video-assistant plugin. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-17

### Added

- First release as a plugin for Claude Code and Codex, from the `euryperez-io` marketplace: the eleven video skills, `CONVENTIONS.md` and the Crumb Theory example brand.
- `check-setup` skill: checks ffmpeg and its encoders, Python packages, uv, Chrome, Node.js, HyperFrames, the Codex CLI and the keys in environment variables, and reports per skill what is ready.

### Changed

- The skills find `CONVENTIONS.md` and the example brand at the root of the plugin, and on GitHub when a skill is installed without the plugin.
