# 更新日志

本文件记录 `wist-knowledge` 的所有重要变更。格式遵循 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)，
版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

> 说明：自 0.1.5 起维护本文件。

## [1.4.0-beta] - 2027-01-02

与 `1.4.0`（alpha 通道 `v1.4.0-alpha`）内容相同，推进到 beta 通道（代码与制品内容无变化）。

## [1.4.0] - 2027-01-01

### 变更

- `server-software.toml` 升级到产品层（`server_software_version` 3 → 4）：144 个产品
  （`[[products]]`：产品 id / 分类 / 名称 / 匹配 pattern，可选 `canonical`）；
  Windows / Linux 软件明细新增 `package.product_id` / `package.category`，供事件发现按
  产品身份匹配漏洞；类别由网关从产品派生下发，旧 agentd 仍可继续使用。
- `compat.json` 要求 `wist-gateway >=0.104.0`（旧网关无法解析产品层格式）。

## [1.3.0] - 2026-12-31

### 变更

- `server-software.toml` 补齐常见服务的 Windows 可执行名 / 服务名（`server_software_version` 2 → 3）：
  数据库（`mysqld.exe` / `mariadbd.exe` / `postgres.exe` / `mongod.exe` / `redis-server.exe` /
  `sqlservr.exe` / `MSSQLSERVER` 等）、Web（`nginx.exe` / `httpd.exe` / `w3wp.exe` / `W3SVC` /
  `iisexpress.exe` / `tomcat8-11.exe`）、运行时（`python.exe` / `node.exe` / `javaw.exe`）、
  监控 / 安全 / 远程接入 / 虚拟化（`splunkd.exe` / `msmpeng.exe` / `sshd.exe` /
  `openvpnserv.exe` / `wireguardtunnel` / `dockerd.exe`）。

## [1.2.0] - 2026-12-30

### 新增

- Windows 安全审计事件补齐（issue #96）：
  - `windows-evtlog-logon` 加入 Security 4776；
  - `windows-evtlog-service` 加入 Security 4699、4946、4947；
  - `windows-evtlog-rdp` 加入 TerminalServices-RemoteConnectionManager 1149，
    并将 RDP 单元提升为 active；
  - 新增 `windows-evtlog-object-access`（5140/5145）、`windows-evtlog-winrm`（91）、
    `windows-evtlog-wmi`（5858）、`windows-evtlog-taskscheduler`（106/140/141）、
    `windows-evtlog-defender`（5001/5007/5013/1150/1151）；新单元加入 `windows-base`。
- `catalog_version` 47 → 48，三个模板 `template_version` 各 +1。

## [1.1.0] - 2026-12-30

### 新增

- 新增采集面 `ApplicationMetrics`（应用指标）：与 `ApplicationLog` 对称，按主机配置指标来源
  （管理 API `/file-metric-sources`），网关物化为 `host_config` 单元
  `file-metrics-<source_id>`（来源 kind `FileMetrics`）；无知识库单元、不进基线。
- `catalog_version` 46 → 47，包 / 模板 / 敏感度策略 / 服务投影同步。

## [1.0.1] - 2026-12-30

### 修复

- Windows `windows-evtlog-process`（Security 4688 原生进程创建）恢复为默认基线：
  新 agent（>=0.76.0）不再依赖旧的全量 Security 兼容单元；4688 与 Sysmon Event 1
  并行采集，Sysmon 未安装、配置缺项或通道故障时仍保留进程创建正交证据。
- `windows-security-extra` 只保留手写 spec 才启用的 RDP 会话单元；
  `catalog_version` 45 → 46，三个模板 `template_version` 各 +1。

## [1.0.0] - 2026-12-29

**结构与内容契约升级到 1.0.0：三张 agent 模式表 + 统一内容注册表。**

### 新增

- `server-software.toml`：**服务器软件白名单**（`server_software_version = 2`），
  分类（database / web / messaging / runtime / monitoring / security / remote_access /
  virtualization / backup / mail_collab / directory / finance_erp / office_oa）与 `exclude`
  排除项；含国产商业软件（金蝶 / 用友 / 浪潮 / 远光 / 鼎捷 / 泛微 / 致远 / 蓝凌 / 达梦 /
  人大金仓 / 神通 / 南大通用 / 东方通 / 中创 / 奇安信 / 深信服 / 启明星辰 等）。
  含 Linux 包名别名（`mssql` / `dameng` / `dm8`）；Linux agentd 匹配前会去包名词尾数字
  （`apache2` / `php8.2` / `kingbase8` 均可命中），上报保留原始包名。
- 网关新增 `POST /api/v1/agent/knowledge-tables:poll` 统一下发三张 agent 模式表
  （`server-software.toml` / `security-libraries.toml` / `governed-software.toml`）；
  agentd 一次拉取、逐表落盘并内置最小集兜底。
- `security-libraries.toml`：**安全相关共享库白名单**（`security_libraries_version = 1`），
  crypto / ssh / network / compression / xml / database / auth / image / regex 九类库族前缀；
  agentd 用于 Linux `package` 的 `kind = library` 明细筛选（替代原
  `discovery/library.rs::WHITELIST` 代码常量）。
- `governed-software.toml`：**治理软件分类规则**（`governed_software_version = 1`），
  agent / middleware / runtime 三类有序 pattern；agentd 用于 `governed_software[]`
  类别判定（替代原 `discovery/governed.rs::RULES` 代码常量）。

### 变更

- 新增内容注册表 `scripts/tables.py`（文件 / 版本键 / 打包清单 / agent 表）/单一来源，
  `package.sh`、`check_content_versions.py`、CI 与新增的 `scripts/check_tables.py`
  （TOML + agent 表结构校验，PR 阶段即拦）都从它派生；新增 `scripts/test_tables.py`
  自检脚本（注册表覆盖 / 表结构 / 内容版本单调性 / CLI 拒坏表）。
- 修正 `check_content_versions.py` 对 `templates` 列表版本的判定：最大值不变但新增模板
  （旧版本全保留）现在正确放行；旧值被更低的数替换/最大值下降仍拒。

## [0.26.0] - 2026-12-21

**Windows 安全审计事件：按内容面拆分的过滤单元。**

### 新增

- `windows-evtlog-logon` / `windows-evtlog-identity-audit` / `windows-evtlog-service` /
  `windows-evtlog-powershell`：按 family 拆分，来源带 Event ID 白名单；
- P1 feature 包 `windows-security-extra`：`windows-evtlog-rdp`（RDP 会话）与
  `windows-evtlog-process`（4688 原生进程创建）；两者保持 `status = "draft"`，
  自动展开不选，通过手写 spec 显式开启；
- `windows-base` / `windows-server` 模板接入上述 P0 单元。

### 变更

- 旧全量 `windows-evtlog-system` / `windows-evtlog-application` /
  `windows-evtlog-security` 标 `max_agentd_version = "0.75.0"`，只保留给旧 agent；
- 新单元标 `min_agentd_version = "0.76.0"`；
- `catalog_version` / `packs` / `templates` / `sensitivity-policy` / `service-faces`
  全部 44 → 45；三个模板 `template_version` 各 +1（macos 25→26、linux-host 23→24、
  windows-server 3→4）；包版本 0.26.0；
- 要求网关 `>=0.95.0`（来源 `event_filter` 与 `max_agentd_version` 支持）。

## [0.25.0] - 2026-12-21

**Windows 主机指标：新增单元 `windows-host-metrics`（接入 `windows-base` 基线）。**

### 新增

- `catalog.toml`：新单元 `windows-host-metrics`（family `HostMetrics`、`capability = collect_metrics`、
  `platform = windows`、`origin = curated`、`rule_ref = agent_uplink`、`requires_privilege = none`、
  `min_agentd_version = "0.75.0"`，来源 `kind = "MetricInterval"` / `target = "15s"`）。
- `packs.toml`：`windows-base` 的 `families` 增 `HostMetrics`、`unit_refs` 增 `windows-host-metrics`。

### 变更（catalog_version 43 → 44）

- 12 个 pack、3 个 template、`sensitivity-policy.toml`、`service-faces.toml` 的 `catalog_version` 全部 44；
- `templates.toml` 三个模板 `template_version` 各 +1（macos 24→25、linux-host 22→23、windows-server 2→3）。

### 兼容 / 升级顺序

- `compat.json`：`requires.wist-gateway >=0.94.0`（页面展示 CPU 使用率需要网关的 `cpu_usage_percent`）；
  单元自身 `min_agentd_version = "0.75.0"`（`wist-agentd` 0.75.0 起才有 Windows 逐核 CPU）。
- 顺序：网关 0.94.0 → 本包 → `wist-agentd` 0.75.0（agentd 未到位时单元标 `agent_too_old`，不下发）。

## [0.24.0] - 2026-12-20

**Windows 网络流：Sysmon 连接事件单元（`windows-sysmon-flow`）+ `NetworkFlow` 面加 Windows。**

### 新增

- `catalog.toml`：`NetworkFlow.platforms` 加 `windows`（family 语义补充：Windows 为 Sysmon 连接事件，
  一连接一条、无字节/包数）；新单元 `windows-sysmon-flow`（family `NetworkFlow`、
  `capability = collect_flows`、`platform = windows`、`origin = curated`、`rule_ref = agent_uplink`、
  `min_agentd_version = "0.74.0"`，来源 `kind = "SysmonFlow"`、
  `target = "Microsoft-Windows-Sysmon/Operational"`）。
