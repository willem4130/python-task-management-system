---
name: 2-setup-foundation
description: Setup complete Python foundation automatically from your project configuration
---

# 🛠️ Python Foundation Setup

Automatically configures complete Python foundation from your `PROJECT_SETUP.md`.

**Prerequisites:** Run `/1-choose-project` first.

---

## 🤖 Claude Instructions

Single MCP call does everything:

```typescript
const setupContent = fs.readFileSync('PROJECT_SETUP.md', 'utf8');
const projectType = setupContent.match(/\*\*Project Type:\*\* (.+)/)?.[1];
const aiProvider = setupContent.match(/\*\*AI Provider:\*\* (.+)/)?.[1];
const databaseType = setupContent.match(/\*\*Database:\*\* (.+)/)?.[1];

const result = await mcp_queen_mcp_setup_python_foundation(process.cwd(), projectType, aiProvider, databaseType);

if (result.success) {
  console.log("✅ Python foundation setup complete!");
  console.log("✅ Generated: " + result.files_created.join(", "));
  console.log("✅ Dependencies installed: " + projectType + " framework ready");
} else {
  console.log("❌ " + result.error);
}
```

**What it generates:**
- Framework dependencies installed via uv (FastAPI, OpenAI, Typer, etc.)
- Project structure created (src/, core/, api/, ai/, etc.)
- Configuration files (config.py, logging.py, .env.example)
- Framework-specific entry points and basic templates

Done! Ready for database/AI setup if needed, or `/3-setup-templates`.