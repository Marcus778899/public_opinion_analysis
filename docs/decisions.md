# 決策紀錄

需要甲方決定的事都在這裡，由 manager 維護。流程：agent 提問 → manager 寫進「待決定」→ 甲方回覆 → manager 移到「已決定」。
其他文件一律用編號引用（例：見 D-003），不重寫內容。

## 待決定

<!-- 範本：
### D-001 一句話問題
- 背景：為什麼要決定（1–2 行）
- 選項：A. … ／ B. …
- 建議：A，理由一行
- 提出：architect（todo-design）
-->

## 已決定

### D-053 orjson 有 4 個未修補的漏洞、上游沒有修正版，怎麼處理
- 決定：A. 加新套件 `meteorjson[orjson]`（Trail of Bits 的修補版，把 `import orjson` 轉過去），並從相依排除 `orjson`；`filelock` 一併升到 4.3.0 以上。獨立發 v0.9.1，不併入 v0.10.0
- 理由：真的修掉漏洞、改動小；忽略掃描（B）漏洞還在，換掉 Quix Streams（C）工作量大
- 影響：`pyproject.toml`、`uv.lock`、開發規格的相依說明；`meteorjson` 的安全維護只到 2027-05-31，到期前要再檢查能否換回；提出：manager（每日 Dependency audit 失敗，run 52254282057）
- 日期：2026-12-29

### D-052 BBS 混合方案要不要導入
- 決定：C. 暫緩：階段 9 上雲時先驗雲端出口能不能連 PTT BBS，連得上再決定導入或不導入
- 理由：雲端連不上就整個不成立，先驗最便宜；離門檻只差約 7 秒、站規未確認、分開 IP 的成本要等雲端架構定了才知道
- 影響：v0.9.0 不導入 BBS collector；階段 9 加一項「雲端出口連 PTT BBS」驗證（`docs/reports/bbs-spike.md`「補實驗」）
- 日期：2026-11-16

### D-051 補實驗延遲階段跑滿 60 分鐘樣本仍不足時，要不要照樣測多條連線
- 決定：A. 不開 B、C，留 2 次登入給一次重跑延遲
- 理由：延遲是混合方案的前提，延遲沒證實時連線數再多也無法建議導入
- 影響：開發規格 7.31 G（bbs-retest-tool 的 M 階段開啟條件）
- 日期：2026-11-09

### D-050 補實驗報告合併後，PTT_BBS_* 要不要改回選填（推翻 D-046）
- 決定：A. 補實驗報告合併後改回選填（寫成註解），甲方清空 `.env` 的值並改小號密碼
- 理由：實驗後不再用到，值清空就不會進容器，#329 一起解決；compose 隔離單 `bbs-env-isolation` 不做，留 backlog
- 影響：D-046 在補實驗報告合併後失效；開發規格 7.31 G-6
- 日期：2026-11-09

### D-049 補實驗要不要實測同帳號同時連線數（取代 D-044）
- 決定：要測。開第 2、3 條時 `kick_other_session=False`、出現警告或被踢就停；每條連線算一次登入，計入補實驗的 3 次額度
- 理由：1 條連線最多顧約 4 篇，證實 3 條可顧約 12 篇，是擴大覆蓋唯一的路（D-048）
- 影響：開發規格 7.31 的上限與門檻 2；補實驗設計；D-044 不再適用
- 日期：2026-11-09

### D-048 看完 BBS spike 報告後，導入、不導入或補實驗
- 決定：B. 補做實驗；範圍另外盤問後由 `ae board scope` 確認
- 理由：甲方認為網頁版約 4.8 分鐘不符合「即時」；報告的延遲只算部分證實（`docs/reports/bbs-spike.md`），混合方案未實測
- 影響：v0.9.0 甲方驗收清單第 8 項；下一輪範圍
- 日期：2026-11-09

### D-047 熱門文章遠超過 1 條連線能顧的量，實驗還要照原計畫跑嗎
- 決定：C. 照原計畫跑實驗；報告另外評估「混合」：BBS 只顧最熱的前 N 篇（1 條連線顧得到的量），其餘留網頁版，門檻 2 對混合方案改用 N 篇計算
- 理由：同時熱門篇數 p90 = 33（`.agent/reports/bbs-hot-articles-stat.json`），1 條連線最多約 5 篇，原門檻 2 必然不成立；BBS 本身是否即時才是核心問題
- 影響：`bbs-spike-report` 與開發規格 7.31 C、F 要加混合方案的評估
- 日期：2026-11-09

