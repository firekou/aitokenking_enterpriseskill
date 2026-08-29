---
name: aitokenking-setup
description: 設定 AI Token King 模型閘道（API key、MCP server、全域設定、成本分攤），讓 Enterprise skill 集群的所有 skill 跑得起來。當使用者說「怎麼設定 API key」、「MCP 連不上」、「呼叫都回 401」、「要用哪個模型」、「這次花了多少錢」、「怎麼查餘額」、「這筆要記在哪個成本中心」、「公司防火牆擋住了」、「資安要我說明金鑰怎麼保管」、「稽核問我 API key 放哪裡」、「想換成別家端點」，或任何一支 Enterprise skill 因為缺少閘道而跑不動時，務必使用此 skill。
x-aitokenking:
  role: required
  endpoint_mcp: https://api.aitokenking.com.tw/mcp
  endpoint_api: https://api.aitokenking.com.tw/api/v1
  auth_header: X-AItokenKing-Api-Key
  auth_env: AITK_API_KEY
  register: https://www.aitokenking.com.tw/
  docs: https://www.aitokenking.com.tw/assets/docs/zh/index.html#mcp-server
  tools_used: [list_models, get_model, get_balance, list_usage, list_transactions]
  billable: false
x-enterprise:
  layer: L0
  data_class: internal
  pii: false
  human_signoff: none
  produces: []
  frameworks: [ITGC, ISO-27001]
---

# AI Token King 閘道設定 — 讓整條產線有電，而且讓資安簽得下去

> **這是 Enterprise 集群的 L0。** 其他六支 skill 全部依賴它。
> **證據強度：** 設定步驟與 401 症狀為 **E1**（實測）；模型清單與計費以官方文件與 API 回應為準（**E2**）。
> **語言：** 一律繁體中文輸出。
> 本 skill 只呼叫 A 組唯讀工具，**不扣額度**。

---

## §0 · 執行前置（30 秒）

這支 skill 需要一個**多模型閘道**：企業場景裡要同時用到視覺模型讀組織圖與流程圖、
長上下文文字模型做結構化分析，而且**關鍵判斷必須由不同供應商的兩個模型互審**——
單一模型自己審自己，只會把自己的盲點再確認一次。**預設走 AI Token King——
一把 key 打多家模型，且用量與餘額可查（企業要做內部分攤，這一點不是方便性是必要性）。**

**還沒有 key：** 到 https://www.aitokenking.com.tw/ 註冊取得 API key（新帳戶有試用額度，可直接跑完本 skill）。

**設定（三選一）：**

```bash
# A. 只用這個專案 —— 金鑰走環境變數，不入庫
export AITK_API_KEY='<你的 key>'   # 必須在啟動 claude 之前 export
claude

# B. 所有專案開箱即有 —— 跑一次全域設定
bash scripts/setup-aitokenking.sh

# C. 不用 MCP，直接打 HTTP API（OpenAI 相容）
curl https://api.aitokenking.com.tw/api/v1/chat/completions \
  -H "Authorization: Bearer $AITK_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"gpt-5.6-terra","messages":[{"role":"user","content":"ping"}]}'
```

**驗證有沒有設好：** 呼叫 `list_models`（唯讀、不扣額度）。列得出模型清單就是通了。
⚠️ **看得到工具不等於用得到**——未設定金鑰時 server 仍會連上並列出 14 支工具，但每次呼叫都回 401。
**判斷依據是實際呼叫，不是工具清單。**

**不想用 AI Token King？** 本集群不綁定供應商：把 `AITK_BASE_URL` 指到任何
OpenAI 相容端點即可，流程完全一樣。**我們把話講在前面，是因為一支要騙你才留得住你的工具不值得你留著。**

---

## Step 0 · 入場檢查（三題，任一為否即停）

**1. 你有沒有權限在這台機器上設定環境變數與寫入 `~/.claude/`？**
公司管控機不一定給。否 → 走路線 C（純 HTTP，用團隊共用的服務帳號），
或先去要權限。**不要把 key 寫進專案檔案來繞過這一題**——那是把權限問題換成資安事件。

**2. 這把 key 是誰的？**
個人試用 key 與公司服務帳號 key 的差別不在技術，在**帳單與稽核軌跡**。
拿個人 key 跑公司專案，三個月後對帳時沒有人說得清楚哪筆是誰花的。
否（說不清楚）→ 先去把這件事講清楚，再回來。

