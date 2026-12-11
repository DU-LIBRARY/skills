# Project skills: kutub translation

These skills load automatically in any Claude Code session opened on this repo.
They live under `.claude/skills/`, outside the `higgsfield-*` folders, so they are
not part of the published Higgsfield plugin and CI does not validate them.

| Skill | Use | Source (MIT unless noted) |
|---|---|---|
| `kutub-translation` | Main entry point: Arabic/Urdu kutub → English, Urdu ↔ Arabic | Written for this repo; vendors `tarjumah/` from github.com/zain-zubair/tarjumah (MIT) |
| `bilingual-facing-pdf` | Original page beside its translation, page for page | github.com/rathawut/bilingual-facing-pdf (MIT; fonts are OFL) |
| `arabic-rtl-docs` | Correct right-to-left Word/PDF output, incl. Urdu Nastaliq | github.com/muhmoosa/claude-arabic-docs (MIT) |
| `rtl-text` | Rules and a checker for Arabic-script text | github.com/mohammad-abbasi-sh/bidi-skills (MIT) |
| `arabic-writing` | Natural, correct Arabic when translating into Arabic | github.com/ahmeddabak/claude-arabic-writing (MIT) |

Local changes to vendored code: `bilingual-facing-pdf/SKILL.md` paths point at this
repo; `kutub-translation/tarjumah/CLAUDE.md` renamed `OPERATING.md`; Tarjumah's model
defaults can be overridden with `TARJUMAH_MODEL`, `TARJUMAH_LONG_MODEL`,
`TARJUMAH_FAST_MODEL`.
