# 即時輿情雷達

追蹤 PTT 看板的話題，在討論開始發酵的前幾分鐘偵測並用 Telegram 通知，同時提供情緒分析、推噓與爭議度。給想第一時間掌握 PTT 輿情的個人使用。

## 快速開始

1. 設定：在自己的終端機（不是 agent 的 sandbox）跑 `ae check-env`（`.claude/skills/agent-engineering/bin/ae`），依提示在 `.env` 填入缺少的值（Telegram 需要 `TELEGRAM_BOT_TOKEN`，並在 `TELEGRAM_ALLOWED_CHAT_IDS` 填自己的 chat id——沒填 bot 會拒絕啟動，要開放所有人必須另設 `TELEGRAM_ALLOW_ALL=true`（D-010）；情緒推論需要 `INFERENCE_MODEL_VERSION` 與 `models/` 下的模型；四個密碼 `POSTGRES_PASSWORD`、`CLICKHOUSE_PASSWORD`、`CLICKHOUSE_GRAFANA_PASSWORD`、`GRAFANA_ADMIN_PASSWORD` 都要自訂，留空或用範例值 `CHANGE_ME`／`change-me` 時 PG、ClickHouse、Grafana 與所有 app 服務都不會啟動）
2. 安裝：`make setup`（Python 3.12、[uv](https://docs.astral.sh/uv/)、Docker；`pre-commit install` 啟用 commit 前檢查）
3. 全部啟動（爬蟲、入庫、CDC、watchdog、API、Grafana、熱度警示、Telegram bot、情緒推論；會對真實 PTT 發請求，自動建表、topic 與 CDC connector）：

   ```bash
   docker compose -f infra/docker-compose.yaml --env-file .env --profile app --profile alerting --profile inference up -d --build --wait
   ```

   指令結束後所有容器都應該是 `running`／`healthy`（`radar_secret_check`、`radar_init`、`radar_apicurio_db_init` 是一次性工作，`exited (0)` 是正常的；`radar_secret_check` 是 `exited (1)` 代表有密碼還是範例值，log 會列出是哪幾個變數）。

   > **已經有資料後要換密碼**：PG 與 Grafana 的密碼只在第一次建立 volume 時套用，只改 `.env` 不會生效。PG 先執行 `docker compose -f infra/docker-compose.yaml --env-file .env exec postgres psql -U radar -d radar -c "ALTER USER radar PASSWORD '<新密碼>'"` 再改 `.env`；Grafana 用 `docker compose -f infra/docker-compose.yaml --env-file .env exec grafana grafana cli admin reset-admin-password '<新密碼>'` 再改 `.env`；ClickHouse 改 `.env` 後重新執行第 3 步即可。

   > **選擇性啟動**：上面的 `--profile` 決定開哪些服務，拿掉就不開。Kafka、PostgreSQL、ClickHouse、Debezium、Grafana、Kafka UI 不分 profile 一律啟動。
   >
   > | profile | 服務 | 什麼時候拿掉／加上 |
   > |---|---|---|
   > | `app` | init、api、scheduler、crawler ×3、ingest、cdc-watchdog | 核心，一定要有 |
   > | `alerting` | heat、bot | 不要 Telegram 通知時拿掉 |
   > | `inference` | inference | `.env` 沒設 `INFERENCE_MODEL_VERSION` 時拿掉 |
   > | `shadow` | inference-shadow | 預設不開；匯入 BERT 模型、設好 `INFERENCE_SHADOW_MODEL_VERSION` 後才加（見下方階段 8 第 5 步） |
   > | `labeling` | label-stream | 預設不開；會持續呼叫 LLM API（花額度），要串流標註時才加 |
   >
   > 全新環境一定要帶 `--profile app`：CDC connector 由 `init` 建立，沒有它時 `connect` 的健康檢查一直失敗、`--wait` 會在 5 分鐘後逾時（#309）。
   >
   > 注意：指令最後**不要**接服務名稱（例如 `… up -d inference`），接了就只會啟動那個服務和它依賴的基礎設施，其他服務（Grafana、watchdog、api、爬蟲、bot…）都不會起來。

4. 建立看板：`make seed`（api 已在上一步的容器裡，不需要另外 `make api`；Gossiping、Stock、Tech_Job，Scheduler 30 秒內開始爬取）；狀態：`curl localhost:8000/status`
5. 在 Telegram 對 bot 傳 `/start`，用主選單按鈕訂閱看板、看現在熱門與看板概況；Dashboard：瀏覽器開 `http://localhost:<GRAFANA_PORT>`，帳號 `admin`、密碼為 `GRAFANA_ADMIN_PASSWORD`，dashboard「radar」不需手動設定（第 3 步已一併啟動 Grafana）
6. 停止（資料保留在 volume）：

   ```bash
   docker compose -f infra/docker-compose.yaml --env-file .env --profile app --profile labeling --profile inference --profile shadow --profile alerting down --remove-orphans
   ```

7. 檢查：`make check`（lint + 單元測試）；整合測試需要 Docker：

   ```bash
   docker compose -f compose.yaml --env-file .env run --rm test
   docker compose -f compose.yaml --env-file .env down -v   # 做完清掉測試容器
   ```

端到端測試用假 PTT、獨立 volume，不碰開發資料（開發與 e2e 共用容器名稱，不能同時運作，#41）：

1. 開發環境有在跑就先用第 6 步的指令停掉（不刪 volume）
2. 啟動 e2e 環境：

   ```bash
   docker compose -f infra/docker-compose.yaml -f infra/docker-compose.e2e.yaml --env-file .env --profile app up -d --build --wait
   ```

3. 跑測試：`uv run --env-file .env pytest tests/e2e -m e2e`
4. 停止並刪除 e2e 專用的 volume（不碰開發資料）：

   ```bash
   docker compose -f infra/docker-compose.yaml -f infra/docker-compose.e2e.yaml --env-file .env --profile app down -v --remove-orphans
   ```

標註與訓練（階段 3）的指令見[開發規格](docs/development-spec.md)第 6 章與 [docs/labeling-guideline.md](docs/labeling-guideline.md)。

### BERT 與 shadow 比較（階段 8）

新模型先以 shadow 和現行模型並行推論，結果只寫 ClickHouse `predictions_shadow`，Telegram 與 Dashboard 仍只用現行模型。以下指令都在主目錄、自己的終端機執行；`python -m` 指令要帶 `uv run --env-file .env`，不然會缺 ClickHouse 帳密。細節與門檻見開發規格 7.27。

1. 匯出訓練資料：`uv run --env-file .env python -m radar.ml.training.export`，得到 `data/datasets/` 下的 `.jsonl` 與同名 meta 檔
2. fine-tune（Colab，免費版即可；D-019、D-021、D-024）。要跑兩次：第一次 `macbert`、第二次 `ckip`，每次下載 2 個模型包（一般版與 `-int8` 版），共 4 個：
   1. 瀏覽器開 <https://colab.research.google.com>，用 Google 帳號登入；跳出「開啟筆記本」視窗就選「上傳」，選這個 repo 的 `notebooks/bert_finetune.ipynb`（沒跳視窗就用選單「檔案 → 上傳筆記本」）
   2. 開 GPU：選單「執行階段 → 變更執行階段類型」，硬體加速器選 **T4 GPU** → 儲存。沒開的話第 3 部分會停下來說「沒有 GPU」
   3. 第一次跑：程式格維持 `BASE = "macbert"`（第一個灰底程式格裡，不用改）。按選單「執行階段 → 全部執行」，notebook 會從上往下自動跑
   4. 第一格在裝套件，約 1～3 分鐘。如果跳出「需要重新啟動工作階段」的提示，按「重新啟動」，再按一次「執行階段 → 全部執行」（這是正常的，第二次就不會再跳）
   5. 跑到「2. 上傳訓練資料」會出現「選擇檔案」按鈕，同時選第 1 步產出的兩個檔：`data/datasets/` 裡檔名相同的 `.jsonl` 與 `.meta.json`（按住 ⌘ 複選；有好幾組就選時間最新的那組）。上傳完會印出筆數與各類別數量
   6. 「3. fine-tune」是訓練，最久：跑 50 步後會印「預估總時間 X 小時」，目前資料量（約 3,300 筆）預估在 1 小時內。這段時間**不要關分頁、電腦不要睡眠**，免費版閒置太久會斷線，斷線後檔案全部消失要從頭來
   7. 最後一格會印出兩行 `bert-macbert-<時間>.zip  size=…  sha256=…`，把這兩行複製存起來（第 3 步匯入要對照），瀏覽器會自動下載這兩個 zip 到「下載」資料夾（瀏覽器問「允許下載多個檔案」請按允許；沒下載到就從左側資料夾圖示進 `/content/packages/` 右鍵下載）
   8. 第二次跑：把第一格的 `BASE = "macbert"` 改成 `BASE = "ckip"`，再「執行階段 → 全部執行」，到上傳那格要**重新選一次**同樣兩個檔，其餘同 4～7，得到 `bert-ckip-<時間>.zip` 與 `-int8.zip`
   9. 中途出錯：紅字最後一行會說原因（例如沒開 GPU、上傳的檔不對、預估超過 10 小時要把 `MAX_LEN = 512` 改成 `256`），照著改完再「全部執行」；看不懂就把紅字貼給我
3. 匯入（4 個 zip 各做一次）：`uv run --env-file .env python -m radar.ml.training.import_model --zip ~/Downloads/<檔名>.zip --sha256 <第 2 步存下來的 sha256 值>`，會放到 `models/<檔名去掉 .zip>/`。`--sha256` 必填，對不上就拒絕匯入（擋整包被換掉；不符時請重新下載，不要改填印出的實際值）。同版本已存在不會覆寫；檔案不存在、不是 zip、驗證失敗等錯誤會印一行中文說明與下一步
4. 評估：`uv run --env-file .env python -m radar.ml.training.evaluate --model models/<模型版本>`，結果在該資料夾的 `evaluation.md`；依開發規格 7.27「自行決定」挑一個進 shadow
5. 啟動 shadow：`.env` 設 `INFERENCE_SHADOW_MODEL_VERSION`（`models/` 下的資料夾名稱；沒設容器會不斷重啟），再執行：

   ```bash
   docker compose -f infra/docker-compose.yaml --env-file .env --profile app --profile shadow up -d --wait inference-shadow
   ```

6. 比較：shadow 運作至少 3 天、兩版重疊 ≥ 500 篇後，`uv run --env-file .env python -m radar.ml.training.compare --a <現行版本> --b <shadow 版本> --since <shadow 開始時間，例 2026-10-26T00:00:00+00:00>`，輸出 `models/<shadow 版本>/comparison.md` 與 `data/review/disagreements-<a>-vs-<b>.csv`
7. 依比較結果決定是否切換預設模型與 `TELEGRAM_SENTIMENT_MIN_SCORE`

## 功能

| 功能 | 版本 | 說明 |
|---|---|---|
| PTT 爬取與入庫 | v0.6.0 | Scheduler 排程、crawler ×3、ingest 寫入 PostgreSQL；管理 API 管看板 |
| CDC → ClickHouse | v0.6.0 | Debezium 把 PG 變更送進 Kafka，再寫入 ClickHouse 供查詢 |
| 情緒標註與模型 | v0.6.0 | LLM 主標註、Claude 交叉比對、人工測試集、訓練與評估（Stock 重新標註待補，見開發規格第 6 章） |
| 情緒推論 | v0.6.0 | 新文章即時推論情緒，結果寫 ClickHouse |
| 熱度偵測與警示 | v0.6.0 | 依推文速度與平常的倍數發出文章、看板警示（3 天驗收待做，見開發規格第 6 章）；v0.8.1 起回放與人工暴增寫到 `replay.alerts`、不推 Telegram，步驟見開發規格 7.20 |
| 停機補抓與停擺警告 | v0.8.1 | 爬蟲重啟後依停機時間往回補抓（最多 80 頁）；`cdc-watchdog` 在 ClickHouse 超過 30 分鐘沒新資料時記 ERROR 並送 heartbeat 失敗（開發規格 7.28） |
| 穩定性與自我恢復 | v0.8.2 | Kafka producer 進入 fatal 時服務結束、由 docker 重啟；Connect 內部 topic 2 份副本，停任一台 broker 照樣運作，健康檢查會發現 connector 不見（D-041）；init 遇 connector task 失敗先重啟；推論上限 2 CPU、2g |
| Telegram bot | v0.6.0 | 按鈕操作訂閱、現在熱門、看板概況、通知設定；警示含推／噓／箭頭、爭議度與情緒；v0.7.0 起沒設允許清單就拒絕啟動（D-010） |
| Dashboard | v0.7.0 | Grafana 6 個面板：各看板推文量、情緒分布與趨勢、爭議度最高的文章、近 24 小時警示、熱門文章排行（D-014） |
| PTT BBS spike | v0.9.0 | 一次性延遲實驗工具 `tools/bbs_spike.py`（甲方手動跑，第一次實驗見開發規格 7.31 B、補實驗 `retest` 見 7.31 G-1）；結論與建議見 [docs/reports/bbs-spike.md](docs/reports/bbs-spike.md)，導入與否見 D-052 |
| BERT 與 shadow 比較 | v0.8.0 | Colab fine-tune 中文 BERT、匯入 ONNX 模型包、shadow 並行推論、ClickHouse 比較兩版（見上方「BERT 與 shadow 比較」）；2026-11-04 起正式推論改用 `bert-ckip-202610280849`（D-040） |

## 架構

| 目錄 | 用途 |
|---|---|
| `src/radar/collector/` | Scheduler 與 crawler |
| `src/radar/ingest/` | 爬取結果寫入 PG |
| `src/radar/cdc/` | CDC 監控 |
| `src/radar/streaming/` | 熱度偵測 |
| `src/radar/ml/` | 標註、訓練、推論 |
| `src/radar/bot/` | Telegram bot |
| `src/radar/api/` | 管理 API |
| `src/radar/common/` | 設定、log、Kafka、DB 共用元件 |
| `notebooks/` | Colab fine-tune notebook（甲方執行） |
| `infra/` | docker-compose、Kafka、PG、ClickHouse、Debezium 設定 |
| `tools/` | 營運腳本：建 topic、ClickHouse migration、註冊 connector、seed（D-006） |
| `.agent/` | agent 團隊布告欄、派工單、回報（流程指令 `ae` 由 agent-engineering 提供） |

設計見 [docs/realtime-sentiment-radar-design.md](docs/realtime-sentiment-radar-design.md)，開發規格見 [docs/development-spec.md](docs/development-spec.md)。

## 開發方式

由 agent 團隊開發（規則見 `CLAUDE.md`）。分支：`main` ← `develop` ← `feat/…`、`fix/…`；每個階段合回 `main` 並打 tag（D-003）。
決策紀錄：`docs/decisions.md`；使用者測試：`docs/uat/`；資安審查：`docs/security/`。

## 版本

| 版本 | 日期 | 內容 |
|---|---|---|
| `stage-1`、`stage-2` | 2026-10 | 爬取入庫、CDC → ClickHouse |
| v0.6.0 | 2026-10-20 | 階段 3～6：情緒標註與模型、推論、熱度警示、Telegram 互動 |
| v0.7.0 | 2026-10-21 | 階段 7：Grafana Dashboard（情緒信心下限為下拉選單）；整合測試改用 compose test 服務並平行執行（#78）；bot 允許清單 fail closed（D-010） |
| v0.8.0 | 2026-10-28 | 階段 8：BERT fine-tune notebook（已在 Colab 實跑 macbert、ckip）、ONNX 模型包匯入、shadow 並行推論、兩版比較；ONNX 推論依長度分小批（選填 `INFERENCE_MAX_BATCH_TOKENS`）；authlib 漏洞升級；gitleaks 誤判根治（D-018、D-026）。模型進 shadow 與切換由 #178 追蹤（D-027） |
| v0.8.1 | 2026-11-04 | backlog 修正：停機後依時間補抓與停擺警告（#180）；Kafka 升 4.1.2（D-034）；推文年份推斷、未來時間推文重爬（D-033）；密碼範例值擋啟動、PG 只綁本機（#119、D-035）；bot 斷線重試、推送照允許清單、訂閱切換先回應；scheduler 查詢逾時；模型匯入 `--sha256` 與錯誤提示；回放不推 Telegram；gitleaks 放行收緊、CI 工具驗 checksum；joserfc 漏洞升級（#274）；CI 改用 agent-engineering v3 的 `ae ci`、移除 v1 流程副本（D-036）；Kafka 對外 port 只綁 127.0.0.1（D-039）；清掉回放殘留的 consumer group 與內部 topic（D-038） |
| v0.8.2 | 2026-11-04 | 穩定性小版（D-042）：producer fatal 後結束交給 restart（#281）；Connect 內部 topic 2 份副本、`/health` 與 connector 存在的健康檢查、watchdog 發現 connector 不見會告警（#282、D-041）；推論 2 CPU、2g、`INFERENCE_THREADS=2`（#289）；init 遇 task FAILED 先重啟（#262）；補抓終點改用檔名時間，標頭未來時間不會讓補抓停掉（#268）；模型匯入 `--sha256` 必填、錯誤訊息中文一行（#263、#270）；CI 先 checkout 工具再跑 PR 程式（#277） |
| v0.9.0 | 2026-11-10 | PTT BBS 即時資料來源 spike（#57）：站規與板規調查、熱門篇數統計、兩次 PyPtt 延遲實驗；補實驗（D-048、D-049）1 條連線輪讀 4 篇 p50 約 53 秒（網頁版約 5.3 分鐘）、同帳號 3 條同時連線證實；報告最終建議導入混合方案（前 12 篇走 BBS、其餘網頁版，導入前確認站規；D-047、D-052）；實驗工具修 ledger 誤刪與門檻選取規則；`PTT_BBS_*` 實驗後改回選填（D-050）；gitleaks 放行測試哨兵值與假雜湊鍵 |
| v0.9.1 | 2026-12-29 | 相依漏洞修補（D-053）：`orjson` 上游未修，改用 Trail of Bits 的修補版 `meteorjson` 並排除 `orjson`；`filelock` 升到 4.7.0；新增每日相依漏洞掃描；gitleaks 排除派工單封存（D-018）。`meteorjson` 只維護到 2027-05-31，到期前複查見 #351 |

## 下一步：v1.0.0

功能面到 v0.9.0 已完整（爬取、CDC、情緒推論、熱度警示、Telegram、Grafana、BERT 模型）。
v1.0.0 只剩階段 9 上雲：用 Terraform 建雲端環境並部署現有服務；上雲時一併驗證雲端出口能否連 PTT BBS（D-052），以及延後的多天驗收（D-031）。

## 授權

[PolyForm Noncommercial License 1.0.0](LICENSE)：禁止商業用途。