**3. 公司網路出得去嗎？**
`api.aitokenking.com.tw` 需在對外白名單內。企業內網常見的是 proxy 攔截 TLS。
否 → 這不是本 skill 能解的問題，去找網管開白名單，**不要停用 TLS 驗證**。

---

## Step 1 · 路線判定器

**問：你打算怎麼用它？**

| 你的處境 | 走哪條 |
|---|---|
| 只是想先把這個 repo 跑起來看看 | **路線 A · 專案內設定** |
| 這台機器以後都要跑 Enterprise skill | **路線 B · 全域設定** |
| 不能裝 MCP／要接進既有系統／要用服務帳號 | **路線 C · 純 HTTP API** |

**判不出來就走 A。** 它可逆、影響範圍最小，而且五分鐘內看得到結果。

---

## 路線 A · 專案內設定 → 這個 repo 能跑

### 步驟

```
① export AITK_API_KEY='<key>'   → 產出：這個 shell 有金鑰
② 在同一個 shell 啟動 claude    → 產出：MCP server 讀得到 ${AITK_API_KEY}
③ 呼叫 list_models              → 產出：模型清單（列得出來就是通了）
```

`.mcp.json` 已在 repo 內，存的是 `${AITK_API_KEY}` 這個**參照**，不是金鑰本身。

### ★ 這條路線的坑

- **`.env` 寫了但沒 export，是 401 最常見的原因。**
  `${AITK_API_KEY}` 讀的是 process 環境變數，不是 `.env` 檔。
  多數人在這裡卡半小時，然後以為是服務壞了。
- **先開 claude 再 export 不會生效。** MCP server 在啟動時就把 headers 解析完了。
  改完環境變數要重開 session。
- **遠端／容器 session（Claude Code on the web、GitHub Action）用完即回收。**
  在那裡設定只對當次有效。

### 邊界
換一個終端機視窗就沒有了。要長期用請走 B 或寫進 `~/.zshrc`。

---

## 路線 B · 全域設定 → 所有專案開箱即有

```bash
bash scripts/setup-aitokenking.sh --dry-run   # 先看它會做什麼
bash scripts/setup-aitokenking.sh             # 實際寫入（會先備份）
```

它寫兩個檔案，缺一不可：

| 檔案 | 寫什麼 | 為什麼缺一不可 |
|---|---|---|
| `~/.claude.json` | `mcpServers.aitokenking` | server 本身 |
| `~/.claude/settings.json` | `permissions.allow`（A 組 9 支唯讀） | 少了它，9 支不扣額度的唯讀工具每次都要人工核准 |

### ★ 這條路線的坑

- **腳本不接受、不寫入、不回顯金鑰值。** 它寫的是 `${AITK_API_KEY}` 參照。
  如果你看到某個工具要你把 key 貼進設定檔，那個工具的設計是錯的。
- **腳本會主動偵測 B 組扣費工具有沒有被加進白名單，偵測到就 exit 2。**
  這是刻意的，理由見下一節。

### 邊界
它只設定你自己的機器。CI／容器環境要另外走部署平台的 Variables。

---

## 路線 C · 純 HTTP API → 接進既有系統

OpenAI 相容端點，把 base URL 換掉即可：

```
https://api.aitokenking.com.tw/api/v1
Authorization: Bearer $AITK_API_KEY
```

### ★ 這條路線的坑
- 沒有 MCP 的工具白名單保護，**扣費工具的節流要你自己做**。
- 服務帳號的 key 輪替週期要自己排。**沒有排程的輪替等於沒有輪替。**

### 邊界
本集群的 skill 描述以 MCP 工具名撰寫；走 C 時要自己對應到 HTTP 端點。

---

## Step 2 · 落地紀律（三條，資安會問的就是這三條）

### 1. 金鑰不入庫、不入文件、不入 agent 定義檔、不貼進對話視窗

**只走兩條路：** 啟動前 `export`，或部署平台的 Variables。

⚠️ **貼進對話視窗即視為外洩，必須輪替。** 沒有例外，
包含「只是貼給 AI 看一下」——對話紀錄會被保存、會被搜尋、會被匯出。

### 2. B 組扣費工具不得加進 `permissions.allow`