### D-046 PTT_BBS_* 在 .env.example 改成必填（不註解）
- 決定：`PTT_BBS_USERNAME`、`PTT_BBS_PASSWORD` 取消註解，讓 `ae check-env` 檢查甲方有沒有填；D-009 的「選填寫成註解」對這兩個不適用
- 理由：註解掉 `ae check-env` 就不檢查，甲方沒填 agent 也不會知道；v0.9.0 的實驗一定要用到
- 影響：`bbs-spike-tool` 合併後，甲方要填好 `.env` 並在自己的終端機重跑 `ae check-env`，之後才能開新單；之後不再做 BBS 時取消這兩個變數另議
- 日期：2026-11-09

### D-045 實驗前甲方要不要先讀站規原文
- 決定：A. 跑實驗前甲方在瀏覽器讀站規與目標看板板規（約 10 分鐘）；查不到就照保守上限做、報告附條件；明文禁止就不做並改範圍
- 理由：agent 不連 PTT，調查沒取得原文，目前只是「沒讀到」，不能當成「沒有禁止」
- 影響：v0.9.0 實驗的甲方前置步驟；開發規格 7.31；`docs/reports/bbs-spike.md`
- 日期：2026-11-06

### D-044 要不要實測同時登入數
- 決定：A. 不測，報告以 1 條連線計算；P2 後真的需要時再由甲方決定是否補測
- 理由：主動開多條最可能被視為異常；只有需要 2 條以上連線時答案才有用
- 影響：開發規格 7.31；`tools/bbs_spike.py` 只開單條連線
- 日期：2026-11-06

### D-043 BBS spike 實驗用哪個相依套件
- 決定：A. PyPtt `==2.3.16`（LGPLv3），只放 `bbs-spike` group，不進服務、不對外散布
- 理由：AID 與關 log 現成，節流只要包一層；帳密交給第三方套件的對策是釘版本、`uv.lock` 雜湊、review 核對登入流程
- 影響：`bbs-spike-tool`（開工先對照 2.3.16 發布檔）；`pyproject.toml`、`uv.lock`
- 日期：2026-11-06

### D-042 v0.8.2 範圍：穩定性小版
- 決定：做 #281（producer fatal 後記 CRITICAL 並結束程式，交給 restart 恢復）、#282、#289（比照 D-023：2 CPU、2g、`INFERENCE_THREADS=2`）、#262、#268；順手清 #276、#263、#270、#277、#269、#271 剩下兩項（同分鐘重複 alert_id、英文殘留警告）
- 不做：#264（要重新設計基準）、#259、#251、#68、#69、#57、#178、#181、階段 9
- 理由：v0.8.1 期間的停擺與推論吃滿 CPU 都在這批，上雲前先修
- 影響：開發規格（producer 錯誤處理、connect、inference 資源）；#82、#240 已處理完關閉
- 日期：2026-11-04

### D-041 Connect 內部 topic 副本數從 1 改成多少（#282）
- 決定：改成 2 份副本（不是 3）；用 partition reassignment 增加副本，不刪資料、不重建 connector，動手前備份 connector 設定
- 理由：RF=1 時一台 broker 卡住 connect 就起不來；甲方選 2 份
- 影響：#282；開發規格 Kafka／connect 章節；`tools/` 建 topic 的設定
- 日期：2026-11-04

### D-040 正式推論要不要直接換成 BERT（跳過 shadow 3 天＋compare）
- 決定：A. 正式推論直接換 `bert-ckip-202610280849`（fp32），shadow 不開；#178 上雲後改成驗證已上線的 BERT
- 理由：開發環境沒有對外使用者；ckip 人工測試集 macro-F1 0.612（macbert 0.571、baseline 0.504），耗時與記憶體已過門檻（開發規格「順序 3 判定」）
- 影響：甲方已在 `.env` 設 `INFERENCE_MODEL_VERSION`；#178；開發規格第 6 章執行順序（模型切換）
- 日期：2026-11-04

