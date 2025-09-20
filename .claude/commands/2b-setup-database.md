---
name: 2b-setup-database
description: Setup database infrastructure with SQLAlchemy and migrations automatically
---

# 🗄️ Database Setup

Automatically configures SQLAlchemy database infrastructure from your `PROJECT_SETUP.md`.

**Prerequisites:** Run `/2-setup-foundation` first.

---

## 🤖 Claude Instructions

Single MCP call configures everything:

```typescript
const setupContent = fs.readFileSync('PROJECT_SETUP.md', 'utf8');
const databaseType = setupContent.match(/\*\*Database:\*\* (.+)/)?.[1];
const authType = setupContent.match(/\*\*Authentication:\*\* (.+)/)?.[1];

const result = await mcp_queen_mcp_setup_python_database(process.cwd(), databaseType, authType);

if (result.success) {
  console.log("✅ Database setup complete!");
  console.log("✅ Generated: " + result.files_created.join(", "));
  console.log("✅ " + databaseType + " configured with " + authType + " authentication");
} else {
  console.log("❌ " + result.error);
}
```

**What it generates:**
- SQLAlchemy models with async support
- Alembic migration configuration
- Repository pattern with CRUD operations
- Authentication service (if auth enabled)
- Database session management

Done! Ready for `/2c-setup-ai` or `/3-setup-templates`.