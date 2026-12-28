# 布告欄

<!-- 只放目前這一階段；只有 manager 透過 ae board 修改；階段完成時整份封存到 .agent/tasks/<tag>.md -->

> 上一階段：`.agent/tasks/v0.9.0.md`（派工單在 `.agent/tasks/v0.9.0/`）

## 目標與範圍

- 本輪：v0.9.1 相依漏洞修補（D-053）：orjson 改用修補版 meteorjson、filelock 升到 4.3.0 以上；一併發出 develop 上已合併的 gitleaks 封存排除（PR #348）與 CI 調整
- 不做：v0.10.0 階段 9 上雲（之後另行盤問範圍）；其他套件升級；換掉 Quix Streams；backlog 小項
- 驗收條件：
  - uv.lock 不再有 orjson，filelock 4.3.0 以上，osv-scanner 0 個漏洞，沒有新增任何忽略
  - heat 服務（含 app 映像檔內）實際用的是 meteorjson，單元測試與整合測試通過
  - 合併後 develop 的 Dependency audit 轉綠

## 已定案決策（細節見 docs/decisions.md；要改先問甲方）

| 日期 | 編號 | 決策 |
|---|---|---|
| 2026-10-20 | D-003 | semver；階段 1～6 以 v0.6.0 合進 main，不等階段 3、5 驗收；stage-3～6 tag 不補打 |
| 2026-10-20 | D-009 | .env.example 的選填設定寫成註解，check_env 不再當必填 |
| 2026-10-20 | D-011 | 維持放行 docker compose *，接受 M-3 風險 |
| 2026-10-20 | D-008 | 修上游範本：check_env 戳記取代讀 .env；修好前甲方代開單 |
| 2026-10-20 | D-010 | bot 允許清單沒設就啟動失敗，開放所有人須 TELEGRAM_ALLOW_ALL=true（v0.7.0） |
| 2026-10-20 | D-012 | 本機 .git/info/exclude 加 .venv；上游範本 .gitignore 不加斜線 |
| 2026-10-20 | D-013 | worktree 用 sparse-checkout 排除 .claude/、.mcp.json、.vscode/（上游範本已修） |
| 2026-10-20 | D-014 | 階段 7 全用 Grafana；自建 web 前端延到階段 9 |
| 2026-10-20 | D-015 | CI 加速加 pytest-xdist，不用付費 runner |
| 2026-10-20 | D-016 | qa 也可以跑 docker compose |
| 2026-10-21 | D-017 | Dashboard 變數一律 percentencode 由 ClickHouse 解碼；驗收只做靜態＋正常值，不用攻擊字串 |
| 2026-10-21 | D-018 | gitleaks 不掃 tasks/ 封存，改設定根治（不再逐筆加忽略） |
| 2026-10-21 | D-019 | 階段 8：agent 準備 notebook／匯出／評估，甲方在 Colab 跑 fine-tune |
| 2026-10-21 | D-020 | 推論套件 onnxruntime＋tokenizers |
| 2026-10-21 | D-021 | 預訓練模型 ckiplab 與 hfl macbert 各訓一版比較（接受 GPL，不對外散布） |
| 2026-10-21 | D-022 | Colab 端 torch、transformers、optimum |
| 2026-10-21 | D-023 | shadow 上限 2 CPU、1.5g、INFERENCE_THREADS=2 |
| 2026-10-21 | D-024 | 訓練資料只在 Colab 工作階段上傳 |
| 2026-10-22 | D-025 | ckiplab 釘 safetensors 轉換 PR；macbert 載 .bin 要求 torch>=2.6、釘 revision |
| 2026-10-25 | D-026 | gitleaks 對 generic-api-key 放行 rev/sha 變數名＋40 位小寫 hex（不逐筆忽略） |
| 2026-10-26 | D-027 | v0.8.0 先發版；模型驗收（Colab、shadow 3 天、compare）改由 #178 追蹤 |
| 2026-10-27 | D-028 | 推文立場分類先不做，列 backlog #181（D-029、D-030 延到設計時） |
| 2026-10-29 | D-031 | 多天驗收（階段 5 的 3 天、shadow 3 天＋compare、階段 9 的 7 天）往後擺，上雲後一起跑；階段 9 不等 3 天驗收 |
| 2026-10-29 | D-032 | 停機漏抓的文章不補，開發規格記缺口日期 |
| 2026-10-29 | D-033 | 未來時間推文所屬 55 篇重爬，依新規則覆寫 |
| 2026-10-29 | D-034 | Kafka 升到 4.1.2（修 KAFKA-19888 停擺） |
| 2026-10-29 | D-035 | #254 排進 v0.8.1（基礎服務擋範例密碼、PG port 綁本機） |
| 2026-11-02 | D-036 | CI 用 fine-grained token（repo secret AE_TOKEN，唯讀）取得 agent-engineering |
| 2026-11-02 | D-037 | agent-v1-cleanup 仲裁後狀態卡住由甲方處理工具，不用空 commit 繞過 |
| 2026-11-04 | D-038 | 遺留 heat-replay-* 的 group 與內部 topic 清掉（v0.8.1） |
| 2026-11-04 | D-039 | Kafka 三個對外 port 改綁 127.0.0.1（v0.8.1） |
| 2026-11-04 | D-040 | 正式推論直接換 bert-ckip-202610280849，shadow 不開；#178 上雲後驗證 |
| 2026-11-04 | D-041 | Connect 內部 topic 改 2 份副本（#282） |
| 2026-11-04 | D-042 | v0.8.2 穩定性小版範圍（#281 #282 #289 #262 #268＋小項） |
| 2026-11-06 | D-043 | BBS spike 用 PyPtt ==2.3.16，只放 bbs-spike group |
| 2026-11-06 | D-044 | 不實測同時登入數，報告以 1 條連線計算 |
| 2026-11-06 | D-045 | 跑實驗前甲方先讀站規與目標看板板規；明文禁止就不做並改範圍 |
| 2026-11-09 | D-046 | PTT_BBS_USERNAME／PASSWORD 改必填（取消註解），讓 check-env 檢查 |
| 2026-11-09 | D-047 | BBS spike 照跑；報告另評估混合方案（BBS 只顧前 N 篇，其餘網頁版） |
| 2026-11-09 | D-048 | BBS spike 補做實驗（範圍另行盤問） |
| 2026-11-09 | D-049 | 補實驗實測同帳號同時連線數（取代 D-044），不踢線、警告即停 |
| 2026-11-09 | D-050 | 補實驗報告合併後 PTT_BBS_* 改回選填，甲方清空 .env 值並改小號密碼；bbs-env-isolation 留 backlog |
| 2026-11-09 | D-051 | 延遲階段 60 分鐘樣本不足就不開 B、C，留登入重跑延遲 |
| 2026-11-16 | D-052 | BBS 混合方案暫緩，階段 9 上雲時先驗雲端出口能否連 PTT BBS |
| 2026-12-28 | D-053 | orjson 漏洞上游未修：改用 meteorjson[orjson] 並排除 orjson，filelock 一併升級，獨立發 v0.9.1（meteorjson 維護到 2027-05-31） |

## 任務狀態

| 任務 | 負責 | 狀態 | 嘗試 | 驗收證據 |
|---|---|---|---|---|
| gitleaks-archive-path | architect | done | 0 | PR #348 |
| orjson-meteorjson-swap | backend | done | 0 | PR #350 |

## 卡住／待甲方決定

- （無）

## 注意事項（踩過的坑）

- （無）
