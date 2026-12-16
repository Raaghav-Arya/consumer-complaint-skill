# Consumer complaint self-filing skill

An agent skill for navigating an Indian District Consumer Commission complaint in person: NCH, an optional lawyer's notice, drafting, e-Jagriti and registry follow-up. It can be used with Claude Code, OpenCode, Codex, Antigravity, Pi and other compatible agents. The bundled blank forms are Bengaluru Urban adaptations, not government-certified or necessarily appropriate for another commission. Confirm current requirements with the selected registry.

The author's personal filing experience is limited to the Bengaluru Urban District Consumer Commission. Offline practices, including physical copies, binding and service materials, may differ elsewhere; confirm them with the selected commission's registry. The author is not a lawyer, and this skill is not legal advice.

## Installation

With Node.js 22.20 or later, install directly from GitHub. Replace `opencode` with your agent ID from the supported agents list linked below. Check for an existing `consumer-complaint-india` installation first: agents may share a directory and installation may overwrite files.

```sh
npx skills add Raaghav-Arya/consumer-complaint-skill --agent opencode --global
```

See the [Skills CLI documentation](https://github.com/vercel-labs/skills#readme) and its [supported agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

This repository is the skill: `SKILL.md`, `references/` and `templates/` live at its root. Keep the complete skill together, including its templates, and never include private case files.

## Use

Ask your agent to use the `consumer-complaint-india` skill for an overview, a new complaint, or help with an existing grievance or filing. Explicit invocation syntax varies by agent; consult your agent's documentation if needed.

Try in a fresh session: “Use consumer-complaint-india to explain how I can file a consumer complaint in India. Don't browse or install anything.” If it doesn't load, check the install scope, conflicting skill IDs and your agent's skill permissions.

Browser assistance works with your preferred setup, including Playwright, existing signed-in sessions and normal browser snapshots. You approve installations and data entry, and personally handle authentication, declarations, notarisation, payment and final submission on both portals. The skill is not legal representation; it cannot guarantee a remedy.

## Templates and privacy

The bundled templates were generated from a scan of the form recommended by the Bengaluru Urban District Consumer Commission. The [guided filing reference](templates/filing-guide-reference.pdf) explains the fields and prompts and is a necessary companion to the blank forms; do not file the reference itself. For AI-assisted drafting the skill prefers LaTeX and local PDF generation; the editable DOCX and fillable PDF remain available. The LaTeX and PDF forms use fixed space, so longer filings need continuation pages and careful visual checks. Make a private working copy; never fill the packaged originals or put real case files, browser artifacts or credentials in a Git repository.

The bundled `templates/generate_filing_templates.py` generates blank templates for a specified district, city and state. See [drafting guidance](references/drafting.md#generate-a-location-specific-blank) for requirements and an example. Changing the location does not establish that another commission accepts the form; check with its registry.

## License

The skill's original instructions, documentation and generator code are available under the [MIT License](LICENSE). The government-derived forms in `templates/` are excluded from that license; the license does not grant or assert rights over the underlying government material.
