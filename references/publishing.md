# Publishing this skill

The skill's source of truth is `.claude/skills/socioverse/` in the Socioverse app
repo (AnshulRastogi20/SOCIOVERSE). `npm run check:surfaces` there fails when the
skill disagrees with the API gateway, and `npm run skill:refs` regenerates the
route, scope and MCP tables. The public repo
[AnshulRastogi20/socioverse-skill](https://github.com/AnshulRastogi20/socioverse-skill)
is a copy of that folder at the repo root (`SKILL.md`, `LICENSE.txt`,
`references/`, `scripts/`).

## Release

1. In the app repo, run `npm run skill:refs` and `npm run check:surfaces`.
2. Copy `.claude/skills/socioverse/` over the root of socioverse-skill, so
   removed files are removed there too.
3. Bump `metadata.version` in SKILL.md and commit.
4. skills.sh indexes the GitHub repo; users install with
   `npx skills add AnshulRastogi20/socioverse-skill -g -a claude-code -y`.

## Check before a release

- `python3 scripts/socioverse_api.py --method GET --path /v1/health` returns 200 with a fresh key on a paid workspace.
- `python3 scripts/socioverse_api.py --mcp-tool get_workspace_entitlements` returns the plan.
- Install steps in SKILL.md match the docs page (https://www.socioverse.io/docs, section "Claude Code Skill").
