# English Volume 1 Implementation Plan

**Goal:** English main version of Data Science volume 1, beside a French version whose money is in $.
**Architecture:** folder move, then a self-contained English copy of the volume (own data generators, figures, build), translated chapter by chapter against a shared glossary.
**Tech stack:** Markdown, `build/fill.py` (runs code blocks), pandoc + xelatex.
**Spec:** `docs/superpowers/specs/2026-12-25-english-edition-design.md`

## Global constraints
- Same seeds, section numbers, exercise numbers and numerical results in both languages.
- No amount is converted; only the symbol changes.
- Prose dollar is `\$`; code dollar is plain; matplotlib text dollar is `\\$`; inside bash double quotes a dollar is escaped.
- Nothing is pushed before the author approves chapter 1.

## Review focus
- A stray `$` that turns prose into a formula: compare the count of math spans per file, French against English.
- Category order changed by translation (groupby, legends): compare numeric outputs, French against English.
- A section or exercise reference that points nowhere: every cited number exists in the target file.
- Accented French left in charts or tables: scan sources, then look at the PDF pages.
- Moved paths: README links resolve and scripts contain no `/volumes/`.

## Tasks
- [x] 1. Baseline `make check` on French volume 1, recorded before any change.
- [x] 2. Move `1-data-science/volumes/*` to `1-data-science/french/`; fix README, HANDOFF, BRIEF, tools and `build/gabarits` paths; `make check` gives the baseline result; commit.
- [x] 3. French volume 1: euro to dollar in sections, cahier, build; `make fill`, `make check`; commit.
- [x] 4. `english/GLOSSARY.md` and `english/volume-1-foundations/` skeleton: build scripts, data, styles, figure scripts, PDF settings in English; commit.
- [x] 5. Chapter 1 in English (book and exercise book); run, compare numbers with French, build a PDF, look at the pages; commit. **Stop: author review.**
- [ ] 6. Chapters 2 to 6, foreword, refresher, project and closing, one commit per chapter, same checks as task 5.
- [ ] 7. Full PDFs, English-first README, HANDOFF update, final checks, push.