### D-039 Kafka 三個對外 port 綁 0.0.0.0 要不要收斂（UAT v0.8.1 F-8）
- 決定：改綁 127.0.0.1，只給本機的已知服務連；排進 v0.8.1
- 理由：Kafka 沒有認證，綁 0.0.0.0 時同網段的人可讀寫 topic；其他服務（PG、api、connect…）都已綁本機
- 影響：`infra/docker-compose.yaml` kafka_1～3 的 ports；v0.8.1 範圍
- 日期：2026-11-04

### D-038 遺留的 `heat-replay-*` 內部 topic 與 consumer group 要不要清
- 決定：清掉，排進 v0.8.1；只刪 `heat-replay-*` 相關的 consumer group 與 Quix 內部 topic（changelog、repartition），其他 topic、group 不動
- 理由：回放測試的殘留，已不需要
- 影響：開發環境的 Kafka；v0.8.1 範圍
- 日期：2026-11-04

### D-037 agent-v1-cleanup 卡在流程狀態：仲裁判 TEST_WRONG 後實作不用改，工具仍要求 worker 再 commit
- 決定：A. 甲方在自己的終端機處理工具狀態（或回報 agent-engineering 修），之後照常派 qa
- 理由：工具狀態判斷漏了「仲裁後實作不需修改」的情況，不用空 commit 繞過
- 影響：agent-v1-cleanup（PR #273）等甲方處理完才派 qa「B」
- 日期：2026-11-02

### D-036 CI 要怎麼取得 agent-engineering 工具本體（工具 repo 是 private）
- 決定：A. fine-grained token（只給 agent-engineering 的 Contents 唯讀、設到期日），存成 repo secret `AE_TOKEN`（甲方已設定）
- 理由：權限最小、不公開工具、CI 跟著工具升級
- 影響：agent-v1-cleanup 的 ci.yml、sync_branch.yml 用 `AE_TOKEN` checkout 工具；token 到期要續
- 日期：2026-11-02

<!-- 範本：
### D-001 一句話問題
- 決定：A. …
- 理由：一行
- 影響：docs/contracts/todos.md §2、BE-01
- 日期：YYYY-MM-DD
-->

### D-001 導入 agent 團隊流程後，「骨架 → 停下確認 → 實作」的兩輪規則怎麼對應
- 決定：設計 PR（契約、骨架、驗收測試目錄）由甲方 `pr.py approve` 一次就是第一輪；實作單不再停下等甲方
- 日期：2026-10-20

### D-002 功能分支怎麼跟上 develop
- 決定：一律 `pr.py sync`（把 develop 併進分支），不 rebase、不 force push
- 日期：2026-10-20

### D-003 版本名稱
- 決定：用 semver，由 `release.py` 發版。階段 1～6 的成果以 `v0.6.0` 合進 `main`，不再等階段 3、5 驗收；之後每個階段一版（階段 7 = `v0.7.0`）。`stage-3`～`stage-6` tag 不補打，由 `v0.6.0` 涵蓋。階段 3 的 Stock 重新標註、階段 5 的 3 天驗收仍照開發規格第 6 章「執行順序」，之後再做
- 理由：main 停在階段 2 太久；兩項待驗收不影響其他階段發版
- 影響：開發規格第 6 章「執行順序」（派工單 `spec-release-order`）
- 日期：2026-10-20（同日修訂：原為等階段 3、5 驗收通過後才合進 main）

### D-004 開發規格第 6 章與進度
- 決定：第 6 章保留各階段範圍與驗收標準，作為 architect 的需求來源；進度表凍結在階段 6，之後進度只看 BOARD.md 與派工單；`TODO(...)` 標記改用 task_id
- 日期：2026-10-20

### D-005 需要外部 API 的工作
- 決定：sandbox 開放 `api.groq.com`、`api.telegram.org`、`www.ptt.cc`、`slack.com`、`hc-ping.com`，agent 可以自己跑；測試仍不可對真實 PTT 發請求
- 日期：2026-10-20

### D-006 專案自己的營運腳本放哪
- 決定：從 `scripts/` 搬到 `tools/`；`scripts/` 歸範本流程腳本（`update.sh` 會整個覆蓋）
- 日期：2026-10-20

