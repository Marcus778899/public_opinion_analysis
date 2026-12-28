PASS f925502

# QA gitleaks-archive-path（scan 通道）

只改 `.gitleaks.toml`（`git diff develop --name-only` 只有這個檔，+6 行）。

## 1. 8 筆發現都在封存底下
用 develop 的舊設定掃歷史（`gitleaks git --redact --no-banner -c <develop 的 .gitleaks.toml> .`）：`leaks found: 8`，全在 commit ed18b69、`.agent/tasks/v0.9.0/`：
- gitleaks-hash-key-fixture.md 1 筆、gitleaks-hash-key-fixture.report.json 3 筆
- gitleaks-security-report-fixture.md 1 筆、gitleaks-security-report-fixture.report.json 1 筆（含 AKIAZ7QH4XK2NB3RWP6M，報告引用的反例值）
- gitleaks-test-sentinel.md 1 筆、gitleaks-test-sentinel.qa.md 1 筆
共 8 筆，都是封存檔引用先前單的假值／哨兵／反例，沒有不在封存路徑的。

## 2. 新設定掃歷史（同 CI）
```
gitleaks git --redact --no-banner .
INF 561 commits scanned.  INF no leaks found   exit=0
```

## 3. 反例（$TMPDIR，同一份 .gitleaks.toml，gitleaks dir）
每個檔都放一個 AKIA 金鑰與一個 generic api_key。
- 仍被抓到（兩條規則都中）：`.agent/tasks/live.md`、`.agent/tasks/live.report.json`、`.agent/tasks/vx.txt`、`.agent/x.md`、`.agent/reports/r.md`、`.agentx/tasks/a/b.md`、`docs/d.md`、`src/x.py`
- 放行：`.agent/tasks/v0.9.0/a.md`、`.agent/tasks/v1.0.0.md`、`.agent/tasks/deep/x/z.md`（封存子目錄）、`tasks/t.md`（舊規則，保留）
進行中的 `.agent/tasks/<id>.md`、前綴相近的 `.agentx/`、非 .md 的 `v*` 都不會被放行；規則只針對路徑，沒有關掉規則或放寬其他 allowlist。

## 備註（不影響判定）
- allowlist 會放行 `.agent/tasks/` 底下任何子目錄；之後若在那裡放非封存子目錄也會被排除（回報已揭露）。
- 發版前需 security 逐條追認。
- worktree 因 sparse-checkout 沒有 `.agent/tasks/`，不影響上述歷史掃描。
