# Suraj AI Skills Mega Pack (66 Skills)

Complete all-in-one Agent Skills bundle by **Suraj Adhikary** — works with **AntiGem (Android)**, **Claude Code**, **OpenCode**, **Codex**, and **Antigravity**.

- **YouTube:** https://www.youtube.com/@suraajadhikary
- **Telegram:** https://t.me/surajadhikary_ai_tech
- **Instagram:** https://www.instagram.com/suraajadhikary?lqvp=M3M5Y3JzMGhkaXQ2

---

## How to Add Skills in AntiGem (Mobile / Termux / Linux)

### Method 1: AntiGem App UI — "From GitHub" (Zero Copy-Paste, Easiest!)
1. Open **AntiGem** → **Settings → Skills & Plugins → Skills Tab** (or any specific agent's Skills section).
2. Tap **Add Skills from GitHub** (**From GitHub**).
3. Paste:
   `Satyenderparihar/satyanarayan-ai-skills`
   *(or `https://github.com/Satyenderparihar/satyanarayan-ai-skills`)*
4. Tap **Find** → tick only the skills you need → tap **Install**.
5. Go back to **Skills**, tap **Refresh** (`Global` or `All` scope), and use any skill with `/<skill-name>` or `"Use <skill-name> skill"`!

> 💡 **Tip:** Antigravity shares a **20,000-token** customization budget across active skills/MCPs, so install only the skills you actively use (or toggle unused ones OFF inside AntiGem).

### Method 2: 1-Command Terminal Install (AntiGem / Termux)
1. Download & extract `Suraj_AI_Skills_Mega_Pack.zip` (or `git clone https://github.com/Satyenderparihar/satyanarayan-ai-skills.git`).
2. Open **AntiGem Terminal** inside the folder and run:
   ```bash
   # Creator, Video Editing, Coding, REA & Security Pack (40 skills — recommended)
   bash install_antigem_mobile.sh --creator

   # OR ALL 66 skills (including Google Cloud & BigQuery)
   bash install_antigem_mobile.sh

   # OR current project folder only (.agents/skills + .claude/skills)
   bash install_antigem_mobile.sh --creator --project
   ```

### Method 3: Manual Copy (No Script Needed)
Copy any skill folder from `skills/<skill-name>/` directly into your agent's exact global skills path:
- **AntiGem Antigravity (`agy`):** `~/.gemini/antigravity/skills/<skill-name>/SKILL.md`
- **Claude Code (`claude`):** `~/.claude/skills/<skill-name>/SKILL.md`
- **Codex CLI (`codex`):** `~/.codex/skills/<skill-name>/SKILL.md`
- **OpenCode (`opencode`):** `~/.config/opencode/skills/<skill-name>/SKILL.md`
- **Project / Workspace Scope:** `<your-project>/.agents/skills/<skill-name>/SKILL.md`

> **Important:** Always keep `<skill-name>/SKILL.md` **1 folder level inside** `skills/` (never double-nest folders inside `skills/`, otherwise tools won't detect `SKILL.md`).

---

## Optional Requirements (Only for Specific Skills)
Most Markdown coding/workflow skills work immediately with **zero extra installs**. Only specialized runner skills need external tools:
- `reanimate` / `motion-graphics-director`: `ffmpeg`, `python3` (`numpy`, `pillow`), `node` (`hyperframes`)
- `thumbnail-director`: `python3` (`pillow`), optional Playwright/Chromium
- `reverse-engineer-anything` / `rea-*`: `rea` CLI & analysis tools (where applicable)
- `canva-*` / `figma*`: Canva CLI/MCP or Figma MCP connection
- `imagegen` / `sora`: `OPENAI_API_KEY`
- `bigquery-*` / `gcp-*` / `google-cloud-*`: Google Cloud SDK (`gcloud`, `bq`)

See **`SKILLS_CATALOG.md`** for the complete list of all 66 skills!