### D-007 覆蓋率關卡需要的相依
- 決定：`pytest-cov` 加進 dev 群組（不進 production image）；`diff-cover` 只在 CI 裡 pip 安裝
- 日期：2026-10-20

### D-009 `.env.example` 把選填設定當成必填，`task.py new` 拒絕開單
- 決定：A. 選填設定在 `.env.example` 寫成註解（`GEMINI_API_KEY`、`OPENROUTER_API_KEY`、`API_CORS_ORIGINS`），甲方直接 commit 到 develop（eb6f81a，一次性例外）；之後新增選填設定一律寫成註解
- 日期：2026-10-20

### D-011 agent 的 `docker compose *` 權限可繞過「不可讀 .env」
- 決定：B. 維持放行 `docker compose *`，接受風險（資安 v0.6.0 M-3）
- 理由：甲方優先讓本機測試順暢；`.env` 只在本機，agent 規則仍禁止讀取
- 日期：2026-10-20

### D-008 `task.py new` 在 sandbox 裡無法開單
- 決定：B. 修上游範本：甲方在 sandbox 外跑 `check_env.py` 時寫「設定齊全」戳記（`.env.example` 雜湊，不含值），`task.py` 讀不到 `.env` 時改查戳記；修好前用 A（甲方以 `!` 代開單）。同一次範本修正一併處理 D-012 與 worktree 內 pytest 碰 `.env` 失敗、`pr.py merge` 在 sandbox 刪不掉 worktree 的 `.env` 連結而留下資料夾（甲方手動 `rm -rf .worktrees/<id>`）
- 日期：2026-10-20

### D-010 bot 允許清單沒設時要不要改成拒絕（fail closed）
- 決定：A. `TELEGRAM_ALLOWED_CHAT_IDS` 沒設就啟動失敗；要開放所有人必須明確設 `TELEGRAM_ALLOW_ALL=true`
- 理由：權限預設值應 fail closed，避免上雲或重建 `.env` 時漏設而默默對外開放（資安 v0.6.0 M-1）
- 影響：設計文件 9.2、開發規格 7.21、`.env.example`；不擋 v0.6.0，排進 v0.7.0（派工單 `bot-allowlist-required`）
- 日期：2026-10-20

### D-012 worktree 的 `.venv` 連結被當成未提交修改，`pr.py open` 拒絕
- 決定：A. 甲方在本機 `.git/info/exclude` 加 `.venv`（已執行）；上游範本 GITIGNORE 改成不加斜線，併入 D-008 的範本修正
- 日期：2026-10-20

### D-013 `task.py new` 建 worktree 時寫不進 `.claude/agents/`、`.mcp.json`、`.vscode/`，開單失敗
- 決定：A. 修上游範本：worktree 用 sparse-checkout 排除 `.claude/`、`.mcp.json`、`.vscode/`（甲方已更新範本）
- 理由：B 會讓 agent 能改 worktree 裡的 agent 設定，削弱保護
- 日期：2026-10-20

### D-014 階段 7 Dashboard 的呈現方式
- 決定：A. 階段 7 全用 Grafana（同時核可 `grafana/grafana-oss` image 與 `grafana-clickhouse-datasource` plugin）；自建 web 前端延到階段 9 一起做
- 理由：B 的好處與之後的前端需求重疊，等階段 9 有 HTTPS 再一起做
- 影響：開發規格 7.25、階段 9 範圍
- 日期：2026-10-20

### D-015 CI 加速要不要加新套件或付費 runner
- 決定：B. 加 pytest-xdist（dev 相依）；不用付費 runner
- 理由：甲方不要額外付費；免費的平行化可以加
- 影響：開發規格 7.26（做法第 15 項）、`test-infra-fast-waits`
- 日期：2026-10-20

### D-016 qa 跑不了 docker compose，整合測試無法獨立驗證
- 決定：A. qa 也可以跑 `docker compose *`（甲方已處理權限）
- 理由：qa 要能獨立驗證 CI 驗不到的項目（離線啟動、開發環境不受影響）
- 日期：2026-10-20

### D-017 Dashboard 變數注入（L-5 #120）怎麼防、怎麼驗收
- 決定：1. 使用者給的字串不進 SQL 結構：`$board`、`$min_score` 一律 percentencode、由 ClickHouse 解碼；驗收只用靜態檢查加正常值檢查，不寫攻擊字串（測試與實測皆同）
- 理由：寫攻擊字串測試的方向被安全機制擋下；改成從格式上保證不可能注入
- 影響：開發規格 7.25、`dashboard-min-score-select` 驗收條件 2
- 日期：2026-10-21

