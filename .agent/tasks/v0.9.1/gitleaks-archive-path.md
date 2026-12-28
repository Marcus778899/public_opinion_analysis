# 派工單 gitleaks-archive-path

- **類型**：chore
- **負責**：architect
- **通道**：scan
- **目標**：gitleaks 不掃 `.agent/tasks/` 封存（D-018 延伸），讓 develop CI 的 Security job 轉綠
- **背景**：develop CI 的 Secrets (gitleaks) 從 v0.9.0 封存 commit `ed18b69` 起報 `leaks found: 8`（CI run 43821273315）。封存已從 `tasks/` 搬到 `.agent/tasks/`（布告欄 `.agent/tasks/<版本>.md`、派工單 `.agent/tasks/<版本>/`），`.gitleaks.toml` 依 D-018 只排除 `^tasks/`。這是把 D-018 延伸到新的封存路徑，屬掃描誤判，不開新 D-編號；舊的 `^tasks/` 要保留（CI 掃整段歷史）。
- **設計依據**：`docs/decisions.md` D-018、D-026；`.github/workflows/ci.yml`（Secrets (gitleaks) 步驟）
- **相依**：無
- **負責檔案**：
  - `.gitleaks.toml`
- **禁區**：其他規則不放寬；不逐筆加 fingerprint／`.gitleaksignore`；不改 CI 與其他檔案；8 筆裡有任何一筆不在封存路徑或像真密鑰，就停下來回報，不放行
- **驗收測試**：無
- **驗收條件**：
  - [ ] 確認 8 筆發現都在 `.agent/tasks/` 封存底下而且都是假值，在回報裡逐筆列出路徑與規則
  - [ ] allowlist 盡量窄，只涵蓋封存（進行中的 `.agent/tasks/<id>.md` 要不要一起排除，由你判斷並寫理由），附上註解說明理由與 D-018
  - [ ] 對 git 歷史跑 `gitleaks git --redact --no-banner .`（同 CI），結果是 0 筆
  - [ ] 證明同樣格式的真密鑰放在封存路徑以外仍然會被抓到（用暫存檔或暫存 repo，附上指令與輸出）
- **驗證指令**：`gitleaks git --redact --no-banner .`
- **回報檔**：`.agent/reports/gitleaks-archive-path.json`

## 執行資訊（ae task 產生）

- Issue：#347
- 分支：`chore/gitleaks-archive-path`（從 develop 開出）
- 工作目錄：`.worktrees/gitleaks-archive-path`；所有修改、指令、commit 都在這裡做，回報檔寫在主目錄 `.agent/reports/`
