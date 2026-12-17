# AI Skills

Reusable [Agent Skills](https://agentskills.io) for building with AI beyond code, published as a plugin marketplace for Claude Code and Codex. Each skill is a folder with a `SKILL.md` that any agent with skills support can load.

The `euri16` marketplace has two plugins:

| Plugin | Skills | What it does |
|---|---|---|
| [`video-assistant`](plugins/video-assistant) | 12 | Turns an agent into an assistant for short vertical videos (Reels, TikTok, Shorts, LinkedIn), from research and script to the edited MP4, its cover, its caption and its schedule |
| [`orchestrator-pattern`](plugins/orchestrator-pattern) | 5 | Keeps a project's knowledge on disk so every new session starts knowing how the work is done, and keeps those documents true with two rules |

Each plugin's README lists its skills, what they need and the outside accounts they use.

## Install

### Claude Code

In a Claude Code session:

```
/plugin marketplace add euri16/ai-skills
/plugin install video-assistant@euri16
/plugin install orchestrator-pattern@euri16
```

Or from the shell, with `claude plugin marketplace add euri16/ai-skills` and `claude plugin install video-assistant@euri16`. Run `/reload-plugins` or start a new session, then `/video-assistant:check-setup` to see what your computer still needs for the video skills.

**Updates.** Claude Code leaves auto-update off for marketplaces outside Anthropic's. Turn it on once in `/plugin`: **Marketplaces**, select `euri16`, **Enable auto-update**. Or add the marketplace to `~/.claude/settings.json` with `autoUpdate`:

```json
{
  "extraKnownMarketplaces": {
    "euri16": {
      "source": { "source": "github", "repo": "euri16/ai-skills" },
      "autoUpdate": true
    }
  }
}
```

With it on, Claude Code checks for new versions in the background after a session starts. Without it, update by hand:

```
claude plugin marketplace update euri16
claude plugin update video-assistant@euri16
claude plugin update orchestrator-pattern@euri16
```

### Codex

```
codex plugin marketplace add euri16/ai-skills
codex plugin add video-assistant@euri16
codex plugin add orchestrator-pattern@euri16
```

Then ask Codex to use `$check-setup`. To update, refresh the marketplace and add the plugins again, which installs their new version:

```
codex plugin marketplace upgrade euri16
codex plugin add video-assistant@euri16
codex plugin add orchestrator-pattern@euri16
```

### Any agent, with `npx skills`

The [skills CLI](https://github.com/vercel-labs/skills) copies the skills into your agent's skills folder (Claude Code, Codex, Cursor and others):

```
npx skills add euri16/ai-skills
```

It asks which skills and which agents; `--skill <name>` and `--agent <agent>` choose without asking, and `npx skills update` updates them later. Install all the video skills together, side by side in the same folder: they call each other's scripts by sibling path, and `schedule-social-piece` does not work without `buffer-api`. Installed this way the skills have no plugin folder around them, so they read `CONVENTIONS.md` and the example brand on GitHub; copy [`CONVENTIONS.md`](plugins/video-assistant/CONVENTIONS.md) into your workspace if you prefer a local copy.

## Outside accounts

The orchestrator-pattern plugin needs none. Some video skills work through services you sign up for yourself, each with its own terms and pricing: an OpenAI account signed in to the Codex CLI (`generate-ai-images`), Buffer (`buffer-api`, `schedule-social-piece`), Cloudflare R2 or Vercel Blob to host the media Buffer downloads, and optionally Freesound (`find-video-audio`). Keys are read from environment variables and never printed. The plugins create no account and pay for nothing; see [what each one is for](plugins/video-assistant/README.md#outside-accounts).

## How the repository is organized

- `.claude-plugin/marketplace.json` is the catalog Claude Code reads, and `.agents/plugins/marketplace.json` the one Codex reads; both list the same two plugins by path.
- `plugins/<name>/` holds one plugin: `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `skills/`, `README.md`, `CHANGELOG.md` and `LICENSE`. The video plugin also holds `CONVENTIONS.md` and `examples/crumb-theory/`, and the orchestrator plugin its guide in `docs/`.
- Skills that call each other's scripts live in the same plugin, so an install always brings them together.
- Each plugin has its own version, in its two `plugin.json` files only, following [Semantic Versioning](https://semver.org). Every change to a plugin raises it and adds an entry to its `CHANGELOG.md`: installed copies update only when the version changes.

[`CONTRIBUTING.md`](CONTRIBUTING.md) explains how to change a skill, test it and release it.

## License

[Apache License 2.0](LICENSE).