- `packs.toml`：新 Feature 包 `windows-flow`（`families = ["NetworkFlow"]`、`unit_refs = ["windows-sysmon-flow"]`），
  **不进 `windows-base` 基线**（需客户安装 Sysmon；不默认开启）。
- `templates.toml`：`windows-server` 的 `pack_refs` 加 `windows-flow`（`template_version` 1 → 2）；
  另两个模板的 `catalog_version` / `template_version` 同步（macos 23 → 24、linux-host 21 → 22）。

### 变更（catalog_version 42 → 43）

- 11 个既有 pack、3 个 template、`sensitivity-policy.toml`、`service-faces.toml` 的 `catalog_version` 全部 43；
- `sensitivity-policy.toml` 头部注释改掉已删除的 `collection/redaction-policy.toml` 引用
  （脱敏规则正文由数据面执行，agentd 只保留 `secret_guard`）。

### 兼容 / 升级顺序

- 依赖 `wist-contracts 0.24`（新 `SysmonFlow` 来源 kind 与 `wist.sysmon_flow/v1` 记录）：
  必须按 **contracts 0.24 → api 0.24 / validate 0.23 / metrics 0.32 → gateway 0.92.0 → 本知识包 →
  agentd 0.74.0** 的顺序升级；旧网关会把含 `SysmonFlow` 的包整包拒绝（`unknown source kind "SysmonFlow"`）。
- `compat.json`：`version` 0.24.0；`requires.wist-gateway` >= 0.92.0（首个依赖 contracts 0.24 的网关）。
- 新单元只对 `agentd >= 0.74.0` 派发（单元 `min_agentd_version`）；Sysmon 基线未满足时由 agentd 报原因。

## [0.23.0] - 2026-12-20

**采集面清理：27 面 → 19 面，去掉空转 / 重复面与全部 draft 单元，明确崩溃/重启事件归属。**

### 改造

- 删除面：`MiscSystem`、`NetworkService`、`NetworkFirewall`、`PrivacyTcc`、
  `GatekeeperQuarantine`、`DevToolchain`、`ComputeWorkload`、`BackupJob`。
- 删除 13 个单元：`mac-misc-system` / `linux-misc-system` / `linux-network-service` /
  `mac-network-wifi` / `linux-network-firewall` / `mac-login-session` /
  `mac-privilege-exec` / `mac-crash-panic` / `mac-privacy-tcc` / `mac-gatekeeper` /
  `mac-dev-toolchain` / `linux-compute-workload` / `linux-backup-job`；
  新增 1 个 `linux-crash-panic-dmesg`（最终 19 面 / 40 单元，全部 `active`；无 draft 单元）。
- `MiscSystem` 拆归：`/var/log/alternatives.log` → `linux-software-change`，
  `/var/log/cron` → `linux-backup-job`（随后随面删除）；`fsck_apfs*` 保留在 `StorageHealth`。
- 崩溃/重启归属：`CrashPanic` 只收应用崩溃现场（coredump / `/var/crash/*`）；
  `KernelSystem` 是 systemd 主机的内核日志权威源（含 panic / OOM）；新增非 systemd 兜底单元
  `linux-crash-panic-dmesg`（`match = not_path_exists:/run/systemd/journal`）采 `dmesg:panic`；
  `RebootPower` 只收关机/重启/电源生命周期事件。
- 文案口径：`StorageHealth` 去掉“容量”（容量归 `HostMetrics`）；`TrafficInspection` 改为
  “IDS 事件（当前载体 Suricata eve.json）”。
- 服务面：nginx profile 的 `log_faces` 置空（`NetworkService` 已删除）。
- 内容版本：`catalog_version` 39 → **42**；`macos` `template_version` 20 → **23**；
  `linux-host` 18 → **21**；`service-faces.toml` / `sensitivity-policy.toml` 同步 42。
- 兼容性：`requires.wist-gateway` 抬到 **>=0.90.0**（旧网关的追加式校验会拒绝退场面）。

## [0.22.0] - 2026-12-19

**采集正交化 D0–D12 内容落地：27 面（新增 `InternalFlow`）、面级正交轴、
两维敏感度策略表、服务→面投射表。**

### 新增

- **`InternalFlow` 面（D7）**：常驻内网关注流（`ContentKind=FlowRecords`、
  `ExecutionShape=rule_watch`、`scope=host`），与限时观测 `watch_flow` 共用执行内核、
  但独立面 / 独立 Feature 包 / 独立授权与预算。新单元 `linux-internal-flow`
  （`WatchFlow` 来源，默认规则 id `internal-watch`，要求 agentd ≥ 0.71.0）；
  `NetworkFlow` 只保留 `linux-host-flow` / `linux-overlay-flow`。
- **`sensitivity-policy.toml`（D9，声明与校验）**：`impact_scope × exploitability` 3×3 → 策略档
  （open / internal / restricted / strict）与保留期 / 读取角色 / 脱敏规则组 / 落点基线；
  `[legacy_6]` 提供旧 6 档到两维的单向映射。
  注意：本期只做策略表声明与校验；采集侧脱敏执行、产物携带两维与数据面保留期映射属 P6，未接线。
- **`service-faces.toml`（D4）**：服务类型 → `log_faces` / `metric_faces` 运行期投影
  （与 `wist-software-kb` profile 一致，由 `wist-design/scripts/check-collection-surfaces.sh` 校验）。

### 变更

- `catalog.toml`：26 面 → **27 面**；每个面补类别级正交轴
  `content_kind` / `scope` / `impact_scope` / `exploitability` / `semantics_version`
  （`ApplicationLog` 另带 `origins = ["curated", "host_config"]`）；全部单元补 `origin = "curated"`；
  三个流单元 `capability` 改为 `collect_flows`，并把三个流单元的 `min_agentd_version` 统一抬到
  **0.71.0**（`collect_flows` 能力从 agentd 0.71.0 起才存在；旧 agentd 会在预检报 `agent_too_old`）。
- `packs.toml`：`linux-flow` 移除 `linux-watch-flow`；新增独立 Feature 包
  `linux-internal-flow`（`InternalFlow`，不进基线）。
- 内容版本：`catalog_version` 37 → **39**；`template_version` 最大值 19 → **20**
  （`linux-host` 17→18、`macos` 19→20）；`sensitivity-policy.toml` / `service-faces.toml` 随目录锁 39。
- `scripts/package.sh`：打包白名单加入 `sensitivity-policy.toml` / `service-faces.toml`；
  `scripts/check_content_versions.py` 登记两份文件由 `catalog_version` 驱动。
- `compat.json`：`requires.wist-gateway` 抬到 **>=0.88.0**（只有带 `wist-contracts 0.21`
  的网关才认 `collect_flows` 与面级正交字段）；`supports.wist-agentd` 抬到 **>=0.71.0**
  （三个流单元使用 `collect_flows` 能力名；低于 0.71.0 的 agentd 只能采其余非流面）。

### 兼容与顺序

- 升级顺序：**网关 0.88.0 → 证据服务（支持 `wist.internal_flow/v1`）→ 知识库 0.22.0 →
  agentd 0.71.0**。
- 旧 `linux-watch-flow` 授权锁在旧 `catalog_version`，重新授权会走 `InternalFlow` 面的
  `linux-internal-flow`。

## [0.21.0] - 2026-12-17

**内网关注采集面统一改名 `WatchFlow`（issue #68）。**

### 变更

- `catalog.toml`：单元 **`linux-internal-flow` → `linux-watch-flow`**，来源
  `kind = "InternalFlow"` → **`WatchFlow`**；规则默认 target 的 rule id 改为
  `watch-flow`（语法不变）；`min_agentd_version` 抬到 **0.68.0**（旧 agentd 不认
  `WatchFlow`，预检报 `agent_too_old`）。记录正文 `wist.internal_flow/v1` 不变。
- `packs.toml`：`linux-flow` 的 unit_refs 同步改名。
- 内容版本：`catalog_version` 36 → **37**；`template_version` 最大值 18 → **19**
  （`macos` 18→19、`linux-host` 16→17）。
- `compat.json`：`requires.wist-gateway` 抬到 **>=0.83.0**（只有带 `wist-contracts`
  0.19 的网关才认 `WatchFlow` 来源）；`supports.wist-agentd` 仍为 `>=0.48.0`
  （只有 `linux-watch-flow` 单元需要 0.68.0）。

### 兼容与顺序

- 升级顺序：**网关 0.83.0 → 知识库 0.21.0 → agentd 0.68.0**。
- 已授权旧 `linux-internal-flow` 的工作锁在旧 `catalog_version`，需重新授权
  `NetworkFlow` 面才会带上 `linux-watch-flow`（旧授权不会自动改名）。

## [0.20.0] - 2026-12-17

**新增内网关注采集面 `linux-internal-flow`（issue #68），并同步 v2 流记录说明。**

### 新增

