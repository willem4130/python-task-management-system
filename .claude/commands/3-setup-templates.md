---
name: 3-setup-templates
description: Generate production-ready code templates automatically from your complete configuration
---

# 📋 Template Generation

Automatically generates production-ready code templates from your complete `PROJECT_SETUP.md`.

**Prerequisites:** Run `/2-setup-foundation` (and `/2b-setup-database` or `/2c-setup-ai` if needed).

---

## 🤖 Claude Instructions

Single MCP call generates everything:

```typescript
const setupContent = fs.readFileSync('PROJECT_SETUP.md', 'utf8');

const projectConfig = {
  type: setupContent.match(/\*\*Project Type:\*\* (.+)/)?.[1],
  framework: setupContent.match(/\*\*Framework:\*\* (.+)/)?.[1],
  database: setupContent.match(/\*\*Database:\*\* (.+)/)?.[1],
  auth: setupContent.match(/\*\*Authentication:\*\* (.+)/)?.[1],
  ai_provider: setupContent.match(/\*\*AI Provider:\*\* (.+)/)?.[1],
  vector_store: setupContent.match(/\*\*Vector Storage:\*\* (.+)/)?.[1]
};

const result = await mcp_queen_mcp_generate_python_templates(process.cwd(), projectConfig);

if (result.success) {
  console.log("✅ Templates generated successfully!");
  console.log("✅ Generated: " + result.files_created.join(", "));
  console.log("✅ Production-ready " + projectConfig.type + " templates ready for development");
} else {
  console.log("❌ " + result.error);
}
```

**What it generates:**
- Framework-specific code templates (API endpoints, CLI commands, AI agents)
- Service layer patterns and business logic templates
- Comprehensive test templates with real functionality
- Integration patterns and utility functions

Done! Ready for `/4-start-development` or begin coding immediately.