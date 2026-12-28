# 雲端 VM 選型調查（2026-11-25）

## 結論
- Oracle A1 免費額度官方現為 2 OCPU / 12 GB（原 4 OCPU / 24 GB），無法免費跑 4 vCPU / 16 GB；閒置回收與 home region 限制另有風險。
- 付費對照中，4 vCPU / 16 GB 的官方 USD 月費多數查不到，表內多為第三方數字，待甲方到各家主控台確認。
- Terraform state 可用 HCP Terraform 免費方案（500 managed resources）或 OCI native backend；備份可比 R2（10 GB 免費、egress 免費）與 B2（前 10 GB 免費）。

## 1. Oracle Always Free（ARM A1）
- 額度：「first 1,500 OCPU hours and 9,000 GB hours per month … equivalent to 2 OCPUs and 12 GB of memory」，最多 2 台（[docs](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)）
- 調降：舊額度 3,000 OCPU hours / 18,000 GB hours，生效日 2026-06-15（[InfoQ](https://infoq.com/news/2026/07/oracle-cloud-free-tier-limits/)，二手）；「2026-08-18 執行」僅見二手站，官方查不到
- 儲存：boot+block 合計 200 GB（須在 home region）；Object Storage 免費版 20 GB 合計、50,000 requests/月（同上 docs）
- 流量：「10 TB per month of outbound data」（同上 docs）
- 閒置回收：7 天內 CPU 95th percentile < 20%、網路 < 20%、記憶體 < 20%（A1）（同上 docs）
- 容量不足：官方用語為「out of host capacity」，建議換 AD 或稍後再試；A1 不可建於 South Korea North (Chuncheon) 的 AD（同上 docs）；大阪、新加坡官方說法查不到
- 超額：免費帳號超額實例被關閉，直到縮回 2 OCPU / 12 GB；PAYG 是否適用：官方 docs 寫「All tenancies get…」，支援人員口頭說法僅限免費帳號，官方未澄清（[InfoQ](https://infoq.com/news/2026/07/oracle-cloud-free-tier-limits/)）
- home region：官方要求 Always Free compute 建在 home region；更改方式官方查不到，論壇回報被擋（[論壇](https://forums.oracle.com/ords/apexds/post/request-to-enable-additional-region-for-always-free-tier-i-4815)，非官方）
- 註冊：需信用卡驗證，prepaid／虛擬卡不收；「US$300, valid for 30 days」試用；免費帳號不享 Oracle Support；「doesn't charge for Always Free resources after you upgrade」（[FAQ](https://www.oracle.com/cloud/free/faq/) 搜尋摘要）。授權金額 $100 查不到

## 2. 付費對照（4 vCPU / 16 GB / ~100 GB；Hetzner、Contabo 為 EUR，其餘 USD 非官方可核）
| 方案 | arm64 | 官方 TF provider | 月費（來源） | 流量 | 亞洲 |
|---|---|---|---|---|---|
| Hetzner | CAX31 為 8 vCPU/16 GB Arm，無 4 vCPU/16 GB 規格（[sparecores](https://sparecores.com/server/hcloud/cax31)）；CAX 新加坡查不到 | 未查證 | 官方僅「from」€5.49 Regular、€36.99 General Purpose（[官網](https://www.hetzner.com/cloud/)）；USD 查不到 | 查不到 | SIN 機房列於[官網](https://www.hetzner.com/cloud/) |
| Vultr | 查不到 | 未查證 | 官網 4 vCPU/16 GB 列 6 TB、$0.076/hr（[官網摘要](https://www.vultr.com/pricing/)，地區不明）；第三方 $120/mo（[whtop](https://www.whtop.com/plans/vultr.com/137606)） | 6 TB（同上） | Tokyo 有，價查不到 |
| Akamai/Linode | 查不到 | 未查證 | 官方頁 403／轉址，Tokyo 價查不到；NA 16 GB shared $96/mo 為 6 vCPU/8 TB（[官網](https://www.akamai.com/cloud/pricing)，搜尋摘要） | 8 TB（同上，非同規格） | Tokyo 查不到 |
| AWS t4g.xlarge | 是（t4g Graviton） | 未查證 | Tokyo $0.1728/hr，第三方非官方（[aws-pricing](https://aws-pricing.com/t4g.xlarge.html)） | 「100 GB of free data transfer out」（[官方](https://aws.amazon.com/ec2/pricing/on-demand/)） | Tokyo 官方價查不到 |
| GCP asia-east1 | c4a-standard-4 Arm：$0.208/hr 第三方（[DevZero](https://www.devzero.io/instances/gcp/c4a-standard-4)）；e2-standard-4 查不到 | 未查證 | 官方價查不到 | Taiwan egress 查不到（[官方](https://cloud.google.com/vpc/network-pricing) 截斷） | 彰化 |
| Contabo | 查不到 | 未查證 | 無 4 vCPU/16 GB；Cloud VPS 4 為 4 vCPU/8 GB「€4.40」（24 個月價，[官網](https://contabo.com/en/vps/)） | 「Unlimited」，附 fair usage | JP、SG 列於官網，方案對應查不到 |

## 3. Terraform state
- HCP Terraform 免費：「Free organizations are limited to 500 managed resources」，1 concurrent remote run；state 容量限制查不到（[docs](https://developer.hashicorp.com/terraform/cloud-docs/overview)）
- OCI：S3 相容 backend 官方標為 deprecated，建議 Terraform 1.12+ 用 native `oci` backend；native 以 `If-None-Match: *` 提供 locking（[Oracle](https://docs.oracle.com/en-us/iaas/Content/API/SDKDocs/terraformUsingObjectStore.htm)、[HashiCorp](https://developer.hashicorp.com/terraform/language/backend/oci)）

## 4. 備份物件儲存
- Cloudflare R2：「10 GB-month / month」免費，$0.015 / GB-month，「no charges for egress bandwidth」（[官方](https://developers.cloudflare.com/r2/pricing/)）
- Backblaze B2：「First 10GB storage is always free」，「Starts at $6.95 / TB / mo」，「Free egress up to 3x storage」，超出「$0.01/GB」（[官方](https://www.backblaze.com/cloud-storage/pricing)）
- OCI：見第 1 節（免費版 20 GB 合計，與 VM 共用）

## 查不到／待確認
- Hetzner CAX Singapore 與 USD 價；Vultr、Akamai Tokyo 官方價；GCP Taiwan 價與 egress；Contabo Arm；各家 Terraform provider 官方來源（未查證）；Oracle 大阪官方容量說法。
