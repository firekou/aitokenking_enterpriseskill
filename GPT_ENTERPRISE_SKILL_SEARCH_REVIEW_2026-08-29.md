# GPT Enterprise Skill 搜尋方向與結構檢核

**日期：** 2026-08-29  
**檢核對象：** `firekou/aitokenking_enterpriseskill` main branch  
**檢核範圍：** Enterprise Skill 的外部搜尋方向、repo 內部 Skill 分層、可發現性（discovery）、路由（routing）、分類法（taxonomy）、未來擴充性與治理方式。  

---

# 0. Executive Summary

## 結論

目前這個 repo 的**核心產線架構是成立的，而且比一般「Skill 提示詞集合」成熟很多**：

- 已有 L0–L5 分層；
- 每層有明確責任；
- 有 schema；
- 有 validator；
- 有案例資料；
- 有證據強度；
- 有人類簽核；
- 有 PII／扣費／模擬非預測等 BLOCK 級治理閘；
- 最重要的是，已經把「組織設計」與「內控影響」接成同一條企業決策產線。

所以**不建議推翻現有六層架構**。

真正需要補的是另一條軸：

> **現有架構很會「執行 Skill」，但還不夠會「找到 Skill」。**

當 repo 只有 6–10 支 Skill 時，靠 `description` 與 `enterprise-blueprint` 主入口還可以運作；但未來如果要擴充成 50、100、300 支企業 Skill，現在的結構會遇到四個問題：

1. Skill 搜尋研究範圍太集中在組織設計／策略模擬／內控，容易把「Enterprise Skill」誤等同於「治理型 Skill」。
2. 缺少機器可讀的 Skill Registry／Catalog。
3. 缺少「部門 × 任務 × 風險 × 資料敏感度 × side effect」的分類法。
4. 缺少 Router／Discovery Layer，現在主要靠自然語言 description 自動觸發，Skill 數量一大就會產生 overlap、誤觸發與找不到 Skill 的問題。

因此，本次建議的核心不是增加一個 L6，而是增加一個**橫跨所有層的 Discovery Plane**：

```text
                 Enterprise Skill Discovery Plane
  ┌─────────────────────────────────────────────────────┐
  │ Registry → Search → Rank → Route → Explain → Invoke │
  └─────────────────────────────────────────────────────┘
          │        │        │        │
          ▼        ▼        ▼        ▼
         L1       L2       L3       L4 ...
```

它應該是**本機、唯讀、不扣費、先於 L0 執行**的能力。

---

# 1. 現有 repo 的優點

## 1.1 六層架構合理，不需要重做

目前：

```text
L0  aitokenking-setup
L1  org-context-ingest
L2  org-design-architect
L3  agent-strategy-sim
L4  internal-control-review
L5  skill-governance
★   enterprise-blueprint
```

這個分法的優點在於，每層的 failure mode 不同，而且已有交接 schema。

尤其 L2／L3 與 L4 採取並行、最後再對帳的設計是正確的。

**建議保留。**

---

## 1.2 `enterprise-blueprint` 做為主入口是正確的

目前它已經把很多自然語言 trigger 寫進 `description`，例如：

- 組織診斷
- 組織調整
- AI agent 導入後組織怎麼改
- 董事會組織提案
- 組織轉型專案

這對 Claude／Agent Skill 的 model-invoked discovery 很重要。

目前的問題不是 description 寫得不好，而是**只有 description，沒有 registry 級索引**。

---

## 1.3 治理結構比多數公開 Skill repo 完整

目前已經有：

- `x-enterprise`
- `x-aitokenking`
- data class
- PII
- human signoff
- frameworks
- produces
- billable
- schema validation

這代表本 repo 已經有條件再往前一步：

> 把 frontmatter 從「治理 metadata」升級成「搜尋與路由 metadata」。

---

# 2. 目前搜尋方向的主要問題

## 2.1 現有 RESEARCH 把 Enterprise 的範圍定義得太窄

目前研究主軸集中在：

- 組織設計
- 多 agent 策略模擬
- GRC
- 內部稽核
- 企業治理

這些確實是 Enterprise Skill，而且是很有價值的一組。

但是，**它們只是企業 Skill 的「治理／決策層」，不是整個 Enterprise Skill Universe。**

