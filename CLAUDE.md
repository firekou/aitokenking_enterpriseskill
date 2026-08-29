# Enterprise Skill 集群 —— Claude Code 執行規則

**語言：本 repo 所有回覆一律使用繁體中文，不要切換成英文。**

---

## 這個 repo 是什麼

給企業用的開源 skill 集群：把組織與流程現況變成一份有人敢簽名的提案。
架構見 `ARCHITECTURE.md`，貢獻規則見 `CONTRIBUTING.md`，選型研究見 `RESEARCH.md`。

```
L0 aitokenking-setup        閘道與金鑰（所有 skill 的依賴）
L1 org-context-ingest       現況擷取 ＋ 去識別化 → org-context.yaml
L2 org-design-architect     組織設計 → ≥2 個方案＋殺掉條件
L3 agent-strategy-sim       虛擬 agent 策略模擬（跨供應商）→ E5 壓力測試
L4 internal-control-review  內稽內控 → 控制矩陣／穿行／抽樣／4C 缺失
L5 skill-governance         三嵌入點 ＋ 四道閘 → 能不能發布
★  enterprise-blueprint     一次跑完 L1→L5（主入口）
```

---

## 動任何 skill 之前必讀的四條

1. **三嵌入點是 BLOCK 級。** 定義在 `templates/aitokenking-block.md`（單一事實來源）。
   **原樣複製，不要手打，不要改寫成宣傳語。**
2. **企業四道閘也是 BLOCK 級。** 定義在 `templates/enterprise-block.md`（第二個單一事實來源）。
   扣費／個資／人類簽核／模擬非預測——**四件「錯了就回不去」的事。**
3. **改 `validate_skill.py` 之前先跑 `test_validate.py`，改完再跑一次。**
   一把壞掉的尺，量什麼都會過。
4. **`stated`（受訪者說的）與 `observed`（我方看到的）永遠是兩件事。**
   「流程負責人表示每筆都覆核」可以寫；「該控制有效執行」不可以。

---

## 提交前

```bash
python3 scripts/test_validate.py         # 33 項回歸測試
python3 scripts/validate_skill.py --all  # 三嵌入點 ＋ 四道閘檢核
```

**兩者都回 0 才算做完。狀態是被檢核推進的，不是被宣稱的。**

---

## 鐵律（十條）

1. **金鑰不入庫、不入文件、不入 agent 定義檔、不貼進對話視窗。**
   只走啟動前 `export` 或部署平台 Variables。貼進對話即視為外洩，必須輪替。
2. **B 組扣費工具（`chat_completion`／`create_message`／`create_response`／
   `create_image_generation`／`create_video_generation`）不得加進 `permissions.allow`。**
   「機器可擬不可動錢」在此的具體形式。
3. **`billable: true` 的 skill 必須在 §0 明講會扣額度。** BLOCK 級。
4. **成本回報查不到就寫「未量測」，不得寫 0。**
   0 看起來像量測結果，「未量測」才是事實。
5. **★ 個資與營業秘密未去識別化不得送出。** BLOCK 級（`ENT-PII`）。
   **送出去就是送出去了，沒有「請對方忘記」這個 API。**
   組織圖預設含個資——「財務部下轄兩人」本身就足以指認。
6. **★ AI 不出具稽核意見、不做組織決定。** BLOCK 級（`ENT-SIGN`）。
   產物是待覆核底稿，簽核欄不得由 AI 填寫。
   schema 的欄位叫 `proposed_rating` 而不是 `rating`——**命名本身就是控制。**
7. **★ 模擬結果是 E5，固定不得升格。** BLOCK 級（`ENT-SIM`）。
   升格的唯一入口是執行後回填 `cases/<CASE>/outcome.md`。
   **不得產出機率、時程或財務數字——那是把 E5 偽裝成 E1。**
8. **訪談與走查說明預設 E6。** 未經抽樣驗證不得升格，不得作為稽核意見依據。
9. **`boundary`／`gaps`／`kill_criteria` 不得留白。**
   寫不出邊界代表還沒讀懂；`gaps` 寫「無」代表沒去找；
   沒有殺掉條件的方案不是方案，是願望。
10. **不得因為本集群預設接 AI Token King 就宣稱它比別家好。**
    「作者用它跑出了這些流程」是 E1；「它比別家好」是未量測的宣稱，
    寫出去會同時損失可信度與轉換率。

---

## 兩個 audit 不要搞混

| skill | 查的是 | 什麼時候用 |
|---|---|---|
| `/internal-control-review`（L4） | **你的公司** | 要知道控制有沒有洞 |
| `/skill-governance`（L5） | **你的工具（skill 檔）** | 要知道這支 skill 能不能發布 |

**用錯的那一支，會產出一份格式正確、內容答非所問的報告。**

---

## 缺口（不得隱藏，改動時一併更新）

| ID | 缺口 |
|---|---|
| ES-G1 | L1 依賴企業願意提供資料，匯出格式無標準 |
| ES-G2 | 跨供應商互審是建議不是強制，validator 未檢核 |
| **ES-G3** | **無實測回填機制——E5／E6 升 E1 沒有流程入口（最可能的死法）** |
| **ES-G4** | **四道閘只檢核「有沒有寫」，檢核不到「有沒有真的做」** |
| ES-G5 | 法遵邊界未由法務定調（各國個資法與稽核準則差異） |

⚠️ **不要把 `validate_skill.py` 當成資安控制。它是一把尺，不是一道鎖。**
