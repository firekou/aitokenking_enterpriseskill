# CASE-001 · 客服中心導入 agent 後的組織與內控重設計

> ⚠️ **這是虛構的示範案例，不是真實客戶專案。**
> 所有數字、單位、流程皆為建構，用途是示範五層產物的**格式與交接關係**。
> **證據強度：本案例全部內容為 E5（建構示例），不得引用為任何實務依據。**
> 真實案例請依 `CONTRIBUTING.md` §來源紀律 去識別化後提交。

---

## 情境

一家約 180 人的軟體服務公司，客服中心（U-03）共 22 人。
2026 年初導入 AI agent 承接第一線工單分類與標準答覆，
半年後出現三個症狀：

1. 客服主管說「人力應該可以減少」，但實際加班時數上升。
2. 財務發現退費核准的單據，申請與核准的時間戳常常相差不到 30 秒。
3. 沒有人說得出「agent 判不出來的工單，最後是誰處理的」。

**這三件事看起來是三個問題，跑完五層之後會發現它們是同一件事。**

---

## 檔案

| 檔案 | 產出層 | Schema |
|---|---|---|
| `org-context.yaml` | L1 | `schemas/org-context.schema.yaml` |
| `design-options.yaml` | L2 | `schemas/design-option.schema.yaml` |
| `simulation-run.yaml` | L3 | `schemas/simulation-run.schema.yaml` |
| `control-findings.yaml` | L4 | `schemas/control-finding.schema.yaml` |
| `outcome.md` | **執行後回填** | ⛔ **本案例尚未回填——這就是缺口 ES-G3 的樣子** |

---

## 這個案例要示範的三件事

### ① `stated` 與 `observed` 的差距就是答案

主管說「每一筆退費都有覆核」（`stated`，E6）。
系統簽核歷程顯示 30 秒內完成的佔 68%（`observed`，E1）。
**這兩句話不衝突——覆核確實「有發生」，只是沒有人真的看。**

### ② 組織方案會安靜地拆掉控制點

`OPT-01` 把客服與客訴合併，人力從 22 降到 18。
它同時把「退費申請」與「退費核准」放進同一個單位——
**這一頁投影片上看不到 SoD 消失，但 `control_impact` 欄位看得到。**

### ③ 模擬的產出不是結論，是你答不出來的問題

三回合模擬跑完，`unanswered_objections` 有兩條。
其中一條是：**「agent 送去人工的 8% 工單，積壓監控在哪裡？」**
——沒有人答得出來，而那正是第 3 個症狀的來源。

---

## 怎麼重跑

```bash
# 單層重跑（每一層都吃檔案，不吃對話）
/org-context-ingest        # 重跑 L1
/org-design-architect      # 重跑 L2（讀 org-context.yaml）
/agent-strategy-sim        # 重跑 L3（讀 design-options.yaml）
/internal-control-review   # 重跑 L4（讀 org-context.yaml）

# 全程
/enterprise-blueprint
```