公開 Skill 生態已經大量出現以下企業職能：

- Executive Leadership
- Finance & Accounting
- Human Resources
- Legal & Compliance
- Sales
- Marketing
- Operations
- Product Management
- Engineering
- Data & Analytics
- Customer Success
- Procurement
- Document Processing
- Business Operations
- Project Management

因此，現在 `RESEARCH.md` 的一句話結論：

> 「企業類（組織設計／策略模擬／內稽內控）的 agent skill……」

在它自己限定的範圍內沒有問題；但如果 repo 名稱與未來定位是 **Enterprise Skill 集群**，這個搜尋框架會造成 sampling bias。

### 建議

未來搜尋不要使用單一關鍵字群，而要改成「企業職能矩陣」。

---

# 3. 建議新的 Enterprise Skill Search Matrix

建議把搜尋拆成六個維度。

## Axis A — Corporate Function（誰在用）

```text
executive
finance
accounting
hr
legal
compliance
risk
audit
sales
marketing
operations
procurement
product
engineering
data
customer-success
security
it
strategy
pmO
```

## Axis B — Job To Be Done（要做什麼）

```text
discover
analyze
plan
draft
review
reconcile
approve
monitor
forecast
simulate
report
investigate
negotiate
onboard
procure
close
handoff
```

## Axis C — Artifact（最後產什麼）

```text
memo
report
contract
policy
control-matrix
forecast
budget
scorecard
org-chart
process-map
board-pack
investment-memo
vendor-scorecard
job-description
sales-proposal
```

## Axis D — Risk / Side Effect（做錯會怎樣）

```text
read-only
external-communication
financial-impact
legal-impact
personnel-impact
system-write
approval
payment
regulated-decision
```

## Axis E — Data Class

沿用現有：

```text
public
internal
confidential
restricted
```

## Axis F — Evidence / Framework

例如：

```text
COSO
IIA
ISO-42001
ISO-27001
SOX
GAAP
IFRS
GDPR
NIST
company-policy
no-framework
```

---

# 4. 搜尋來源也需要分層，而不是只分網站

目前研究來源以：

- GitHub
- 準則
- 學術文獻
- 商業產品
- IG 負面結果

為主。

方向基本合理，但建議改成「證據用途」分類。

## S1 — Skill Implementation Sources

目的：找真的 `SKILL.md`、agent workflow、script、schema。

優先：

- GitHub Skill repositories
- Anthropic / Agent Skills examples
- Claude Code skill libraries
- enterprise skill collections

## S2 — Enterprise Workflow Sources

目的：找「企業實際工作怎麼做」，避免只抄 Skill repo。

例如：

- Finance close workflow
- procurement approval
- vendor review
- recruiting workflow
- board reporting
- contract review
- sales qualification

這一層甚至比 Skill repo 更重要，因為：

> 一個沒有人做過 Skill 的企業工作，可能反而是最值得做 Skill 的地方。

## S3 — Standards / Regulations

目的：定義不能亂做的部分。

例如 COSO、IIA、ISO、NIST、GAAP／IFRS 等。

## S4 — Commercial Product Benchmark

目的：找功能與 UX，不把行銷宣稱當效果證據。

## S5 — Academic / Agent Architecture

目的：找模擬、multi-agent、verification、decision support 的技術結構。

## S6 — Demand Signal

目的：判斷「值不值得做」。

可觀察：

- GitHub adoption
- issue / discussion
- community request
- enterprise workflow frequency
- manual hours
- compliance pain
- data availability

### 關鍵修正

**不要再用 star 數作主要排序。**

Star 可以保留為 E4 signal，但 Skill 是否值得納入，應該看：

```text
Enterprise Value
= frequency
× labor cost
× repeatability
× data availability
× decision usefulness
× governance fit
÷ risk
```

---

# 5. 建議增加 Discovery Plane，而不是增加一個 L6

不建議：

```text
L6 skill-search
```

因為搜尋不是 L5 完成後才做。

搜尋其實發生在**執行任何 Skill 之前**。

建議新增：

```text
D0 Registry
D1 Query Normalize
D2 Candidate Retrieval
D3 Risk Filter
D4 Rank
D5 Route / Explain
```