- `catalog.toml`：单元 **`linux-internal-flow`**（`NetworkFlow`），来源
  `kind = "InternalFlow"`，target 为策展默认规则
  `rule:internal-watch|cidr:10.0.0.0/8|cidr:172.16.0.0/12|cidr:192.168.0.0/16|cidr:fc00::/7|port:22|port:135|port:445|port:3306|port:3389|port:5432|port:5985|port:5986|port:6379`：
  - 正文 `record_schema = "wist.internal_flow/v1"`（会话级：五元组、首末时间、字节/包数、
    `rule_id`、连接来源/发起方）；仍走 `agent_uplink_flow` 的 `FLOW:` 帧；
  - `min_agentd_version = "0.67.0"`：旧 agentd 在预检就报 `agent_too_old`；
  - 规则当前是**目录级全网一份**（RFC1918 + IPv6 ULA + 常见横向移动端口）；按主机下发不同规则
    属于后续平台配置面。
- `packs.toml`：`linux-flow` 包加上 `linux-internal-flow`。不默认打开：仍需授权
  `NetworkFlow` 面；已授权的工作锁在旧 `catalog_version`，**重新授权**才会带上该单元。
- 公网/覆盖网单元的注释补充 `wist.host_flow/v2` / `wist.nic_flow/v2`（`record_version`
  灰度开关，目录不区分版本，正文原样入证据服务）。

### 变更

- 内容版本：`catalog_version` 34 → 36（合并远端 Sysmon 变更后从 35 再抬一格；`catalog.toml` /
  `packs.toml` / `templates.toml` 同步）；`template_version`：`linux-host` 15 → 16、
  `macos` 17 → 18（后者只抬 catalog 针）。
- 当前 alpha 分支自 0.19.0 起的其它内容改动一并纳入本版：
  - Windows 基线包补 `windows-evtlog-sysmon`（`PrivilegeExecution`，Sysmon 通道
    `Microsoft-Windows-Sysmon/Operational`）；
  - `aspect-policies.toml` 新增办公终端三面 `session` / `autostart` / `device`（windows + macos），
    `container` / `k8s` 只对 linux 下发（`policy_version` 4）。

### 兼容与顺序

- `compat.json`：`version` 0.20.0，`requires.wist-gateway` 抬到 **>=0.82.0** —— 只有带
  `wist-contracts 0.18.2` 的网关才认 `InternalFlow` 来源（旧网关会把整份目录报 `unknown
  source kind` 拒载）。网关需先发版。
- 升级顺序：**网关（认 `InternalFlow`）→ 证据服务（接受 `wist.internal_flow/v1`）→ 知识库 →
  agentd 0.67.0**。旧证据服务收到 `wist.internal_flow/v1` 会整批 400，故不要在证据升级前
  授权这个面。
- `supports.wist-agentd` 仍为 >=0.48.0：其余单元不受影响，只有 `linux-internal-flow` 需要 0.67.0。

## [0.19.0] - 2026-12-13

**Windows Server 有可派的内容了：事件日志三个通道 + windows 基线包 / 模板 / 用途册。**

此前 catalog / packs / templates 里 windows 单元为 0：Windows 主机接进来后「数据上报了，
但一个采集面都不开」。这一版补上 v1 的全部内容。

### 新增（Windows Server v1）

- 三个事件日志单元，来源是**进程内 EvtApi**（不 spawn 外部命令，也不依赖客户机上装了什么）：
  - `windows-evtlog-system`（`KernelSystem`，`win-evtx-system`）
  - `windows-evtlog-application`（`ApplicationLog`，`win-evtx-application`）
  - `windows-evtlog-security`（`LoginSession`，`win-evtx-channel:Security`）

  都**不带 `path_exists` 门**：事件日志不是文件，通道能不能读由 agentd 如实报
  `channel_missing` / `channel_disabled`；「没配审计策略」与「通道没有事件」是两件事。
- `windows-base` 基线包（`Baseline`，三个单元）+ `windows-server` 常驻模板
  （机器类别 `WindowsServer`，`status = draft`：alpha 可装，stable 通道会被打包脚本拦下）。
- `windows-v1` 用途册：**只有 `baseline_class`、没有规则** —— v1 只有一个机器类别，
  「推断」与「基线」结论相同，多写规则只会制造虚假区分度。

### 变更

- 面归属：`KernelSystem` / `ApplicationLog` 的 `platforms` 加 `windows`。
- `aspect-policies.toml`：`host` / `network` / `process` / `endpoint` 加 `windows`；
  `service` 仅 `windows`（unix 的 systemd 单元挂在 `process.service_unit` 上，是另一种建模）；
  `container` / `k8s` / `package` **不进** Windows v1。
- 内容版本：`catalog_version` 33 → 34（`catalog.toml` / `packs.toml` / `templates.toml` 同步）、
  `policy_version` 2 → 3、`purpose_version` 5 → 6、模板最大版本 16 → 17。

### 兼容与顺序

- `compat.json`：`requires.wist-gateway` 抬到 **>=0.77.0** —— 网关在装载期校验平台闭集，
  0.76.x 遇到 `platform = "windows"` 会以 `unknown platform windows` 拒载**整份**目录，
  而不是丢掉 windows 那几条。升级顺序：**网关 → 知识库 → agentd**（网关 0.77.0 已发布）。
- `supports.wist-agentd` 仍是 >=0.48.0：其余单元不受影响；Windows 主机需要
  agentd ≥ 0.62.0（Windows v1 首次发布在 0.62.0）。

## [0.18.1] - 2026-12-11

**覆盖网全流量面：网卡改成「平台按主机指定」（`target = "platform"`）。**

为什么改：0.18.0 把 `linux-overlay-flow` 的 target 写死成 `iface:wt0`、并用
`path_exists:/sys/class/net/wt0` 做事实门。但网卡名是**每台主机的局部事实**
（NetBird 的接口可能是 `wt0` / `wt1` / `enp1s0`），目录是全网一份 —— 写死一个名字，
换台机器就静默采不到；用事实门钉住它还意味着「运维给别的卡配了也永远不展开」。

### 变更

- `linux-overlay-flow`（`NetworkFlow`）：
  - `target` `iface:wt0` → **`platform`**（契约 `INTERFACE_FLOW_PLATFORM_TARGET`，0.17.6 起）；
  - `match` `path_exists:/sys/class/net/wt0` → **空**：**配了才派**，不再用接口存在性当门。
- `catalog_version` 32 → 33（`catalog.toml` / `packs.toml` / `templates.toml` 同步）；
  `template_version`：`linux-host` 14 → 15、`macos` 15 → 16（后者只抬 catalog 针）。

### 兼容与顺序

- `compat.json`：`requires.wist-gateway` 抬到 **>=0.76.0** —— 只有 0.76 起的网关才会把
  `platform` 落实成本机配置的网卡；旧网关会原样派下去（agentd 报 `unsupported`，可见但不采）。
- 单元级 `min_agentd_version = "0.61.1"` 不变（更旧的 agentd 在预检就判 `agent_too_old`）。
- 运维侧：Agent 详情 → 「网络流记录」卡片 → **指定网卡**（网关 0.76 + 前端 0.62.1 起）；
  **没配 = 这个面不派**（页面显示「待配置」，不是失败）。
- 下游口径不变：正文 `wist.nic_flow/v1`，指标 `system_network_interface_*`，两族不得相加。

## [0.18.0] - 2026-12-10

**新增一个采集面：覆盖网接口的全流量（`linux-overlay-flow`，issue #61）。**

NetBird routing peer 的 `wt0` 是 **L3 TUN**，覆盖网 / 内网地址又会被公网面整体过滤，
所以它进不了 `HostFlow`。这一版给它一个独立单元：指定网卡上的全量记录。

### 新增

- `catalog.toml`：单元 **`linux-overlay-flow`**（`NetworkFlow`），来源
  `kind = "InterfaceFlow"`、`target = "iface:wt0"`：
  - 事实门 `match = "path_exists:/sys/class/net/wt0"` —— 没这张卡的主机**不展开**，
    也不进健康分母；接口在 NetBird 停掉后消失时，采集状态是
    `source_not_ready` + `subject="iface:wt0"`（不是静默零流量）；
  - `min_agentd_version = "0.61.1"`：旧 agentd 在**预检**就判 `agent_too_old`，
    比派下去再报 `unsupported` 好定位；
  - 接口名在**平台内容**里（不在 agentd 代码里），换名字只改这份目录。

### 变更

- `packs.toml`：`linux-flow` 包加上这个单元。它与 `linux-host-flow` **可以同时授权**：
  同一张网卡只 attach 一次，包按面入账，产出的两条记录靠正文
  `record_schema`（`wist.host_flow/v1` / `wist.nic_flow/v1`）分流。
- `catalog_version` 31 → 32（`catalog.toml` / `packs.toml` / `templates.toml` 四份同步 ——
  网关要求三者的 `catalog_version` **完全相等**）。
- `template_version`：`linux-host` 13 → 14（`linux-flow` 包多了一个单元）、`macos` 14 → 15
  （只抬 catalog 针，面集未变）—— 内容版本门禁按「模板版本最大值」判单调，必须有模板跨过 14。

### 兼容

- `compat.json`：`requires.wist-gateway` 抬到 **>=0.75.2** —— 网关在**装载期**校验来源词表，
  旧网关遇到 `InterfaceFlow` 会把整份目录判为装载失败（报 unknown source kind），
  而不是静默丢那一条来源。升级顺序：**网关 → 知识库 → agentd**。
- `supports.wist-agentd` 仍是 >=0.48.0：其余单元不受影响，只有这个单元需要 0.61.1。
- 下游口径：覆盖网记录**不进** `system_network_internet_*`，走另一族
  `system_network_interface_*`；两族不得相加（同一批字节在两族各计一次是设计如此）。

