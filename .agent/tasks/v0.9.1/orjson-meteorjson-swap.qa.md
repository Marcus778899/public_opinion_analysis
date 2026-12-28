PASS 89f4ef1

# QA 證據：orjson-meteorjson-swap（PR #350）

全部由 qa 自己重跑。merge-base＝develop＝e79e619。改動檔：`pyproject.toml`、`uv.lock`、`docs/development-spec.md`、驗收測試 1 檔。

## 1. uv.lock 版本不變（tomllib 逐套件比對 develop 與本分支）

```
count 98 99
removed [('filelock', '4.2.4'), ('orjson', '3.13.0')]
added [('filelock', '4.7.0'), ('meteorjson', '3.13.0'), ('meteorjson-orjson', '0.1.0')]
CHANGED confluent-kafka 2.12.2   只有 json extra 少了 orjson
CHANGED quixstreams 3.28.1       只有 dependencies 少了 orjson
CHANGED public-opinion-analysis  只加 meteorjson[orjson]>=3.13.0
top: manifest excludes = ['orjson']
```

其他套件版本、來源、hash 都沒變。已讀安裝後的轉接套件：`.pth` 掛一個只攔 `orjson` 的 finder，把名稱指到 meteorjson。

## 2. 只裝正式相依

`UV_PROJECT_ENVIRONMENT=$TMPDIR/nodev uv sync --frozen --no-dev`（80 套件），以該直譯器匯入 heat、quixstreams 的 json、confluent 的 sync/async json_schema：

```
{"sys.modules": "meteorjson", "file": ".../nodev/lib/python3.12/site-packages/meteorjson/__init__.py", "quix": "meteorjson", "quix_rt": true, "sync": "meteorjson", "async": "meteorjson", "orjson": "absent", "meteorjson": "3.13.0", "meteorjson-orjson": "0.1.0", "filelock": "4.7.0", "pytest": "absent"}
```

## 3. app 映像檔

暫時的 compose（專案 `qa-orjson-swap-img`、tag `qa-orjson-swap-app:tmp`、`network_mode: none`），context 是工作目錄，`build --no-cache app` 成功。

同一支探測腳本在容器內：

```
{"sys.modules": "meteorjson", "file": "/app/.venv/lib/python3.12/site-packages/meteorjson/__init__.py", "quix": "meteorjson", "quix_rt": true, "sync": "meteorjson", "async": "meteorjson", "orjson": "absent", "meteorjson": "3.13.0", "meteorjson-orjson": "0.1.0", "filelock": "4.7.0", "pytest": "absent"}
```

heat 載入路徑：容器內用 `runpy.run_module("radar.streaming.heat", run_name="__main__", alter_sys=True)`（等同 `python -m`），atexit 印出模組。沒給設定，所以 main() 停在 `KafkaSettings bootstrap_servers Field required`（預期）：

```
RESULT orjson= meteorjson /app/.venv/lib/python3.12/site-packages/meteorjson/__init__.py quix= meteorjson heat_main_ran= True
```

接上 Kafka 的 heat 行為由整合測試涵蓋。

## 4. 測試與 lint（工作目錄）

```
uv sync --frozen                         Checked 91 packages
uv run --no-sync pytest tests/unit -q -n 4    2258 passed in 77.21s
pre-commit run --all-files               trailing whitespace / end of files / yaml / ruff / ruff format / bandit 全部 Passed
docker compose --env-file .env -f .worktrees/orjson-meteorjson-swap/compose.yaml run --rm test
                                         436 passed in 63.09s（含 tests/integration/streaming/test_heat_app.py）
```

驗收測試沒有 skip、xfail 或 mock。`git status --short` 空；`TODO(orjson-meteorjson-swap)` 無結果。

## 5. PR CI（run 52349857548，head 89f4ef1）

Check pass、Integration Test pass、Security pass。Security job（161914421072）log：

```
Dependencies (osv-scanner)  success
/home/runner/work/_temp/osv-scanner: OK
Scanned .../uv.lock file and found 99 packages
No issues found
```

有實際掃描，不是走 128「略過」那條。gitleaks：no leaks found。

## 6. 禁區與文件

- 沒有新增或修改掃描忽略（無 `osv-scanner.toml`）、沒有改 `src/`、沒有降版 orjson。
- 開發規格 7.20 有排除原因、轉接方式、2027-05-31、D-053。
- 沒有新增寫死的 port、網址、token。

## 清理

整合測試容器、volume、network、grafana 映像檔已 `down -v --rmi local`；qa 映像檔已刪；`$TMPDIR` 暫存已刪。專案 `radar` 沒有動。`--no-cache` 建置留下的 build cache 未清。

## 建議（不列 FAIL）

- commit 89f4ef1 的 `Co-Authored-By` 前少一個空行，併進了標題列。
- 合併後主目錄要 `uv sync`，開發環境的 `radar-app` 映像檔要重建才會換掉 orjson。
- `meteorjson` 維護到 2027-05-31，可開 backlog 提醒到期前複查。