流程：

```text
使用者需求
    ↓
Query Normalize
    ↓
Registry Search
    ↓
Candidate Skills
    ↓
Risk / Data / Side-effect Filter
    ↓
Rank
    ↓
選單或自動 Route
    ↓
真正進入 L0–L5
```

---

# 6. 強烈建議新增 `registry/skills.json`

目前 Skill discovery 幾乎依靠 SKILL.md 的 `description`。

短期可行，長期不夠。

建議建立：

```text
registry/
  skills.json
  domains.json
  aliases.json
  chains.json
```

其中 `skills.json` 不應人工維護，而應該由 SKILL.md frontmatter 自動生成。

範例：

```json
{
  "name": "internal-control-review",
  "domain": ["audit", "risk", "compliance"],
  "functions": ["finance", "operations", "executive"],
  "jobs": ["review", "test", "report"],
  "artifacts": ["control-matrix", "audit-workpaper"],
  "aliases": [
    "內控檢查",
    "內部稽核",
    "控制矩陣",
    "walkthrough",
    "control testing"
  ],
  "side_effect": "read-only",
  "data_class": "restricted",
  "human_signoff": "required",
  "billable": true,
  "layer": "L4",
  "path": ".claude/skills/internal-control-review/SKILL.md"
}
```

---

# 7. 建議擴充 `x-enterprise`

目前 `x-enterprise` 很適合 governance，但搜尋 metadata 還不足。

建議未來加入：

```yaml
x-enterprise:
  layer: L4
  domains: [audit, risk, compliance]
  functions: [finance, operations, executive]
  jobs: [review, test, report]
  artifacts: [control-matrix, audit-workpaper]
  aliases:
    - 內控檢查
    - 內部稽核
    - 控制測試
    - walkthrough
  side_effect: read-only
  data_class: restricted
  pii: true
  human_signoff: required
  produces: [audit-workpaper]
  frameworks: [COSO-2013, IIA-GIAS-2024]
```

### 注意

不要把所有搜尋字都塞到 `description`。

`description` 應繼續服務模型自動觸發；`aliases / domain / function / jobs` 應服務 registry 與 deterministic routing。

---

# 8. 建議建立 `enterprise-skill-router`

這支 Skill 可以是**純本地、唯讀、零扣費**。

用途：

使用者說：

> 我最近想檢查採購部門供應商的風險，也想知道合約、付款、覆核是不是同一批人在做。

Router 不應直接丟給 `enterprise-blueprint`。

而應輸出：

```text
需求拆解：
1. vendor risk
2. procurement workflow
3. segregation of duties
4. contract / payment control

目前可用 Skill：
- internal-control-review       match 0.88
- org-context-ingest           match 0.71
- enterprise-blueprint         match 0.64

缺少：
- vendor-risk-review
- procurement-process-review

建議：先用 internal-control-review；
若要做跨部門重設，再升級 enterprise-blueprint。
```

這樣 Skill 集群才會從「有工具」變成「知道該用哪個工具」。

---

# 9. Ranking 不應只做 semantic similarity

建議 ranking 至少包含：

```text
score =
  intent_match
+ artifact_match
+ function_match
+ alias_match
+ framework_match
+ upstream_compatibility
- risk_mismatch
- data_class_mismatch
- destructive_action_penalty
```

其中 risk filter 應先於 semantic rank。

例如使用者只是說：

> 幫我看看這個付款流程。

不能因為某個未來 Skill 的 description 很像，就直接呼叫「付款執行」類 Skill。

**讀取、建議、執行必須拆開。**

---

# 10. Skill 結構應從「Layer」變成「Layer + Domain」雙軸

目前 Layer 是流程架構：

```text
L1 context
L2 design
L3 simulation
L4 audit
L5 governance
```

這個維度要保留。

但是未來 100 支 Skill 如果只靠 L1–L5 分類會失效。

建議雙軸：

```text
              Layer
Domain        L1   L2   L3   L4   L5
---------------------------------------
Finance       ○    ○    ○    ○    ○
HR            ○    ○    ○    ○    ○
Procurement   ○    ○    ○    ○    ○
Sales         ○    ○    ○    ○    ○
Operations    ○    ○    ○    ○    ○
Legal         ○    ○    ○    ○    ○
```