## [0.17.0] - 2026-12-08

### 变更（模板合并成「每平台一份」）

- `templates.toml`：**删掉 `linux-compute` / `linux-data` / `macos-daily` / `macos-dev`**，
  只留两个模板：`linux-host`（Linux 全平台）与 `macos`（macOS 全平台）。
  面能不能采，由**单元的事实门**（`match = path_exists:… | port:… | container:…`）回答，
  不再靠人先给机器贴一个“用途”。
- Linux 合并的理由：三个类别之间的真实差异只剩几个**目标驱动**的外部系统指标面
  （PG / MySQL / Doris / Kafka）—— 没 target 的机器上它们只是“待就绪（等目标）”。
- macOS 合并的理由：Daily / Dev 的差异也基本能用事实表达 —— dev 包的
  `mac-db-service` / `mac-postgres-metrics` / `mac-mysql-metrics` / `mac-doris-metrics`
  本来就带门（库数据目录 / 端口 / 容器名）；其余还是 draft（不展开）。
  `mac-storage-health` 与 Linux 同姿态：**不设门**（缺 `smartctl` 只是 `MISSING_TOOL` 警告）。
- `catalog_version` 30 → 31（四份同步）；`template_version` 最大值 12 → 14。
- `purpose-rules.toml` **不动**（下次随“删除用途判定体系”一起下线）：两个平台都不再用它出建议。

### 兼容

- `requires.wist-gateway` → `>=0.73.0`：旧网关找不到 `LinuxData` / `LinuxCompute` / `MacDev`
  的模板时会直接拒掉派活（“no work template”），新网关会回退到平台基线模板。
  **先升网关，再升知识库**。
- 已判定为旧类别的机器**不需要重新判定**：网关回退到平台模板，页面同样回退
  （`templateForClass`）。

## [0.16.0] - 2026-11-30

### 新增（采集面 `ApplicationLog`）

- `catalog.toml` 的 `[[families]]` 增加 **`ApplicationLog`（应用日志）**，平台 `linux` + `macos`。
  它描述“业务/自建应用自己的文本日志”，与 `MiscSystem`（系统杂项）量级 / 保留期 /
  下游消费者都不同，所以单开一面。
- **本面没有知识库单元**：采集目录由管理 API 按主机配置
  （`/api/v1/admin/agents/{agent_id}/custom-log-sources`），网关物化成
  **一个目录一个单元**（`application-log-<source_id>`，`FileGlob`，`target` 是目录，
  `suffixes` 是可选后缀）。
  ⚠ 数据面**尚未**为本面提供 WPL/OML：帧会落到 `raw_log` 的 `#[no_match]` 旁路，
  那条 OML 不保留 `family`/`unit`；若接到网关 ingest 会因缺 `agent_id` 被拒。
  上线前须同批补数据面规则/OML/sink（详见 `wist-gateway` 0.62 的 CHANGELOG）。
- `catalog_version` 29 → 30（三份同步）；`template_version` `linux-data` 11 → 12
  （组成未变，只为满足门禁的模板版本单调性）。

## [0.15.1-alpha] - 2026-11-28

> 只改注释：数据面规则/OML 改名后，`catalog.toml` 里对它的两处引用跟着改。

### 变更

- `catalog_version` 28 → 29（三份同步）；`template_version` `linux-data` 10 → 11
  （组成未变，只为满足门禁的模板版本单调性）——
  注释变了也算内容变更，改内容就必须抬版本，否则回滚会回错东西。
- `linux-host-flow` 的注释：`agent_uplink_flow_frame` → **`agent_uplink_flow`**
  （数据面模型 1.3.0 起，与 `agent_uplink_obs_fact` / `agent_uplink_ivsrep` 一致）。
  `rule_ref` 仍是 `agent_uplink`（包级），派单与解析口径都不变。

### 升级顺序

- 与 0.15.0 相同（网关 ≥ 0.60.0 → agentd ≥ 0.46.0 → 录入/激活）。本版可与数据面模型 1.3.0
  一起升，也可以单独升（不影响任何单元的状态）。

## [0.15.0-alpha] - 2026-11-28

> 本版只做一件事：把 `NetworkFlow`（网络流记录）从 `draft` 翻 `active`——现在可以在
> 「常驻工作」页上逐面授权它了。

### 升级顺序

- **网关 ≥ 0.60.0**（依赖 `wist-contracts 0.16`，能认 `HostFlow` 这个 source kind）
  → **agentd ≥ 0.46.0**（采集器默认只留「一端是公网」的流量）→ 最后录入/激活本包。
  顺序反了也不会坏事：旧 agent 会把这一面报成 `unsupported`，只是暂时不出现。

### 变更

- `linux-host-flow`：`status = "draft"` → `"active"`。
  能力已就绪：`wist-agentd` 0.46.0 起采集器可用；数据面规则 `agent_uplink_flow_frame`
  （WPL + OML + `agent-flows` sink）已落地并有用例（`dev/tests/agent-uplink-flow.test.sh`）。
- `linux-host-flow`：`rule_ref = ""` → `"agent_uplink"`。
  以前是空值（原文照进、显示「原文未归类」）；现在帧能被归类到 `agent_uplink_flow_frame`。
  **正文仍不拆字段**（形状只在 `wist-contracts::host_flow` 定义一份，数据面只搬不建模）。
- `linux-flow`（特性包）：`status = "draft"` → `"active"`。
  包早就挂在 `linux-compute` / `linux-data` / `linux-host` 上，翻 active 后这三个模板的
  展开面集才多出 `NetworkFlow`。
- `catalog_version` 27 → 28（`packs.toml` / `templates.toml` 同步）；
  `template_version`：`linux-compute` 4→5、`linux-data` 9→10、`linux-host` 4→5。

### 口径提醒（写给授权的人）

- 授权是**逐面**的：卡片出现后还要点「授权这份工作」才会下发 `HostFlow:auto`。
- 采集口径默认**只留一端是公网的流量**（入站与出站都算）；内网东西向在聚合前就丢弃。
  只跑东西向的机器会持续零记录，那是 `success`，不是故障
  （`agentd diagnose` 的 `flows.status` 会打 `sent=0 但 filtered>0`）。
- 能力不满足（内核 < 5.4 / 缺 CAP / qdisc 装不上）时 agentd 报 `blocked`，不会静默。
- 本面对数据面的落盘目前是 `agent-flows.jsonl`（文件 sink）；经网关入库/进平台库尚未接。

## [0.14.0-alpha] - 2026-11-28

> 本版**首次包含**主机流记录面 `NetworkFlow`（原 0.13.0 内容，那一版未发布）。
> `catalog_version` 26 → 27，`template_version` linux-compute 3→4 / linux-data 8→9 / linux-host 3→4。

### 升级顺序

- **先升网关（认 `ContainerMetrics` 来源与 `ContainerMetrics` 面），再升 agentd
  （≥ 0.45.0），最后录入/激活本包**。旧网关遇到未知来源 kind 会把整个单元判成不可采，
  旧 agent 会在预检里得到 `agent_too_old`（单元带了 `min_agentd_version`）—— 都不会坏事，
  但会让容器指标面暂时不出现。

### 变更

- 新增采集面 `ContainerMetrics`（容器指标）：**每个容器**一条序列（内存 / CPU / 状态）。
  与 `HostMetrics` 的粒度不同（整机 vs 每容器，与 `ProcessMetrics` 拆出去同构），
  与 `ContainerWorkload`（容器 stdout 日志）是两类内容。
- 新增单元 `linux-container-metrics`（`MetricInterval 15s` + `ContainerMetrics auto`）：
  `match` 判的是「这台机器有没有容器运行时」（`path_exists:` 顶层目录），不是「采不采得到」；
  有运行时但 agent 读不到时，由 agentd 采集记账如实报
  「容器运行时看不见」+ 原因（`event=ContainerScanUnreadable`）。
- 新增特性包 `linux-container-metrics`（`Feature`），挂到 `linux-compute` / `linux-data` /
  `linux-host` —— 容器指标是「主机普遍能力」，不绑机器用途；没容器的机器由单元 `match` 挡掉。
- `catalog_version` 26 → 27（`packs.toml` / `templates.toml` 同步）；
  `template_version`：`linux-compute` 3→4、`linux-data` 8→9、`linux-host` 3→4（组成变了）。
- 新增 `exporters.toml`（`exporters_version = 1`）：导出器二进制的**搜索目录**（按平台）与
  可选周期/超时覆盖。它只影响“去哪找同名可执行文件、多久跑一次”，**不改跑什么**
  （二进制名与参数在 agentd 代码里登记）。网关装载时校验（ID 属契约闭集、目录属系统目录白名单、
  周期/超时在界内），经 `POST /api/v1/agent/exporter-policy:poll` 下发；
  **旧包没这份文件也照常装载**（agentd 回落内置表）。
- `scripts/check_content_versions.py` 新增一条门禁：manifest 里出现**没登记版本键**的文件时
  直接判失败。没登记等于给这个文件留了“改了不升版本”的免检通道 —— 比单调性本身更该先挡住
  （本次 `exporters.toml` 就是靠这条规则才不会漏登记）。只查本版，不让历史缺口回溯失败。

## [0.13.0-alpha] - 2026-11-26

### 升级顺序

