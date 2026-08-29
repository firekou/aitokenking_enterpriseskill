# 企業 Skill 選型研究 —— 我們抄了誰，以及為什麼有些不抄

**調查日：** 2026-08-29　**調查人：** Enterprise 集群建置
**方法：** GitHub Search API（star 數為當日實查）＋ Web 搜尋 ＋ 逐一讀取候選 repo 的結構
**證據強度：** star 數與 repo 結構為 **E4 平台訊號**；各 repo 的自我效果宣稱為 **E6**。
**★ 本研究未實測任何一支候選 skill。以下沒有一句是「它好不好用」的結論。**

---

## §1 一句話結論

**企業類（組織設計／策略模擬／內稽內控）的 agent skill，目前是一個「有需求、有零件、但沒有產線」的領域。**

具體證據：

| 類別 | 最高星數 | 代表 |
|---|---|---|
| 泛用 skill 精選集 | **73,831** | ComposioHQ/awesome-claude-skills |
| 多 agent 模擬框架（學術／通用） | **34,142** | OpenBMB/ChatDev |
| 生成式 agent 社會模擬 | **22,013** | joonspk-research/generative_agents |
| **企業 GRC／合規 skill** | **859** | Sushegaad/Claude-Skills-Governance-Risk-and-Compliance |
| **內部稽核專用 skill** | **0–2** | Harbor-View/Internal-Audit-AI-Skills 等 |

**差兩個數量級。** 而且差距不是出在「有沒有人做」——內部稽核那幾個 repo 的**內容品質相當高**，
是出在**沒有人把它做成一條有交接契約、有檢核、有證據強度標記的產線**。

**這就是本集群要補的位置。**

---

## §2 逐一檢視（含我們抄了什麼）

### ① Sushegaad/Claude-Skills-Governance-Risk-and-Compliance　★859

**是什麼：** ISO 27001／SOC 2／FedRAMP／GDPR／HIPAA／NIST CSF／PCI DSS／EU AI Act／
ISO 42001／DORA／CSRD／DPDPA／CMMC 2.0／SWIFT CSP 等框架的合規 skill 包。
每個框架一個資料夾，打包成 `.skill` 檔，內含 SKILL.md ＋ 漸進揭露的參考文件。

**我們抄了：**
- **一框架一資料夾 ＋ 漸進揭露**的組織方式（大型參考資料不塞進主 SKILL.md）。
- `frameworks` 欄位的概念——**導入方在法遵審查時第一個問的就是「你依據哪個準則」**。

**我們刻意沒抄：**
- **它的 benchmark 宣稱。** repo 描述寫「93% vs 79%」，README 內文寫「93% vs 74%」，
  同一份文件兩個基準線。方法是 165 個測試案例、827 條斷言、由 agent 自評。
  **這是一個很好的教材：一個沒有第三方驗證、且自己前後不一致的數字，
  在企業採購審查裡會變成扣分項而不是加分項。**
- 因此本集群的立場是：**不放任何未經第三方驗證的效能數字**，
  而不是放一個比它更好看的數字。（見 `CLAUDE.md` 鐵律 10）

**證據強度：** 結構 E4（實際讀取）／效果宣稱 E6（自評，且內部不一致）。

---

### ② Harbor-View/Internal-Audit-AI-Skills　★0

**是什麼：** 12 個內部稽核實務 use case 的提示模板，其中 1 個是多 agent 工作流。
星數是 0，**但這是整個調查裡實務密度最高的一份。**

12 個 use case：風險評估深度研究、稽核範圍與工時估算（多 agent）、
PBC 索取清單生成、走查逐字稿轉底稿、全母體測試與例外篩選、跨稽核案件的樣態辨識、
**稽核委員會 dry-run**、複製資深覆核人的修改風格、白話轉 SQL/Python、
招募盡職調查、閃卡生成、新人 onboarding Q&A。

**我們抄了：**
- **「稽核委員會 dry-run」這個點子，並把它擴大成整個 L3。**
  這是本次調查最有價值的單一發現：
  **把「模擬決策者會怎麼問」當成一個獨立的、值得做成產線一層的動作。**
  本集群的 `/agent-strategy-sim` 路線 A 直接源自這裡。
- **「走查逐字稿 → 底稿」**進了 L1 路線 C 與 L4 路線 B。
- **「全母體測試與例外篩選」**進了 L4 路線 C 的母體完整性紀律。

**我們加了它沒有的：**
- 它是**提示模板集**，沒有層間交接契約、沒有 schema、沒有檢核器。
  「複製貼上到 ChatGPT」是它的使用方式。
- **它沒有處理個資。** 走查逐字稿與抽樣單據上全是名字，而模板裡沒有去識別化步驟。
  **這是我們把閘② 做成 BLOCK 級的直接原因。**
- 它也沒有「AI 不出具稽核意見」的界線。**這是閘③ 的直接原因。**

