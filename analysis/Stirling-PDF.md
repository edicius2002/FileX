# Stirling-PDF — `Stirling-Tools/Stirling-PDF`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/Stirling-PDF.md)

89.9k ⭐ · **MIT with proprietary exceptions** · Java/Spring · ~571k lines · 100+ commits/30d

**Verdict: It is not a base (it is just PDF and Java), but its MCP is the most important strategic signal of all research.**

## ⚠️ Correction on GitHub Metadata
GitHub API reports `NOASSERTION` and no MCP signal. **Both things are deceptive.** Reading the repository:

- The `LICENSE` root **MIT**, followed *"Portions of this software are licensed as follows"*, with **10 directories excluded**: `app/proprietary/`, `app/saas/`, `engine/`, and seven routes `frontend/editor/src/`.
- `app/proprietary/LICENSE` is the **"Stirling PDF User License"**: *"Production use of the Stirling PDF Software is only permitted with a valid Stirling PDF User License."* Free use only for evaluation or "minimal use"".

## The data that changes the analysis: your MCP exists and is paid
`app/proprietary/src/main/java/stirling/software/proprietary/mcp/` contains a full MCP server:

| File | Function |
|---|---|
| `catalog/McpToolCatalog.java` | Discover the operations and publish them as tools |
| `tools/McpOperationExecutor.java` | Run the requested operation |
| `tools/DescribeOperationTool.java` | Introspection of operations |
| `security/McpApiKeyAuthFilter.java` | API Key Authentication |
| `security/McpConfigValidator.java`, `McpSecurityConfig.java` | Security configuration and validation |

**The Market Leader (89.9k ¢) already built MCP for file operations and put it behind a subscription.** That reformulates the gap: it is not that anyone has thought about it — it is that **who thought it was monetizing it**. Validate that the angle is worth money, and warn that the window is not infinite.

## The technical idea that deserves to be copied
`McpToolCatalog` **does not declare the tools by hand**: scans the beans `RequestMappingHandlerMapping` spring and convert existing REST endpoints into MCP tools:

```java
log.info("MCP tool catalog discovered {} PDF operation(s)", pdfOps.size());
// "Only POST/PUT endpoints are exposed as tools; DELETE and GET are excluded."
```
More: an area `mcp.tools.write` to separate writing reading, and lists of allowed/unlocked manageable.

**For FileX:** the MCP catalog must **generated from the converters log**, not handwritten. A new engine appears as a tool without touching the MCP layer. Combined with the conversion graph, the MCP server is almost free.

## GPU
Zero. 571k Java lines and no call to CUDA or NVENC. Your OCR delegates to OCRmyPDF/Tesseract, on CPU.

## What to extract
1. **Automatic generation of the MCP catalog** from the record of operations.
2. **Reading/writing separation by area** and exclusion of destructive verbs.
3. **The Business Lesson**: MIT-with-exceptions troceado allows you to have 89.9k ¢ community and charge for MCP, SaaS and desktop. It is the model that FileX could imitate if one day is marketed.
4. **What do you not copy**: Java/Spring for a CLI. The start of a JVM is incompatible with a tool that an agent invokes hundreds of times.