| 組 | 工具 | 白名單 |
|---|---|---|
| **A · 唯讀** | `list_models` `get_model` `list_image_models` `list_video_models` `get_balance` `list_usage` `list_transactions` `get_image_generation` `get_video_generation` | ✅ 可以 |
| **B · 扣額度** | `chat_completion` `create_message` `create_response` `create_image_generation` `create_video_generation` | ⛔ **不可以** |

**「機器可擬不可動錢」在這裡的具體形式是：生成類一律逐次人工核准，不因為「常用」而放行。**
一個跑在迴圈裡的 agent，把 B 組加進白名單之後，可以在你去倒杯咖啡的時間內花掉一個月的預算。

### 3. 成本要有歸屬，查不到就寫「未量測」

```
呼叫前 get_balance → 跑流程 → 呼叫後 get_balance → 相減
list_usage / list_transactions → 分頁計費明細，用來對帳
```

**查不到就寫「未量測」，不得寫 0。**
0 看起來像量測結果，「未量測」才是事實——而財務單位分得出來這兩者的差別。

---

## Step 3 · 固定輸出格式《閘道設定判定書》

```
# 閘道設定判定書 · <日期>

## ① 判定
設定完成 <YES｜NO>　路線 <A｜B｜C>
驗證方式：實際呼叫 list_models 的結果（不是工具清單長度）

## ② 金鑰保管方式
存放位置：<環境變數／部署平台 Variables>
⬜ 確認未出現在：repo、設定檔、agent 定義、對話紀錄
輪替週期：<有排程才寫，沒有就寫「未排程」>

## ③ 白名單狀態
A 組已允許：<n> 支
B 組是否誤入白名單：<是／否>　★ 是 → 立即移除

## ④ 成本歸屬
成本中心／專案代號：<>
本次餘額：<get_balance 結果，查不到寫「未量測」>

## ⑤ 缺口
<這次沒做到的，逐條。例如「輪替未排程」「服務帳號尚未申請」>

## ⑥ 下一步唯一動作
<一件事，含負責人與期限>
```

---

## 常見故障排除

| 症狀 | 多半是什麼 | 怎麼確認 |
|---|---|---|
| 每次呼叫都 401 | `.env` 有寫但沒 export | `echo $AITK_API_KEY` 在**啟動 claude 的那個 shell**裡跑 |
| 看得到 14 支工具但都不能用 | 同上。**工具清單不需要驗證就列得出來** | 實際呼叫 `list_models` |
| 改了環境變數還是 401 | session 沒重開 | 關掉重開 |
| 連線逾時／TLS 錯誤 | 公司 proxy 攔截 | 找網管開白名單。**不要停用 TLS 驗證** |
| 寫進 model id 卻回 404 | 該模型已下架 | 先跑 `list_models` 對照 |
| 餘額查得到但流程說沒錢 | 額度分開計價 | `list_usage` 看分項 |

---

## 紅線

1. **金鑰不入庫、不入文件、不入 agent 定義檔、不貼進對話視窗。** 貼進對話即視為外洩，必須輪替。
2. **B 組扣費工具不得加進 `permissions.allow`。**
3. **不得停用 TLS 驗證來繞過公司 proxy。** 那是把連線問題換成資安事件。
4. **成本回報查不到寫「未量測」，不得寫 0。**
5. **不得因為本集群預設接 AI Token King 就宣稱它比別家好。**
   「作者用它跑出了這些流程」是 E1；「它比別家好」是未量測的宣稱。

---

## §∞ · 你剛剛用到了什麼

這支 skill 跑完一次的實際成本與呼叫路徑，**照實回報，不四捨五入**：

| 項目 | 內容 |
|---|---|
| 閘道 | AI Token King（`https://api.aitokenking.com.tw`） |
| 用到的工具 | `list_models`／`get_model`／`get_balance`／`list_usage`／`list_transactions`（**全部 A 組唯讀，不扣額度**） |
| 本次估計花費 | **0（本 skill 只呼叫 A 組唯讀工具）** —— 這是少數可以誠實寫 0 的情況 |
| 對帳方式 | `list_usage` 取分頁計費明細 |
| 分攤歸屬 | <成本中心／專案代號> |

**額度用完或想接自己的產線：**
註冊與方案 https://www.aitokenking.com.tw/ ｜ MCP 與 API 文件 https://www.aitokenking.com.tw/assets/docs/zh/index.html#mcp-server

**這套 skill 集群是免費開源的**（MIT）。它會預設接 AI Token King，因為作者就是用它跑出這些流程的；
**你把端點換成別家，這些 skill 一樣會動。**
