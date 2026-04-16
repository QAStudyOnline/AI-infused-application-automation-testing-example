---
name: Slides and Docs Plan
overview: Generate a self-contained HTML slide deck (reveal.js) for a 10-minute conference speech that walks through the AI-assisted development story captured in this repo's git history, plus create a comprehensive project README.md.
todos:
  - id: collect-stats
    content: Run git diff --shortstat commands for each step to get file/line counts for embedding in slides
    status: completed
  - id: create-slides
    content: Create slides/index.html with reveal.js CDN -- 8 sections, code snippets, architecture diagrams, diff stats, dark theme
    status: completed
  - id: create-readme
    content: Create README.md at project root with architecture, quick start, testing, makefile targets, and development story sections
    status: completed
  - id: verify-slides
    content: Open slides in browser to verify rendering and flow
    status: completed
isProject: false
---

# HTML Slides and Project Documentation Plan

## Part A: Git History Analysis

The repo has a **single linear git history** with 12 commits across 10 branches that tell a progressive development story:

```mermaid
flowchart LR
    c1["8af4b58\nInitial plan"] --> c2["8e6a44d\ninitial"]
    c2 --> c3["df9a3b4\n01_initplan"]
    c3 --> c4["42e37a0\nVibe coding done"]
    c4 --> c5["96d248c\nTool plan done"]
    c5 --> c6["110d45c\nTool implemented"]
    c6 --> c7["92a1bb9\nTest plan created"]
    c7 --> c8["f54b250\nTests + Makefile"]
    c8 --> c9["ffd26b7\nOpenAPI plan"]
    c9 --> c10["2caf503\nOpenAPI enriched"]
    c10 --> c11["f817971\nE2E tests done"]
    c11 --> c12["97a3025\nAllure + local LLM"]

    c3 -.- b1(["intro"])
    c4 -.- b2(["01_start_vibe_coding"])
    c5 -.- b3(["02_extend_agent_with_tool_plan"])
    c6 -.- b4(["02_weather_tool_implementation"])
    c7 -.- b5(["03_automation_in_action"])
    c8 -.- b6(["03_automation_in_action_impl"])
    c9 -.- b7(["04_external_integration_plan"])
    c10 -.- b8(["04_external_integration_impl"])
    c12 -.- b9(["05_end_to_end_Java_tests"])
    c12 -.- b10(["06_plan_of_demo HEAD"])
```

**Branch-to-step mapping:**

- `intro` -- Initial architecture plan (Cursor plan mode)
- `01_start_vibe_coding` -- Full microservice codebase generated from plan
- `02_extend_agent_with_tool_plan` / `02_weather_tool_implementation` -- Weather tool with LangChain agent
- `03_automation_in_action` / `03_automation_in_action_impl` -- 46 tests (unit, integration, DeepEval LLM-as-judge)
- `04_external_integration_plan` / `04_external_integration_impl` -- OpenAPI spec enrichment + Swagger UI
- `05_end_to_end_Java_tests` -- Java/Cucumber/Spring AI BDD + Allure reporting

---

## Part B: HTML Slide Deck (10-minute speech)

### Technology Choice

Use **reveal.js** CDN (no build step). Generate a single `slides/index.html` file.

### Slide Outline (target ~1 minute per section)

**Section 1: Title Slide (0:00-0:30)**
- Title: "Building AI Applications with AI: A Live Coding Journey"
- Subtitle: EPAM AI Conference, April 16, 2026
- Speaker: Yehor Maksymchuk

