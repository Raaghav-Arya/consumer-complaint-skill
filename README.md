# Consumer complaint self-filing skill

An agent skill for navigating an Indian District Consumer Commission complaint in person: NCH, an optional lawyer's notice, drafting, e-Jagriti and registry follow-up. It can be used with Claude Code, OpenCode, Codex, Antigravity, Pi and other compatible agents. The bundled blank forms are Bengaluru Urban adaptations, not government-certified or necessarily appropriate for another commission. Confirm current requirements with the selected registry.

## Installation

With Node.js 22.20 or later, install directly from GitHub. Replace `opencode` with your agent ID from the table below. Check for an existing `consumer-complaint-india` installation first: agents may share a directory and installation may overwrite files.

```sh
npx skills install Raaghav-Arya/consumer-complaint-skill --agent opencode --global
```

If you already have a local copy, run the command for your agent from the **repository root**:

| Agent | Install for your user |
| --- | --- |
| Claude Code | `npx skills install "$PWD" --agent claude-code --global` |
| OpenCode | `npx skills install "$PWD" --agent opencode --global` |
| Codex | `npx skills install "$PWD" --agent codex --global` |
| Antigravity | `npx skills install "$PWD" --agent antigravity --global` |
| Pi | `npx skills install "$PWD" --agent pi --global` |

The source argument (`"$PWD"`) is required: `npx skills install` without a source restores a project's existing `skills-lock.json` instead. For a project-only installation, run from the **target project**. For example, with this repository in a sibling folder, substitute your agent ID as needed:

```sh
npx skills install ../consumer-complaint-skill --agent claude-code --project
```

See the [Skills CLI documentation](https://github.com/vercel-labs/skills#readme) and its [supported agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

This repository is the skill: `SKILL.md`, `references/` and `templates/` live at its root. Keep the complete skill together, including its templates, and never include private case files.

## Use

Ask your agent to use the `consumer-complaint-india` skill for an overview, a new complaint, or help with an existing grievance or filing. Explicit invocation syntax varies by agent; consult your agent's documentation if needed.

Try in a fresh session: “Use consumer-complaint-india to explain how I can file a consumer complaint in India. Don't browse or install anything.” If it doesn't load, check the install scope, conflicting skill IDs and your agent's skill permissions.

Browser assistance works with your preferred setup, including Playwright, existing signed-in sessions and normal browser snapshots. You approve installations and data entry, and personally handle authentication, declarations, notarisation, payment and final submission on both portals. The skill is not legal representation; it cannot guarantee a remedy.

## Templates and privacy

Use the editable DOCX with a suitable font for long or multilingual filings. The fillable PDF and LaTeX alternatives have fixed space; check text, glyphs and signatures in print preview. Make a private working copy of a file in `templates/`; never fill the packaged originals or put real case files, browser artifacts or credentials in a Git repository. Before distributing these templates publicly, confirm the applicable redistribution and licensing terms.
