---
name: 2c-setup-ai
description: Setup AI framework integration with OpenAI, Anthropic, or local LLMs automatically
---

# 🤖 AI Framework Setup

Automatically configures AI integration from your `PROJECT_SETUP.md`.

**Prerequisites:** Run `/2-setup-foundation` first.

---

## 🤖 Claude Instructions

Single MCP call configures everything:

```typescript
const setupContent = fs.readFileSync('PROJECT_SETUP.md', 'utf8');
const aiProvider = setupContent.match(/\*\*AI Provider:\*\* (.+)/)?.[1];
const vectorStore = setupContent.match(/\*\*Vector Storage:\*\* (.+)/)?.[1];

const result = await mcp_queen_mcp_setup_python_ai(process.cwd(), aiProvider, vectorStore, true);

if (result.success) {
  console.log("✅ AI setup complete!");
  console.log("✅ Generated: " + result.files_created.join(", "));
  console.log("✅ " + aiProvider + " configured with " + (vectorStore !== 'none' ? vectorStore + " vector storage" : "no vector storage"));
} else {
  console.log("❌ " + result.error);
}
```

**What it generates:**
- AI provider client with retry logic and error handling
- Pydantic AI agents with type-safe responses
- Conversation management and state persistence
- Vector storage integration (if selected)
- Prompt templates and utilities

Done! Ready for `/3-setup-templates`.