**證據強度：** E4（實際讀取 repo 結構與 use case 清單）。

---

### ③ takusaotome/claude-skills-library — internal-audit-assistant

**是什麼：** 對齊 IIA 國際準則的內部稽核助理 skill，
六階段流程（風險評估 → 稽核規劃 → 程式開發 → 執地執行 → 缺失發展 → CAR 追蹤），
附 `risk_scorer.py`、`car_tracker.py`，references 目錄含 IIA 準則摘要與抽樣指引。

**我們抄了：**
- **缺失用 4C 結構**（Condition／Criteria／Cause／Effect）——已寫進
  `schemas/control-finding.schema.yaml`。
- **CAR（改善追蹤）生命週期**——同上，`findings[].car`。
- **references 目錄放準則摘要**的做法——但見下方「刻意沒抄」。

**我們刻意沒抄：**
- **不在 repo 內重製準則原文或大段摘要。** 準則有著作權，
  而一個要被企業採購的開源專案，不應該把授權問題留給導入方。
  本集群只引用**條號與要求要旨**（見 `CONTRIBUTING.md` §來源紀律）。
- 它的 `rating` 由流程產生。**我們改成 `proposed_rating`，定級由覆核人決定。**

**證據強度：** E4（讀取其公開文件頁）。

---

### ④ joonspk-research/generative_agents　★22,013 ／ OpenBMB/ChatDev　★34,142

**是什麼：** 前者是史丹佛「生成式 agent 小鎮」，多 agent 社會模擬的原型；
後者是用多 agent 扮演軟體公司各職能（CEO／CTO／programmer／tester）跑完開發流程。

**我們抄了：**
- **「用 agent 扮演組織角色」這個核心構想的可行性證明。**
  這兩個 repo 加起來 5.6 萬顆星，證明的是**這個做法有人真的在用**，
  而不是證明它準。
- ChatDev 的**角色化分工**進了 L3 的 `roster[]` 設計。

**我們刻意沒抄：**
- **它們都是單一模型跑所有角色。** 這是它們作為研究原型完全合理的選擇，
  但放進企業決策場景會產生本集群 §0.1 講的三個問題（太快收斂、共同盲點、
  語氣多元而實質一致）。
- **這個差異就是本集群 L3 要求跨供應商的由來，也是閘道在 L3 的結構性理由。**

**證據強度：** E4（star 數與 repo 描述）。

---

### ⑤ 學術文獻（E2 級的少數幾筆）

| 文獻 | 貢獻 | 我們用在哪 |
|---|---|---|
| **WarAgent**（arXiv 2311.17227） | LLM 多 agent 模擬歷史戰爭決策 | L3 路線 C 賽局推演的先例 |
| **BusiAgent**（arXiv 2508.15447） | 企業環境的多 agent 決策框架，含層級式賽局 | L3 角色 mandate 設計 |
| **LLM Multi-Agent for Digital Twin Parametrization**（arXiv 2405.18092） | 觀察／推理／決策／彙總的角色分工 | L3 回合結構 |
| **IIA 全球內部稽核準則（2024）** | 2025-01-09 生效，15 項指導原則 | L4 的準則依據；**★ 只引用不重製** |
| **三道防線模式（2020）** | 治理角色分工 | L1／L2 的獨立性判準 |

**⚠️ 這些是 E2（文獻原文），不是 E1。**
它們證明「有人研究過這個方向」，不證明「這個做法在你公司會有效」。

---

### ⑥ 商業組織設計工具（Functionly／OrgTool／ChartHop 等）

**是什麼：** AI 輔助的組織設計與人力規劃 SaaS，功能含角色地圖、
職掌重疊與空隙偵測、控制幅度分析、情境比較、繼任規劃、**AI 曝險（AI exposure）評估**。

**我們抄了：**
- **控制幅度（span of control）分析**進了 L2 路線 B。
- **職掌重疊與空隙**進了 L2 路線 C。
- **`ai_exposure` 欄位**進了 `schemas/org-context.schema.yaml`——
  但我們規定**填「未評估」比填 0 誠實**。

**我們刻意沒抄：**
- 它們都是封閉 SaaS，資料要上傳到對方平台。
  **本集群的整條產線可以在你自己的機器上跑，資料要不要出去、出去哪些，是你決定的。**

**證據強度：** E4（產品頁與第三方評測文章，未實際使用）。

---

### ⑦ Instagram（IG）—— ★ 誠實的負面結論

**要求裡有一項是從 IG 找熱門企業 skill。我們找了，結果是：沒有可用的來源。**

搜到的中文 IG 內容集中在**演算法解析、觸及率、內容排程**這類社群經營主題；
「企業組織設計」「內稽內控」「虛擬 agent 策略模擬」在 IG 上**沒有形成可辨識的內容聚落**。