- 本包只新增一个 **draft 面 + draft 单元 + draft 包**，不改任何既有单元：旧网关 / 旧
  agentd 装载后派单结果不变，可以先升包。
- 本包**不要求**升 `wist-agentd`。单元是 `draft`，不会被派；`HostFlow` 来源要等
  `wist-contracts` 与 agentd 侧能力落地后才生效（那一步再单独抬一次版本并翻 `active`）。

### 变更

- 新增采集面 `NetworkFlow`（网络流记录）：主机对外网卡的 TCP/UDP/ICMP 五元组窗口聚合。
  与四个既有网络面各自回答的问题不同 —— `NetworkFirewall`「被拦了什么、策略变没变」、
  `NetworkService`「服务自己报了什么」、`TrafficInspection`「IDS 报了哪些告警」，
  而 `NetworkFlow` 是「和谁、哪个端口、多大量」的**通信事实**。
- 新增单元 `linux-host-flow`（`source kind = HostFlow`、`target = auto`、`status = draft`）：
  观测哪张网卡由 agentd 按**本机事实**判定；平台不指定接口名（与自探域同一条纪律）。
  前置条件是能力而不是文件（内核基线 / CAP / qdisc），所以不用 `match` 猜。
- 新增特性包 `linux-flow`（`Feature`）：聚合表内存与 per-packet CPU 不适合每台机默认开，
  实际是否展开仍由 agentd 能力决定。
- 三个 Linux 模板挂上 `linux-flow`（`linux-compute` / `linux-data` / `linux-host`），与 `linux-ids`
  同构：包与单元都是 draft，展开只取 active 单元，**现在不会多出一面**；先挂是为了
  能力就绪、翻 `active` 时不必再改一轮模板版本。
- `catalog_version` 25 → 26（`packs.toml` / `templates.toml` 同步）；
  `template_version`：`linux-compute` 2→3、`linux-data` 7→8、`linux-host` 2→3（组成变了）。

## [0.12.0-alpha] - 2026-11-21

### 升级顺序

- 先升 gateway ≥ 0.49.0、agentd ≥ 0.36.0（关键进程面的前置，跟 0.11 一致），再录入/激活本包。

### 变更

- **`linux-host` 模板挂上 `linux-process-metrics`**：基线主机也能授权关键进程指标。
  理由：关键进程是「主机普遍能力」（与容器 stdout 同理），不应绑在「这台机器算什么用途」上；
  没装 kafka / nginx / redis / postgres 的机器由单元自己的 `match` 挡掉，不会多出一个采不到的选项。
  此前只有 `linux-compute` / `linux-data` 带这个包，结果是「授权了模板的主机一台都不采」。
- `catalog_version` 24 → 25（`packs.toml` / `templates.toml` 同步）。
- `template_version`：`linux-host` 1 → 2（组成变了）；`linux-data` 6 → 7
  （本模板组成未变，抬它只为满足 CI 的模板版本单调性：比对取所有模板的最大值）。

### 未变

- 4 个 `linux-keyproc-*` 单元、`ProcessMetrics` 面、采集签名与 `min_agentd_version = "0.36.0"` 均未改。

## [0.11.0-alpha] - 2026-11-21

### 升级顺序

- **先升 gateway 到 ≥ 0.49.0、agentd 到 ≥ 0.36.0**，再录入/激活本包。
  gateway 0.48 不认识新的采集面与来源类型，会以 `package_content_invalid` 拒收整包；
  agentd 0.35 不认识 `KeyProcessMetrics`，单元会被 `min_agentd_version` 裁掉（不报错，但采不到）。

### 新增（关键进程指标）

- 新采集面 **`ProcessMetrics`**（平台 linux）：采**关键进程**的运行指标（rss / cpu / state），
  每个服务只取一个代表进程。与「全部进程指标」是两件事 —— 后者基数不可接受（一台机器上千进程）。
- 4 个单元 `linux-keyproc-{kafka,nginx,redis,postgres}`，每个两条来源：
  `MetricInterval/15s`（周期）+ `KeyProcessMetrics/<签名列表>`（选哪些进程）。
  签名是**或**语义：`unit:`（systemd 单元名子串）、`exe:`（可执行名 basename）、
  `port:`（该进程持有的监听端口）。选哪些进程仍由 agentd 按本机事实判定，知识库只描述“它长什么样”。
  - nginx 的签名**故意不含 `port:80|443`**：那会把 apache / caddy / traefik 当成 nginx。
  - 单元 `match` 只用**有探针的**条件（`path_exists:` / `port:`），没装这些服务的机器不会多出一个采不到的选项。
  - 4 个单元都声明 `requires_privilege = "root"`（`port:` 要读别的用户的 fd / netns）
    与 `min_agentd_version = "0.36.0"`。
- 新包 `linux-process-metrics`，挂到 `linux-compute` 与 `linux-data` 模板。

### 变更

- `catalog_version` 23 → 24（`packs.toml` / `templates.toml` 同步）。
- `template_version`：`linux-compute` 1 → 2、`linux-data` 5 → 6（组成变了）。

### 兼容性

- `compat.json`：`requires.wist-gateway` 抬到 `>=0.49.0`；`supports.wist-agentd` 不变
  （旧 agentd 只会少掉这几个面，不影响其他单元）。

## [0.10.0-alpha] - 2026-11-09

### 升级顺序

- **先升 gateway 到 ≥ 0.41.0**（它引入 `container:` 匹配条件），再录入/激活本包。
  0.40.x 不认识这个匹配类型，会以 `package_content_invalid` 拒收整包。

### 新增

- **macOS 数据库指标**：`DatabaseMetrics` 的 `platforms` 加 `macos`，新增三个单元
  `mac-postgres-metrics` / `mac-mysql-metrics` / `mac-doris-metrics`（`collect_metrics`，
  来源仍是 `auto` —— 端点由 agentd 自探，不接受手写地址）。
  - 单元自带门控：`container:<关键词>`（容器名）/ `port:<默认端口>` / Homebrew 数据目录；
    `macos-dev` 是开发机大包，不门控会把“没装库”的机器也派上活。
    `container:` 是为 **Docker / OrbStack 里的库**加的：宿主看不到它们的进程，
    发布端口又常落在临时端口段（不进 `port:` 事实）。
  - 三个单元都声明 `min_agentd_version = "0.30.0"`：旧 agentd 在 macOS 上没有这条
    发现链（`/proc`），预检会直接说「要升级 agentd」而不是派下去报 `unsupported`。
  - 覆盖边界：原生 / Homebrew 安装走进程自探；**Docker / OrbStack 里的库**走容器发布端口
    （凭据口径 `container-<name>`）。没发布到宿主的容器与远端库不在这条路上。
  - Doris 没有 Homebrew 公式、装法不固定，只用端口（FE 的 MySQL 协议口 `9030`）门控。
- `macos-dev` 包加入 `DatabaseMetrics` 与上述三个单元。
- `catalog_version` 22 → 23。

## [0.9.5-alpha] - 2026-11-08

### 变更

- **PostgreSQL / MySQL / Doris 指标单元转为 `active`**：三个单元都已在真实服务上验过
  （PG 11 facts、MySQL 13 facts、Doris 4.1 4 facts，见 agentd 采集能力报告 §4），
  Doris 4.x 的 `Host` 列名缺陷也已修复。`DatabaseMetrics` 从此可派单；
  没有对应实例的机器 agentd 自探不出目标，不会凭空产生指标。
  - TiDB 走同一个 `MysqlInstance` 来源，协议兼容，但未单独实测。
- `catalog_version` 21 → 22；`template_version` 3 → 4（仅随目录版本抬升，模板组成未变）。

## [0.9.4-alpha] - 2026-11-08

### 变更（删除已废弃的采集面）

- **删除四个已废弃的指标面**：`KafkaMetrics` / `PostgresMetrics` / `MysqlMetrics` / `DorisMetrics`
  从 `catalog.toml` 的 `[[families]]` 中移除。它们自 0.9.3 起已无单元，且确认**没有历史数据**，
  保留 id 的理由（历史可解释 + 词表追加式校验）不再成立。
- 词表从 26 个面收敛到 **22 个**；模型 `families.mju` 与网关 `FAMILIES` 常量同步删除。
- `catalog_version` 20 → 21。
- **升级注意**：已激活旧包的网关会因追加式校验拒绝新包（新包删了已生效的面）。
  本次是确认无历史数据后的一次性清理；现场需要重置/重新录入知识状态后再激活。

### 变更（发布流程）

- **成熟度（maturity）由通道自动推导**：`manifest.json` 新增 `maturity` ——
  `-alpha` → `experimental`、`-beta` → `preview`、无后缀 → `stable`；**不允许手填**。
  同时新增 `counts`（单元按 `status` 计数 + 面/包/模板数），供消费方判断内容就绪度。
- **打包闸门**：`stable` 包不得包含 `draft` 单元（要带必须显式 `--allow-draft`，会写进 manifest 留痕）；
  `compat.json` 的 `version` 必须等于 `version.txt`。
- **CI 通道校验**：tag 与分支不一致从 warning 改为**失败**；补发场景用仓库变量
  `ALLOW_CHANNEL_MISMATCH=true` 放行并留 warning。
- **内容版本单调性（CI）**：新增 `scripts/check_content_versions.py` —— 五份数据里任何一份
  的 sha256 变了，它对应的版本（`catalog_version` / `template_version` / `policy_version` /
  `purpose_version`）必须**严格变大**；版本倒退同样失败。取不到上一版时只告警不阻塞。