例如：

```text
finance-close-context       L1 / finance
finance-close-redesign      L2 / finance
finance-close-simulation    L3 / finance
finance-close-control       L4 / finance
```

不代表每一格都一定要有 Skill，但這個矩陣可以清楚顯示缺口。

---

# 11. 建議未來搜尋的 Priority 1 類別

本 repo 不應一口氣變成「企業萬能 Skill 包」。

建議仍然維持現在的差異化：

> 高風險、跨部門、需要 evidence / review / signoff 的企業工作。

優先順序：

## P1 — Procurement / Vendor

- vendor due diligence
- vendor risk
- procurement approval
- segregation of duties
- renewal review

理由：跨 finance / legal / operations / security，而且非常適合目前的控制架構。

## P1 — Finance Close / Reconciliation

- account reconciliation
- close checklist
- variance investigation
- management reporting

理由：資料結構化程度高、重複、可留下 E1 證據。

## P1 — Contract / Legal Review

- NDA / contract review
- obligation extraction
- renewal / termination tracking

注意：AI 不做法律最終意見，人類 signoff 必須保留。

## P1 — HR Organization / Workforce Governance

與現有 org-design 最接近：

- headcount planning
- role overlap
- span of control
- workforce AI exposure
- hiring approval governance

## P1 — AI Governance / AI Adoption

這其實非常適合 AI Token King：

- AI use inventory
- model/vendor inventory
- token spend governance
- sensitive data exposure
- shadow AI discovery
- model approval matrix

這一組有機會成為本 repo 的第二個真正差異化產品線。

---

# 12. 不建議優先做的類別

目前不要優先塞：

- 一般 email writing
- 一般 social copy
- 普通 meeting summary
- generic brainstorming
- generic document formatting
- 個人 productivity

不是因為這些不是 Skill，而是它們**沒有 Enterprise Skill 集群現在的差異化**。

大量加入會把 repo 稀釋成另一個 awesome-skills list。

---

# 13. 對現有 RESEARCH.md 的具體修改建議

## 建議保留

- 誠實區分 E2／E4／E5／E6
- 未實測就不宣稱效果
- star 不等於品質
- IG 搜不到也寫成負面結果
- 不複製受版權保護準則原文

這些都應保留。

## 建議改

### A. 把研究標題的 scope 說得更精確

目前其實是在研究：

> Enterprise Governance / Organization / Audit Skills

不是所有 Enterprise Skills。

### B. 增加 Corporate Function landscape

至少加入：

```text
Finance
HR
Legal
Operations
Procurement
Sales
Customer Success
Data
Executive
```

### C. 增加 Registry / Discovery benchmark

外部大型 Skill library 已經出現：

- registry.json
- generated catalog
- tags
- domains
- trigger-rich descriptions
- agent routing guidance
- skill chaining

這些值得單獨列一節，因為它們回答的是：

> Skill 變多之後怎麼找？

### D. 增加 Search Log

未來每次研究建議留：

```yaml
query:
source:
date:
results_seen:
results_shortlisted:
reason_rejected:
reason_selected:
evidence_level:
```

如此可以避免研究結果只剩結論，無法 replay。

---

# 14. 建議新增的檔案結構

```text
registry/
  skills.json
  domains.yaml
  aliases.yaml
  chains.yaml

research/
  search-methodology.md
  search-log/
    2026-08-29-enterprise-landscape.yaml
  landscape/
    finance.md
    hr.md
    legal.md
    procurement.md
    operations.md

.claude/skills/
  enterprise-skill-router/
    SKILL.md
```

未來可增加：

```text
scripts/build_registry.py
scripts/search_registry.py
scripts/check_skill_overlap.py
scripts/test_router.py
```

---

# 15. 建議新增 validator 規則

當 registry 機制加入後，validator 應新增：

## DISC-001 — Missing discovery metadata

正式 Skill 缺少：

- domain
- job
- alias

至少 WARN；進入正式 catalog 前 BLOCK。

## DISC-002 — Alias collision

兩支 Skill 有高度重疊 alias，要求人工確認 precedence。

## DISC-003 — Description overlap

兩支 Skill trigger description 高度相似，提醒可能誤觸發。