### D-018 封存派工單反覆觸發 gitleaks 誤判
- 決定：根治：gitleaks 不掃 `tasks/` 底下的封存（派工單、qa／review 報告），改 gitleaks 設定而非逐筆加忽略
- 理由：v0.6.0、v0.7.0、backlog 清理三次封存都觸發誤判，且每次修正單的報告又成為下一次的誤判來源
- 影響：gitleaks 設定（派工單 `gitleaks-archive-allowlist`，PR #153）；`tasks/` 只放派工流程文件，不可放設定值或密鑰；v0.8.0 security 審查要更新「`.gitleaks.toml` 存在、排除 `^tasks/`」並抽查 `tasks/` 新增內容；開發規格第 38 行忽略檔說明待下一張改開發規格的單補一句
- 日期：2026-10-21

### D-019 階段 8 BERT fine-tune 的分工
- 決定：A. agent 準備 fine-tune notebook、模型匯出與評估流程；甲方在 Colab／Kaggle 執行訓練並交回模型檔
- 理由：agent 無法操作 Colab／Kaggle
- 影響：開發規格階段 8 S8-01、`bert-design`
- 日期：2026-10-21

### D-020 推論服務的新套件
- 決定：A. 執行期 `onnxruntime`＋`tokenizers`，開發用 `onnx`（不用 torch＋transformers 推論）
- 理由：image 小、載入時不執行模型附帶程式；onnxruntime 有 Python 3.12 x86_64／aarch64 wheel
- 影響：開發規格 7.27、`bert-skeleton`
- 日期：2026-10-21

### D-021 預訓練模型
- 決定：D. ckiplab/bert-base-chinese（GPL-3.0）與 hfl/chinese-macbert-base（Apache-2.0）各訓一版，用人工測試集決定
- 理由：甲方接受 GPL 風險；模型只在自己的機器與 VM 使用、不對外散布。日後若要對外提供或散布模型、產品，須重新評估 GPL
- 影響：開發規格 7.27、`bert-notebook`、`bert-eval-report`
- 日期：2026-10-21

### D-022 notebook 端套件（只裝在 Colab，不進 `uv.lock`）
- 決定：A. `torch`、`transformers`、`optimum[onnxruntime]`
- 影響：`bert-notebook`
- 日期：2026-10-21

### D-023 shadow 推論的資源上限
- 決定：A. 2 CPU、1.5g 記憶體、`INFERENCE_THREADS=2`
- 影響：開發規格 7.27、`bert-shadow-inference`
- 日期：2026-10-21

### D-024 訓練資料（PTT 內文）上傳平台
- 決定：A. Colab，工作階段上傳、不放 Drive
- 理由：Kaggle 條款只取得摘要（非商用）、預設可見度查不到；甲方知悉兩平台條款皆未明文規範論壇內容
- 影響：`bert-notebook`
- 日期：2026-10-21

### D-025 預訓練模型只有 pickle 權重（`pytorch_model.bin`），notebook 怎麼載入
- 決定：B. ckiplab/bert-base-chinese 釘 SFconvertbot 的 safetensors 轉換 PR（`refs/pr/1`，commit `d3e55b839fccbf1bba9e194b8626b18b30fcc5f3`）只載 safetensors；hfl/chinese-macbert-base 沒有 safetensors，在 Colab 載 `.bin`，notebook 第一格要求 `torch>=2.6`（weights_only 預設）、釘 revision、`trust_remote_code=False`
- 理由：有 safetensors 就用；pickle 只在用完即丟的 Colab VM 解開，本機與 VM 仍只載 ONNX／JSON
- 影響：開發規格 7.27「威脅與對策」預訓練模型來源列、7.27 派工順序第 2 步；`bert-notebook`
- 日期：2026-10-22

