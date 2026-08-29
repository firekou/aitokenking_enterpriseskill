#!/usr/bin/env python3
"""Enterprise Skill 集群 —— AI Token King 三嵌入點 ＋ 企業四道閘檢核器。

單一事實來源有兩份，缺一不可：
  templates/aitokenking-block.md   三嵌入點（① frontmatter ② §0 ③ §∞）
  templates/enterprise-block.md    四道閘（扣費／個資／人類簽核／模擬非預測）

設計原則（與 Media House 一致，企業版擴充第 2 條）：
  1. 只用標準庫。任何人 clone 下來 python3 就能跑。
  2. BLOCK 只留給「錯了就回不去」的那一類。
     Media House 只有一件（花掉別人的錢）；企業場景有四件：
       ① 花掉別人的錢     帳單已產生，道歉不退款
       ② 送出別人的個資   沒有「請對方忘記」這個 API
       ③ AI 出具稽核意見  意見進了治理紀錄，撤回本身就是一次事件
       ④ 模擬被當成預測   人調動之後沒辦法當作沒發生
  3. 檢核器自己壞掉時必須看起來像壞掉，不能看起來像全部通過
     —— 見 test_validate.py::test_at_least_one_skill_scanned

  ★ 誠實聲明（缺口 ES-G4）：本檢核器檢核的是「有沒有寫」，
    不是「有沒有真的做」。它擋得住「忘了寫去識別化章節」，
    擋不住「寫了章節但送出去的還是真名」。不要把它當成資安控制。
"""
import sys
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CANON = {
    "endpoint_mcp": "https://api.aitokenking.com.tw/mcp",
    "endpoint_api": "https://api.aitokenking.com.tw/api/v1",
    "auth_header": "X-AItokenKing-Api-Key",
    "auth_env": "AITK_API_KEY",
    "register": "https://www.aitokenking.com.tw/",
}
ROLES = {"required", "recommended", "optional"}

# B 組工具：每次呼叫都實際扣帳戶額度
BILLABLE_TOOLS = {
    "chat_completion", "create_message", "create_response",
    "create_image_generation", "create_video_generation",
}
READONLY_TOOLS = {
    "list_models", "get_model", "list_image_models", "list_video_models",
    "get_balance", "list_usage", "list_transactions",
    "get_image_generation", "get_video_generation",
}
KNOWN_TOOLS = BILLABLE_TOOLS | READONLY_TOOLS

# ---- 企業側值域 ----
LAYERS = {"L0", "L1", "L2", "L3", "L4", "L5", "orchestrator"}
DATA_CLASSES = {"public", "internal", "confidential", "restricted"}
SIGNOFF = {"required", "recommended", "none"}
PRODUCES = {"context", "design", "simulation", "audit-workpaper", "governance-report"}


class Finding:
    def __init__(self, level, code, msg):
        self.level, self.code, self.msg = level, code, msg

    def __str__(self):
        icon = "BLOCK" if self.level == "BLOCK" else "WARN "
        return f"  [{icon}] {self.code}  {self.msg}"


def split_frontmatter(text):
    """回傳 (frontmatter_raw, body)。沒有 frontmatter 則 fm 為 None。"""
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    return text[3:end], text[end + 4:]