- `compat.json` 的 `version` 修正为 `0.9.2`（此前停在 `0.9.1`，与实际版本漂开）。
- `alpha` / `beta` 分支对齐到 `main`（此前两个分支停在 10-27 的旧快照，内容实际都在 `main` 上迭代）。

## [0.9.3] - 2026-11-08

### 变更（采集面按领域收敛）

- **数据库指标合成一个面**：`PostgresMetrics` / `MysqlMetrics` / `DorisMetrics`
  → 新增 `DatabaseMetrics`。判据是模型自己的定义（面描述「要看见什么」，不是「从哪拿」）：
  产品差异由单元 + `CollectionSourceKind` 承载，指标命名空间（`pg_*` / `mysql_*` / `doris_*`）**仍各自独立**。
- **消息队列指标单独成面**：`KafkaMetrics` → 新增 `MessageQueueMetrics`（看的是 broker 拓扑与消费组 lag，
  与数据库不是同一个「要看见什么」）。
- 四个旧面**保留在词表里但不再有单元**（标“已废弃”）：历史数据可解释，且词表追加式校验不得删面。
- `catalog_version` 19 → 20。

### 变更（包归属：指标不再进基线包）

- 四个指标单元从 `linux-base` **移出** —— 在基线包等于「给每台 Linux 机（含纯 nginx 机）都授权了数据库采集」。
- `linux-datastore` 增加 `DatabaseMetrics`（3 个 DB 指标单元），语义成「数据服务」：
  数据库日志 + 备份 + 数据库指标。
- 新增 `linux-messaging` 包（`MessageQueueMetrics` + `linux-kafka-metrics`），由 `linux-data` 模板引用。
- 新增用途规则 `linux-data-kafka`（进程 `kafka` → `LinuxData`）：否则只跑 Kafka 的机器落 `LinuxHost`，
  拿不到 `linux-messaging`。`purpose_version` 4 → 5。

### 升级注意

- 已授权的工作锁在旧 `catalog_version`，**不会被自动改写**；要让新归属生效，需要重新授权。
- 升级后，**纯业务机（`LinuxHost`）不再展开数据库/消息队列指标面**。

## [0.9.2] - 2026-11-07

### 新增（外部系统指标面）

- 新增四个采集面与单元（`catalog_version` 18 → 19）：
  - `KafkaMetrics` / `linux-kafka-metrics`（`KafkaCluster`）—— **active**：
    真集群验过 broker 拓扑、日志目录容量、消费组 lag 与 state；
  - `PostgresMetrics` / `linux-postgres-metrics`（`PostgresInstance`）、
    `MysqlMetrics` / `linux-mysql-metrics`（`MysqlInstance`）、
    `DorisMetrics` / `linux-doris-metrics`（`DorisCluster`）—— **draft**：
    单元已在基线包内，但派单闸门（`status = active`）会挡住，
    等真库验收后再切 active（一行改动）。
- 四个单元的 `target` 一律 `auto`：端点 / 协议 / 凭据只来自 agentd 本机自探，
  工作里写具体地址会被 agentd 判 `unsupported`（不扩大 SSRF 面）。
- `requires_privilege = "root"`：自探要读 `postgres` / `mysql` / `java` 等
  **其它用户**的 `/proc/<pid>` 才能拿到监听端口与 netns 地址。
- 平台只开 `linux`：自探读 `/proc`，macOS 没有。

## [0.9.1] - 2026-11-05

### 变更（容器 stdout：多行合并）

- **`linux-container-stdout` 的读法改为 `container_cri`**（`catalog_version` 17 → 18）：
  kubelet 的 CRI 日志里，应用的一条日志可能被拆成很多行，**每行都是 `stdout F` / `stderr F`**
  —— `F` 只说“这一行写完了”，不能拿来合并。改为按应用自己的头部（行首时间戳 /
  glog / `RuntimeLogger`）切记录，堆栈续行（`at …` / `Caused by:`）跟着整条走。
  由此 WARN / ERROR 的多行正文与堆栈才能作为**一条**进数据面解析。
- 要求 agentd 支持 `multiline = container_cri`（能力轴 `multiline:container_cri`）：
  旧 agent 由网关按能力清单裁掉这条来源（预检可见），不会拆散着采。
- 身份（namespace / pod / pod UID / 容器 / log_path / 节点）自 contracts 0.10.1 /
  agentd 0.25.0 起随帧下发，采集侧不需要再改。

### 变更（兼容声明）

- `compat.json` 的 `requires.wist-gateway`：`>=0.28.0` → **`>=0.40.0`**。
  网关的读法词表来自 **`wist-contracts`**：目录里新增的 `multiline = "container_cri"`
  只有 contracts ≥ 0.10.1 的构建才认识；旧网关会在**校验目录**时把整包当成非法内容拒载
  （不是“少一个面”，是整包进不来）。所以把搭配关系写进包里，录入时直接报
  `package_incompatible`，而不是让现场去猜 `unknown multiline`。
- 新增 `supports.wist-agentd: ">=0.25.0"`（**只告警、不阻止**）：0.25.0 是第一个能
  折叠 CRI 多行记录的 agentd。更旧的 agent 不会被拒：网关按能力清单（`multiline:container_cri`）
  裁掉这条来源，其余采集面照旧（预检里能看见“缺这个能力”）。
- `compat.json` 补上 `version` 字段（与 `manifest.json` 同值，便于不读包也能看出版本）。

## [0.9.0] - 2026-11-03

### 新增

- **`metrics-app-registry.toml`**：指标选择类 label 的 `app` / `role` **取值闭集**。
  网关拿 agent 上报的高置信度证据（systemd 单元名 / 容器名）来命中这张表，
  命不中就留空（`{app=""}` 可查），绝不猜。
  为什么必须是闭集：选择类 label 会把指标序列分段，自由发挥的取值等于把历史切断且查不回来。
  首批登记 Kafka / RabbitMQ / NATS / Redis / PostgreSQL / MySQL / MongoDB / Elasticsearch /
  ClickHouse / MinIO / ZooKeeper / etcd / TiDB / TiKV / PD / Nginx / HAProxy / Envoy /
  Prometheus / Grafana / VictoriaMetrics。
  会随选举变的主从（Redis Cluster、Patroni、MGR）**不登记 role**，用 one-hot 指标表达。

## [0.8.1] - 2026-10-31

### 变更（流量检测：固定落点改为 `/opt/suricata/logs/eve.json`）

- **`linux-suricata-eve` 的来源与事实门改为 `/opt/suricata/logs/eve.json`**（`catalog_version` 16 → 17）：
  现场是按**自定义安装**跑的 Suricata（不是发行版包的 `/var/log/suricata`），eve-log 的
  `filename` 固定指向 `/opt/suricata/logs/eve.json`。
- 为什么现在就改：v0.8.0 的这个单元还没在任何现场生效（包刚发，尚未激活），改路径的成本是
  一次内容变更；一旦进了 fleet，已授权的 `standing_work` 会锁在旧 `catalog_version` 上，
  改单元就不追改在跑的工作，现场会出现“官网显示已采、实际跟的是旧路径”的漂移。
- 部署契约跟着变：Suricata 的 `outputs → eve-log: filename: /opt/suricata/logs/eve.json`，
  logrotate / 权限也按这个目录配（详见 `wist-agentd/docs/design/suricata-eve-collection.md` §4 / §8）。

## [0.8.0] - 2026-10-30

### 新增（流量检测面：Suricata `eve.json`）

- **新面 `TrafficInspection`**（`catalog_version` 15 → 16）：镜像流量的入侵检测事件。
  为什么不并进 `NetworkFirewall`：那个面是 nft / iptables 的**规则快照**（KB 级、一次一份），
  这里是 GB/天级的事件流 —— 容量、保留期、下游消费者三样全反向。
- **新单元 `linux-suricata-eve`**：`FileGlob /var/log/suricata/eve.json`，一行一条 JSON
  （`multiline = "none"`），`requires_privilege = "root"`。
  事实门是 `path_exists:/var/log/suricata/eve.json`（不用 `installed:`：容器化 / 静态编译会误判）；
  网关的**路径探测白名单从目录里的 `path_exists` 推导**，不用另改网关。
- **新包 `linux-ids`（Feature，不挂基线包）**：只有真在跑 Suricata 的机器才需要它；
  三份 Linux 模板都带上这块积木，没装的机器只是不展开这个面（门在单元的 `match` 上）。
- 解析未就绪（`rule_ref = ""`）：原文照进，归类 / 抽字段留给数据面规则。

### 变更（兼容声明）

- `compat.json` 的 `requires.wist-gateway`：`>=0.26.0` → **`>=0.28.0`**。
  旧网关虽能装载本包（词表来自包本身），但 0.28.0 才是**内置词表就认识 `TrafficInspection`** 的版本
  （旧包回落路径也一致）；把搭配关系写在包里，别让混版现场拿到一个半生效的采集面。

## [0.7.2] - 2026-10-29

### 变更（内容不变，重发一版）

