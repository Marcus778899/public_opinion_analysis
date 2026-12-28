# 雲端存取 PTT 與私有存取 Grafana 調查

結論：
- PTT 網頁版：站方是否擋雲端 IP，查不到站方公開說明。PyPtt 官方頁稱「PTT 封鎖雲端 IP」（作者聲明）；2022 年部落格見 Cloudflare 挑戰頁，dev.to 文章稱 GCP 連線常被擋。需在目標 VM 實測，不能只憑既有資料判定。
- PTT BBS：PyPtt 官方頁系統需求寫「非雲端環境」；term.ptt.cc 從雲端連線的案例查不到。
- Grafana：Tailscale Personal 免費 6 人、不需網域；Cloudflare Access＋Tunnel 免費 50 人，但對外發布 hostname 需自有網域（私有 hostname 不需公開網域）。

## 1. PTT 網頁版（www.ptt.cc，未對 ptt.cc 發請求）
| 年份 | 雲端商／來源 | 現象 | 來源 |
|---|---|---|---|
| 2020 | AWS、Linode（PTT SYSOP 板，搜尋摘要，未開原文） | 連不上，板上回覆稱舊有封鎖、清單久未更新 | https://www.ptt.cc/bbs/SYSOP/M.1607994960.A.681.html |
| 2022-05 | 未指明主機 | 回應為「DDoS protection by Cloudflare」，爬蟲停止回資料 | https://www.evanlin.com/ptt-cloudflare/ |
| 日期不明（dev.to 顯示 Jan 11，隱藏欄位 2025-05-25） | GCP | 「after PTT put the data behind Cloudflare protection, GCP connections were often blocked」 | https://dev.to/evanlin/golang-research-and-implementation-replacing-a-ptt-data-crawler-with-the-firecrawl-api-m96 |
| 2026（PyPI 頁現行） | 雲端 | 系統需求：「非雲端環境 (因 PTT 封鎖雲端 IP)」（PyPtt 作者聲明，非站方文件） | https://pypi.org/project/PyPtt/ |
- 2023～2026 具體 GitHub issue 與站方公告：查不到。
- 403／timeout 的實際回應碼：查不到（既有案例無原始回應碼）。

## 2. PTT BBS（PyPtt、term.ptt.cc）
- PyPtt 最新版：2.3.20，發布日 Nov 23, 2026；需求 Python >=3.11（https://pypi.org/project/PyPtt/ ）。
- 連線方式（WebSocket／Telnet／SSH）：PyPI 0.9.12 頁寫「choose between WebSocket and Telnet」，未提 SSH（https://pypi.org/project/PyPtt/0.9.12/ ，搜尋摘要）；最新頁查不到。
- 同帳號多重登入、踢線規則：查不到。PyPtt 舊手冊列 `LoginTooOften` 例外，但只適用 0.8.36（https://hackmd.io/@CodingMan/PTTLibraryManual_0_8 ，搜尋摘要）。
- PyPtt 專案 FAQ（pyptt.cc）：查不到連線或 IP 相關內容（頁面僅導覽）。

## 3. 私有存取 Grafana
| 方案 | 使用者／裝置限制 | 網域需求 | 手機 | 來源 |
|---|---|---|---|---|
| Tailscale Personal | 「Up to 6 users」「Unlimited user devices」「50 tagged resources included」；「only suitable for non-commercial use」 | 不需 | iOS、Android 官方 app | https://tailscale.com/pricing 、https://tailscale.com/download |
| Cloudflare Zero Trust Free | User Limit「50 users」 | 發布 hostname：「A domain on Cloudflare (required to publish applications)」 | 查不到 | https://www.cloudflare.com/plans/sase-zero-trust.md 、https://developers.cloudflare.com/tunnel/get-started/ |
| SSH tunnel（OpenSSH） | 無 | 不需 | 查不到（未查手機 SSH app） | https://man.openbsd.org/ssh （-L、-N） |
- Cloudflare 私有 hostname：「Enter the fully qualified domain name (FQDN)」，例 `wiki.internal.local`；需 cloudflared 2025.7.0+（https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/private-net/cloudflared/connect-private-hostname ）。手機端 WARP 是否可用：查不到。
- SSH tunnel 需 VM 的 22 port 可被連到或經跳板，與「不對外開 port」目標衝突，需另議。

## 4. 雲端 IP 被擋時的替代（官方文件）
- Tailscale exit node：「Exit nodes are available for all plans」；Linux 需開 IP forwarding；GCP Linux VM 有「known issue」（https://tailscale.com/kb/1103/exit-nodes ）。
- Tailscale subnet router：「Subnet routers are available for all plans」；Linux 需 IP forwarding（https://tailscale.com/kb/1019/subnets ）。
- 家中小主機跑爬蟲：查不到官方指引；Tailscale 與 Cloudflare 文件只涵蓋連線與出口，不涵蓋爬蟲合規。
- 建議：先在 VM 實測 www.ptt.cc 與 term.ptt.cc 的回應，若被擋，再比較 exit node 與家中主機；涉及付費或範圍取捨者交甲方決定。
