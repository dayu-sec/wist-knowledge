# wist-knowledge

wist 的**知识库**——网关装载后用于：采集单元 / 包 / 工作模板、用途推断、发现方向策略。
（这些是**人审定**的知识（代码里称「策展数据」），区别于 agent 自动上报的「事实」。）

## 文件

| 文件 | 网关配置段 | 作用 |
| --- | --- | --- |
| `catalog.toml` | `[content] catalog_file` | 采集单元目录（`sources` / `match` / `rule_ref` / 就绪度） |
| `packs.toml` | `[content] packs_file` | 采集包（基线包 ⊕ 特性包） |
| `templates.toml` | `[content] templates_file` | 常驻工作模板（按 `machine_class` 组合包）——**决定「系统类型」建议** |
| `purpose-rules.toml` | `[purpose] rules_file` | 用途推断规则 |
| `aspect-policies.toml` | `[discovery] policies_file` | 发现方向策略（下发给 agent） |
| `metrics-app-registry.toml` | `[metrics] registry_file` | `app` / `role` 推断的取值闭集（选择类 label）；**不随知识包下发**，由网关单独装载 |
| `sensitivity-policy.toml` | 同 `catalog.toml` 目录（可选） | 采集敏感度策略表（随 `catalog_version` 生效） |
| `service-faces.toml` | 同 `catalog.toml` 目录（可选） | 服务类型 → 采集面投影（随 `catalog_version` 生效） |
| `exporters.toml` | 同 `catalog.toml` 目录（可选） | 导出器运行参数：二进制**搜索目录** + 周期 / 超时（网关 `POST /api/v1/agent/exporter-policy:poll` 下发） |
| `server-software.toml` | 同 `catalog.toml` 目录（可选） | 服务器软件白名单（产品层 `id` / 分类 / pattern + 排除项）：Windows / Linux `package` 明细筛选与 `package.product_id` 归属用（统一下发端点 `POST /api/v1/agent/knowledge-tables:poll`） |
| `security-libraries.toml` | 同 `catalog.toml` 目录（可选） | 安全相关共享库白名单（分类 + 库族前缀）：Linux `package` 的 `kind = library` 明细筛选用（统一下发端点 `knowledge-tables:poll`） |
| `governed-software.toml` | 同 `catalog.toml` 目录（可选） | 治理软件分类规则（agent / middleware / runtime 的有序 pattern）：`governed_software[]` 类别判定用（统一下发端点 `knowledge-tables:poll`） |

> **采集面词表**：`catalog.toml` 的 `[[families]]` 是**运行期词表的唯一来源**（ID、平台归属、
> 中英名称与说明）。网关从包装载它，新增面**不用发网关**；面元数据、采集能力契约、校验链、
> 知识包发布/回退与新增面的标准流程，见
> [`collection-family-capability-contract.md`](../../wist-design/doc/design/center/collection-family-capability-contract.md)。

版本（各自在文件内声明；文件/版本键清单统一登记在 `scripts/tables.py`）：`catalog_version = 48`（目录 / 包 / 模板 / 敏感度 / 服务投影）、`template_version = 28`（macos）/ 26（linux-host）/ 6（windows-server）、
`policy_version = 4`（发现策略）、`purpose_version = 6`（用途规则）、`exporters_version = 1`（导出器运行参数）、`server_software_version = 4`（服务器软件白名单）、`security_libraries_version = 1`（安全相关共享库白名单）、`governed_software_version = 1`（治理软件分类规则）、
`schema_version`（指标 label 注册表，见文件内声明）。**改内容要 bump 对应版本**——
已授权的工作锁在它展开时那一版目录上（`standing_work.catalog_version`），换版不追改在跑的工作；
用途规则那个版本是**建议的归因锚**（见网关侧 `docs/design/knowledge-content-management.md` §8.2）。

## 创作源

本仓就是**创作源**（2026-09 起从 `wist-design/jumo/model/content/` 迁来）：改内容只改这里。
网关侧只**读**——部署时把这几份拷进它的配置目录（如 `content/`），不在代码里内嵌默认副本
（内嵌就有两份真相，改内容必然漂移）。

仓外引用数据的位置：

| 位置 | 用途 |
| --- | --- |
| `wist-gateway/src/app/{content,purpose,discovery_policy}.rs`、`src/api/tests.rs` | 用**真实数据**跑装载/推断/下发；**缺数据即失败**（不再静默跳过）。定位：`WIST_KNOWLEDGE_DIR` 优先，否则 `<网关仓>/../wist-knowledge` |
| `wist-gateway-stack/dev/svc.sh` | 开发态把三件套拷进 `~/.wist-gateway/content`（`WIST_KNOWLEDGE_DIR` 可覆盖源目录） |

网关的 `cargo test` 除了本仓，还读**模型仓 `wist-design`**（`jumo/model/static/.../families.mju`，校验采集面闭集一致），
定位：`WIST_DESIGN_DIR` 优先，否则 `<网关仓>/../wist-design`（本地开发仓组里它在上一级）。
CI 把两个仓都 checkout 成网关仓的同级目录（见 `wist-gateway/.github/workflows/build-and-test.yml`）。