- 知识内容与 **0.7.1 完全一致**（`catalog / templates / packs / purpose-rules / aspect-policies` 均未改），
  仅为让中心落一条**新的发布记录**：0.7.1 的记录创建于中心兼容能力上线之前，`compat_json`
  为空（中心只在发布那一刻写这个字段，且同一版本同 sha 重发会走幂等、不补写），导致包列表
  显示「未验证」。新版本号 ⇒ 新字节 ⇒ 新记录，`compat.json` 会正常落库并参与检查。
- 包继续带 `compat.json`（`requires: wist-gateway >=0.26.0`）。

## [0.7.1] - 2026-10-29

### 变更（发版带上升级兼容声明）

- 新增仓根 `compat.json`：`requires: { "wist-gateway": ">=0.26.0" }`。
  知识包是网关加载的内容，schema 能力由网关版本决定；需求写在网关入库/激活时校验。
- `scripts/package.sh` 把它放进包根（与知识文件同级）；缺省不阻断（没有它只告警“兼容性未知”）。

## [0.7.0] - 2026-10-27

### 新增（macOS 开发机：本地数据库与存储健康）

- **`DatabaseService` 与 `StorageHealth` 开始支持 macOS**（`platforms` 加 `macos`）：
  - 新单元 `mac-db-service`：Homebrew 装的 PostgreSQL / MySQL / Redis / MongoDB 日志
    （Apple Silicon 在 `/opt/homebrew/var/...`，Intel 在 `/usr/local/var/...`）。
  - 新单元 `mac-storage-health`：`smartctl`（需 `brew install smartmontools`）+
    `/var/log/fsck_apfs*`。
- 两者**只进 `macos-dev` 包**（MacDev 开发机），MacDaily 个人机不受影响。
- macOS 没有 `/proc`，所以这两个单元**不用 `from_dir`**（不走进程推导）：只认 Homebrew 的约定位置，
  异位仍然用管理面的人工覆盖（与 Linux 同一套 API）。
- `catalog_version` 14 → 15。

### 升级注意

- 要求 **agentd ≥ 0.10.1-alpha**：`smartctl` 在 macOS 上位于 Homebrew 前缀下，
  旧 agentd 只认 `/usr/sbin`，会把存储健康面报成「工具缺失」。
- `ContainerWorkload`（容器 stdout）**仍只支持 Linux**：macOS 的容器跑在虚拟机里，
  宿主文件系统上没有 `*-json.log`，需要新的运行时来源类型。

## [0.6.0] - 2026-10-27

### 新增（数据库面：日志目录不再写死）

- 数据库面的采集来源从「只认 `/var/log/*` 字面路径」改为 **`from_dir = "log_source:<service>"`**：
  目录由机器上报（从进程参数 / 配置文件 / 打开的 fd 推出来）或人工指定，**装在 `/data/db/...`
  这类非标准位置也能采到**。文件名模式仍由知识库定（`pattern`），采什么不变。
- 服务证据从「日志目录在不在」改为 **端口在听或日志仍在标准目录**（`any:` 跨 kind 的 OR）。
  以前把 PostgreSQL 装在 `/data/pg` 的机器直接判成「这台机器没有数据库」。
- 新增**可选**字段（默认不开，取消注释 + bump `catalog_version` 才生效）：
  - `[[units]] search_roots`：L3 受限搜索的舰队上限（生效值 = 本列表 ∩ 网关
    `[collection] allowed_source_roots`，由网关下发）；
  - `min_agentd_version`（包级 / 单元级）：低于此版本的 agentd 不会被派新工作
    （预检直接说“升级后自动恢复”，已在采的不会停）。
- `catalog_version` 13 → 14。

### 升级注意

- 本包要求 **网关 ≥ 0.23.0-alpha**（新目录字段与预检状态），
  **`from_dir` 的日志目录采集要求 agentd ≥ 0.10.0-alpha**。
  ⚠ 旧网关遇到未知单元字段会**拒载整份知识包** —— 必须先升网关。
- ⚠ **先 revoke，再授权**（与 0.5.5 同一条）：已授权的数据库工作锁在旧目录上，
  里面仍然指着 `/var/log/...` 字面值；重新授权后才会按新目录展开。

## [0.5.5] - 2026-10-25

### 变更（面拆分：容器 stdout 独立成 `ContainerWorkload`）

- **新增面 `ContainerWorkload`**（Linux）：容器 stdout（13 business / 15 gateway / 16 k8s_pod）。
  两个容器单元 `linux-container-stdout` / `linux-docker-container-stdout` 从 `ComputeWorkload`
  迁入，并被 `linux-base` 基线包引用 —— **所有 Linux 模板（含 `LinuxHost`）都带上它**。
  以前它们只在 `linux-workload`（compute/data 模板）里，只跑业务容器的纯 Docker 主机
  **拿不到容器面**。
- **`ComputeWorkload` 回归「作业与加速卡」**（`slurm/*` + `dmesg:nvidia-xid`，仍是 `draft`）：
  展示名从「作业、加速卡与容器」改为「作业与加速卡」。
- **`purpose_version` 3 → 4**：**撤回** 0.5.4 加的 `dockerd` / `containerd` → `LinuxCompute` 判据。
  面拆分后不再需要，而且把业务容器主机标成“计算节点”本身是错的。
- `catalog_version` 12 → 13。

### 升级注意

- 本包要求**网关 ≥ 0.20.5-alpha**（面词表加了一项）。
- ⚠ **已授权 `ComputeWorkload` 的站点：那台机的容器采集会停** —— 单元已经属于新面，
  旧授权里没有它。激活后需要**重新授权 `ContainerWorkload`**（或整机重新授权）。
  这是本次升级唯一的操作步骤。
- ⚠ **先 revoke，再授权**：已经存在的那份 `ComputeWorkload` 常驻工作锁的是旧 spec，
  里面仍然指着容器单元。若直接再授权 `ContainerWorkload`，同一批文件会被**两条工作、
  两个 input 各采一遍**（各自 checkpoint，不会去重）。正确顺序：
  1) `revoke` 该机器的 `ComputeWorkload` 工作；2) 授权 `ContainerWorkload`。
- 激活后 `catalog_version = 13`、`purpose_version = 4` 可确认新包生效。

## [0.5.4] - 2026-10-24

### 新增

- **容器主机的用途规则**（`purpose_version` 2 → 3）：新增 `dockerd` / `containerd` 两条
  `LinuxCompute` 判据（各 15 分）。以前一台**只跑业务容器**的机器（无 k8s、无数据库守护进程）
  一条规则都不命中 → 落 `LinuxHost` 基线 → 而 `linux-host` 模板不带 `linux-workload` →
  容器 stdout 单元**根本派不到**。权重压在 40 以下：同机跑数据库时仍归 `LinuxData`
  （它的模板本来就包含 `linux-workload`），不会被抢成计算类。

### 变更

- `linux-docker-container-stdout` 的注释补上**已知限制**：`not_path_exists` 是整机级开关。
  `k8s(containerd) + 独立 dockerd` 的混跑主机、以及 `/var/log/containers` 残留目录的主机，
  会少采 / 不采 docker 容器 stdout。逃生口：人工授权直接点名该单元
  （`spec=linux-docker-container-stdout`，不再保证去重）。
- 目录注释订正：`match` 可用 kind 补上 `not_path_exists`；`FileGlob` 是**任意层** glob
  （`*` 不跨目录、`**` 不支持）；容器身份已进帧（M1），不再是“等帧字段落地”。

### 升级注意

- 本包要求**网关 ≥ 0.20.3-alpha**：不认识 `not_path_exists` 的旧网关会把 docker 单元
  整条不展开（保守，不会重采）。对 agentd 的要求不变（该单元只需按 glob 读文件）。
- 已激活过知识包的站点：录入并激活 0.5.4 后**重新授权**一次，用途建议与模板展开才会用新规则。
  `catalog_version` 保持 12（单元内容未变），可以用 `purpose_version = 3` 确认新包生效。

## [0.5.3] - 2026-10-24

### 变更

- **`linux-docker-container-stdout` 加否定条件**：
  `match = "path_exists:/var/lib/docker/containers;not_path_exists:/var/log/containers"`。
  `k8s + cri-dockerd` 的主机上 kubelet 把 pod 日志路径指向 docker 的 json 文件，两个容器单元
  会同时命中 → 同一份日志采两遍。现在有 `/var/log/containers` 的机器交给
  `linux-container-stdout`，docker 单元不再展开。
- `catalog_version` 11 → 12（目录 / 包 / 模板同步）。

### 升级注意

- **旧网关不认识 `not_path_exists:`** → 该单元整条不展开（保守：不会重复采，但纯 Docker
  主机上容器 stdout 会暂时采不到）。所以升级顺序是 **网关 → agentd → 知识库包**，
  与之前一致。
- ⚠ **重新授权前先确认 agent 已探测过 `/var/log/containers`**：否定条件靠三态求值，
  “没探过”等于“无法判定”。这条路径从 0.5.1 的 k8s 单元起就在探测白名单里，
  所以通常升级后直接重新授权即可；如果刚升级完 agent，先等一轮策略拉取（≤ 5 分钟）
  并把 `probed_paths` 确认下来—— spec 在**授权那一刻**固化，缺了就得再授权一次。

## [0.5.2] - 2026-10-24

### 新增

