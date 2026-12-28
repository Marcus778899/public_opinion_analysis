APPROVE 89f4ef1

# Review：orjson-meteorjson-swap（PR #350）

對照派工單、D-053、開發規格 7.20、官方公告（Trail of Bits 2026-12-10）。沒有需要修改的項目。

## 範圍

- 改動只有負責檔案 `pyproject.toml`、`uv.lock`、`docs/development-spec.md`，加 qa 的驗收測試；沒動 `src/`、沒加掃描忽略。驗收測試只有 qa 的 commit 6f1ff55 動過
- `uv.lock` 用 tomllib 比對 develop：移除 `orjson`，新增 `meteorjson` 3.13.0、`meteorjson-orjson` 0.1.0，`filelock` 4.2.4 → 4.7.0；其他套件只有 `confluent-kafka[json]`、`quixstreams`、專案本身的相依清單改變，版本不變
- `uv lock --check --offline` 通過，lock 與 `pyproject.toml` 一致

## 做法

- `meteorjson[orjson]` 放在正式相依，加 `[tool.uv] exclude-dependencies`，與 D-053 選項 A、官方遷移說明一致
- 讀過安裝後的轉接套件：`.pth` 在啟動時掛 finder，只攔 `orjson` 這個名稱，沒有其他行為。環境裡沒有 `orjson` 本體，公告說的「先載入就失效」不會發生
- `quixstreams`、`confluent_kafka` 都是模組層 `import orjson`，會經過轉接；Dockerfile、compose、Makefile 沒有用 `python -S`／`-I` 啟動
- `meteorjson` 有 cp312 的 manylinux x86_64、aarch64 與 macOS wheel，映像檔不需要編譯

## 漏洞確實修掉（自己跑，工作目錄的 `.venv`）

- OSV 查 `orjson` 3.13.0 是 4 個漏洞；`meteorjson` 3.13.0、`meteorjson-orjson` 0.1.0、`filelock` 4.7.0 都是 0 筆
- 經轉接後的行為，4 個裡驗了 2 個：
  - 快取鍵碰撞（CVE-2026-111182）：公告的範例經 `quixstreams.utils.json.loads` 回傳正確的鍵，沒有變成 `admin`
  - 已釋放的 memoryview（CVE-2026-111189）：丟 `JSONDecodeError`，沒有讀到已釋放的記憶體
- 兩個 `dumps` 溢位（CVE-2026-111186、CVE-2026-120506）沒有實測，依據是 OSV 與公告

## 測試與 CI

- 驗收測試重跑：12 passed；用全新的直譯器檢查實際載入的模組，有測到驗收條件
- 單元 2258、整合 436、`--no-dev`、app 映像檔內的載入路徑沒有重跑，採用 qa 證據檔
- PR CI（run 52349857548，head 89f4ef1）Check、Integration Test、Security 全綠。看過 Security 的 log：osv-scanner 掃了 `uv.lock` 99 個套件，`No issues found`，不是走「沒有相依清單，略過」

## 文件

開發規格 7.20 有原因、轉接方式、失效條件、維護期限 2027-05-31，並引用 D-053；與實作相符。

## 提醒 manager（不擋合併）

- commit 89f4ef1 的 `Co-Authored-By` 前少一個空行，併進標題列；只影響 log 外觀
- 合併後主目錄要 `uv sync`，`radar-app` 映像檔要重建，執行中的服務才會換掉 `orjson`
- `meteorjson` 2027-05-31 停止維護，建議開 backlog issue 在到期前複查；目前只寫在文件裡，沒有東西會提醒