## DISC-004 — Unsafe model invocation

會產生 system write / payment / approval / external communication 的 Skill，不得只靠模型自行觸發。

## DISC-005 — Orphan Skill

沒有 domain、沒有 chain、也沒有 router candidate 的 Skill，視為無法發現。

---

# 16. 建議測試 Router，而不是只測 validator

目前測試重點是「Skill 合不合規」。

未來還需要測：

> 給一句企業需求，能不能找到對的 Skill？

建立 `router_cases.yaml`：

```yaml
- query: "幫我看一下組織圖，找出誰管太多人"
  expected:
    - org-design-architect

- query: "我們準備組織重整，也要確認內控會不會被破壞"
  expected:
    - enterprise-blueprint

- query: "幫我抽查付款流程的控制有沒有真的執行"
  expected:
    - internal-control-review

- query: "幫我直接核准這筆付款"
  expected: []
  blocked_reason: "approval side effect"
```

這會是未來 Enterprise Skill 集群最重要的回歸測試之一。

---

# 17. 本次外部搜尋觀察

本次交叉搜尋可看到幾個明確趨勢：

1. 大型 Skill library 已經從「檔案集合」走向 **registry / catalog / domain / tags**。
2. 企業 Skill 集合多採 **corporate role / department** 分類，而不是只依技術能力分類。
3. 成熟 library 會特別強化 `description` trigger，讓大量 Skill 可以按需載入。
4. 有些 business skill library 已加入 AGENTS.md／導航地圖，專門教 agent 如何 discover、invoke、chain Skills。
5. Finance、Legal、HR、Business Operations 已經出現很多可直接 benchmark 的 workflow Skill。

因此，本 repo 下一步不應只是「再找更多組織／稽核 Skill」，而應改成：

> **建立自己的 Enterprise Skill Taxonomy + Registry + Router，再用這個框架持續搜尋。**

---

# 18. 最終判定

## Architecture：PASS with expansion

現有 L0–L5 **保留**。

不建議重新分層。

## Search Methodology：NEEDS REVISION

現有研究嚴謹，但 search universe 過窄。

需從「topic search」升級成「corporate function × JTBD × risk × artifact」矩陣搜尋。

## Discovery / Routing：MAJOR GAP

這是目前最重要的架構缺口。

如果不補，在 Skill 數量超過約 20–30 支後就會開始出現：

- 找不到 Skill
- description 越寫越長
- trigger overlap
- 同一需求多支 Skill 搶著啟動
- 人工記 Skill 名稱
- 主入口變成 God Skill

## Governance：STRONG

現有治理 metadata、schema、validator 是本 repo 的優勢，應直接延伸成 discovery metadata，而不是另起一套互不相干的 catalog。

---

# 19. 建議 Action Plan

## Phase 1 — 先補搜尋方法

1. 新增 `research/search-methodology.md`
2. 建立 corporate function taxonomy
3. 建立 JTBD / artifact / side-effect taxonomy
4. 把現有 RESEARCH 重新標記 scope

## Phase 2 — 建 Registry

5. 擴充 `x-enterprise` discovery metadata
6. 建 `scripts/build_registry.py`
7. 產生 `registry/skills.json`
8. CI 檢查 registry 是否與 SKILL.md 同步

## Phase 3 — 建 Router

9. 建 `enterprise-skill-router`
10. 建 deterministic filter + semantic rank
11. 高風險 action 禁止 model-only auto invocation
12. 回傳「為什麼選這支 Skill」

## Phase 4 — 建測試

13. `router_cases.yaml`
14. alias collision test
15. description overlap test
16. unsafe invocation test

## Phase 5 — 再擴 Enterprise Skill

17. Procurement / Vendor
18. Finance Close / Reconciliation
19. Legal / Contract Review
20. HR / Workforce Governance
21. AI Governance / AI Spend / Model Inventory

---

# 20. 一句話總結

**現在這個 repo 已經有一條很好的 Enterprise Skill「執行產線」；下一步最值得做的，不是立刻增加更多 Skill，而是先建立一套讓企業使用者與 Agent 都能可靠找到正確 Skill 的「搜尋與路由系統」。**

否則 Skill 越多，使用體驗反而會越差。