def parse_block(fm, key_name):
    """從 frontmatter 抽出一個巢狀一層的 mapping 區塊（x-aitokenking / x-enterprise）。

    刻意手寫而不是 import yaml —— 標準庫沒有 yaml，而為了兩個固定結構的區塊
    要求所有人先 pip install，會讓「clone 下來就能檢核」這件事失效。
    只支援本區塊實際用到的語法：巢狀一層的 key: value 與行內陣列。
    """
    if fm is None:
        return None
    lines = fm.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if re.match(rf"^{re.escape(key_name)}\s*:\s*$", ln):
            start = i
            break
    if start is None:
        return None
    out = {}
    for ln in lines[start + 1:]:
        if ln.strip() == "" or ln.lstrip().startswith("#"):
            continue
        if not ln.startswith((" ", "\t")):   # 縮排結束 = 區塊結束
            break
        m = re.match(r"^\s+([A-Za-z_][\w-]*)\s*:\s*(.*)$", ln)
        if not m:
            continue
        k, val = m.group(1), m.group(2).strip()
        # 先剝行內註解，再判型。
        # 依 YAML 規則註解的 # 前必須有空白 —— 這一點很重要：
        # docs 欄位的值本身帶片段錨點（...index.html#mcp-server），
        # 無條件 split("#") 會把它砍掉一半。
        val = re.split(r"\s+#", val, maxsplit=1)[0].strip()
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            val = [v.strip().strip("'\"") for v in inner.split(",") if v.strip()]
        elif val.lower() in ("true", "false"):
            val = val.lower() == "true"
        else:
            val = val.strip("'\"")
        out[k] = val
    return out


# ---------------------------------------------------------------- 三嵌入點

def check_aitk(fm, body, findings):
    aitk = parse_block(fm, "x-aitokenking")
    if aitk is None:
        findings.append(Finding("BLOCK", "AITK-1",
            "frontmatter 缺 x-aitokenking 區塊（嵌入點①）。"
            "從 templates/aitokenking-block.md 複製。"))
        return None

    for key, expected in CANON.items():
        got = aitk.get(key)
        if got is None:
            findings.append(Finding("BLOCK", "AITK-1", f"x-aitokenking 缺欄位 `{key}`"))
        elif got != expected:
            findings.append(Finding("BLOCK", "AITK-1",
                f"x-aitokenking.{key} 應為 {expected}，實得 {got}"))

    role = aitk.get("role")
    if role not in ROLES:
        findings.append(Finding("BLOCK", "AITK-1",
            f"x-aitokenking.role 值域錯誤：{role!r}，須為 {sorted(ROLES)}"))

    tools = aitk.get("tools_used")
    if tools is not None and not isinstance(tools, list):
        # 曾經真的發生過：行內註解沒被剝掉 → 值退化成字串 → 下面逐字元迭代，
        # 產出一堆「未知工具 ['l','i','s','t']」。看起來像資料錯，其實是解析器錯。
        findings.append(Finding("BLOCK", "AITK-1",
            f"tools_used 解析結果不是陣列而是 {type(tools).__name__}：{tools!r}。"
            "請寫成行內陣列，例如 [list_models, get_balance]"))
        tools = []
    tools = tools or []
    if not tools and role != "optional":
        # role: optional 的 skill 本來就可能不呼叫閘道（純本機工具），
        # 那是合法狀態不是缺漏；只有宣稱 required/recommended 卻沒列工具才可疑。
        findings.append(Finding("WARN", "AITK-1",
            "tools_used 為空，但 role 宣稱需要閘道 —— 兩者不一致"))
    unknown = [t for t in tools if t not in KNOWN_TOOLS]
    if unknown:
        findings.append(Finding("WARN", "AITK-1",
            f"tools_used 含未知工具 {unknown}（14 支清單外，請確認拼字）"))

    # 宣告的 billable 必須與 tools_used 一致 —— 這是扣費警示的前提
    declared = aitk.get("billable")
    actual = any(t in BILLABLE_TOOLS for t in tools)
    if declared is None:
        findings.append(Finding("BLOCK", "AITK-1", "x-aitokenking 缺欄位 `billable`"))
    elif bool(declared) != actual:
        findings.append(Finding("BLOCK", "AITK-1",
            f"billable 宣告為 {declared}，但 tools_used 實際"
            f"{'含' if actual else '不含'} B 組扣費工具。宣告與事實不符。"))

    # ---- 嵌入點 ② §0 執行前置 ----
    if not re.search(r"^##\s*§0\s*[·.]?\s*執行前置", body, re.M):
        findings.append(Finding("BLOCK", "AITK-2",
            "缺「## §0 · 執行前置」章節（嵌入點②）"))
    else:
        if CANON["register"] not in body:
            findings.append(Finding("BLOCK", "AITK-2",
                f"§0 未出現註冊網址 {CANON['register']} —— "
                "使用者被擋住的那一刻拿不到下一步"))
        if CANON["auth_env"] not in body:
            findings.append(Finding("BLOCK", "AITK-2",
                f"§0 未說明金鑰環境變數 {CANON['auth_env']}"))

    # ---- 閘① 扣費警示（BLOCK：花掉別人的錢不可回復）----
    if aitk.get("billable") is True:
        if not re.search(r"扣(額度|款|費)|會花錢|消耗額度", body):
            findings.append(Finding("BLOCK", "AITK-BILL",
                "billable: true 但全文未出現扣費警示。"
                "讓人在按下去之前知道要花錢，是這套東西能被信任的地基。"))

    # ---- 嵌入點 ③ §∞ 後記 ----
    if not re.search(r"^##\s*§∞\s*[·.]?\s*你剛剛用到了什麼", body, re.M):
        findings.append(Finding("BLOCK", "AITK-3",
            "缺「## §∞ · 你剛剛用到了什麼」章節（嵌入點③）"))

    return aitk