## 发布

本仓发布的是**制品**（知识包），走 `alpha → beta → main` 三通道：

| 分支 | 用途 | 打什么 tag |
| --- | --- | --- |
| `alpha` | 开发线：新内容先在这里迭代 | `vX.Y.Z-alpha` |
| `beta` | 候选线：从 `alpha` 合入，现场预发验证 | `vX.Y.Z-beta` |
| `main` | 稳定线：从 `beta` 合入 | `vX.Y.Z` |

**打 tag 即出可下载包**（`.github/workflows/release.yml`，tag `v*.*.*` 触发）：

1. 在 `alpha` 上 bump `version.txt`（版本权威；`gx adm v_patch` / `v_feat`）→ commit / push
2. 在**对应分支**上打 tag：`gx adm tag_alpha` / `tag_beta` / `tag_stable`
   （`version.txt` 是**核心版本**，tag 只多一个通道后缀；`package.sh` 会核对核心版本，
   防“打了 tag 却忘了 bump”）
3. `alpha` / `beta` 在 GitHub Release 上标为 **prerelease**；只有 `main` 的 `vX.Y.Z` 是正式版

下游一律按**显式 tag** 引用（栈里是 `ARTIFACT_HOME` + `KNOWLEDGE_PATH`）：生产钉 stable、
预发钉 beta、尝鲜钉 alpha。COS 的 `latest/` **只在 stable 时移动**，预发布不会把现场“最新”指到通道版。
推分支/合入用普通 PR：`alpha → beta → main`，tag 只在对应分支上打（workflow 会提示不一致但不拦）。

产物（GitHub Release 附件 + workflow artifact，保留 7 天）：

- `wist-knowledge-<version>.tar.gz` —— 顶层一层同名目录，内含全部策展数据（清单见 `scripts/tables.py::PACKAGE_FILES`）+ `manifest.json`
  （`version` / `created_at` / `commit` / `content_versions` / 每份文件的 sha256）
- `wist-knowledge-<version>.tar.gz.sha256`
- `wist-knowledge-<version>.tar.gz.sig` —— **仅在 CI secret `KNOWLEDGE_SIGNING_KEY` 配了时**产出

### 签名（一把钥匙，与安装脚本那套同一简单度）

签的是 **sha256 摘要的十六进制文本**（与 `.sha256` 里那串同一段字节），Ed25519，base64 一行。
私钥**只在** CI secret `KNOWLEDGE_SIGNING_KEY`，不进仓、不进网关；网关侧只配公钥。

**当前生效的签名公钥就在本仓**：`keys/knowledge-signing.pub.pem`（公钥是公开信息）。
部署侧拿它去配网关（`[knowledge] signing_public_key_file`），任何人都能拿它**本地复核**一个包：

```bash
# 拿 release 附件与仓库里的公钥，手工验一遍（不依赖网关）。
# 注意 `tr -d '\n'`：签名时用的是 `printf '%s'`（**不带换行**），awk/echo 会多补一个换行就验不过了。
awk '{print $1}' wist-knowledge-<版本>.tar.gz.sha256 | tr -d '\n' > /tmp/msg
base64 -d < wist-knowledge-<版本>.tar.gz.sig > /tmp/sig.bin
openssl pkeyutl -verify -pubin -inkey keys/knowledge-signing.pub.pem \
  -rawin -in /tmp/msg -sigfile /tmp/sig.bin                            # → Signature Verified Successfully
```

换钥匙（很少发生）：重跑 `gen-signing-key.sh` → 私钥更新 secret → **新公钥入库替换 `keys/`** →
各网关换掉那份公钥文件并重启。**换锚要挨个动网关**，所以别轻易换。

```bash
./scripts/gen-signing-key.sh ./keys      # 只需一次：生成一对钥匙
#  私钥 → GitHub secret KNOWLEDGE_SIGNING_KEY（内容 = 整个 PEM）
#  公钥 → 入库为 keys/knowledge-signing.pub.pem（可公开）
#         部署侧拷成 <网关配置目录>/state/knowledge-signing.pub.pem，
#         并在 wist-gateway.toml 里写 [knowledge] signing_public_key_file = "state/knowledge-signing.pub.pem"
```

配了公钥的网关会**拒收未签名/验不过**的包；没配就只记 sha256。
私钥丢了 = 以后的新包都签不出来（要重生成并到**每台**网关换公钥）—— 所以把它存在只有发布流程能取到的地方。

本地预览与自测：`./scripts/package.sh --dry-run`（版本取自 `version.txt`；显式传 `--version` 时
**核心版本**必须与它相同，可带 `-alpha` / `-beta` 通道后缀）。CI（`ci.yml`）在三个分支上跑同一套门禁：
`bash -n scripts/*.sh` + 试打包 + `scripts/check_tables.py`（TOML 解析 + agent 表结构校验，清单来自 `scripts/tables.py`）。

为什么打成包、而不是让网关读本仓目录：形态对齐既有「Agent 安装包」——管理面录入 / 离线投放 /
版本历史 / 内容寻址。**网关侧的导入流程还没做**（生效版本指针、签名、schema 兼容校验、旧版共存），
见后续设计稿。