- **`linux-docker-container-stdout`（ComputeWorkload，`active`）**：纯 Docker 主机（没有 kubelet）
  的容器 stdout。来源 `/var/lib/docker/containers/*/*-json.log*`，
  `match = path_exists:/var/lib/docker/containers`，`requires_privilege = root`。
  与 `linux-container-stdout` 是**两个载体、同一批语义**（13/15/16 仍是同一类，归类在数据面）。

  **正文原样**：这里不解析 docker 的 JSON 信封（`{"log":…,"stream":…,"time":…}`），
  解码归数据面（与 CRI 头同一层）。所以本单元**不需要新读法、也不需要新能力轴**，
  旧 agentd 照样能执行 —— 代价是正文暂时是原始 JSON 行，等数据面规则落地才好看。

- `catalog_version` 10 → 11（目录 / 包 / 模板同步）；`linux-workload` 包加入该单元。

### 升级注意

- ⚠ **k8s + cri-dockerd 的主机会重复采集**：那类机器上 kubelet 的 pod 日志路径指向 docker
  的 json 文件，两个单元的 `match` 会同时命中。否定条件（`not_path_exists:`）落地前，
  这类集群先不要把机器纳入 `linux-workload` 包。纯 Docker 主机（无 kubelet）不受影响。
- 日志量取决于容器数量与活跃度；单轮读取量仍受 `max_read_bytes_per_tick` 限制，
  首次授权从 `tail` 开始（不回放历史）。

## [0.5.1] - 2026-10-24

### 新增 / 变更（§6.6 G2 + G3）

- **新增 `linux-container-stdout`（ComputeWorkload，`active`）**：来源 `/var/log/containers/*.log`，
  `match = path_exists:/var/log/containers`。13 business / 15 gateway / 16 k8s_pod 是**同一批
  容器 stdout** 的三种归类 —— 只建一个单元（拆两条 active 会重复采，G5），归类在数据面按正文分派。
  `filters` 默认留空（= 全采）：namespace 白名单是部署结论，需要时改这一条来源即可。
- **`linux-compute-workload` 去掉 `/var/log/pods/*`**：旧形态与容器单元重叠，且 `0.log` / `1.log`
  与轮转产物在同一目录（D4）。仍保持 `draft`（slurm / nvidia 面未验收）。
- **`linux-db-service` 翻 `active`（W4）**：Postgres csvlog（`/var/log/postgresql/*.csv`，
  `multiline = "postgres_csv"`）与 MySQL slow log（`/var/log/mysql/*slow*.log`，
  `multiline = "mysql_slow"`）。删掉旧的全目录 glob（会与上面两条重叠）。
  事实门从 `installed:*` 改为 `path_exists:/var/log/{postgresql,mysql,redis,mongodb}`：
  包清单探针还没实现（`packages` 恒空），用 `installed:` 会让这个面永远展不开。
  redis / mongodb 来源收窄到 `*.log`（不把轮转产物当新文件重读）。
- **`auth.log` / `secure` 配 `drop_if_contains`**：`pam_unix(cron:session)`、`systemd-logind`、
  `pam_unix(systemd-user:session)`（§6 W4 指定）。
- `catalog_version` 9 → 10（目录 / 包 / 模板同步）；`linux-workload` 包加入容器单元。

### 升级提示

- 现场滚动顺序：**contracts → 网关 → agentd → web → 本目录包**。
  - 老网关收到新 agentd 的能力上报会 `deny_unknown_fields` **整份拒收**，所以网关先升；
  - `drop_if_contains` 是**减法**：agent 不支持或没报能力时，网关**去掉这个字段继续采**
    （auth 仍然可用，只是噪音行会上送；不会再出现整份 spec 拒收）；
  - `filters` 与新**读法**不同：前者不支持就裁源（范围结论不能被忽略），后者不支持时旧
    agent 会按“一行一条”读（csvlog / slow 记录会被切碎）；旧**网关**不认识新读法会整份目录拒载。
  - 所以推荐的机队前置是 agentd ≥ 0.9.1；至少要 0.9.0-alpha（上报能力）。目录包最后发。
- `systemd-logind` 子串会连带丢掉“New session …”这类会话事件（子串过滤分不出噪音与正事）。
  若现场需要保留会话事件，把这条换成更长的子串（如 `systemd-logind: New seat`）。

## [0.5.0] - 2026-10-23

### 变更

- **内核日志（`KernelSystem`）改为 journald 唯一来源**：`linux-kernel-system` 的来源从
  `/var/log/kern.log` + `/var/log/messages` 改为 `Exporter journalctl-kernel`
  （`journalctl -k -p 4 -o json`，采集端靠游标续读，周期 60s）。
  理由：文件是 rsyslog 的派生副本，**没有 `PRIORITY` / `_TRANSPORT`**，保留期也和 journal
  不同步；两个源并存必然重复 + 漂移，不存在稳定的“优先”中间态。
- **`match = "path_exists:/run/systemd/journal"`**：非 systemd 主机上该面不展开（不派空活），
  **不做文件回退**。
- `catalog_version` 8 → 9（目录 / 包 / 模板同步）。

### 升级提示

- ⚠ **发布顺序：contracts → agentd → 网关 → 本目录包**。
  - 旧 agentd 不认识 `journalctl-kernel`，会把该单元如实报 `unsupported`（不静默）；
  - 旧网关不认识这个 ID，会把「`active` 但无可执行来源」当成装载错误 —— **整份目录加载失败**，
    所以不要在网关升级前把这份包推下去。
- 升级后首轮会回看最近 5 分钟（首个游标），之后按游标续读。游标被 journal vacuum 后
  journalctl **不会报错**（实测 systemd 259，会静默从起点重读）；agentd 在带游标**超时**时
  会清掉游标、下一轮从 `--since` 重读（`event=ExporterCursorReset`）。

## [0.4.0] - 2026-10-22

### 变更

- **`linux-auditd-exec` → `linux-audit-log`**：来源从导出器 `auditd-execve` 换成整文件
  `/var/log/audit/audit.log`（`match = "path_exists:/var/log/audit/audit.log"`）。
  8 个 `host_audit_*` 由数据面按 `type=` 分派，采集端不按 type 丢行；避免同一批 EXECVE
  从文件和 `ausearch` 两路重复。`auditd-execve` 导出器 ID 仍保留在词表，但目录不再引用。
- **`linux-auth-session` 增加 `path_exists:/var/log/auth.log|/var/log/secure` 门控**：
  两条路径都不存在的机器不再派空活；单条不存在的路径由网关派活时按探测事实裁掉。
- `catalog_version` 7 → 8（目录 / 包 / 模板同步）。

### 升级提示

- 建议先升级到带「按探测事实裁剪来源」的网关；旧网关仍会把不存在的路径当来源下发，
  该 input 每轮报一次 `ProcessingFailed`（不丢数据，但会持续报错）。
- 旧 agentd 不受影响：`audit.log` 是显式路径，`FileGlob` 本来就能 tail。

## [0.3.0] - 2026-10-18

### 变更

- **`linux-privilege-exec` 拆成两个采集单元**（同一 `PrivilegeExecution` 面）：
  - `linux-sudo-log`：来源 `/var/log/sudo.log`，`match = "path_exists:/var/log/sudo.log"`。
    RHEL 系默认有这个文件，Debian 系需要 sudoers 里配 `logfile` —— 没有就不派，
    避免「已授权却什么都没采到」。
  - `linux-auditd-exec`：来源是导出器 `auditd-execve`，`match = ""`（导出器自己处理没装的情况）。
    之前这两个来源混在同一个单元里，`match` 只能全有或全无。

- **采集单元开始使用 `path_exists` 三态门控**：`match` 可用 `path_exists:<绝对路径>`，
  探测范围由本文件的 `path_exists` 条件推导（网关下发给 agentd 实探）。
  「没探测过」（无法判定）与「探测过不存在」（不满足）从此可区分。

- `catalog_version` 6 → 7（目录 / 包 / 模板同步）。

### 升级提示

- **需要先升级网关（≥ 0.14.0）与 agentd（≥ 0.5.0）**：旧网关不认 `path_exists` 条件
  （装载即拒），旧 agentd 不会探路径 —— 那时该单元会永远停在「无法判定」。
  顺序：网关 → agentd → 本包 → 激活。

## [0.2.0] - 2026-10-18

### 新增

- **采集面词表入目录（`[[families]]`）**：18 个面的 `id` / `platforms` / 中英文名称与说明。
  网关从包里装载词表，**新增采集面只改这里、不再发网关**；文案改动同样不发版。
  `catalog_version` 5 → 6（目录 / 包 / 模板同步）。

### 升级提示

- **本版起需要先升级网关（≥ 0.13.0）**：旧网关的目录结构是 `deny_unknown_fields`，
  遇到 `[[families]]` 会拒载整包。顺序：网关 → 本包 → 激活。

## [0.1.6] - 2026-10-14

### 变更

- **制品推送到 COS 时自带 sha256**：上传的每个对象带自定义元数据 `x-cos-meta-artifact-sha256`
  （COS 只存 MD5 ETag，GitHub 资产摘要过不来）；可用 `coscli stat`（HEAD）读回。`x-cos-meta-`
  是 COS 对自定义元数据的强制前缀。

## [0.1.5] - 2026-10-13

### 变更

- **发布时可选把制品推送到腾讯云 COS**：打 tag 时新增 `upload-cos` job，把 `dist/*` 制品上传到
  `cos://<桶>/wist-knowledge/<tag>/` 与 `.../latest/`（未配置 `COS_BUCKET` 时自动跳过，不影响发布）。