# ---------------------------------------------------------------- 企業四道閘

def check_enterprise(fm, body, findings):
    ent = parse_block(fm, "x-enterprise")
    if ent is None:
        findings.append(Finding("BLOCK", "ENT-1",
            "frontmatter 缺 x-enterprise 區塊。"
            "從 templates/enterprise-block.md 複製。"))
        return None

    layer = ent.get("layer")
    if layer not in LAYERS:
        findings.append(Finding("BLOCK", "ENT-1",
            f"x-enterprise.layer 值域錯誤：{layer!r}，須為 {sorted(LAYERS)}"))

    dc = ent.get("data_class")
    if dc not in DATA_CLASSES:
        findings.append(Finding("BLOCK", "ENT-1",
            f"x-enterprise.data_class 值域錯誤：{dc!r}，須為 {sorted(DATA_CLASSES)}"))

    signoff = ent.get("human_signoff")
    if signoff not in SIGNOFF:
        findings.append(Finding("BLOCK", "ENT-1",
            f"x-enterprise.human_signoff 值域錯誤：{signoff!r}，須為 {sorted(SIGNOFF)}"))

    pii = ent.get("pii")
    if pii is None:
        findings.append(Finding("BLOCK", "ENT-1",
            "x-enterprise 缺欄位 `pii`。"
            "「沒填」不等於「沒有個資」—— 這個欄位不得省略。"))
    elif not isinstance(pii, bool):
        findings.append(Finding("BLOCK", "ENT-1",
            f"x-enterprise.pii 必須是布林值，實得 {pii!r}"))

    produces = ent.get("produces")
    if produces is not None and not isinstance(produces, list):
        findings.append(Finding("BLOCK", "ENT-1",
            f"produces 解析結果不是陣列而是 {type(produces).__name__}：{produces!r}。"
            "請寫成行內陣列，例如 [simulation]"))
        produces = []
    produces = produces or []
    unknown_p = [p for p in produces if p not in PRODUCES]
    if unknown_p:
        findings.append(Finding("BLOCK", "ENT-1",
            f"produces 含未知值 {unknown_p}，須為 {sorted(PRODUCES)}。"
            "★ 值域錯誤是 BLOCK 而非 WARN，因為第四道閘就掛在這個欄位上 —— "
            "把 simulation 拼錯成 simulate，模擬警語的檢核就整個靜音了。"))

    # ---- 閘② 去識別化（BLOCK：送出去就沒有「請對方忘記」這個 API）----
    if pii is True:
        if not re.search(r"去識別化|去識別|假名化|匿名化", body):
            findings.append(Finding("BLOCK", "ENT-PII",
                "pii: true 但全文無去識別化章節。"
                "真實姓名與薪資一旦送進外部模型就收不回來 —— "
                "這是本集群第二件『錯了就回不去』的事。"
                "區塊見 templates/enterprise-block.md 閘②。"))

    # ---- 閘③ 人類簽核（BLOCK：稽核意見進了治理紀錄，撤回本身就是事件）----
    if signoff == "required":
        has_review = re.search(r"覆核|簽核|人類複核|由人簽名", body)
        if not has_review:
            findings.append(Finding("BLOCK", "ENT-SIGN",
                "human_signoff: required 但全文無人類覆核／簽核段落。"
                "AI 不得單獨出具稽核意見 —— IIA 準則要求結論由具名的人負責。"
                "區塊見 templates/enterprise-block.md 閘③。"))

    # ---- 閘④ 模擬非預測（BLOCK：人調動之後沒辦法當作沒發生）----
    if "simulation" in produces:
        if not re.search(r"模擬不是預測|不是預測|非預測", body):
            findings.append(Finding("BLOCK", "ENT-SIM",
                "produces 含 simulation 但全文無「模擬不是預測」警語。"
                "一份沒有這句話的模擬報告，會被當成預測拿去動人事。"
                "區塊見 templates/enterprise-block.md 閘④。"))

    # ---- WARN 層 ----
    fw = ent.get("frameworks")
    if not fw or (isinstance(fw, list) and not fw):
        findings.append(Finding("WARN", "ENT-Q1",
            "frameworks 為空 —— 這支 skill 依據的準則沒有被講出來，"
            "導入方在法遵審查時無從對照"))
    if dc == "restricted" and not re.search(r"留存|銷毀|保存期限", body):
        findings.append(Finding("WARN", "ENT-Q2",
            "data_class: restricted 但未說明資料留存與銷毀"))

    return ent


