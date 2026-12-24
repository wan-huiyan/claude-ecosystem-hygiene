# ecosystem-audit: the skill usage scan (removed in 1.3.0)

Claude Code's `/skill-doctor` and `/doctor` now report skill use and cost. The text below and
`parse_skill_usage.py` are kept for reference; the skill no longer reads them.

### 1A. Skill Usage Scan

Parse JSONL session logs to determine which skills are actually invoked.

**Data source:** `~/.claude/projects/<dir>/<uuid>.jsonl`

**What to extract:**
- Lines where `message.content[].name == "Skill"` — these are invocations
- Extract `input.skill` (skill name), `input.args`, and `timestamp`
- Cross-reference with `toolUseResult.commandName` and `toolUseResult.success`

**Classification rules:**
- **Active**: invoked in the session log window (default: 30 days)
- **Relevant-Dormant**: not invoked but domain-aligned with user's work (check user profile
  in memory files for role/domain context)
- **Niche-Dormant**: specialized domain unlikely to be needed (bio/chem databases, quantum
  computing, wet-lab integrations, astrophysics, game dev, embedded systems)
- **DevOps-Dormant**: IaC/CI/CD tools (terraform, helm, k8s, ansible, dockerfile, jenkins,
  github-actions generators and validators)
- **Not-a-Skill**: workspace directories, cloned repos, .DS_Store, README files
- **Deprecated**: SKILL.md explicitly says "DEPRECATED" or "merged into"

**Also check:**
- Duplicate/overlap clusters: skills with similar trigger phrases
- Adware: skills that say "ALWAYS run" or inject into every session
- Skills without SKILL.md files

The score that went with it:

**Skills**: `active_count / total_installed * 100`
Simple utilization rate. Active = invoked in the log window.
