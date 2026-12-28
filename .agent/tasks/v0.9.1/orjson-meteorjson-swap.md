# 派工單 orjson-meteorjson-swap

- **類型**：fix
- **負責**：backend
- **通道**：full
- **目標**：修掉每日 Dependency audit 的漏洞：`orjson` 改由修補版 `meteorjson` 取代並從相依排除，`filelock` 升到 4.3.0 以上
- **背景**：
  - 甲方已選 D-053 的 A；失敗紀錄是 CI run 52254282057（`orjson` 4 個、`filelock` 30 筆）
  - `orjson` 由 `quixstreams` 與 `confluent-kafka[json]` 帶入，本專案程式沒有直接 import；`filelock` 由 `tokenizers` → `huggingface-hub` 帶入
  - 官方做法：<https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson>（`meteorjson[orjson]` 轉接、uv 的 `exclude-dependencies`）；公告提醒 `orjson` 若先於轉接載入，轉接會失效
  - 還沒有人實際試裝過；相容性由本單驗證
- **設計依據**：`docs/decisions.md` D-053；開發規格 7.20「相依套件」
- **相依**：無
- **負責檔案**：
  - `pyproject.toml`
  - `uv.lock`
  - `docs/development-spec.md`
- **禁區**：不新增 `osv-scanner.toml` 或任何忽略；不升其他套件；不改 `src/`；不降版 `orjson`。轉接行不通、或需要動到這些，就停下回報
- **驗收測試**：
  - `tests/unit/acceptance/orjson-meteorjson-swap/`
- **驗收條件**：
  - [ ] `uv.lock` 沒有 `orjson` 套件本體，`filelock` ≥ 4.3.0；除了 `meteorjson` 與它的轉接套件，其他套件版本不變（附 diff 摘要）
  - [ ] Quix Streams 的 JSON 序列化與 `confluent_kafka` 的 JSON schema 模組實際用到的都是 `meteorjson`；只裝正式相依（`uv sync --frozen --no-dev`）時也成立
  - [ ] 在 app 映像檔內以 `python -m radar.streaming.heat` 的載入路徑確認同一件事（附指令與輸出）
  - [ ] 單元測試全過；整合測試全過，含 `tests/integration/streaming/test_heat_app.py`
  - [ ] PR 的 CI Security job 裡 osv-scanner 實際有跑，而且 0 個漏洞
  - [ ] 開發規格 7.20 記下為什麼排除 `orjson`、轉接方式，以及 `meteorjson` 只維護到 2027-05-31（引用 D-053）
- **驗證指令**：`uv sync --frozen`；`uv run pytest tests/unit -q -n 4`；`docker compose --env-file .env -f .worktrees/orjson-meteorjson-swap/compose.yaml run --rm test`；`pre-commit run --all-files`
- **回報檔**：`.agent/reports/orjson-meteorjson-swap.json`

## 執行資訊（ae task 產生）

- Issue：#349
- 分支：`fix/orjson-meteorjson-swap`（從 develop 開出）
- 工作目錄：`.worktrees/orjson-meteorjson-swap`；所有修改、指令、commit 都在這裡做，回報檔寫在主目錄 `.agent/reports/`（用 Write 工具，Bash 寫會被 sandbox 擋）
- 環境：用自己的，不共用主目錄的（這張單會改相依（pyproject.toml、uv.lock））。要跑指令前，工作目錄裡還沒有 `.venv`、`node_modules` 就先在工作目錄跑 `make setup`（qa 也一樣）；之後改了相依就再跑一次。不要在主目錄裝