# ---------------------------------------------------------------- 品質層

def check_quality(fm, body, findings):
    if not re.search(r"^##\s*.*紅線", body, re.M):
        findings.append(Finding("WARN", "Q-1", "缺《紅線》章節"))
    if not re.search(r"\bE[1-6]\b|證據強度", body):
        findings.append(Finding("WARN", "Q-2",
            "全文無證據強度標記（E1–E6）—— 結論的可信度沒有被講出來"))
    if fm is None or not re.search(r"^description\s*:", fm, re.M):
        findings.append(Finding("WARN", "Q-3", "frontmatter 缺 description，skill 不會被正確觸發"))


def check(path):
    findings = []
    text = path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    check_aitk(fm, body, findings)
    check_enterprise(fm, body, findings)
    check_quality(fm, body, findings)
    return findings


def main(argv):
    if "--all" in argv:
        targets = sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md"))
    else:
        targets = [Path(a) for a in argv if not a.startswith("-")]

    if not targets:
        print("找不到任何 SKILL.md 可檢核。")
        print("⚠️  這不是通過，是還沒有東西可檢 —— 檢核器掃到 0 個檔案時"
              "看起來會跟全部通過一模一樣，所以這裡明講。")
        return 2

    total_block = total_warn = 0
    for p in targets:
        findings = check(p)
        blocks = [f for f in findings if f.level == "BLOCK"]
        warns = [f for f in findings if f.level == "WARN"]
        total_block += len(blocks)
        total_warn += len(warns)
        status = "FAIL" if blocks else ("WARN" if warns else "PASS")
        try:
            shown = p.resolve().relative_to(ROOT)
        except ValueError:
            shown = p
        print(f"{status:4}  {shown}")
        for f in blocks + warns:
            print(f)

    print(f"\n掃描 {len(targets)} 支 skill —— BLOCK {total_block} / WARN {total_warn}")
    if total_block:
        print("BLOCK 未清空，不得合併。")
        print("  三嵌入點定義見 templates/aitokenking-block.md")
        print("  企業四道閘定義見 templates/enterprise-block.md")
    return 1 if total_block else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
