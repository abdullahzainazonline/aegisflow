# Contributing to AegisFlow

Thank you for contributing to **AegisFlow**!

## Authoring a New `SKILL.md` Module

1. Create a new directory under `skills/public/<your-skill-name>/`.
2. Add `SKILL.md` with valid YAML frontmatter:
   ```yaml
   ---
   name: your-skill-name
   description: Concise description of what the skill does and when to trigger it.
   ---
   ```
3. Place deterministic helper scripts in `scripts/` and Markdown templates in `templates/`.
4. Add unit tests under `tests/skills/test_<your_skill>.py`.
5. Verify registry integrity:
   ```bash
   python -m unittest tests/test_skill_registry.py -v
   ```

## Adding MCP Tools

1. Register new tools in `backend/mcp_servers/aegis_workspace_mcp.py` using `resolve_safe_path()` for any filesystem access.
2. Add protocol tests in `tests/test_aegis_workspace_mcp.py`.

## Pull Request Checklist

- Follow Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `ci:`, `chore:`).
- Ensure `python scripts/verify_release.py` passes before opening a PR.