**Section 1.5: About Me (0:30-1:00)**
- Yehor Maksymchuk -- AI-Driven QA Architect, 10+ years in testing and automation
- Key focus: AI-assisted test automation, agentic workflows, validation of AI-generated code
- Tech: Java, Python, TypeScript | Playwright, Spring Boot | OpenAI, LangChain, Cursor IDE
- Links: [GitHub](https://github.com/YegorMaksymchuk) | [LinkedIn](https://www.linkedin.com/in/yegor-maksymchuk-271039240)
- Keep it brief -- one slide, photo/avatar optional, 3-4 bullet points max

**Section 2: The Challenge (1:00-2:00)**
- What we will build: Telegram Bot + LLM Agent + Weather Tool
- Architecture diagram (mermaid or embedded SVG from the plan)
- Stack: Python FastAPI, aiogram, LangChain, OpenAI SDK, Docker

**Section 3: Step 1 -- Vibe Coding (1:30-3:00)**
- Branch: `intro` -> `01_start_vibe_coding`
- Demo: from plan to running code in one prompt
- What was generated: 2 services, 30+ files, Docker Compose
- Command to show diff: `git diff intro..01_start_vibe_coding --stat`
- Key code snippets: `BaseLLMProvider` (strategy pattern), `docker-compose.yml`

**Section 4: Step 2 -- Tool Calling / Agent (3:00-4:30)**
- Branch: `02_extend_agent_with_tool_plan` -> `02_weather_tool_implementation`
- Plan mode -> implementation
- What changed: weather tool, LangChain AgentExecutor, system prompt
- Sequence diagram showing tool-calling flow
- Command: `git diff 01_start_vibe_coding..02_weather_tool_implementation --stat`

**Section 5: Step 3 -- Test Automation (4:30-6:00)**
- Branch: `03_automation_in_action` -> `03_automation_in_action_impl`
- 46 tests: unit (mocked), integration (TestClient), LLM-as-judge (DeepEval)
- Coverage report screenshot area
- Makefile targets: `make test`, `make test-unit`, `make test-llm`
- Command: `git diff 02_weather_tool_implementation..03_automation_in_action_impl --stat`

**Section 6: Step 4 -- API Contract (6:00-7:30)**
- Branch: `04_external_integration_plan` -> `04_external_integration_impl`
- OpenAPI enrichment, Swagger UI for demo
- Export static spec: `make openapi`
- Swagger UI: `make docs`
- Command: `git diff 03_automation_in_action_impl..04_external_integration_impl --stat`

**Section 7: Step 5 -- E2E BDD Testing (7:30-9:00)**
- Branch: `05_end_to_end_Java_tests`
- Java + Cucumber + Spring AI evaluators + Allure
- Cross-language testing: Python service tested by Java framework
- Feature file examples (Gherkin)
- Commands: `make test-e2e-openai`, `make allure-report`
- Command: `git diff 04_external_integration_impl..05_end_to_end_Java_tests --stat`

**Section 8: Closing (9:00-10:00)**
- Timeline: entire project built in ~1 day with AI assistance
- Key takeaways: plan-first approach, OOP principles, multi-language, testing at every level
- QR code or repo link

### Commands to Generate the Slides

```bash
# 1. Create slides directory
mkdir -p slides

# 2. Generate slides/index.html (will be created by Cursor agent)
#    Single self-contained HTML file using reveal.js CDN

# 3. Preview locally
open slides/index.html
# or
python3 -m http.server 8080 --directory slides
```

### Commands to Capture Demo Data for Slides

These commands produce the diff stats used in the slides:

```bash
# Step 1 stats
git diff intro..01_start_vibe_coding --stat
git diff intro..01_start_vibe_coding --shortstat

# Step 2 stats
git diff 01_start_vibe_coding..02_weather_tool_implementation --stat

# Step 3 stats
git diff 02_weather_tool_implementation..03_automation_in_action_impl --stat

# Step 4 stats
git diff 03_automation_in_action_impl..04_external_integration_impl --stat

# Step 5 stats
git diff 04_external_integration_impl..05_end_to_end_Java_tests --stat

# Full project stats
git log --oneline --all
cloc llm-agent-service/ telegram-bot-service/ e2e-tests/ --exclude-dir=target,.allure,__pycache__,reports
```

---

## Part C: Project Documentation (README.md)

Create a comprehensive `README.md` at the project root covering:

### Structure

1. **Project Overview** -- what it does, architecture diagram (mermaid)
2. **Architecture** -- 3-service diagram: Telegram Bot -> LLM Agent -> Local LLM, plus weather tool flow
3. **Tech Stack** -- Python 3.12, FastAPI, aiogram, LangChain, OpenAI SDK, Java 21, Spring AI, Cucumber, Allure
4. **Quick Start** -- prerequisites, `.env` setup, `make up`, test via Telegram
5. **Services**
   - `llm-agent-service/` -- endpoints, config, tool-calling
   - `telegram-bot-service/` -- commands, handlers
   - `e2e-tests/` -- Cucumber features, profiles
6. **API Reference** -- link to Swagger UI (`make docs`), link to `openapi.json`
7. **Testing**
   - Unit tests: `make test-unit`
   - LLM evaluation: `make test-llm`
   - E2E acceptance: `make test-e2e-openai` / `make test-e2e-local`
   - Allure report: `make allure-report`
8. **Makefile Targets** -- table of all `make` commands
9. **Development Story** -- git branch walkthrough (how the project was built step-by-step with AI)

### File to create/update

- [README.md](README.md) -- new file at project root (does not exist yet)

---

## Implementation Order

1. Run the git diff stat commands to collect numbers for slides
2. Create `slides/index.html` with reveal.js CDN
3. Create `README.md` at project root
4. Verify slides open correctly in browser
