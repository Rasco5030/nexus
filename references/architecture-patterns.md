# Architecture heuristics by domain

Inspiration, not templates. Derive the structure from the project's real needs; drop anything that does not apply; combine domains for multidisciplinary projects.
For an unanticipated domain, ask: what are the deliverables, who produces them, which parts change at different speeds, what must be validated, and by whom? Then structure around that.

## Universal questions
- **Deliverables**: where does the "product" live, versus working material?
- **Sources vs outputs**: keep raw inputs (assets, data, research notes) apart from generated outputs (builds, exports, reports).
- **Reference vs working docs**: specs and guidelines (stable) vs notes and drafts (volatile).
- **Validation**: tests, review checklists, playtests, user interviews, metrics: where are the criteria and results kept?

## Video game
Typical domains: game design (GDD split by system: core loop, controls, progression, economy, levels), narrative, art and audio (style guide, asset pipeline with raw vs exported), code (by engine conventions), level design, playtesting (sessions, feedback, metrics), build and release.
Typical modules: core gameplay, player/controls, levels/content, UI/HUD, save system, audio, economy/progression.
Key decisions: engine, target platforms, art style, scope of the vertical slice.
Risks: scope creep, fun not validated early → put a playable prototype first in the roadmap.

## Software / application
Typical domains: product (requirements, user stories), architecture (overview, data model, API contracts), source code (by the framework's conventions: do not invent a layout that fights the framework), tests, ops (CI, deployment, environments), docs (user, dev).
Modules map to bounded contexts or services with API/data contracts (`provides: [orders-api@1]`).
Key decisions: language/framework, data storage, hosting, auth.
Validation: automated tests and CI; record the commands in the CLAUDE.md block.

## Website
Content (pages, copy), design (style guide, components), code (framework conventions), SEO/analytics, deployment. Often no modules: a small site needs STATE + a few docs.

## Business / entrepreneurial project
Typical domains: strategy (vision, positioning, business model), market (research, competitors, personas), offer (product/service, pricing), go-to-market (marketing, sales, channels), operations, finance (budget, forecasts: figures in spreadsheets, decisions in NEXUS), legal/admin, roadmap and milestones.
Modules: often per workstream (offer, acquisition, operations…), each with measurable validation criteria (KPIs).
Key decisions: target segment, business model, pricing, legal structure. **Financial commitments always need approval.**

## Research / analysis
Question and hypotheses, sources (bibliography, raw data, read-only), methods, analyses (notebooks/scripts), findings (with confidence level), deliverables (report, slides). Record abandoned hypotheses: they are valuable history.

## Creative (writing, video, music, design)
Concept and references (moodboard, tone), production by unit (chapters, scenes, tracks, shots), assets (raw vs final), review and versions, distribution. Contracts can be a style bible or a character sheet that other units must respect.

## Automation / systems
Inventory of systems and triggers, workflows (one doc per flow: trigger → steps → outputs → failure handling), credentials **by reference only** (never values), monitoring and logs, runbooks.

## Multidisciplinary
Top-level folders by domain, one PROJECT.md for the shared vision, modules for the cross-domain contracts (for example the game's art style guide consumed by both marketing and art production).
