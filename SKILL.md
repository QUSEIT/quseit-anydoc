---
name: anydoc
description: "Use when a task needs the contents of an office document, spreadsheet, presentation, ebook, or PDF you cannot read directly. Converts Word (.doc, .docx), PowerPoint (.ppt, .pptx), Excel (.xls, .xlsx), OpenDocument (.odt, .ods, .odp), RTF, EPUB, CSV, and PDF to GitHub-Flavored Markdown via the anydoc CLI (npx -y @firecrawl/anydoc). Triggers on 文档转Markdown, 读取docx/pptx/xlsx/pdf, 打开办公文档内容, anydoc."
version: 1.2.0
author: firecrawl (original) / ported to Hermes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [documents, conversion, markdown, pdf, office, anydoc, firecrawl]
    related_skills: [ocr-and-documents, nano-pdf, powerpoint]
---

# anydoc (formerly convert-documents-to-markdown)

Run the anydoc CLI. It needs Node 20+ and no install:

```bash
npx -y @firecrawl/anydoc <file>              # Markdown to stdout
npx -y @firecrawl/anydoc <file> -o out.md    # write to a file
npx -y @firecrawl/anydoc - --format csv < f  # read stdin
```

Rules:

1. Supported inputs: `.doc`, `.docx`, `.docm`, `.odt`, `.rtf`, `.epub`, `.pdf`, `.ppt`, `.pps`, `.pot`, `.pptx`, `.pptm`, `.ppsx`, `.ppsm`, `.odp`, `.xls`, `.xlsx`, `.xlsm`, `.xlsb`, `.ods`, `.csv`.
2. The format is detected from the file content. Pass `--format <name>` only when detection cannot work: CSV from stdin, or a missing or wrong extension.
3. Exit codes: 0 success, 1 the document could not be converted, 2 usage error. Failures print one `anydoc: <message>` line to stderr. The CLI never prompts.
4. For a large document, write to a file with `-o` and read the parts you need instead of streaming everything into context.
5. Scanned and image-only PDFs need OCR, which anydoc does not do; they fail as unsupported. The hosted [Firecrawl Parse](https://firecrawl.dev/parse) API handles those.
6. Inside a Node, Python, or Rust codebase, prefer the library over shelling out: `@firecrawl/anydoc` on npm, `firecrawl-anydoc` on PyPI, `anydoc` on crates.io. Each exposes the same `to_markdown` / `toMarkdown` API.

## Hermes Deployment Notes

- Requires **Node 20+** and network access: the CLI is fetched on demand via `npx -y @firecrawl/anydoc`, no persistent install needed.
- The CLI is non-interactive (never prompts). Parse stderr for the single `anydoc: <message>` failure line.
- **Cross-platform invocation**: `npx` ships with Node on Linux, macOS, and Windows — the same command works everywhere. No bash scripts, no system packages, no compiled binaries to vendor.
- **Windows (PowerShell) differences**:
  - `<` input redirection is NOT supported in PowerShell. Read CSV from stdin via the pipeline instead:
    ```powershell
    Get-Content data.csv | npx -y @firecrawl/anydoc - --format csv
    ```
  - Quote paths with spaces: `npx -y @firecrawl/anydoc "C:\My Docs\report.docx" -o out.md`
  - `npx` resolves via `npx.cmd`; if you call from Python subprocess on Windows, pass `shell=False` with the full command list or use `npx.cmd`.
- Do not vendor the tool into the skill; keep the `npx -y` one-shot so the ported skill stays dependency-free.
- If Node is missing, install from https://nodejs.org (LTS) — no admin shell needed on any platform.

## Common Pitfalls

1. **Streaming an entire large document into context** — use `-o out.md` and read only the parts you need.
2. **CSV from stdin without `--format csv`** — content detection cannot work on stdin; you must pass the format explicitly.
3. **Scanned / image-only PDFs** — anydoc does no OCR; they exit 1 as unsupported. Use the hosted Firecrawl Parse API or the `ocr-and-documents` skill for those.
4. **Missing or wrong extension** — detection reads file content, not the name; pass `--format <name>` when the file can't be detected.
5. **Misreading exit codes** — 2 means usage error (check flags), 1 means conversion failure (one `anydoc:` line on stderr), 0 means success.
6. **Shelling out inside a codebase** — prefer the npm / PyPI / crates.io binding (`to_markdown`) over spawning the CLI.
7. **PowerShell `<` redirection** — bash-isms (`< file`, `$()`), `2>&1` order) don't map to PowerShell; use the pipeline form above.
8. **Hardcoded `/tmp` or `C:\` paths in scripts** — use `tempfile.gettempdir()` / `Path.home()` when wrapping anydoc in Python; never assume a temp path.

## Verification Checklist

- [ ] `npx -y @firecrawl/anydoc sample.docx` prints GFM markdown to stdout, exit 0
- [ ] `npx -y @firecrawl/anydoc sample.pdf -o out.md` writes a file
- [ ] CSV from stdin: `npx -y @firecrawl/anydoc - --format csv < data.csv` (bash/zsh) or `Get-Content data.csv | npx -y @firecrawl/anydoc - --format csv` (PowerShell)
- [ ] Failure path: unsupported input exits 1 with one `anydoc:` line on stderr
- [ ] Library binding preferred over CLI when inside a Node/Python/Rust codebase
- [ ] Frontmatter parses: `name`, `description` (≤1024 chars, "Use when ..." prefix), `version`, `author`, `license`, `platforms`, `metadata.hermes.{tags, related_skills}` all present
- [ ] No bash-only syntax in the doc (PowerShell equivalents given for `<` redirection)

## Related Skills

- `ocr-and-documents` — extracting text from PDFs/scans (pymupdf, marker-pdf); complementary for OCR needs anydoc can't cover
- `nano-pdf` — editing PDF text/typos via CLI
- `powerpoint` — creating/reading .pptx decks (pairs with anydoc for content extraction)
