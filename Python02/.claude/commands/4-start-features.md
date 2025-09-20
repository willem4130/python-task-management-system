---
name: 4-start-features
description: Launch autonomous development of all features with parallel Claude instances
---

# Start Feature Development

Launch autonomous development by reading FEATURES.md and spawning parallel Claude instances.

## Prerequisites
- Complete foundation setup (from /1-choose-project, /2-setup-foundation)
- Database setup (from /2b-setup-database, if applicable)
- AI setup (from /2c-setup-ai, if applicable)
- Templates generated (from /3-setup-templates)
- Clean git workspace (committed and pushed)

## 🤖 Claude Instructions

### 1. Verify Prerequisites
```bash
[ -f "pyproject.toml" ] && [ -f "src/*/main.py" ] && [ -f "CLAUDE.md" ] && echo "✅ Complete Python foundation ready" || echo "❌ Run all setup commands first"
git status --porcelain | wc -l  # Should return 0
```

### 2. Launch Autonomous Development
**For each feature in FEATURES.md:**

```typescript
// Create feature in database and get worktree
const feature = await mcp_queen_mcp_create_feature({
  name: "User Authentication", 
  description: "Complete auth system",
  scope_details: { /* feature requirements */ }
});

// Create tasks for the feature
const tasks = await mcp_queen_mcp_create_task({
  feature_id: feature.feature_id,
  name: "Login Form Component",
  requirements: "Build login form with email/password",
  files: ["src/api/routes/auth.py"],
  expected_results: { /* validation criteria */ }
});

// Spawn autonomous Claude for this feature
const claude = await mcp_queen_mcp_spawn_fullstack_claude({
  feature_id: feature.feature_id,
  timeout_minutes: 15
});
```

### 3. Spawned Claude Instructions
**Autonomous Claude uses MCP tools for agent spawning:**
```
Work on feature_id=${feature_id} using the MCP agent spawning system.

AGENT SPAWNING - USE MCP TOOL:
For development tasks:
mcp__queen-mcp__spawn_agent({
  agent_type: "pythonking",    // Full-stack Python expert
  task_id: task_id,
  custom_instructions: "Focus on specific requirements"
})

For backend validation:
mcp__queen-mcp__spawn_agent({
  agent_type: "cheeky_backend",    // Backend/API validation specialist
  task_id: task_id
})

For backend validation:
mcp__queen-mcp__spawn_agent({
  agent_type: "cheeky_backend",    // Backend/API validation specialist
  task_id: task_id
})

AVAILABLE AGENT TYPES:
- pythonking: Complete full-stack Python development (API + database + testing)
- fastapi_backend: FastAPI API and database specialist
- debugpy: Python debugging and error resolution specialist
- cheeky_backend: Backend API, database, and security validation

Process: Get tasks → Spawn agents with MCP tool → Coordinate → Complete
The MCP tool automatically provides complete foundation context to all agents.
```

**That's it!** MCP tools handle worktrees, coordination, and validation automatically.