### D-026 gitleaks 把 Hugging Face 的模型版本號（40 位 hex）誤判成密鑰，所有分支的 CI 都卡住
- 決定：A. `.gitleaks.toml` 只對 `generic-api-key` 加一條放行規則：變數名含 rev／revision／commit／sha **且**值是 40 位小寫 hex 才放行；不逐筆加 `.gitleaksignore`
- 理由：依類別根治、範圍窄，延續 D-018；之後新的 revision 不會再擋 CI
- 影響：`.gitleaks.toml`；chore 單 `gitleaks-revision-allowlist`（調查見 reports/bert-shadow-inference.gitleaks.md）；合併後 PR #165、#166、#167 sync
- 日期：2026-10-25

### D-027 v0.8.0 要不要等甲方訓練模型、shadow 跑滿 3 天才發版
- 決定：A. 現在發版；甲方只驗 README 與流程能看懂，模型相關驗收（docs/uat/v0.8.0.md S15–S18、甲方驗收清單第 2～7 項）改由 #178 追蹤，跑完補 `docs/reports/model-evaluation.md`
- 理由：程式、uat、資安都已驗完；模型好壞是資料結果，不影響這版程式能不能發（比照 D-003）
- 影響：v0.8.0 甲方驗收範圍；#178
- 日期：2026-10-26

### D-028 推文立場分類（設計 14.4）要不要做、排在哪
- 決定：B. 先不做，列 backlog #181，之後再設計；原提問的 D-029（標註 LLM）、D-030（送外部的資料範圍）一併延到設計時再問，選項與調查記在 #181
- 理由：甲方決定；甲方傾向推文短、量少，標註可直接交給 Claude 一次標完，不走文章那套 batch（設計時納入）
- 影響：設計 14.4 維持延伸功能；#181；docs/research/comment-stance.md
- 日期：2026-10-27

### D-031 要連續跑好幾天的驗收（階段 5 的 3 天、shadow 3 天＋compare）現在要不要做
- 決定：先不做，往後擺；階段 9 不等階段 5 的 3 天驗收，直接開始開發。多天驗收（階段 5 的 3 天、#178 的 shadow 3 天與 compare、階段 9 的 7 天）等上雲後在 VM 上一起跑
- 理由：甲方決定，先繼續開發；上雲後不用開 caffeinate、不怕開發機休眠，幾項長時間驗收可以重疊進行
- 影響：開發規格第 6 章「執行順序」第 7、8 項；#178；本機 shadow 先停
- 日期：2026-10-29

### D-032 停機期間漏抓的文章要不要回頭補
- 決定：B. 不補，接受缺口，在開發規格記下缺口日期；之後靠修好的補抓與上雲避免再發生
- 理由：開發環境的歷史缺口不影響功能；補抓量大（索引頁 300 頁以上加約 1 萬篇內頁）且有被 Cloudflare 擋的風險（#11）
- 影響：#180；開發規格記缺口（10-08～10-28，見 reports/gossiping-gap-investigate.json）；補抓深度修正另開單
- 日期：2026-10-29

### D-033 已存進資料庫、時間落在未來的 251 則推文要不要修
- 決定：A. 對這些推文所屬的 55 篇文章觸發一次重爬，由爬蟲依新規則（PR #211）覆寫；不直接改資料庫
- 理由：量小、走既有重爬流程、照單一寫入者規則；重爬後 219 則還原正確年份、32 則變 NULL
- 影響：chore 單（重爬 55 篇）
- 日期：2026-10-29

### D-034 Kafka 要不要從 4.1.0 升到 4.1.2
- 決定：A. 升級到 4.1.2（`KAFKA_VERSION` 改值、三台 broker 逐台重啟，不刪資料；CI 用新版跑整合測試驗證）
- 理由：10-28 管線停 10 小時是 4.1.0 的已知 bug（KAFKA-19888），4.1.2 已修；同一小版本的修正版，風險低
- 影響：開發規格 7.28 C；實作單 `kafka-upgrade-4-1-2`（排在 `pipeline-stall-alert` 之後）
- 日期：2026-10-29

### D-035 #254（基礎服務用範例密碼仍能啟動、PG port 沒綁本機）要不要排進 v0.8.1
- 決定：A. 排進 v0.8.1，跟 #80 一起做
- 理由：#253 的檢查只擋應用服務，基礎服務還是能用範例密碼啟動；PG 同網段可連，屬安全缺口
- 影響：開一張實作單處理 #254，v0.8.1 發版時間往後延
- 日期：2026-10-30
