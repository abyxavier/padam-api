Epic 3 (Dynamic AI Explanations) — ⬜ Not started. ExplanationService.explain_reason() is still a static f-string template, no LLM call.

Epic 4 (Backend Performance) — ⬜ Not started. No Redis/in-memory caching on /api/v1/recommend/, no background tasks, no global exception handler (still per-route try/except).

Epic 5 (UI Polish) — 🟡 Partially done. Themed layout and React Query exist; no framer-motion animations or skeleton loaders yet.