**這不是搜尋失敗，這是一個有意義的發現：**
IG 的內容形態（15–60 秒短影音）與這三個題目的性質不相容——
**一個要簽名負責、要引用條號、要留底稿的東西，做不成一支 Reel。**
Media House 集群從 IG 取材是對的，Enterprise 集群不應該。

**因此本集群的取材來源刻意限定為：GitHub repo（E4）＋ 準則原文（E2）＋ 學術文獻（E2）。**

**證據強度：** E4（搜尋結果為空的觀察）。**這一節寫出來，是因為「找過但沒有」
與「沒去找」在報告上長得一模一樣，而它們是兩件完全不同的事。**

---

## §3 選型判定：本集群的差異化在哪

| 別人已經做得很好的 | 本集群沒有重做 |
|---|---|
| 合規框架的知識密度（GRC repo） | 我們不做框架知識庫，我們做產線 |
| 稽核 use case 的實務感（Harbor-View） | 我們直接引用它的點子並標明出處 |
| 多 agent 模擬的技術可行性（ChatDev／generative_agents） | 我們不重寫框架 |

| 沒有人做的 | 本集群做了 |
|---|---|
| **層間交接契約與 schema** | 5 份 schema，任一層可單獨重跑 |
| **會擋 PR 的檢核器** | `validate_skill.py`，四道閘 BLOCK 級 |
| **證據強度標記制度** | E1–E6，訪談固定 E6、模擬固定 E5 |
| **去識別化做成硬性閘** | `ENT-PII`，`pii: true` 無去識別化章節即 BLOCK |
| **「AI 不出具稽核意見」做成硬性閘** | `ENT-SIGN`，欄位命名為 `proposed_rating` |
| **跨供應商模擬的結構性要求** | `roster[].vendor` 必填，同家不算互審 |
| **★ 組織設計與內控的對帳表** | L2 `control_impact` × L4 控制點，藍圖書 ⑦ |

**最後一項是本集群真正的主張。**
組織設計方案與內控控制矩陣在多數公司是兩個互不通氣的專案，
**而合併兩個部門的那一頁投影片，同時也是把「編製」與「覆核」交到同一個人手上的那一頁。**
沒有任何一個候選 repo 處理這件事。

---

## §4 這份研究的缺口（不得隱藏）

1. **未實測任何一支候選 skill。** 全部結論建立在 repo 結構與文件閱讀上（E4）。
   **「它們好不好用」這個問題，本研究沒有回答，也沒有假裝回答。**
2. **GitHub Search 有召回率限制。** 多字詞查詢在無精確匹配時會回 0 筆——
   本研究已用多組關鍵字交叉查詢，但**不能宣稱窮盡**。
3. **star 數是 2026-08-29 當日快照，且 star 數不等於品質。**
   Harbor-View 那份 0 星的 repo，實務密度高於 859 星的那份。
4. **未涵蓋封閉生態系。** 企業內部自建的 skill、顧問公司的內部工具、
   付費平台上的 skill，在公開搜尋裡看不到。**這可能是最大的一塊，而我們看不到它。**
5. **各國法遵差異未評估。** 見缺口 ES-G5。

---

## §5 來源清單

**GitHub（star 數為 2026-08-29 實查）：**
- https://github.com/Sushegaad/Claude-Skills-Governance-Risk-and-Compliance ★859
- https://github.com/Harbor-View/Internal-Audit-AI-Skills ★0
- https://github.com/jposluns/grc_library ★2
- https://github.com/Obsidian757/aims-audit-agent ★0（ISO/IEC 42001 稽核 agent）
- https://github.com/lucasbrisolla/internal-audit-ops ★0
- https://github.com/joonspk-research/generative_agents ★22,013
- https://github.com/OpenBMB/ChatDev ★34,142
- https://github.com/ComposioHQ/awesome-claude-skills ★73,831
- https://github.com/hesreallyhim/awesome-claude-code ★53,155
- https://github.com/travisvn/awesome-claude-skills ★14,873
- https://github.com/BehiSecc/awesome-claude-skills ★10,064
- https://github.com/anthropics/skills

**準則與文獻：**
- IIA 全球內部稽核準則（2024 版，2025-01-09 生效） https://www.theiia.org/en/standards/2024-standards/global-internal-audit-standards/
- 三道防線模式（2020）
- COSO 內部控制整合架構（2013）
- WarAgent https://arxiv.org/pdf/2311.17227
- BusiAgent https://arxiv.org/html/2508.15447v2
- LLM Multi-Agent System for Digital Twin Parametrization https://arxiv.org/abs/2405.18092

**其他：**
- Claude Skills Library — Internal Audit Assistant https://takusaotome.github.io/claude-skills-library/en/skills/finance/internal-audit-assistant/
- MCP Market — SOX Compliance Guard／SOX Compliance Testing https://mcpmarket.com/
- 組織設計工具評測（Functionly／OrgTool／ChartHop 等，第三方評測文章）
