const log = document.querySelector("#action-log");
const manifestText = document.querySelector("#manifest-text");
const querySql = document.querySelector("#query-sql");
const queryFile = document.querySelector("#query-file");
const manifestStatus = document.querySelector("#manifest-status");
const agentThread = document.querySelector("#agent-thread") || document.querySelector(".agent-thread");
const agentInput = document.querySelector("#agent-input") || document.querySelector(".agent-compose input");
const executionResult = document.querySelector("#execution-result");
const executionResultBody = document.querySelector("#execution-result-body");
const executionResultEmpty = document.querySelector("#execution-result-empty");
const executionResultSource = document.querySelector("#execution-result-source");
const dbParameterList = document.querySelector("#db-parameter-list");
const dbIndexList = document.querySelector("#db-index-list");
const extendedStatisticsList = document.querySelector("#extended-statistics-list");
const columnStatisticsOutput = document.querySelector("#column-statistics-output");
const tuningStatusSource = document.querySelector("#tuning-status-source");
const tuningActionResult = document.querySelector("#tuning-action-result");
const agentRunnerStatus = document.querySelector("#agent-runner-status");
const agentRunnerIntro = document.querySelector("#agent-runner-intro");
const agentConversationList = document.querySelector("#agent-conversation-list");
const agentConversationTitle = document.querySelector("#agent-conversation-title");
const agentEmptyState = document.querySelector("#agent-empty-state");
const manifestQueryLabel = document.querySelector("#manifest-query-label");
const workspaceStatus = document.querySelector("#workspace-status");
const workspaceExecutionNotice = document.querySelector("#workspace-execution-notice");
const localRunnerStatus = document.querySelector("#local-runner-status");
const localRunnerCommand = document.querySelector("#local-runner-command");
const localRunnerRestartCommand = document.querySelector("#local-runner-restart-command");
const submissionDialog = document.querySelector("#submission-dialog");
const submissionDialogTitle = document.querySelector("#submission-dialog-title");
const submissionDialogDetail = document.querySelector("#submission-dialog-detail");
const submissionDialogState = document.querySelector("#submission-dialog-state");
const operationProgressDialog = document.querySelector("#operation-progress-dialog");
const operationProgressTitle = document.querySelector("#operation-progress-title");
const operationProgressDetail = document.querySelector("#operation-progress-detail");
const operationProgressTrack = document.querySelector("#operation-progress-track");
const operationProgressValue = document.querySelector("#operation-progress-value");
const operationProgressPercent = document.querySelector("#operation-progress-percent");
const operationProgressEvents = document.querySelector("#operation-progress-events");
const operationProgressError = document.querySelector("#operation-progress-error");
const operationProgressClose = document.querySelector("#operation-progress-close");
const operationProgressRetry = document.querySelector("#operation-progress-retry");
const executionProgressDialog = document.querySelector("#execution-progress-dialog");
const executionProgressTitle = document.querySelector("#execution-progress-title");
const executionProgressDetail = document.querySelector("#execution-progress-detail");
const executionProgressTrack = document.querySelector("#execution-progress-track");
const executionProgressValue = document.querySelector("#execution-progress-value");
const executionProgressEvents = document.querySelector("#execution-progress-events");
const executionProgressError = document.querySelector("#execution-progress-error");
const executionProgressClose = document.querySelector("#execution-progress-close");
const containerPillToggle = document.querySelector("#container-pill-toggle");
const containerPillText = document.querySelector("#container-pill-text");
const containerDrawer = document.querySelector("#container-drawer");
const executionRunningPill = document.querySelector("#execution-running-pill");
const executionRunningLabel = document.querySelector("#execution-running-label");
const executionRunningTimer = document.querySelector("#execution-running-timer");
const executionToastBanner = document.querySelector("#execution-toast-banner");
const executionToastTitle = document.querySelector("#execution-toast-title");
const executionToastDetail = document.querySelector("#execution-toast-detail");
const executionToastJump = document.querySelector("#execution-toast-jump");
const pev2FullscreenToggle = document.querySelector("#pev2-fullscreen-toggle");
let selectedQuery = "tpch_q5";
let activeWorkspaceTab = "diagnostics";
let activeExecutionPlan = null;
const manifestSyncedByQuery = {};
let latestParameterRows = [];
let latestConfigTextFromCatalog = "";
const parameterTableEdits = new Map();
let containerDrawerUserToggled = false;
let activeExecutionAbortController = null;
let executionTimerInterval = null;
let executionStartedAt = 0;
let activeAgentConversationId = "";
let workspaceExecutionAvailable = false;
let tuningOperationBusy = false;
let executionValidationBusy = false;
let activeOperationTask = null;
let stagedRewrites = {};
let courseQuerySql = {};
let courseMeta = {
  tpch_database: "tpch_sf10",
  tpch_label: "TPC-H SF=10",
  dataset: "postgres_tpch_course",
  thresholds: { tpch_q5: 60, tpch_q17: 60, tpch_q21: 60, tpch_q9: 60 },
  query_ids: ["tpch_q5", "tpch_q17", "tpch_q21", "tpch_q9"],
};
let lastExecutionTimings = {};
let embeddedPlanSequence = 0;
const embeddedPlans = new Map();
const localConnectorPanel = document.querySelector("#local-connector-onboarding");
const localRunnerStudentId = String(localConnectorPanel?.dataset.studentId || "").trim();
const localRunnerDefaultBase = String(localConnectorPanel?.dataset.localRunnerDefault || "http://127.0.0.1:17890").trim();
const localRunnerStorageKey = `dbqo.localRunnerBase.${localRunnerStudentId || "student"}`;
let localRunnerBase = localRunnerDefaultBase;
try { window.localStorage.removeItem(localRunnerStorageKey); } catch (_err) { /* always use canonical local port */ }
let localRunnerSnapshot = null;
let localRunnerIdentityMismatch = "";
let localRunnerPollTimer = null;
let localRunnerCapabilities = {};
const executionPlanStorageKey = String(executionResult?.dataset.planStorageKey || "").trim();
const rewriteStorageKey = executionPlanStorageKey
  ? executionPlanStorageKey.replace("dbqo.execution-plan.v1.", "dbqo.staged-rewrites.v1.")
  : `dbqo.staged-rewrites.v1.${localRunnerStudentId || "student"}`;
const lastTimingStorageKey = `dbqo.last-timings.v1.${localRunnerStudentId || "student"}`;
const workspaceTabStorageKey = `dbqo.workspace-tab.v1.${localRunnerStudentId || "student"}`;
const manifestActionStorageKey = `dbqo.manifest-action.v1.${localRunnerStudentId || "student"}`;
const planHistoryStorageKey = `dbqo.plan-history.v1.${localRunnerStudentId || courseMeta.student_id || "student"}`;
const planHandoffStorageKey = `dbqo.plan-visualizer-handoff.v1.${localRunnerStudentId || courseMeta.student_id || "student"}`;

function detectedClientPlatform() {
  const value = String(navigator.userAgentData?.platform || navigator.platform || navigator.userAgent || "").toLowerCase();
  if (value.includes("win")) return "windows";
  if (value.includes("linux") || value.includes("x11")) return "linux";
  if (value.includes("mac")) return "macos";
  return "unknown";
}

function configureLocalConnectorOnboarding() {
  const panel = document.querySelector("#local-connector-onboarding");
  if (!panel) return;
  const platform = detectedClientPlatform();
  const title = document.querySelector("#local-connector-platform");
  const guidance = document.querySelector("#local-connector-guidance");
  if (platform === "windows") {
    if (title) title.textContent = "已识别：Windows";
    if (guidance) guidance.textContent = "首次使用请在“手动操作”中下载并安装 Windows 本地连接器；之后可一键连接。";
    return;
  }
  if (platform === "linux") {
    if (title) title.textContent = "已识别：Linux";
    if (guidance) guidance.textContent = "首次使用请在“手动操作”中下载并安装 Linux 本地连接器；之后可一键连接。";
    return;
  }
  if (title) title.textContent = platform === "macos" ? "已识别：macOS" : "未能识别本机系统";
  if (guidance) guidance.textContent = platform === "macos"
    ? "首次使用请在“手动操作”中下载并安装 macOS 本地连接器；之后可一键连接。"
    : "请在“手动操作”中选择适合本机系统的连接器。";
}

function normalizeLocalRunnerBase(value) {
  const candidate = String(value || "").trim().replace(/\/$/, "");
  if (!candidate) return localRunnerDefaultBase;
  if (!/^http:\/\/(?:127\.0\.0\.1|localhost)(?::\d+)?$/i.test(candidate)) {
    throw new Error("local-runner 必须是本机回环地址，例如 http://127.0.0.1:17890。");
  }
  return candidate;
}

function localRunnerUrl(path) {
  return `${localRunnerBase}${path}`;
}

async function localRunnerJson(path, options = {}) {
  const init = { ...options, headers: { ...(options.headers || {}) } };
  if (window.isSecureContext && init.targetAddressSpace === undefined) {
    init.targetAddressSpace = "loopback";
  }
  if (options.body && typeof options.body !== "string") {
    init.body = JSON.stringify(options.body);
    init.headers["Content-Type"] = "application/json";
  }
  const response = await fetch(localRunnerUrl(path), init);
  try {
    return await readApiJson(response);
  } catch (error) {
    const rawMsg = String(error && error.message ? error.message : error || "");
    if (/Unknown PostgreSQL course query id/i.test(rawMsg)) {
      throw new Error(
        "本机连接器版本较旧，尚未包含新题（TPC-H Q5 / Q21）。请点击顶部容器状态胶囊 →「手动操作」重新下载并覆盖安装最新版连接器（会自动替换旧进程），刷新页面即可使用。"
      );
    }
    throw error;
  }
}

function enhanceLocalConnectError(rawMessage = "") {
  const text = String(rawMessage || "").trim();
  if (!text) return "";
  if (detectedClientPlatform() === "windows" && /未找到\s*docker\s*命令/i.test(text)) {
    if (text.includes("重新下载") || text.includes("重启电脑")) {
      return text;
    }
    return "未找到 docker 命令。若您刚安装完 Docker Desktop（在打开浏览器之后安装），请先关闭本机连接器黑窗，并重启浏览器或重启电脑以刷新系统 PATH；或点击「手动操作」重新下载覆盖安装最新版 Windows 连接器（可自动读取最新系统 PATH）。";
  }
  return text;
}

function localConnectorDiagnosticsHint(rawError = "") {
  const host = String(window.location.hostname || "").toLowerCase();
  const isInsecurePublicHttp = !window.isSecureContext && host !== "127.0.0.1" && host !== "localhost";
  const isMac = detectedClientPlatform() === "macos";
  const hints = [];
  if (isInsecurePublicHttp) {
    hints.push(
      "Chrome/Edge 142+ 访问 HTTP 页面连接本机 127.0.0.1 时会被「本地网络访问」拦截：请在地址栏打开 chrome://flags/#local-network-access-check（Edge 为 edge://flags/#local-network-access-check）设为 Disabled 后重启浏览器，或换用 Safari / Firefox"
    );
  } else {
    hints.push(
      "若黑窗已显示 listening on 127.0.0.1:17890 但网页仍提示 Failed to fetch，请在地址栏左侧站点权限中允许「本地网络访问」（或打开 edge://flags/#local-network-access-check / chrome://flags/#local-network-access-check 设为 Disabled 后重启浏览器），并确认代理/VPN 已放行 127.0.0.1"
    );
  }
  if (isMac) {
    hints.push(
      "macOS 15+ 请确认「系统设置 → 隐私与安全性 → 本地网络」已允许当前浏览器，并确认 Docker Desktop 已启动（日志：~/Library/Logs/DBQO-Local-Runner.log）"
    );
  } else {
    hints.push("请确认已完成安装并启动 Docker Desktop");
  }
  const prefix = rawError ? `无法访问本机连接器 (${rawError})。` : "尚未检测到本机连接器。";
  return `${prefix}${hints.join("；")}。`;
}

function syncLocalRunnerAddress() {
  localRunnerBase = localRunnerDefaultBase;
  return localRunnerBase;
}

function restoreLocalRunnerAddressInput() {
  const input = document.querySelector("#local-runner-url");
  if (input) input.value = localRunnerBase;
}

function localRunnerAddressFeedback(message) {
  const feedback = document.querySelector("#local-runner-address-feedback");
  if (feedback) feedback.textContent = message;
}

async function saveLocalRunnerAddress(button) {
  const original = button?.textContent || "保存并检测";
  try {
    const base = syncLocalRunnerAddress();
    localRunnerAddressFeedback(`已保存浏览器连接地址：${base}。正在检测该端口上的 local-runner…`);
    if (button) {
      button.disabled = true;
      button.textContent = "正在检测…";
    }
    const status = await loadWorkspaceStatus(true);
    if (status) {
      localRunnerAddressFeedback(`已保存并检测成功：${base}。`);
    } else {
      localRunnerAddressFeedback(`已保存地址 ${base}，但未检测到 local-runner。请确认连接器是否以相同端口启动。`);
    }
  } catch (error) {
    localRunnerAddressFeedback(`未保存：${error.message || error}`);
    setLog(error.message || String(error));
  } finally {
    if (button) {
      button.disabled = false;
      button.textContent = original;
    }
  }
}

try {
  const courseQuerySqlElement = document.querySelector("#course-query-sql");
  const parsed = courseQuerySqlElement ? JSON.parse(courseQuerySqlElement.textContent || "{}") : {};
  if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) courseQuerySql = parsed;
} catch (_error) {
  courseQuerySql = {};
}

try {
  const courseMetaElement = document.querySelector("#course-meta");
  const parsedMeta = courseMetaElement ? JSON.parse(courseMetaElement.textContent || "{}") : {};
  if (parsedMeta && typeof parsedMeta === "object" && !Array.isArray(parsedMeta)) {
    courseMeta = { ...courseMeta, ...parsedMeta };
  }
} catch (_error) {
  // Keep defaults.
}

function restoreLastExecutionTimings() {
  try {
    const saved = JSON.parse(window.sessionStorage.getItem(lastTimingStorageKey) || "{}");
    lastExecutionTimings = saved && typeof saved === "object" && !Array.isArray(saved) ? saved : {};
  } catch (_error) {
    lastExecutionTimings = {};
  }
}

function persistLastExecutionTimings() {
  try {
    window.sessionStorage.setItem(lastTimingStorageKey, JSON.stringify(lastExecutionTimings));
  } catch (_error) { /* no-op */ }
}

restoreLastExecutionTimings();

function restoreStagedRewrites() {
  try {
    const saved = JSON.parse(window.sessionStorage.getItem(rewriteStorageKey) || "{}");
    stagedRewrites = saved && typeof saved === "object" && !Array.isArray(saved) ? saved : {};
  } catch (_error) {
    stagedRewrites = {};
    try { window.sessionStorage.removeItem(rewriteStorageKey); } catch (_ignored) { /* no-op */ }
  }
}

function persistStagedRewrites() {
  try {
    window.sessionStorage.setItem(rewriteStorageKey, JSON.stringify(stagedRewrites));
  } catch (_error) {
    // A staged rewrite remains usable on this page even if browser storage is
    // unavailable. It must never be sent to the platform merely to persist.
  }
}

function clearStagedRewritesOnLogout() {
  try { window.sessionStorage.removeItem(rewriteStorageKey); } catch (_error) { /* no-op */ }
  try { window.sessionStorage.removeItem(lastTimingStorageKey); } catch (_error) { /* no-op */ }
  try { window.sessionStorage.removeItem(workspaceTabStorageKey); } catch (_error) { /* no-op */ }
}

restoreStagedRewrites();

const queries = {
  tpch_q5: { file: "tpch_q5.sql", log: "TPC-H Q5：六表环状连接（customer/orders/lineitem/supplier/nation/region），观察连接顺序、日期范围索引与统计信息。", sql: `SELECT n_name, SUM(l_extendedprice * (1 - l_discount)) AS revenue
FROM customer, orders, lineitem, supplier, nation, region
WHERE c_custkey = o_custkey
  AND l_orderkey = o_orderkey
  AND l_suppkey = s_suppkey
  AND c_nationkey = s_nationkey
  AND s_nationkey = n_nationkey
  AND n_regionkey = r_regionkey
  AND r_name = 'ASIA'
  AND o_orderdate >= DATE '1994-01-01'
  AND o_orderdate < DATE '1994-01-01' + INTERVAL '1 year'
GROUP BY n_name
ORDER BY revenue DESC;` },
  tpch_q17: { file: "tpch_q17.sql", log: "TPC-H Q17：分析相关聚合子查询重复扫描，尝试窗口函数/CTE 去相关与局部覆盖索引。", sql: `SELECT SUM(l_extendedprice) / 7.0 AS avg_yearly
FROM lineitem, part WHERE p_partkey = l_partkey AND p_brand = 'Brand#23' AND p_container = 'MED BOX'
AND l_quantity < (SELECT 0.2 * AVG(l_quantity) FROM lineitem WHERE l_partkey = p_partkey);` },
  tpch_q21: { file: "tpch_q21.sql", log: "TPC-H Q21：四表叠加 EXISTS 半连接 + NOT EXISTS 反连接（lineitem 三次引用），尝试 SQL 改写与精准局部覆盖索引。", sql: `SELECT s_name, COUNT(*) AS numwait
FROM supplier, lineitem l1, orders, nation
WHERE s_suppkey = l1.l_suppkey
  AND o_orderkey = l1.l_orderkey
  AND o_orderstatus = 'F'
  AND l1.l_receiptdate > l1.l_commitdate
  AND EXISTS (SELECT * FROM lineitem l2 WHERE l2.l_orderkey = l1.l_orderkey AND l2.l_suppkey <> l1.l_suppkey)
  AND NOT EXISTS (SELECT * FROM lineitem l3 WHERE l3.l_orderkey = l1.l_orderkey AND l3.l_suppkey <> l1.l_suppkey AND l3.l_receiptdate > l3.l_commitdate)
  AND s_nationkey = n_nationkey
  AND n_name = 'SAUDI ARABIA'
GROUP BY s_name
ORDER BY numwait DESC, s_name
LIMIT 100;` },
  tpch_q9: { file: "tpch_q9.sql", log: "TPC-H Q9：六表综合利润分析（含 LIKE '%green%'），综合运用覆盖索引、连接策略与内存/并行参数。", sql: `SELECT nation, o_year, SUM(amount) AS sum_profit FROM (
SELECT n_name AS nation, EXTRACT(YEAR FROM o_orderdate) AS o_year, l_extendedprice * (1-l_discount)-ps_supplycost*l_quantity AS amount
FROM part, supplier, lineitem, partsupp, orders, nation WHERE s_suppkey=l_suppkey AND ps_suppkey=l_suppkey AND ps_partkey=l_partkey AND p_partkey=l_partkey AND o_orderkey=l_orderkey AND s_nationkey=n_nationkey AND p_name LIKE '%green%') AS profit
GROUP BY nation, o_year ORDER BY nation, o_year DESC;` },
};

function canonicalSqlForQuery(queryId) {
  return courseQuerySql[queryId] || (queries[queryId] || queries.tpch_q5).sql;
}

function querySqlFor(queryId) {
  const stagedSql = stagedRewrites[queryId];
  if (typeof stagedSql === "string" && stagedSql.trim()) return stagedSql;
  return canonicalSqlForQuery(queryId);
}

function activeTpchDatabase() {
  return String(courseMeta.tpch_database || "tpch_sf10");
}

function databaseForTuning() {
  return document.querySelector("#catalog-database")?.value || activeTpchDatabase();
}

function databaseForStatistics() {
  return document.querySelector("#statistics-database")?.value || activeTpchDatabase();
}

function databaseForStatisticsInspection() {
  return document.querySelector("#statistics-inspect-database")?.value || activeTpchDatabase();
}

function representativeQueryForDatabase(_database) {
  return selectedQuery || "tpch_q5";
}

function targetQueryForDatabase(_database) {
  return selectedQuery || "tpch_q5";
}

function setLog(message) {
  if (log) log.textContent = message;
}

const settingDescriptions = {
  cpu_index_tuple_cost: "扫描每个索引项的 CPU 代价估计（默认 0.005）；降低会更倾向索引扫描。",
  cpu_operator_cost: "执行每个运算或函数调用的 CPU 代价估计（默认 0.0025）。",
  cpu_tuple_cost: "处理每条表记录的 CPU 代价估计（默认 0.01）。",
  default_statistics_target: "列统计信息直方图/MCV 的采样精度（默认 100）；调高可改善估算，但 ANALYZE 更慢。",
  effective_cache_size: "优化器估计可用的总缓存（OS + PG，上限 3GB）；仅影响代价判断，不实际分配内存。",
  enable_bitmapscan: "控制优化器是否考虑位图索引扫描（Bitmap Scan）；关闭仅用于对照实验。",
  enable_hashjoin: "控制优化器是否考虑哈希连接（Hash Join）；关闭仅用于对照实验。",
  enable_indexonlyscan: "控制优化器是否考虑仅索引扫描（Index Only Scan）；关闭仅用于对照实验。",
  enable_indexscan: "控制优化器是否考虑普通索引扫描（Index Scan）；关闭仅用于对照实验。",
  enable_mergejoin: "控制优化器是否考虑归并连接（Merge Join）；关闭仅用于对照实验。",
  enable_nestloop: "控制优化器是否考虑嵌套循环连接（Nested Loop）；关闭仅用于对照实验。",
  enable_seqscan: "控制优化器是否考虑全表顺序扫描（Seq Scan）；关闭仅用于对照实验。",
  jit: "控制 PostgreSQL LLVM JIT 编译；中短查询关闭（off）常可减少编译延迟。",
  maintenance_work_mem: "建索引、VACUUM、ANALYZE 可用的维护内存（4 GiB 容器上限 512MB）；增大可加速大表建索引。",
  max_parallel_workers: "实例级最大并行工作进程总数（2 vCPU 容器上限 2）。",
  max_parallel_workers_per_gather: "单个 Gather/Gather Merge 节点可启动的并行 worker 数量（默认 0，2 vCPU 容器上限 2）。",
  parallel_setup_cost: "启动并行查询工作进程池的固定代价估计（默认 1000）；降低会让优化器更积极并行。",
  parallel_tuple_cost: "并行 worker 向主进程传回每条记录的通信代价估计（默认 0.1）。",
  random_page_cost: "随机磁盘页访问代价（默认 4.0）；SSD 环境降至 1.1～1.5 更偏向索引访问。",
  seq_page_cost: "顺序磁盘页访问代价基准（默认 1.0），其余 I/O 代价均以此为参照。",
  shared_buffers: "PostgreSQL 共享缓冲池大小（4 GiB 容器上限 1GB）；属启动时参数，修改后需重启容器生效。",
  work_mem: "每个排序、哈希或聚合节点可使用的工作内存（4 GiB 容器上限 64MB）；避免大哈希或排序落盘。",
};

function settingDescription(name, option = "") {
  return settingDescriptions[option] || settingDescriptions[name] || "PostgreSQL 受控调优参数；支持在线重载（仅 shared_buffers 需重启容器生效）。";
}

function sourceLabel(source) {
  if (source === "mock") return "模拟数据（非容器）";
  if (source === "postgresql") return "PostgreSQL 实测";
  if (source === "local-runner") return "本地 runner";
  if (source === "official-judge") return "官方评测";
  return source || "本地数据";
}

async function readApiJson(response) {
  let data = {};
  try {
    data = await response.json();
  } catch (error) {
    data = {};
  }
  if (!response.ok || data.ok === false) {
    throw new Error(data.detail || data.error || `HTTP ${response.status}`);
  }
  return data;
}

function workspaceLabel(data) {
  return data && data.workspace && data.workspace.container_name ? `，容器 ${data.workspace.container_name}` : "";
}

function getQuerySql() {
  if (!querySql) return "";
  return "value" in querySql ? querySql.value : querySql.textContent;
}

function localSqlForExecution() {
  const sql = getQuerySql().trim();
  // The local bridge recognizes an empty SQL field as the canonical registry
  // query. Compare with the immutable course SQL, not the browser-staged SQL,
  // otherwise a staged CTE/rewrite would accidentally execute the canonical query.
  const canonical = canonicalSqlForQuery(selectedQuery).trim();
  return sql === canonical ? "" : sql;
}

function setQuerySql(sql) {
  if (!querySql) return;
  if ("value" in querySql) {
    querySql.value = sql;
  } else {
    querySql.textContent = sql;
  }
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

async function copyTextToClipboard(value) {
  const text = String(value || "");
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const temporary = document.createElement("textarea");
  temporary.value = text;
  temporary.setAttribute("readonly", "");
  temporary.style.position = "fixed";
  temporary.style.opacity = "0";
  document.body.appendChild(temporary);
  temporary.select();
  const copied = document.execCommand("copy");
  temporary.remove();
  if (!copied) throw new Error("浏览器拒绝访问剪贴板；请手动选择并复制。");
}

document.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-copy-text]");
  if (!button || button.disabled) return;
  const original = button.textContent;
  button.disabled = true;
  try {
    await copyTextToClipboard(button.dataset.copyText || "");
    button.textContent = "已复制 ✓";
    setLog("已复制到剪贴板。");
    window.setTimeout(() => { button.textContent = original; button.disabled = false; }, 1200);
  } catch (error) {
    button.disabled = false;
    setLog(`复制失败：${error.message || error}`);
    renderTuningFeedback("复制失败", `<p>${escapeHtml(error.message || error)}</p>`, true);
  }
});

document.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-drop-index]");
  if (!button || button.disabled) return;
  const indexName = button.dataset.dropIndex || "";
  if (!/^idx_[A-Za-z0-9_]+$/.test(indexName)) return;
  if (!window.confirm(`删除学生索引 ${indexName}？课程基线索引和主键不会被删除。`)) return;
  await applyTuningAction(
    button,
    "index",
    `DROP INDEX ${indexName}`,
    "删除学生索引",
    representativeQueryForDatabase(databaseForTuning()),
  );
  await loadCatalog(false);
});

window.addEventListener("message", (event) => {
  if (!event.data || event.data.type !== "dbqo-pev2-ready") return;
  for (const [frameId, payload] of embeddedPlans.entries()) {
    const frame = document.querySelector(`#${frameId}`);
    if (frame?.contentWindow !== event.source) continue;
    frame.contentWindow.postMessage({ type: "dbqo-pev2-load", plan: payload.plan, query: payload.query }, "*");
    embeddedPlans.delete(frameId);
    break;
  }
});

function embeddedPlanMarkup(data) {
  const frameId = `embedded-pev2-${++embeddedPlanSequence}`;
  // PEV2 accepts PostgreSQL's familiar TEXT format as well as JSON.  Pass the
  // text tree students see, while retaining JSON only as a lossless internal
  // result and an optional copy target.
  embeddedPlans.set(frameId, { plan: displayPlanText(data), query: data.sql || "" });
  window.setTimeout(() => {
    const frame = document.querySelector(`#${frameId}`);
    const payload = embeddedPlans.get(frameId);
    if (frame?.contentWindow && payload) frame.contentWindow.postMessage({ type: "dbqo-pev2-load", plan: payload.plan, query: payload.query }, "*");
  }, 500);
  return `<section class="embedded-plan-visualizer"><h3>PostgreSQL 物理执行计划</h3><p class="result-note">PEV2 已从上方同一份 PostgreSQL 文本计划绘图，不会重复执行 SQL。</p><iframe id="${frameId}" class="plan-visualizer-frame" title="PEV2 PostgreSQL 执行计划" src="/static/vendor/pev2/visualizer.html" sandbox="allow-scripts"></iframe></section>`;
}

function setExecutionResult(title, source, html) {
  if (!executionResult || !executionResultBody) return;
  executionResult.classList.remove("execution-failed");
  delete executionResult.dataset.errorScope;
  executionResultBody.removeAttribute("role");
  if (executionResultEmpty) executionResultEmpty.hidden = true;
  executionResultBody.hidden = false;
  executionResultBody.innerHTML = html;
  if (executionResultSource) executionResultSource.textContent = source || "PostgreSQL 实测";
  executionResult.setAttribute("aria-label", title);
}

function clearExecutionErrorIfScope(scope) {
  if (!executionResult || !executionResultBody) return;
  if (!executionResult.classList.contains("execution-failed")) return;
  if (scope && executionResult.dataset.errorScope !== scope) return;
  executionResult.classList.remove("execution-failed");
  delete executionResult.dataset.errorScope;
  executionResultBody.removeAttribute("role");
  executionResultBody.innerHTML = "";
  executionResultBody.hidden = true;
  if (executionResultEmpty) executionResultEmpty.hidden = false;
  if (executionResultSource) executionResultSource.textContent = "等待运行";
  executionResult.removeAttribute("aria-label");
  if (typeof restoreExecutionPlan === "function") {
    restoreExecutionPlan();
  }
}

function renderExecutionError(title, error, scope = "") {
  const rawMessage = error && error.message ? error.message : String(error || "未知错误");
  const message = scope === "local-connect" ? enhanceLocalConnectError(rawMessage) : rawMessage;
  setExecutionResult(
    title,
    "执行失败",
    `<div class="result-error"><strong>${escapeHtml(title)}</strong><p>${escapeHtml(message)}</p></div>`,
  );
  if (executionResult) {
    executionResult.classList.add("execution-failed");
    if (scope) executionResult.dataset.errorScope = scope;
  }
  if (executionResultBody) executionResultBody.setAttribute("role", "alert");
}

function renderRowsTable(rows) {
  if (!rows || !rows.length) {
    return '<p class="result-note">PostgreSQL 没有返回结果行。</p>';
  }
  const columns = [...rows.reduce((set, row) => {
    Object.keys(row || {}).forEach((key) => set.add(key));
    return set;
  }, new Set())];
  const head = columns.map((column) => `<th>${escapeHtml(column)}</th>`).join("");
  const body = rows
    .map((row) => `<tr>${columns.map((column) => `<td>${escapeHtml(row[column])}</td>`).join("")}</tr>`)
    .join("");
  return `<div class="result-table-wrap"><table class="result-table"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}

function clientPlanText(plan, analyze) {
  const root = plan && plan.Plan;
  if (!root || typeof root !== "object") return "";
  const number = (value) => typeof value === "number" && !Number.isInteger(value) ? value.toFixed(2) : String(value);
  const lines = [];
  const renderNode = (node, depth) => {
    const prefix = depth === 0 ? "" : `  ${"    ".repeat(depth - 1)}->  `;
    let title = node["Node Type"] || "Unknown";
    if (node["Index Name"]) title += ` using ${node["Index Name"]}`;
    if (node["Relation Name"]) title += ` on ${node["Relation Name"]}`;
    const estimates = [];
    if (node["Startup Cost"] !== undefined && node["Total Cost"] !== undefined) estimates.push(`cost=${number(node["Startup Cost"])}..${number(node["Total Cost"])}`);
    if (node["Plan Rows"] !== undefined) estimates.push(`rows=${number(node["Plan Rows"])}`);
    if (node["Plan Width"] !== undefined) estimates.push(`width=${number(node["Plan Width"])}`);
    const actual = [];
    if (analyze && node["Actual Startup Time"] !== undefined && node["Actual Total Time"] !== undefined) actual.push(`actual time=${number(node["Actual Startup Time"])}..${number(node["Actual Total Time"])}`);
    if (analyze && node["Actual Rows"] !== undefined) actual.push(`rows=${number(node["Actual Rows"])}`);
    if (analyze && node["Actual Loops"] !== undefined) actual.push(`loops=${number(node["Actual Loops"])}`);
    lines.push(`${prefix}${title}${estimates.length ? ` (${estimates.join(" ")})` : ""}${actual.length ? ` (${actual.join(" ")})` : ""}`);
    const detailPrefix = `  ${"    ".repeat(depth)}`;
    [["Index Cond", "Index Cond"], ["Filter", "Filter"], ["Join Filter", "Join Filter"], ["Hash Cond", "Hash Cond"], ["Merge Cond", "Merge Cond"], ["Recheck Cond", "Recheck Cond"], ["Group Key", "Group Key"], ["Sort Key", "Sort Key"]].forEach(([key, label]) => {
      if (node[key] !== undefined && node[key] !== null && node[key] !== "") lines.push(`${detailPrefix}${label}: ${Array.isArray(node[key]) ? node[key].join(", ") : node[key]}`);
    });
    const bufferParts = [];
    [["Shared Hit Blocks", "shared hit"], ["Shared Read Blocks", "read"], ["Shared Dirtied Blocks", "dirtied"], ["Shared Written Blocks", "written"], ["Temp Read Blocks", "temp read"], ["Temp Written Blocks", "temp written"]].forEach(([key, label]) => {
      if (node[key]) bufferParts.push(`${label}=${number(node[key])}`);
    });
    if (bufferParts.length) lines.push(`${detailPrefix}Buffers: ${bufferParts.join(" ")}`);
    (node.Plans || []).forEach((child) => renderNode(child, depth + 1));
  };
  renderNode(root, 0);
  if (plan["Planning Time"] !== undefined) lines.push(`Planning Time: ${number(plan["Planning Time"])} ms`);
  if (analyze && plan["Execution Time"] !== undefined) lines.push(`Execution Time: ${number(plan["Execution Time"])} ms`);
  return lines.join("\n");
}

function displayPlanText(data) {
  return String(data.plan_text || "").trim() || clientPlanText(data.plan_json || {}, Boolean(data.analyze)) || "未返回可显示的 PostgreSQL 文本计划。";
}

function planTextMarkup(data) {
  const text = displayPlanText(data);
  return `<p class="result-note">PostgreSQL 文本计划（由本次执行返回的同一计划渲染；不会重复执行 SQL）。</p><pre class="result-sql"><code>${escapeHtml(text)}</code></pre>`;
}

function formatMsDisplay(ms) {
  if (ms === null || ms === undefined || Number.isNaN(Number(ms))) return "-";
  const value = Number(ms);
  return value < 1000 ? `${value.toFixed(0)} ms` : `${(value / 1000).toFixed(2)} s`;
}

function queryDisplayLabel(queryId) {
  return String(queryId || selectedQuery || "tpch_q5").toUpperCase().replace("TPCH_", "TPC-H ");
}

function updateDiagnosticsCompareStrip(kind, data, deltaInfo = null) {
  const qEl = document.querySelector("#diag-query-id");
  const curEl = document.querySelector("#diag-current-time");
  const deltaEl = document.querySelector("#diag-delta-time");
  const bufEl = document.querySelector("#diag-buffers");
  if (!qEl && !curEl) return;
  const qid = String(data?.query_id || selectedQuery || "tpch_q5");
  if (qEl) qEl.textContent = queryDisplayLabel(qid);
  const plan = data?.plan_summary || {};
  if (kind === "analyze") {
    const ms = data?.execution_time_ms ?? data?.timing?.execution_time_ms;
    if (curEl) curEl.textContent = ms != null ? formatMsDisplay(ms) : "-";
    if (deltaEl) {
      deltaEl.classList.remove("delta-faster", "delta-slower");
      if (deltaInfo?.text) {
        deltaEl.textContent = deltaInfo.text;
        if (deltaInfo.direction === "faster") deltaEl.classList.add("delta-faster");
        else if (deltaInfo.direction === "slower") deltaEl.classList.add("delta-slower");
      } else {
        deltaEl.textContent = "首次实际执行";
      }
    }
    if (bufEl) {
      bufEl.textContent = `${plan.shared_hit_blocks ?? 0} / ${plan.shared_read_blocks ?? 0}`;
    }
  } else if (kind === "explain") {
    if (curEl) curEl.textContent = `预估行数 ${plan.plan_rows ?? "n/a"}`;
    if (deltaEl) {
      deltaEl.classList.remove("delta-faster", "delta-slower");
      deltaEl.textContent = `根节点：${plan.node_type || "unknown"}`;
    }
    if (bufEl) bufEl.textContent = "仅预估计划";
  }
}

function computeAndRecordTimingDelta(queryId, currentMs) {
  const key = String(queryId || selectedQuery || "tpch_q5");
  const numeric = currentMs != null ? Number(currentMs) : null;
  const previous = lastExecutionTimings[key]?.ms ?? null;
  let info = { text: "首次实际执行", shortBanner: numeric != null ? `耗时 ${formatMsDisplay(numeric)}` : "", direction: "neutral" };
  if (numeric != null && numeric > 0 && previous != null && previous > 0) {
    const ratio = previous / numeric;
    if (ratio >= 1.02) {
      info = {
        text: `${formatMsDisplay(previous)} → ${formatMsDisplay(numeric)} (${ratio.toFixed(ratio >= 10 ? 1 : 2)}x 加速)`,
        shortBanner: `${formatMsDisplay(previous)} → ${formatMsDisplay(numeric)} (${ratio.toFixed(ratio >= 10 ? 1 : 2)}x)`,
        direction: "faster",
      };
    } else if (ratio <= 0.98) {
      const slow = numeric / previous;
      info = {
        text: `${formatMsDisplay(previous)} → ${formatMsDisplay(numeric)} (变慢 ${slow.toFixed(2)}x)`,
        shortBanner: `${formatMsDisplay(previous)} → ${formatMsDisplay(numeric)}`,
        direction: "slower",
      };
    } else {
      info = {
        text: `${formatMsDisplay(previous)} → ${formatMsDisplay(numeric)} (基本持平)`,
        shortBanner: `${formatMsDisplay(previous)} → ${formatMsDisplay(numeric)}`,
        direction: "neutral",
      };
    }
  }
  if (numeric != null) {
    lastExecutionTimings[key] = { ms: numeric, at: Date.now() };
    persistLastExecutionTimings();
  }
  return info;
}

function syncActivePlanToolbar(kind, data) {
  activeExecutionPlan = data ? { kind, data } : null;
  const enabled = Boolean(activeExecutionPlan);
  ["#pev2-copy-plan-btn", "#pev2-copy-json-btn", "#pev2-send-visualizer-btn"].forEach((sel) => {
    const btn = document.querySelector(sel);
    if (btn) btn.disabled = !enabled;
  });
}

function loadPlanHistoryList() {
  try {
    const raw = window.localStorage.getItem(planHistoryStorageKey);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch (_err) {
    return [];
  }
}

function savePlanHistoryList(items) {
  try {
    window.localStorage.setItem(planHistoryStorageKey, JSON.stringify(items.slice(0, 20)));
  } catch (_err) {
    // Ignore localStorage quota overflow gracefully.
  }
}

function recordPlanHistoryEntry(kind, data) {
  if (!data || (kind !== "explain" && kind !== "analyze")) return;
  const qid = String(data.query_id || selectedQuery || "tpch_q5");
  const execMs = data.execution_time_ms ?? data.timing?.execution_time_ms ?? null;
  const now = new Date();
  const timeLabel = new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit",
  }).format(now);
  const entry = {
    id: `plan-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    query_id: qid,
    kind,
    at: now.toISOString(),
    time_label: timeLabel,
    execution_time_ms: execMs != null ? Number(execMs) : null,
    planning_time_ms: data.planning_time_ms != null ? Number(data.planning_time_ms) : null,
    node_type: String(data.plan_summary?.node_type || ""),
    plan_text: displayPlanText(data),
    plan_json: data.plan_json || {},
    sql: String(data.sql || ""),
    data,
  };
  const existing = loadPlanHistoryList();
  existing.unshift(entry);
  savePlanHistoryList(existing.slice(0, 20));
  renderPlanHistoryBar(entry.id);
}

function renderPlanHistoryBar(activeEntryId = "") {
  const bar = document.querySelector("#plan-history-bar");
  const list = document.querySelector("#plan-history-list");
  if (!bar || !list) return;
  const items = loadPlanHistoryList();
  if (!items.length) {
    bar.hidden = true;
    list.innerHTML = "";
    return;
  }
  bar.hidden = false;
  list.innerHTML = "";
  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = `plan-history-item${activeEntryId && item.id === activeEntryId ? " is-active" : ""}`;
    const qLabel = queryDisplayLabel(item.query_id).replace("TPC-H ", "");
    const isAnalyze = item.kind === "analyze";
    const durText = isAnalyze && item.execution_time_ms != null ? formatMsDisplay(item.execution_time_ms) : "预估";
    row.innerHTML = `
      <button type="button" class="plan-history-select" title="点击切回此历史执行计划">
        <strong>${escapeHtml(qLabel)}</strong>
        <span class="plan-chip-mode ${isAnalyze ? "is-analyze" : ""}">${isAnalyze ? "实测" : "预估"} · ${escapeHtml(durText)}</span>
        <small>${escapeHtml(item.time_label || "")}</small>
      </button>
      <div class="plan-history-item-actions">
        <button type="button" class="plan-mini-btn" data-hist-copy="1" title="复制该条文本计划">复制</button>
        <button type="button" class="plan-mini-btn" data-hist-viz="1" title="发送到左侧「可视化执行计划」打开">可视化</button>
      </div>`;
    row.querySelector(".plan-history-select")?.addEventListener("click", () => {
      if (item.kind === "analyze") renderBenchmarkResult(item.data || item);
      else renderExplainResult(item.data || item);
      renderPlanHistoryBar(item.id);
      setLog(`已切回历史执行计划：${queryDisplayLabel(item.query_id)}（${isAnalyze ? "实际执行" : "预估计划"} · ${item.time_label || ""}）。`);
    });
    row.querySelector("[data-hist-copy]")?.addEventListener("click", async (ev) => {
      const btn = ev.currentTarget;
      const ok = await copyTextSilently(String(item.plan_text || displayPlanText(item.data || item)));
      if (ok && btn) {
        const orig = btn.textContent;
        btn.textContent = "已复制";
        window.setTimeout(() => { btn.textContent = orig; }, 1200);
      }
    });
    row.querySelector("[data-hist-viz]")?.addEventListener("click", () => {
      sendPlanToVisualizer({
        plan: String(item.plan_text || displayPlanText(item.data || item)),
        query: String(item.sql || item.data?.sql || ""),
        label: `${queryDisplayLabel(item.query_id)}（${isAnalyze ? "实测 " + durText : "预估计划"} · ${item.time_label || ""}）`,
      });
    });
    list.appendChild(row);
  });
}

async function copyTextSilently(value) {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(value);
      return true;
    }
  } catch (_err) { /* fallback below */ }
  try {
    const ta = document.createElement("textarea");
    ta.value = value;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
    return true;
  } catch (_err) {
    return false;
  }
}

function sendPlanToVisualizer(payload) {
  if (!payload || !payload.plan) {
    setLog("当前尚无执行计划可发送到可视化工具。");
    return;
  }
  try {
    window.localStorage.setItem(planHandoffStorageKey, JSON.stringify(payload));
  } catch (_err) {
    // Even if storage fails, navigate cleanly.
  }
  window.location.href = "/plan-visualizer";
}

function renderExplainResult(data) {
  const plan = data.plan_summary || {};
  const summary = [
    `查询 ${escapeHtml(queryDisplayLabel(data.query_id || selectedQuery))}`,
    sourceLabel(data.source),
    data.workspace && data.workspace.container_name ? `容器 ${escapeHtml(data.workspace.container_name)}` : "",
    `根节点 ${escapeHtml(plan.node_type || "unknown")}`,
    `估计行数 ${escapeHtml(plan.plan_rows ?? "n/a")}`,
  ].filter(Boolean);
  updateDiagnosticsCompareStrip("explain", data);
  syncActivePlanToolbar("explain", data);
  setExecutionResult(
    "预估 EXPLAIN 计划",
    "预估计划 (EXPLAIN)",
    `<div class="result-summary">${summary.map((item) => `<span>${item}</span>`).join("")}</div>
     ${embeddedPlanMarkup(data)}
     <div class="button-row"><button class="secondary-button" data-copy-text="${escapeHtml(data.sql || "")}">复制 SQL</button><button class="secondary-button" data-copy-text="${escapeHtml(displayPlanText(data))}">复制文本计划</button><button class="secondary-button" data-copy-text="${escapeHtml(JSON.stringify(data.plan_json || {}, null, 2))}">复制原始 JSON 计划</button></div>
     <details class="plan-text-details"><summary>展开查看原始文本计划与执行 SQL</summary>${planTextMarkup(data)}<pre class="result-sql"><code>${escapeHtml(data.sql || "")}</code></pre></details>`
  );
}

function renderBenchmarkResult(data, deltaInfo = null) {
  const timing = data.timing || {};
  const baseline = timing.baseline_seconds ?? "n/a";
  const speedup = timing.speedup ? `${timing.speedup}x` : "n/a";
  const formula = timing.speedup_formula || "baseline_seconds / tuned_seconds";
  const description = timing.baseline_description || "基线为课程预校准参考值。";
  const execMs = data.execution_time_ms ?? timing.execution_time_ms;
  const summary = [
    `查询 ${escapeHtml(queryDisplayLabel(data.query_id || selectedQuery))}`,
    sourceLabel(data.source),
    data.workspace && data.workspace.container_name ? `容器 ${escapeHtml(data.workspace.container_name)}` : "",
    `实际 ${escapeHtml(execMs != null ? formatMsDisplay(execMs) : "n/a")}`,
    `参考基线 ${escapeHtml(baseline)}s`,
    `参考加速比 ${escapeHtml(speedup)}`,
  ].filter(Boolean);
  updateDiagnosticsCompareStrip("analyze", data, deltaInfo);
  syncActivePlanToolbar("analyze", data);
  setExecutionResult(
    "实际执行 EXPLAIN ANALYZE 明细",
    "实际执行 (ANALYZE)",
    `<div class="result-summary">${summary.map((item) => `<span>${item}</span>`).join("")}</div>
     <p class="result-note">规划 ${escapeHtml(data.planning_time_ms ?? "n/a")} ms；执行 ${escapeHtml(execMs ?? "n/a")} ms；根节点缓存命中 ${escapeHtml((data.plan_summary || {}).shared_hit_blocks ?? 0)}、读取 ${escapeHtml((data.plan_summary || {}).shared_read_blocks ?? 0)} blocks；估计行数 ${escapeHtml((data.plan_summary || {}).plan_rows ?? "n/a")} / 实际行数 ${escapeHtml((data.plan_summary || {}).actual_rows ?? "n/a")}。（${escapeHtml(formula)}，${escapeHtml(description)}）</p>
     ${embeddedPlanMarkup(data)}
     <div class="button-row"><button class="secondary-button" data-copy-text="${escapeHtml(data.sql || "")}">复制 SQL</button><button class="secondary-button" data-copy-text="${escapeHtml(displayPlanText(data))}">复制文本计划</button><button class="secondary-button" data-copy-text="${escapeHtml(JSON.stringify(data.plan_json || {}, null, 2))}">复制原始 JSON 计划</button></div>
     <details class="plan-text-details"><summary>展开查看原始文本计划与执行 SQL</summary>${planTextMarkup(data)}<pre class="result-sql"><code>${escapeHtml(data.sql || "")}</code></pre></details>`
  );
}

function saveExecutionPlan(kind, data) {
  if (!data || (kind !== "explain" && kind !== "analyze")) return;
  recordPlanHistoryEntry(kind, data);
  if (!executionPlanStorageKey) return;
  try {
    window.sessionStorage.setItem(executionPlanStorageKey, JSON.stringify({ kind, data }));
  } catch (_error) {
    // Browser storage may be disabled or full. The current page still shows
    // the plan, so execution should never fail just because it cannot persist.
  }
}

async function syncLocalExecutionEvidence(kind, data) {
  if (!data?.ok || !localRunnerStudentId) return null;
  const queryId = String(data.query_id || selectedQuery || "").toLowerCase();
  const database = activeTpchDatabase();
  let catalog = {};
  try {
    catalog = await localRunnerJson(`/api/v1/catalog?database=${encodeURIComponent(database)}`);
  } catch (_error) {
    // The physical plan is still useful agent evidence when a catalog refresh
    // temporarily fails.  Indexes/settings will be empty for this snapshot.
  }
  const evidence = {
    student_id: localRunnerStudentId,
    query_id: queryId,
    client_version: String(localRunnerSnapshot?.client_version || "browser-relay/1"),
    dataset: String(courseMeta.dataset || "postgres_tpch_course"),
    workspace: data.workspace || catalog.workspace || localRunnerSnapshot?.workspace || {},
    explain: data,
    benchmark: kind === "analyze" ? data : {},
    indexes: Array.isArray(catalog.indexes) ? catalog.indexes : [],
    settings: Array.isArray(catalog.settings) ? catalog.settings : [],
    statistics: Array.isArray(catalog.statistics) ? catalog.statistics : [],
  };
  try {
    const response = await fetch("/api/local-runner/context/browser-sync", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(evidence),
    });
    return await readApiJson(response);
  } catch (error) {
    return {
      ok: false,
      message: `本地计划已生成，但同步到调优智能体失败：${error.message || error}`,
    };
  }
}

function restoreExecutionPlan() {
  if (!executionPlanStorageKey || !executionResult) return;
  try {
    const saved = JSON.parse(window.sessionStorage.getItem(executionPlanStorageKey) || "null");
    if (!saved || !saved.data || !["explain", "analyze"].includes(saved.kind)) return;
    if (saved.kind === "analyze") renderBenchmarkResult(saved.data);
    else renderExplainResult(saved.data);
    setLog(`已恢复 ${String(saved.data.query_id || "查询").toUpperCase()} 的上一次 PostgreSQL 执行计划。`);
  } catch (_error) {
    try { window.sessionStorage.removeItem(executionPlanStorageKey); } catch (_ignored) { /* no-op */ }
  }
}

function clearExecutionPlanOnLogout() {
  if (executionPlanStorageKey) {
    try { window.sessionStorage.removeItem(executionPlanStorageKey); } catch (_error) { /* no-op */ }
  }
  clearStagedRewritesOnLogout();
  try { window.sessionStorage.removeItem(manifestActionStorageKey); } catch (_error) { /* no-op */ }
}

function renderTuningFeedback(title, html, failed = false) {
  if (!tuningActionResult) return;
  tuningActionResult.hidden = false;
  tuningActionResult.classList.toggle("failed", Boolean(failed));
  tuningActionResult.innerHTML = `<strong>${escapeHtml(title)}</strong>${html}`;
}

function switchWorkspaceTab(tabKey) {
  const buttons = document.querySelectorAll("[data-workspace-tab]");
  const panels = document.querySelectorAll("[data-workspace-panel]");
  if (!buttons.length || !panels.length) return;
  const target = [...buttons].some((btn) => btn.dataset.workspaceTab === tabKey) ? tabKey : "diagnostics";
  activeWorkspaceTab = target;
  buttons.forEach((btn) => {
    const isActive = btn.dataset.workspaceTab === target;
    btn.classList.toggle("active", isActive);
    btn.setAttribute("aria-selected", String(isActive));
  });
  panels.forEach((panel) => {
    panel.hidden = panel.dataset.workspacePanel !== target;
  });
  try {
    window.sessionStorage.setItem(workspaceTabStorageKey, target);
  } catch (_error) { /* no-op */ }
  if (target === "submit") {
    updateSubmitSummaryCards();
  }
}

function setContainerDrawerOpen(open, userInitiated = false) {
  if (!containerDrawer || !containerPillToggle) return;
  if (userInitiated) containerDrawerUserToggled = true;
  containerDrawer.hidden = !open;
  containerPillToggle.setAttribute("aria-expanded", String(Boolean(open)));
}

function updateContainerPill(stateClass, text) {
  if (!containerPillToggle || !containerPillText) return;
  containerPillToggle.classList.remove("is-connected", "is-warning", "is-error");
  if (stateClass) containerPillToggle.classList.add(stateClass);
  containerPillText.textContent = text;
}

function togglePev2Fullscreen(forceState = null) {
  if (!executionResult) return;
  const next = forceState === null ? !executionResult.classList.contains("pev2-fullscreen") : Boolean(forceState);
  executionResult.classList.toggle("pev2-fullscreen", next);
  if (pev2FullscreenToggle) {
    pev2FullscreenToggle.textContent = next ? "退出全屏 (Esc)" : "全屏展开";
    pev2FullscreenToggle.setAttribute("aria-pressed", String(next));
  }
}

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && executionResult?.classList.contains("pev2-fullscreen")) {
    togglePev2Fullscreen(false);
  }
});

function showExecutionToast({ success = true, title = "执行完成", detail = "", showJump = true } = {}) {
  if (!executionToastBanner) return;
  executionToastBanner.hidden = false;
  executionToastBanner.classList.toggle("is-failed", !success);
  if (executionToastTitle) executionToastTitle.textContent = title;
  if (executionToastDetail) executionToastDetail.textContent = detail;
  if (executionToastJump) executionToastJump.hidden = !showJump;
}

function dismissExecutionToast() {
  if (executionToastBanner) executionToastBanner.hidden = true;
}

function startExecutionRunningIndicator(label) {
  if (!executionRunningPill) return;
  executionStartedAt = performance.now();
  executionRunningPill.hidden = false;
  if (executionRunningLabel) executionRunningLabel.textContent = label;
  if (executionRunningTimer) executionRunningTimer.textContent = "0.0s";
  if (executionTimerInterval) window.clearInterval(executionTimerInterval);
  executionTimerInterval = window.setInterval(() => {
    const elapsedSec = (performance.now() - executionStartedAt) / 1000;
    if (executionRunningTimer) executionRunningTimer.textContent = `${elapsedSec.toFixed(1)}s`;
  }, 100);
}

function stopExecutionRunningIndicator() {
  if (executionTimerInterval) {
    window.clearInterval(executionTimerInterval);
    executionTimerInterval = null;
  }
  if (executionRunningPill) executionRunningPill.hidden = true;
}

async function cancelLocalExecution() {
  if (!executionValidationBusy) return;
  if (activeExecutionAbortController) {
    activeExecutionAbortController.abort();
    activeExecutionAbortController = null;
  }
  try {
    await localRunnerJson("/api/v1/cancel", {
      method: "POST",
      body: { database: activeTpchDatabase() },
    });
  } catch (_error) {
    // Best-effort backend cancellation.
  }
  stopExecutionRunningIndicator();
  setExecutionValidationBusy(false);
  showExecutionToast({
    success: false,
    title: `${queryDisplayLabel(selectedQuery)} 执行已取消`,
    detail: "已终止本地查询并解除数据库操作锁定。",
    showJump: false,
  });
  setLog(`已取消 ${queryDisplayLabel(selectedQuery)} 的本地执行。`);
}

function resetCanonicalSql() {
  const canonical = canonicalSqlForQuery(selectedQuery);
  setQuerySql(canonical);
  delete stagedRewrites[selectedQuery];
  persistStagedRewrites();
  updateSubmitSummaryCards();
  renderTuningFeedback(
    "已重置为原题 SQL",
    `<p>${escapeHtml(queryDisplayLabel(selectedQuery))} 已恢复为课程原始查询，浏览器暂存改写已清除。</p>`,
  );
  setLog(`${queryDisplayLabel(selectedQuery)} 已恢复原题 SQL。`);
}

function updateSubmitSummaryCards() {
  const rewriteEl = document.querySelector("#submit-summary-rewrite");
  if (!rewriteEl) return;
  const rewriteDetailEl = document.querySelector("#submit-summary-rewrite-detail");
  const idxEl = document.querySelector("#submit-summary-indexes");
  const idxDetailEl = document.querySelector("#submit-summary-indexes-detail");
  const cfgEl = document.querySelector("#submit-summary-config");
  const cfgDetailEl = document.querySelector("#submit-summary-config-detail");
  const statEl = document.querySelector("#submit-summary-stats");
  const statDetailEl = document.querySelector("#submit-summary-stats-detail");

  const text = String(manifestText?.value || "");
  const indexNames = [...text.matchAll(/^\s*-\s*name:\s*([A-Za-z0-9_]+)/gm)].map((m) => m[1]);
  const statNames = [...text.matchAll(/CREATE\s+STATISTICS\s+([A-Za-z0-9_]+)/gi)].map((m) => m[1]);
  const configMatch = text.match(/^config:\s*\|\s*\n((?:[ \t]+.*\n?)*)/m);
  const configLines = configMatch
    ? configMatch[1].split(/\r?\n/).map((line) => line.trim()).filter((line) => line && !line.startsWith("#"))
    : [];
  const hasRewriteInManifest = new RegExp(`query_id:\\s*${selectedQuery}\\b`, "i").test(text);
  const hasStaged = Boolean(stagedRewrites[selectedQuery] && stagedRewrites[selectedQuery].trim() !== canonicalSqlForQuery(selectedQuery).trim());

  rewriteEl.textContent = hasRewriteInManifest ? "包含 SQL 改写" : hasStaged ? "本地已暂存（待同步）" : "原题 SQL";
  if (rewriteDetailEl) {
    rewriteDetailEl.textContent = hasRewriteInManifest
      ? `清单已记录 ${queryDisplayLabel(selectedQuery)} 改写`
      : hasStaged
        ? "请点击「同步本地状态到提交草稿」写入清单"
        : "未修改原题 SQL";
  }
  if (idxEl) idxEl.textContent = `${indexNames.length} 个`;
  if (idxDetailEl) idxDetailEl.textContent = indexNames.length ? indexNames.slice(0, 3).join("、") + (indexNames.length > 3 ? "…" : "") : "无学生自定义索引";
  if (cfgEl) cfgEl.textContent = configLines.length ? `${configLines.length} 项参数` : "默认配置";
  if (cfgDetailEl) cfgDetailEl.textContent = configLines.length ? configLines.slice(0, 2).join("；") + (configLines.length > 2 ? "…" : "") : "使用 2C/4GiB 课程默认参数";
  if (statEl) statEl.textContent = `${statNames.length} 个`;
  if (statDetailEl) statDetailEl.textContent = statNames.length ? statNames.slice(0, 3).join("、") + (statNames.length > 3 ? "…" : "") : "无多列扩展统计";
}

document.querySelectorAll("[data-workspace-tab]").forEach((button) => {
  button.addEventListener("click", () => {
    switchWorkspaceTab(button.dataset.workspaceTab || "diagnostics");
  });
});

document.querySelectorAll("[data-leaderboard-tabs-root]").forEach((root) => {
  const buttons = root.querySelectorAll("[data-leaderboard-tab]");
  const panels = root.querySelectorAll("[data-leaderboard-panel]");
  const csvLink = root.querySelector("[data-leaderboard-csv-link]");
  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const target = button.dataset.leaderboardTab || "classroom";
      buttons.forEach((item) => {
        const active = item.dataset.leaderboardTab === target;
        item.classList.toggle("is-active", active);
        item.setAttribute("aria-selected", active ? "true" : "false");
      });
      panels.forEach((panel) => {
        panel.hidden = panel.dataset.leaderboardPanel !== target;
      });
      if (csvLink) {
        csvLink.setAttribute("href", `/api/teacher/leaderboard.csv?scope=${encodeURIComponent(target)}`);
      }
    });
  });
});

manifestText?.addEventListener("input", () => updateSubmitSummaryCards());

document.querySelectorAll(".query-tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    selectedQuery = tab.dataset.query;
    document.querySelectorAll(".query-tab").forEach((item) => item.classList.remove("selected"));
    tab.classList.add("selected");
    document.querySelectorAll("[data-query-row]").forEach((row) => row.classList.toggle("selected-row", row.dataset.queryRow === selectedQuery));
    const data = queries[selectedQuery] || queries.tpch_q5;
    setQuerySql(querySqlFor(selectedQuery));
    if (queryFile) queryFile.textContent = data.file;
    if (manifestQueryLabel) manifestQueryLabel.textContent = queryDisplayLabel(selectedQuery);
    const diagQ = document.querySelector("#diag-query-id");
    if (diagQ) diagQ.textContent = queryDisplayLabel(selectedQuery);
    if (tuningActionResult) tuningActionResult.hidden = true;
    loadManifestDraft(selectedQuery);
    loadJudgeTask(selectedQuery);
    updateIndexNameForQuery();
    updateSubmitSummaryCards();
    setLog(data.log);
    if (workspaceExecutionAvailable) {
      loadTuningStatus();
      loadTuningTask();
    }
  });
});

document.querySelectorAll("[data-action]").forEach((button) => {
  button.addEventListener("click", async () => {
    const action = button.dataset.action;
    if (action === "explain") {
      await runExplain(button);
    } else if (action === "benchmark") {
      await runBenchmark(button);
    } else if (action === "cancel-execution") {
      await cancelLocalExecution();
    } else if (action === "toggle-container-drawer") {
      setContainerDrawerOpen(Boolean(containerDrawer?.hidden), true);
    } else if (action === "toggle-pev2-fullscreen") {
      togglePev2Fullscreen();
    } else if (action === "copy-active-plan") {
      if (activeExecutionPlan?.data) {
        const ok = await copyTextSilently(displayPlanText(activeExecutionPlan.data));
        if (ok) {
          const orig = button.textContent;
          button.textContent = "已复制 ✓";
          window.setTimeout(() => { button.textContent = orig; }, 1400);
          setLog("已复制当前 PostgreSQL 文本执行计划，可直接粘贴到「可视化执行计划」。");
        }
      }
    } else if (action === "copy-active-plan-json") {
      if (activeExecutionPlan?.data) {
        const ok = await copyTextSilently(JSON.stringify(activeExecutionPlan.data.plan_json || {}, null, 2));
        if (ok) {
          const orig = button.textContent;
          button.textContent = "已复制 ✓";
          window.setTimeout(() => { button.textContent = orig; }, 1400);
          setLog("已复制当前 PostgreSQL JSON 执行计划。");
        }
      }
    } else if (action === "send-active-plan-to-visualizer") {
      if (activeExecutionPlan?.data) {
        const d = activeExecutionPlan.data;
        sendPlanToVisualizer({
          plan: displayPlanText(d),
          query: String(d.sql || ""),
          label: `${queryDisplayLabel(d.query_id || selectedQuery)}（${activeExecutionPlan.kind === "analyze" ? "实际执行" : "预估计划"}）`,
        });
      }
    } else if (action === "clear-plan-history") {
      savePlanHistoryList([]);
      renderPlanHistoryBar();
      setLog("已清空本机浏览器的执行计划历史记录。");
    } else if (action === "apply-parameter-table") {
      await applyParameterTableEdits(button);
    } else if (action === "reset-parameter-table") {
      resetParameterTableEdits();
    } else if (action === "jump-to-diagnostics") {
      switchWorkspaceTab("diagnostics");
      dismissExecutionToast();
    } else if (action === "dismiss-execution-toast") {
      dismissExecutionToast();
    } else if (action === "reset-canonical-sql") {
      resetCanonicalSql();
    } else if (action === "update-manifest-draft") {
      await refreshManifestDraftFromLocal(button);
    } else if (action === "apply-rewrite") {
      await applyRewrite(button);
    } else if (action === "apply-index") {
      await applyIndex(button);
    } else if (action === "analyze-table") {
      await analyzeTable(button);
    } else if (action === "create-statistics") {
      await createStatistics(button);
    } else if (action === "apply-postgres-config") {
      await applyPostgresConfig(button);
    } else if (action === "reset-indexes") {
      await resetIndexes(button);
    } else if (action === "refresh-tuning-status") {
      await loadTuningStatus(true);
    } else if (action === "refresh-index-catalog") {
      await refreshIndexCatalog(button);
    } else if (action === "inspect-column-statistics") {
      await loadStatisticsCatalog(false, true);
    } else if (action === "launch-local-connector") {
      await launchLocalConnector(button);
    } else if (action === "connect-local-runner") {
      await connectLocalRunner(button);
    } else if (action === "refresh-local-runner") {
      await refreshLocalRunnerStatus(button);
    } else if (action === "save-local-runner-address") {
      await saveLocalRunnerAddress(button);
    } else if (action === "toggle-local-manual") {
      toggleLocalManualOperations(button);
    } else if (action === "create-workspace") {
      await changeWorkspaceState(button, "create");
    } else if (action === "start-workspace") {
      await changeWorkspaceState(button, "start");
    } else if (action === "stop-workspace") {
      await changeWorkspaceState(button, "stop");
    } else if (action === "delete-workspace") {
      await changeWorkspaceState(button, "delete");
    } else if (action === "retry-workspace") {
      await changeWorkspaceState(button, "retry");
    } else if (action === "retry-operation-task") {
      await retryOperationTask(button);
    } else if (action === "close-operation-progress") {
      operationProgressDialog?.close();
      activeOperationTask = null;
    } else if (action === "close-execution-progress") {
      if (!executionValidationBusy) executionProgressDialog?.close();
    } else if (action === "start-runner-session") {
      await startLocalRunnerSession(button);
    } else if (action === "stop-runner-session") {
      await stopLocalRunnerSession(button);
    } else if (action === "sync-runner-now") {
      await syncRunnerNow(button);
    } else if (action === "submit-current-query") {
      await submitCurrentQuery(button);
    } else if (action === "agent") {
      await askAgent(button);
    } else if (action === "new-agent-conversation") {
      await createAgentConversation(button);
    } else if (action === "validate") {
      await validateManifest(false);
    } else if (action === "submit") {
      await validateManifest(true);
    } else if (action === "submit-query") {
      await validateManifest("query");
    } else if (action === "close-submission-dialog") {
      submissionDialog?.close();
    }
  });
});

document.querySelector("#catalog-database")?.addEventListener("change", () => loadCatalog(true));
document.querySelector("#statistics-inspect-database")?.addEventListener("change", () => loadStatisticsCatalog(true));
document.querySelector("#statistics-inspect-table")?.addEventListener("change", () => {
  const columns = document.querySelector("#statistics-inspect-column");
  if (columns) columns.value = "";
  loadStatisticsCatalog(false);
});
document.querySelector("#statistics-database")?.addEventListener("change", () => loadStatisticsWriteTables(true));
document.querySelector("#postgres-config-file")?.addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  const textArea = document.querySelector("#postgres-config-text");
  if (!file || !textArea) return;
  if (!/\.conf$/i.test(file.name)) {
    event.target.value = "";
    setLog("只接受 .conf PostgreSQL 配置片段。");
    return;
  }
  if (file.size > 16 * 1024) {
    event.target.value = "";
    setLog("配置片段超过 16 KiB，未载入预览。");
    return;
  }
  try {
    textArea.value = await file.text();
    setLog(`已载入 ${file.name}，请检查文本预览后再验证并应用。`);
  } catch (error) {
    setLog(`无法读取配置文件：${error.message || error}`);
  }
});

document.querySelectorAll(".teacher-form").forEach((form) => {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitTeacherForm(form);
  });
});

async function submitTeacherForm(form) {
  const button = form.querySelector("button[type='submit']");
  const original = button ? button.textContent : "";
  const status = teacherFormStatus(form);
  if (button) {
    button.disabled = true;
    button.textContent = "处理中...";
  }
  status.textContent = "正在提交...";
  status.classList.remove("invalid", "valid");
  try {
    const formData = new FormData(form);
    const rosterInput = form.querySelector("input[data-roster-import-file], input[data-csv-import-file]");
    if (rosterInput) {
      const file = rosterInput.files?.[0];
      if (!file) throw new Error("请选择 CSV 或 Excel 文件");
      const isXlsx = /\.xlsx$/i.test(file.name);
      const limit = isXlsx ? 2 * 1024 * 1024 : 512 * 1024;
      if (file.size > limit) throw new Error(`${isXlsx ? "Excel" : "CSV"} 文件不能超过 ${isXlsx ? "2 MiB" : "512 KiB"}`);
      formData.delete(rosterInput.name);
      if (isXlsx) {
        const bytes = new Uint8Array(await file.arrayBuffer());
        let binary = "";
        const chunkSize = 0x8000;
        for (let offset = 0; offset < bytes.length; offset += chunkSize) {
          binary += String.fromCharCode(...bytes.subarray(offset, offset + chunkSize));
        }
        formData.set("roster_xlsx_base64", btoa(binary));
      } else {
        formData.set("csv_text", await file.text());
      }
    }
    const response = await fetch(form.action, { method: form.method || "POST", body: formData });
    const data = await response.json();
    if (!response.ok || data.ok === false) {
      throw new Error(data.error || data.detail || `HTTP ${response.status}`);
    }
    if (form.hasAttribute("data-judge-register-form") && data.token && data.node) {
      const banner = document.querySelector("#judge-token-banner");
      const tokenEl = document.querySelector("#judge-issued-token");
      const cmdEl = document.querySelector("#judge-install-cmd");
      const origin = window.location.origin;
      const installCmd = `sudo bash scripts/setup_judge_node.sh \\\n  --platform-url "${origin}" \\\n  --node-id "${data.node.node_id}" \\\n  --token "${data.token}" \\\n  --slots ${data.node.slots_total || 2} \\\n  --slot-dirs "/mnt/slot0,/mnt/slot1"`;
      if (tokenEl) tokenEl.textContent = data.token;
      if (cmdEl) cmdEl.textContent = installCmd;
      if (banner) {
        banner.hidden = false;
        banner.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
      status.textContent = data.message || "Token 已签发，请复制保存。";
      status.classList.add("valid");
      return;
    }
    const failures = Array.isArray(data.failures) && data.failures.length ? ` 失败明细：${data.failures.join("；")}` : "";
    status.textContent = `${data.message || "操作成功"}${failures} 正在刷新页面...`;
    status.classList.add("valid");
    window.setTimeout(() => window.location.reload(), failures ? 2600 : 650);
  } catch (error) {
    status.textContent = `操作失败：${error.message || error}`;
    status.classList.add("invalid");
  } finally {
    if (button) {
      button.disabled = false;
      button.textContent = original;
    }
  }
}

function teacherFormStatus(form) {
  let status = form.querySelector(".form-status");
  if (!status) {
    status = document.createElement("output");
    status.className = "form-status";
    status.setAttribute("role", "status");
    form.appendChild(status);
  }
  return status;
}

(function bindAdminJudgeClusterControls() {
  const copyBtn = document.querySelector("#judge-copy-cmd");
  const doneBtn = document.querySelector("#judge-token-done");
  const cmdEl = document.querySelector("#judge-install-cmd");
  if (copyBtn && cmdEl) {
    copyBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(cmdEl.textContent || "");
        copyBtn.textContent = "已复制命令 ✓";
        window.setTimeout(() => { copyBtn.textContent = "复制部署命令"; }, 2000);
      } catch (_err) {
        copyBtn.textContent = "请手动选中复制";
      }
    });
  }
  if (doneBtn) {
    doneBtn.addEventListener("click", () => window.location.reload());
  }
  document.querySelectorAll("[data-judge-delete-node]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const nodeId = btn.getAttribute("data-judge-delete-node") || "";
      if (!nodeId || !window.confirm(`确定移除评测机节点 ${nodeId} 吗？绑定到该节点的课堂需重新分配路由。`)) return;
      btn.disabled = true;
      try {
        const resp = await fetch(`/api/admin/judge-nodes/${encodeURIComponent(nodeId)}`, { method: "DELETE" });
        const data = await resp.json();
        if (!resp.ok || data.ok === false) throw new Error(data.error || data.detail || `HTTP ${resp.status}`);
        window.location.reload();
      } catch (err) {
        window.alert(`移除失败：${err.message || err}`);
        btn.disabled = false;
      }
    });
  });
  document.querySelectorAll(".inline-route-form").forEach((form) => {
    const modeSelect = form.querySelector('select[name="routing_mode"]');
    const targetSelect = form.querySelector('select[name="target_node_id"]');
    if (!modeSelect || !targetSelect) return;
    const syncMode = () => {
      const isPool = modeSelect.value === "pool";
      targetSelect.disabled = isPool;
      targetSelect.style.opacity = isPool ? "0.55" : "1";
    };
    modeSelect.addEventListener("change", syncMode);
    syncMode();
  });
})();

async function runExplain(button) {
  if (executionValidationBusy) return;
  const original = button.innerHTML;
  const runningQuery = selectedQuery;
  activeExecutionAbortController = new AbortController();
  setExecutionValidationBusy(true);
  startExecutionRunningIndicator(`正在预估 ${queryDisplayLabel(runningQuery)}…`);
  button.disabled = true;
  button.textContent = "预估中...";
  try {
    const data = await localRunnerJson("/api/v1/explain", {
      method: "POST",
      body: { query_id: runningQuery, sql: localSqlForExecution() },
      signal: activeExecutionAbortController.signal,
    });
    const row = data.plan_summary || {};
    const keyInfo = row.index ? `，index=${row.index}` : "";
    renderExplainResult(data);
    saveExecutionPlan("explain", data);
    const synced = await syncLocalExecutionEvidence("explain", data);
    setLog(`EXPLAIN ${queryDisplayLabel(runningQuery)}（${sourceLabel(data.source)}${workspaceLabel(data)}）：${row.relation || "工作负载"} 使用 ${row.node_type || "物理计划"}，估计 rows=${row.plan_rows || "n/a"}${keyInfo}。`);
    showExecutionToast({
      success: true,
      title: `${queryDisplayLabel(runningQuery)} 预估计划完成（根节点 ${row.node_type || "Plan"}，预估 ${row.plan_rows ?? "n/a"} 行）`,
      detail: synced?.message || "已在「① 执行诊断与可视化」更新 PEV2 执行计划，未打断当前操作。",
      showJump: activeWorkspaceTab !== "diagnostics",
    });
  } catch (error) {
    if (error?.name === "AbortError") return;
    renderExecutionError(`EXPLAIN ${queryDisplayLabel(runningQuery)} 失败`, error);
    setLog(`EXPLAIN ${queryDisplayLabel(runningQuery)} 失败：${error.message || error}`);
    showExecutionToast({
      success: false,
      title: `${queryDisplayLabel(runningQuery)} 预估计划失败`,
      detail: error.message || String(error),
      showJump: activeWorkspaceTab !== "diagnostics",
    });
  } finally {
    activeExecutionAbortController = null;
    stopExecutionRunningIndicator();
    setExecutionValidationBusy(false);
    button.innerHTML = original;
    setDatabaseActionsEnabled(workspaceExecutionAvailable, workspaceExecutionAvailable ? "" : "数据库操作尚不可用。");
  }
}

async function runBenchmark(button) {
  if (executionValidationBusy) return;
  const original = button.innerHTML;
  const runningQuery = selectedQuery;
  activeExecutionAbortController = new AbortController();
  setExecutionValidationBusy(true);
  startExecutionRunningIndicator(`正在实际执行 ${queryDisplayLabel(runningQuery)}…`);
  button.disabled = true;
  button.textContent = "执行中...";
  try {
    const data = await localRunnerJson("/api/v1/analyze", {
      method: "POST",
      body: { query_id: runningQuery, sql: localSqlForExecution() },
      signal: activeExecutionAbortController.signal,
    });
    const timing = data.timing || {};
    const execMs = data.execution_time_ms ?? timing.execution_time_ms;
    const deltaInfo = computeAndRecordTimingDelta(runningQuery, execMs);
    const speedup = timing.speedup ? `，参考加速比 ${timing.speedup}x` : "";
    renderBenchmarkResult(data, deltaInfo);
    saveExecutionPlan("analyze", data);
    const synced = await syncLocalExecutionEvidence("analyze", data);
    setLog(`EXPLAIN ANALYZE ${queryDisplayLabel(runningQuery)}（${sourceLabel(data.source)}${workspaceLabel(data)}）：Execution Time ${execMs ?? "n/a"} ms${speedup}。`);
    showExecutionToast({
      success: true,
      title: `${queryDisplayLabel(runningQuery)} 实际执行完成：${deltaInfo.shortBanner || (execMs != null ? formatMsDisplay(execMs) : "已完成")}`,
      detail: synced?.message || "新的物理计划与 BUFFERS 已更新至「① 执行诊断与可视化」，可随时点击查看。",
      showJump: activeWorkspaceTab !== "diagnostics",
    });
  } catch (error) {
    if (error?.name === "AbortError") return;
    renderExecutionError(`EXPLAIN ANALYZE ${queryDisplayLabel(runningQuery)} 失败`, error);
    setLog(`实际执行 ${queryDisplayLabel(runningQuery)} 失败：${error.message || error}`);
    showExecutionToast({
      success: false,
      title: `${queryDisplayLabel(runningQuery)} 实际执行失败`,
      detail: error.message || String(error),
      showJump: activeWorkspaceTab !== "diagnostics",
    });
  } finally {
    activeExecutionAbortController = null;
    stopExecutionRunningIndicator();
    setExecutionValidationBusy(false);
    button.innerHTML = original;
    setDatabaseActionsEnabled(workspaceExecutionAvailable, workspaceExecutionAvailable ? "" : "数据库操作尚不可用。");
  }
}

function updateIndexNameForQuery() {
  const input = document.querySelector("#index-name");
  if (!input) return;
  input.value = input.value.replace(/_(?:tpch_q\d+|q\d+)_/, `_${selectedQuery}_`);
}

async function applyRewrite(button) {
  const sql = getQuerySql().trim();
  if (!sql) {
    setLog("SQL 改写不能为空。");
    return;
  }
  const canonical = canonicalSqlForQuery(selectedQuery).trim();
  const original = button?.innerHTML || "";
  if (button) {
    button.disabled = true;
    button.textContent = "暂存中...";
  }
  try {
    if (sql === canonical) {
      delete stagedRewrites[selectedQuery];
      persistStagedRewrites();
      updateSubmitSummaryCards();
      renderTuningFeedback(
        "已恢复课程原始 SQL",
        `<p>${escapeHtml(queryDisplayLabel(selectedQuery))} 的浏览器暂存改写已清除。不会访问或修改本地 PostgreSQL 容器。</p>`,
      );
      setLog(`${queryDisplayLabel(selectedQuery)} 已恢复课程原始 SQL。`);
      return;
    }
    stagedRewrites[selectedQuery] = sql;
    persistStagedRewrites();
    updateSubmitSummaryCards();
    renderTuningFeedback(
      "SQL 改写已暂存到当前浏览器",
      `<p>该改写只保存在当前登录会话的浏览器中，不会访问或修改 local-runner、本地容器或服务器。运行「预估计划」或「实际执行」时，才会把这段完整 SQL 发给 local-runner 执行与策略校验。</p><pre class="result-sql"><code>${escapeHtml(sql)}</code></pre>`,
    );
    setLog(`${queryDisplayLabel(selectedQuery)} 改写已暂存到当前浏览器；尚未执行数据库操作。`);
  } finally {
    if (button) {
      button.disabled = false;
      button.innerHTML = original;
    }
  }
}

async function applyIndex(button) {
  const name = document.querySelector("#index-name")?.value.trim();
  const table = document.querySelector("#index-table")?.value.trim();
  const columns = document.querySelector("#index-columns")?.value.trim();
  const includeColumns = document.querySelector("#index-include-columns")?.value.trim();
  const predicate = document.querySelector("#index-predicate")?.value.trim();
  if (!name || !table || !columns) {
    setLog("索引名、表名和列名都不能为空。");
    return;
  }
  let sql = `CREATE INDEX ${name} ON ${table}(${columns})`;
  if (includeColumns) sql += ` INCLUDE (${includeColumns})`;
  if (predicate) sql += ` WHERE ${predicate}`;
  await applyTuningAction(button, "index", sql, "索引调优", targetQueryForDatabase(databaseForTuning()));
}

async function analyzeTable(button) {
  const table = document.querySelector("#analyze-table")?.value.trim();
  if (!table) {
    setLog("请选择要分析的表。");
    return;
  }
  const allTables = table === "__all__";
  await applyTuningAction(
    button,
    "analyze",
    allTables ? "ANALYZE" : `ANALYZE ${table}`,
    allTables ? "全部表统计信息" : "统计信息",
    targetQueryForDatabase(databaseForStatistics()),
  );
}

async function createStatistics(button) {
  const name = document.querySelector("#statistics-name")?.value.trim();
  const columns = document.querySelector("#statistics-columns")?.value.trim();
  const table = document.querySelector("#analyze-table")?.value.trim();
  const kinds = [...document.querySelectorAll('input[name="statistics-kind"]:checked')].map((item) => item.value);
  if (!name || !columns || !table || table === "__all__" || !kinds.length) {
    setLog("创建扩展统计信息时请选择一张具体表，并填写名称、至少两列和统计种类。");
    return;
  }
  const sql = `CREATE STATISTICS ${name} (${kinds.join(", ")}) ON ${columns} FROM ${table}`;
  await applyTuningAction(button, "statistics", sql, "扩展统计信息", targetQueryForDatabase(databaseForStatistics()));
}

async function applyPostgresConfig(button) {
  try {
    button.disabled = true;
    let data = await localRunnerJson("/api/v1/config", {
      method: "POST",
      body: { config_text: document.querySelector("#postgres-config-text")?.value || "" },
    });
    setLog(data.message || "本机 PostgreSQL 配置片段已保存。");
    if (data.queued) data = await waitForLocalTask(data.task, "应用 PostgreSQL 配置") || data;
    const restartRequired = data.config?.restart_required || [];
    await loadTuningStatus();
    renderTuningFeedback(
      "PostgreSQL 配置已应用",
      `<p>${escapeHtml(data.message || "已验证配置片段并在线重载 PostgreSQL；容器、缓存、数据、索引和统计信息均未重启或删除。")}</p>${restartRequired.length ? `<p>以下参数已保存、需重启本地容器后生效：${escapeHtml(restartRequired.join(", "))}。</p>` : ""}`,
    );
  } catch (error) {
    setLog(`PostgreSQL 配置被拒绝：${error.message || error}`);
    renderTuningFeedback("PostgreSQL 配置失败", `<p>${escapeHtml(error.message || error)}</p>`, true);
  } finally { button.disabled = false; }
}

async function resetIndexes(button) {
  const original = button ? button.innerHTML : "";
  let queued = false;
  if (button) {
    button.disabled = true;
    button.textContent = "重置中...";
  }
  try {
    const data = await localRunnerJson("/api/v1/reset-indexes", {
      method: "POST",
      body: { query_id: targetQueryForDatabase(databaseForTuning()) },
    });
    if (data.queued) {
      queued = true;
      renderTuningTask(data.task || null);
      setLog(data.message || "索引重置已排队。");
      return;
    }
    const rows = data.dropped_indexes || [];
    renderTuningFeedback(
      "重置索引结果",
      `<p>${escapeHtml(data.message || "已重置索引。")}</p><p>删除 ${escapeHtml(data.dropped_count || 0)} 个当前学生命名前缀索引。</p>${renderRowsTable(rows)}`,
    );
    setLog(`已重置 ${selectedQuery.toUpperCase()} 的索引对比起点：删除 ${data.dropped_count || 0} 个非 PRIMARY 索引。`);
    await loadTuningStatus();
    await loadCatalog(true);
    showOperationOutcome(true, "索引已重置", data.message || "当前索引状态已刷新。 ");
  } catch (error) {
    renderTuningFeedback("重置索引失败", `<p>${escapeHtml(error.message || error)}</p>`, true);
    showOperationOutcome(false, "重置索引失败", error.message || String(error));
    setLog(`重置索引失败：${error.message || error}`);
  } finally {
    if (button) {
      button.disabled = queued || tuningOperationBusy;
      button.innerHTML = original;
    }
  }
}

async function applyTuningAction(button, action, sql, title, queryId = selectedQuery) {
  const original = button ? button.innerHTML : "";
  let queued = false;
  if (button) {
    button.disabled = true;
    button.textContent = "执行中...";
  }
  try {
    showOperationProgress("notice", {
      task_id: `local-${action}-${Date.now()}`,
      action,
      status: "running",
      progress_percent: 18,
      phase: "正在提交",
      notes: `正在向本机 PostgreSQL 提交${title}操作。`,
      events: [{ phase: "正在提交", message: "浏览器正在等待 local-runner 返回执行结果。" }],
    });
    // Let the browser paint the progress dialog before a fast local request
    // completes; otherwise it appears to pop up only after the action ended.
    await new Promise((resolve) => window.requestAnimationFrame(resolve));
    const data = await localRunnerJson("/api/v1/tuning", {
      method: "POST",
      body: { query_id: queryId, action, sql },
    });
    if (data.queued) {
      queued = true;
      renderTuningTask(data.task || null);
      setLog(data.message || `${title}已排队。`);
      return;
    }
    renderTuningFeedback(
      `${title}执行结果`,
      `<p>${escapeHtml(data.message || "调优动作已执行。")}</p>${renderRowsTable(data.rows || [])}<pre class="result-sql"><code>${escapeHtml(data.sql || sql)}</code></pre>`,
    );
    setLog(`${title}已应用到 ${selectedQuery.toUpperCase()}：${data.sql || sql}`);
    await loadTuningStatus();
    if (action === "index") await loadCatalog(true);
    if (action === "statistics" || action === "analyze") await Promise.all([loadStatisticsCatalog(false), loadStatisticsWriteTables(false)]);
    showOperationOutcome(true, `${title}已应用`, data.message || "当前有效参数和索引状态已刷新。 ");
  } catch (error) {
    renderTuningFeedback(`${title}失败`, `<p>${escapeHtml(error.message || error)}</p>`, true);
    showOperationOutcome(false, `${title}失败`, error.message || String(error));
    setLog(`${title}失败：${error.message || error}`);
  } finally {
    if (button) {
      button.disabled = queued || tuningOperationBusy;
      button.innerHTML = original;
    }
  }
}

function workspaceStatusLabel(status) {
  return {
    not_created: "未创建",
    provisioning: "处理中",
    running: "运行中",
    stopped: "已停止",
    failed: "操作失败",
  }[status] || status || "未知";
}

function setDatabaseActionsEnabled(enabled, message = "") {
  const actions = [
    "explain", "benchmark", "apply-index",
    "analyze-table", "create-statistics", "apply-postgres-config", "reset-indexes",
    "refresh-tuning-status", "refresh-index-catalog", "inspect-column-statistics",
    "update-manifest-draft",
  ];
  const nodes = new Set();
  actions.forEach((action) => {
    document.querySelectorAll(`[data-action="${action}"]`).forEach((btn) => nodes.add(btn));
  });
  document.querySelectorAll("[data-db-lock]").forEach((btn) => nodes.add(btn));
  nodes.forEach((button) => {
    button.disabled = !enabled || tuningOperationBusy || executionValidationBusy;
    button.title = !enabled
      ? message
      : tuningOperationBusy
        ? "当前调优操作尚未完成。"
        : executionValidationBusy
          ? "本地查询执行中，已锁定数据库变更与执行操作；您仍可自由切换标签页浏览。"
          : "";
  });
  if (!enabled && executionResultEmpty) {
    executionResultEmpty.textContent = message || "请先连接本地 PostgreSQL 容器，再运行预估计划或实际执行。";
  }
  if (typeof updateParameterTableDirtyUI === "function") updateParameterTableDirtyUI();
}

function setExecutionValidationBusy(busy) {
  executionValidationBusy = Boolean(busy);
  setDatabaseActionsEnabled(workspaceExecutionAvailable, workspaceExecutionAvailable ? "" : "数据库操作尚不可用。");
  // Keep horizontal workspace tabs, SQL editor, tables, and sidebar navigation
  // completely interactive during execution; only lock query switching & DB mutations.
  document.querySelectorAll(".query-tab").forEach((tab) => {
    tab.disabled = executionValidationBusy;
  });
  document.querySelectorAll(".workspace-action-buttons [data-action]").forEach((button) => {
    if (executionValidationBusy) {
      button.dataset.executionValidationDisabled = button.disabled ? "1" : "0";
      button.disabled = true;
      button.title = "执行验证进行中，请等待或取消当前执行。";
    } else if (button.dataset.executionValidationDisabled !== undefined) {
      button.disabled = button.dataset.executionValidationDisabled === "1";
      delete button.dataset.executionValidationDisabled;
      button.title = button.disabled ? button.title : "";
    }
  });
}

function showExecutionValidationProgress(title, detail) {
  if (!executionProgressDialog) return;
  executionProgressDialog.classList.remove("completed", "failed");
  executionProgressDialog.classList.add("busy");
  if (executionProgressTitle) executionProgressTitle.textContent = title;
  if (executionProgressDetail) executionProgressDetail.textContent = detail;
  if (executionProgressTrack) {
    executionProgressTrack.classList.add("indeterminate");
    executionProgressTrack.setAttribute("aria-valuetext", "正在执行");
  }
  if (executionProgressValue) executionProgressValue.style.width = "0%";
  if (executionProgressEvents) executionProgressEvents.innerHTML = "<li><strong>执行验证进行中</strong> · 已锁定工作台操作，正在等待服务器返回。</li>";
  if (executionProgressError) {
    executionProgressError.hidden = true;
    executionProgressError.textContent = "";
  }
  if (executionProgressClose) executionProgressClose.hidden = true;
  if (typeof executionProgressDialog.showModal === "function" && !executionProgressDialog.open) executionProgressDialog.showModal();
  else if (!executionProgressDialog.open) executionProgressDialog.setAttribute("open", "");
}

function showExecutionValidationOutcome(success, title, detail) {
  if (!executionProgressDialog) return;
  executionProgressDialog.classList.remove("busy");
  executionProgressDialog.classList.toggle("completed", Boolean(success));
  executionProgressDialog.classList.toggle("failed", !success);
  if (executionProgressTitle) executionProgressTitle.textContent = title;
  if (executionProgressDetail) executionProgressDetail.textContent = detail;
  if (executionProgressTrack) {
    executionProgressTrack.classList.remove("indeterminate");
    executionProgressTrack.setAttribute("aria-valuetext", success ? "执行完成" : "执行失败");
  }
  if (executionProgressValue) executionProgressValue.style.width = success ? "100%" : "0%";
  if (executionProgressEvents) executionProgressEvents.innerHTML = `<li><strong>${success ? "执行完成" : "执行失败"}</strong> · ${escapeHtml(detail)}</li>`;
  if (executionProgressError) {
    executionProgressError.hidden = success;
    executionProgressError.textContent = success ? "" : detail;
  }
  if (executionProgressClose) executionProgressClose.hidden = false;
}

executionProgressDialog?.addEventListener("cancel", (event) => {
  if (executionValidationBusy) event.preventDefault();
});

function operationActionLabel(action) {
  return {
    connect: "连接本地容器",
    create: "创建专属容器",
    start: "启动专属容器",
    stop: "停止专属容器",
    delete: "删除专属容器",
    index: "创建索引",
    analyze: "ANALYZE",
    statistics: "创建扩展统计信息",
    rewrite: "暂存 SQL 改写",
    config: "应用 PostgreSQL 配置",
    reset_indexes: "重置索引",
    refresh_tuning_status: "刷新当前配置",
  }[action] || "本机操作";
}

function showOperationProgress(kind, task, workspace = {}) {
  if (!operationProgressDialog || !task) return;
  const status = task.status || "queued";
  const failed = status === "failed";
  const busy = status === "queued" || status === "running";
  const progress = Math.max(0, Math.min(100, Number(task.progress_percent || 0)));
  activeOperationTask = { kind, taskId: task.task_id, action: task.action };
  operationProgressDialog.classList.toggle("failed", failed);
  operationProgressDialog.classList.toggle("busy", busy);
  operationProgressDialog.classList.toggle("completed", status === "succeeded");
  if (operationProgressTitle) operationProgressTitle.textContent = `${operationActionLabel(task.action)}${failed ? "失败" : busy ? "中" : "完成"}`;
  if (operationProgressDetail) operationProgressDetail.textContent = task.notes || task.phase || "任务已排队。";
  if (operationProgressTrack) {
    operationProgressTrack.setAttribute("aria-valuenow", String(progress));
    operationProgressTrack.classList.toggle("indeterminate", kind === "tuning" && busy && task.phase === "正在执行");
  }
  if (operationProgressValue) operationProgressValue.style.width = `${progress}%`;
  if (operationProgressPercent) operationProgressPercent.textContent = kind === "tuning" && busy && task.phase === "正在执行" ? "执行中" : `${progress}%`;
  if (operationProgressEvents) {
    const events = task.events || [];
    operationProgressEvents.innerHTML = events.length
      ? events.map((event) => `<li><strong>${escapeHtml(event.phase || "处理中")}</strong> · ${escapeHtml(event.message || "")}</li>`).join("")
      : "<li>等待服务器返回进度…</li>";
  }
  const rawError = task.error || (kind === "workspace" ? workspace.last_error : "");
  const error = enhanceLocalConnectError(rawError);
  if (operationProgressError) {
    operationProgressError.hidden = !error;
    operationProgressError.textContent = error || "";
  }
  if (operationProgressClose) operationProgressClose.hidden = busy;
  if (operationProgressRetry) operationProgressRetry.hidden = !(failed && kind === "tuning");
  if (typeof operationProgressDialog.showModal === "function" && !operationProgressDialog.open) operationProgressDialog.showModal();
  else if (!operationProgressDialog.open) operationProgressDialog.setAttribute("open", "");
  if (kind === "workspace" && !busy && !failed) {
    window.setTimeout(() => {
      if (operationProgressDialog.open && activeOperationTask?.kind === "workspace" && activeOperationTask.taskId === task.task_id) {
        operationProgressDialog.close();
        activeOperationTask = null;
      }
    }, 1300);
  }
}

function showOperationOutcome(success, title, detail) {
  showOperationProgress("notice", {
    task_id: "notice",
    action: "",
    status: success ? "succeeded" : "failed",
    progress_percent: success ? 100 : 0,
    phase: success ? "已完成" : "失败",
    notes: detail,
    error: success ? "" : detail,
    events: [{ phase: success ? "已完成" : "失败", message: detail }],
  });
  if (operationProgressTitle) operationProgressTitle.textContent = title;
}

function localConnectorFeedback(message, { isError = false, hide = false } = {}) {
  const feedback = document.querySelector("#local-connector-status-feedback");
  if (!feedback) return;
  if (hide || !message) {
    feedback.hidden = true;
    feedback.textContent = "";
    feedback.classList.remove("is-error-feedback");
    return;
  }
  feedback.hidden = false;
  feedback.textContent = message;
  feedback.classList.toggle("is-error-feedback", Boolean(isError));
}

function updateLocalConnectorPrimary(status, connected, mismatch = "") {
  const button = document.querySelector('[data-action="launch-local-connector"]');
  if (!button) return;
  button.classList.remove("is-connected");
  if (mismatch) {
    button.disabled = true;
    button.textContent = "连接器属于其他学号";
    button.title = mismatch;
    return;
  }
  button.title = "";
  if (connected) {
    button.disabled = true;
    button.textContent = "已连接 ✓";
    button.classList.add("is-connected");
    return;
  }
  if (status === "starting") {
    button.disabled = true;
    button.textContent = "正在初始化本地容器…";
    return;
  }
  button.disabled = false;
  button.textContent = status === "stopped" ? "启动本地容器" : "一键连接本地容器";
}

function scheduleLocalRunnerStatusPoll() {
  if (localRunnerPollTimer || localRunnerIdentityMismatch || !localRunnerSnapshot) return;
  const status = localRunnerSnapshot.workspace?.status || "";
  if (status !== "starting") return;
  localRunnerPollTimer = window.setTimeout(async () => {
    localRunnerPollTimer = null;
    await loadWorkspaceStatus(false);
    scheduleLocalRunnerStatusPoll();
  }, 2500);
}

function renderWorkspaceStatus(data) {
  const workspace = data.workspace || {};
  localRunnerCapabilities = data.capabilities && typeof data.capabilities === "object" ? data.capabilities : {};
  const expectedStudentId = localRunnerStudentId;
  const actualStudentId = String(workspace.student_id || "");
  const status = workspace.status || "not_created";
  localRunnerIdentityMismatch = expectedStudentId && actualStudentId && expectedStudentId !== actualStudentId
    ? `检测到 ${actualStudentId} 的本地连接器；当前登录账号是 ${expectedStudentId}。请关闭该连接器，或用对应账号打开课程页面。`
    : "";
  workspaceExecutionAvailable = !localRunnerIdentityMismatch && Boolean(data.execution_available ?? workspace.execution_available);
  const capabilityNotice = localRunnerCapabilities.column_statistics !== true || localRunnerCapabilities.utf8_statistics_display !== true
    ? "本地连接器版本较旧：请下载并安装最新版后彻底关闭旧连接器，再重新连接，才能正确查询表/列统计信息。"
    : "";
  const stoppedRecoveryGuide =
    "本地 PostgreSQL 容器已停止（常见原因为电脑休眠或 Docker Desktop 资源节省模式暂停）。请直接点击上方「启动本地容器」按钮一键恢复，无需手动执行命令；若频繁停止，可在 Docker Desktop → Settings → Resources 中关闭 Resource Saver。";
  const workspaceNotice = localRunnerIdentityMismatch
    ? localRunnerIdentityMismatch
    : workspaceExecutionAvailable
      ? `${data.message || "本机 PostgreSQL 数据库操作已可用。"}${capabilityNotice ? ` ${capabilityNotice}` : ""}`
      : status === "stopped" && !data.last_error
        ? stoppedRecoveryGuide
        : enhanceLocalConnectError(data.message || "尚未连接本机 PostgreSQL 课程容器。");
  if (workspaceStatus) {
    workspaceStatus.dataset.status = localRunnerIdentityMismatch ? "identity_mismatch" : status;
    workspaceStatus.innerHTML = `<strong>${escapeHtml(localRunnerIdentityMismatch ? "学号不匹配" : workspaceExecutionAvailable ? "已连接" : workspaceStatusLabel(status))}</strong><small>本机容器：${escapeHtml(workspace.container_name || "dbqo-pg-<学号>")} · ${escapeHtml(workspaceNotice)}</small>`;
    workspaceStatus.classList.toggle("valid", status === "running" && workspaceExecutionAvailable);
  }
  if (localRunnerIdentityMismatch) {
    updateContainerPill("is-error", "本地连接器学号不匹配");
    if (!containerDrawerUserToggled) setContainerDrawerOpen(true);
  } else if (workspaceExecutionAvailable) {
    updateContainerPill("is-connected", `本地容器已连接 (${workspace.container_name || "2C/4GiB"})`);
    if (!containerDrawerUserToggled) setContainerDrawerOpen(false);
    clearExecutionErrorIfScope("local-connect");
  } else if (status === "starting") {
    updateContainerPill("is-warning", "本地容器启动中…");
    if (!containerDrawerUserToggled) setContainerDrawerOpen(true);
  } else {
    updateContainerPill("is-warning", `本地容器${workspaceStatusLabel(status)}`);
    if (!containerDrawerUserToggled) setContainerDrawerOpen(true);
  }
  const checkedAt = new Intl.DateTimeFormat("zh-CN", { hour: "2-digit", minute: "2-digit", second: "2-digit" }).format(new Date());
  if (workspaceExecutionAvailable && !localRunnerIdentityMismatch && !capabilityNotice) {
    localConnectorFeedback("", { hide: true });
  } else {
    localConnectorFeedback(`${workspaceNotice}（最近检测：${checkedAt}）`, { isError: Boolean(localRunnerIdentityMismatch || !workspaceExecutionAvailable) });
  }
  updateLocalConnectorPrimary(status, workspaceExecutionAvailable, localRunnerIdentityMismatch);
  if (workspaceExecutionNotice) workspaceExecutionNotice.textContent = workspaceNotice;
  setDatabaseActionsEnabled(workspaceExecutionAvailable, workspaceNotice);
  scheduleLocalRunnerStatusPoll();
}

let workspacePollTimer = null;
function scheduleWorkspacePoll() {
  if (workspacePollTimer) return;
  workspacePollTimer = window.setTimeout(async () => {
    workspacePollTimer = null;
    const data = await loadWorkspaceStatus();
    if (data?.workspace?.status === "running" && workspaceExecutionAvailable) {
      await loadTuningStatus();
      await loadCatalog(true);
      await Promise.all([loadStatisticsCatalog(true), loadStatisticsWriteTables(true)]);
    }
  }, 1000);
}

async function loadWorkspaceStatus(userInitiated = false) {
  if (!workspaceStatus && !agentRunnerStatus) return null;
  try {
    syncLocalRunnerAddress();
    const data = await localRunnerJson("/api/v1/status");
    localRunnerSnapshot = data;
    renderWorkspaceStatus(data);
    if (agentRunnerStatus) {
      setAgentRunnerStatus({
        workspace_available: workspaceExecutionAvailable,
        workspace_provider: "local-runner",
        workspace_container_name: data.workspace?.container_name || "",
      });
    }
    if (userInitiated) setLog(localRunnerIdentityMismatch || data.message || "已检测本机 local-runner。");
    return data;
  } catch (error) {
    workspaceExecutionAvailable = false;
    localRunnerIdentityMismatch = "";
    localRunnerSnapshot = null;
    if (workspaceStatus) workspaceStatus.innerHTML = `<strong>local-runner 未连接</strong><small>${escapeHtml(error.message || error)}。请通过“手动操作”安装本地连接器后重试。</small>`;
    updateContainerPill("is-warning", "本地容器未连接（点击展开）");
    if (!containerDrawerUserToggled) setContainerDrawerOpen(true);
    const offlineMessage = /failed to fetch|networkerror|load failed/i.test(String(error?.message || error || ""))
      ? localConnectorDiagnosticsHint(String(error?.message || error || ""))
      : `未检测到本机连接器：${error.message || error}`;
    localConnectorFeedback(offlineMessage, { isError: true });
    updateLocalConnectorPrimary("not_created", false);
    if (agentRunnerStatus) setAgentRunnerStatus({ workspace_available: false, local_runner_available: false });
    setDatabaseActionsEnabled(false, "local-runner 未连接。请先安装并启动本地连接器。");
    if (userInitiated) setLog(`读取本机 local-runner 状态失败：${error.message || error}`);
    return null;
  }
}

function toggleLocalManualOperations(button) {
  const panel = document.querySelector("#local-manual-operations");
  if (!panel) return;
  panel.hidden = !panel.hidden;
  if (button) button.setAttribute("aria-expanded", String(!panel.hidden));
}

async function refreshLocalRunnerStatus(button) {
  const original = button?.innerHTML || "重新检测本机状态";
  if (button) {
    button.disabled = true;
    button.textContent = "检测中…";
  }
  localConnectorFeedback("正在重新检测本机连接器和 PostgreSQL 容器状态…");
  try {
    const result = await loadWorkspaceStatus(true);
    if (!result) throw new Error("未检测到本机连接器。");
  } catch (_error) {
    // loadWorkspaceStatus already rendered a detailed inline status message.
  } finally {
    if (button) {
      button.disabled = false;
      button.innerHTML = original;
    }
  }
}

async function waitForLocalTask(task, title = "本机操作") {
  if (!task?.task_id) return task?.result || null;
  setTuningOperationBusy(true);
  showOperationProgress("local", task);
  for (let attempt = 0; attempt < 1800; attempt += 1) {
    await new Promise((resolve) => window.setTimeout(resolve, 1000));
    const data = await localRunnerJson(`/api/v1/tasks/${encodeURIComponent(task.task_id)}`);
    const current = data.task;
    if (!current) throw new Error(`${title}任务不存在。`);
    showOperationProgress("local", current);
    if (current.status === "succeeded") {
      setTuningOperationBusy(false);
      await loadWorkspaceStatus();
      return current.result || current;
    }
    if (current.status === "failed") {
      setTuningOperationBusy(false);
      throw new Error(enhanceLocalConnectError(current.error || `${title}失败。`));
    }
  }
  setTuningOperationBusy(false);
  throw new Error(`${title}等待超时；请查看本机 local-runner 终端输出。`);
}

async function connectLocalRunner(button) {
  const original = button?.innerHTML || "";
  try {
    syncLocalRunnerAddress();
    if (button) {
      button.disabled = true;
      button.textContent = "连接中...";
    }
    const status = await localRunnerJson("/api/v1/status");
    localRunnerSnapshot = status;
    renderWorkspaceStatus(status);
    if (localRunnerIdentityMismatch) throw new Error(localRunnerIdentityMismatch);
    const data = await localRunnerJson("/api/v1/connect", { method: "POST", body: {} });
    if (data.queued) await waitForLocalTask(data.task, "连接本地容器");
    await loadWorkspaceStatus();
    if (workspaceExecutionAvailable) {
      clearExecutionErrorIfScope("local-connect");
      await loadCatalog(true);
      await Promise.all([loadStatisticsCatalog(true), loadStatisticsWriteTables(true)]);
      await loadTuningStatus();
    }
    setLog(data.message || "本地 PostgreSQL 容器已连接。");
  } catch (error) {
    setLog(`连接本地容器失败：${error.message || error}`);
    renderExecutionError("连接本地容器失败", error, "local-connect");
  } finally {
    if (button) {
      if (localRunnerSnapshot?.workspace) {
        updateLocalConnectorPrimary(
          localRunnerSnapshot.workspace.status || "not_created",
          workspaceExecutionAvailable,
          localRunnerIdentityMismatch,
        );
      } else {
        button.disabled = false;
        button.innerHTML = original;
      }
    }
  }
}

async function waitForLocalConnector(button) {
  let bridgeReachable = false;
  let lastFetchError = "";
  const offlineBudgetSeconds = 30;
  for (let attempt = 0; attempt < 300; attempt += 1) {
    await new Promise((resolve) => window.setTimeout(resolve, 1000));
    try {
      const data = await localRunnerJson("/api/v1/status");
      bridgeReachable = true;
      localRunnerSnapshot = data;
      renderWorkspaceStatus(data);
      if (localRunnerIdentityMismatch) throw new Error(localRunnerIdentityMismatch);
      if (workspaceExecutionAvailable) {
        await loadCatalog(true);
        await Promise.all([loadStatisticsCatalog(true), loadStatisticsWriteTables(true)]);
        await loadTuningStatus();
        return true;
      }
      const connectError = enhanceLocalConnectError(
        (data.connect_task?.status === "failed" ? data.connect_task.error : "") || data.last_error || ""
      );
      if (connectError) {
        throw new Error(connectError);
      }
      if (button) button.textContent = `正在启动本地容器… ${attempt + 1}s`;
    } catch (error) {
      if (localRunnerIdentityMismatch) throw error;
      if (bridgeReachable && error && !/failed to fetch|networkerror|load failed/i.test(String(error.message || error))) {
        throw error;
      }
      lastFetchError = String(error?.message || error || "");
      if (!bridgeReachable) {
        if (attempt + 1 === 10) {
          localConnectorFeedback(localConnectorDiagnosticsHint(lastFetchError));
        }
        if (button) button.textContent = `等待连接器响应… ${attempt + 1}s`;
        if (attempt + 1 >= offlineBudgetSeconds) {
          throw new Error(localConnectorDiagnosticsHint(lastFetchError));
        }
      }
    }
  }
  return false;
}

async function launchLocalConnector(button) {
  const original = button?.innerHTML || "连接本地容器";
  try {
    syncLocalRunnerAddress();
    // A running bridge is the common case after the first setup. Avoid minting
    // an enrollment code or opening a second process when it is already here.
    try {
      const status = await localRunnerJson("/api/v1/status");
      localRunnerSnapshot = status;
      renderWorkspaceStatus(status);
      if (localRunnerIdentityMismatch) throw new Error(localRunnerIdentityMismatch);
      await connectLocalRunner(button);
      return;
    } catch (error) {
      if (localRunnerIdentityMismatch) throw error;
      // Continue with the one-time browser-to-connector enrollment path.
    }
    if (!["windows", "linux", "macos"].includes(detectedClientPlatform())) {
      throw new Error("当前系统没有可用的 DBQO 本地连接器；请在“手动操作”中查看可下载平台。")
    }
    if (button) {
      button.disabled = true;
      button.textContent = "正在唤起本地连接器…";
    }
    const runnerPort = new URL(localRunnerBase).port || "17890";
    const form = new URLSearchParams({ base_url: window.location.origin, runner_port: runnerPort });
    const response = await fetch("/api/local-runner/launch", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8" },
      body: form.toString(),
    });
    const launch = await readApiJson(response);
    if (!launch.launch_url) throw new Error("课程平台未返回本地连接器启动链接。")
    window.location.href = launch.launch_url;
    const connected = await waitForLocalConnector(button);
    if (connected) {
      clearExecutionErrorIfScope("local-connect");
      setLog("本地连接器已唤起；课程容器已在本机 Docker 中连接完成。");
      return;
    }
    throw new Error("没有检测到本地连接器。首次使用请在“手动操作”中下载并安装对应系统的连接器，随后再次点击连接。")
  } catch (error) {
    renderExecutionError("连接本地容器失败", error, "local-connect");
    setLog(`连接本地容器失败：${error.message || error}`);
  } finally {
    if (button) {
      if (localRunnerSnapshot?.workspace) {
        updateLocalConnectorPrimary(
          localRunnerSnapshot.workspace.status || "not_created",
          workspaceExecutionAvailable,
          localRunnerIdentityMismatch,
        );
      } else {
        button.disabled = false;
        button.innerHTML = original;
      }
    }
  }
}

async function changeWorkspaceState(button, action) {
  if (action === "delete" && !window.confirm("确定删除专属容器吗？真实 Docker 阶段会同时删除该容器的私有数据卷。")) return;
  const original = button.innerHTML;
  let queued = false;
  button.disabled = true;
  button.textContent = "处理中...";
  try {
    const endpoint = action === "delete" ? "/api/student/workspace?confirm=true" : `/api/student/workspace/${action}`;
    const response = await fetch(endpoint, { method: action === "delete" ? "DELETE" : "POST" });
    const data = await readApiJson(response);
    queued = Boolean(data.queued);
    renderWorkspaceStatus(data);
    if (data.workspace?.task && data.provider === "docker") showOperationProgress("workspace", data.workspace.task, data.workspace);
    setLog(data.message || `专属容器已${data.queued ? "进入处理队列" : workspaceStatusLabel(data.workspace?.status)}。`);
    if (data.queued) scheduleWorkspacePoll();
  } catch (error) {
    setLog(`专属容器操作失败：${error.message || error}`);
  } finally {
    button.disabled = queued;
    button.innerHTML = original;
  }
}

async function retryOperationTask(button) {
  if (!activeOperationTask?.taskId || activeOperationTask.kind !== "tuning") return;
  const original = button.innerHTML;
  let queued = false;
  button.disabled = true;
  button.textContent = "重试中...";
  try {
    const response = await fetch(`/api/tuning/tasks/${encodeURIComponent(activeOperationTask.taskId)}/retry`, { method: "POST" });
    const data = await readApiJson(response);
    queued = Boolean(data.queued);
    if (data.task) renderTuningTask(data.task);
    setLog(data.message || "调优操作已重新排队。");
  } catch (error) {
    showOperationOutcome(false, "重试失败", error.message || String(error));
    setLog(`调优操作重试失败：${error.message || error}`);
  } finally {
    button.disabled = queued || tuningOperationBusy;
    button.innerHTML = original;
  }
}

let tuningTaskPollTimer = null;
let completedTuningTaskId = "";

function setTuningOperationBusy(busy) {
  tuningOperationBusy = Boolean(busy);
  setDatabaseActionsEnabled(workspaceExecutionAvailable, workspaceExecutionAvailable ? "" : "数据库操作尚不可用。");
}

function renderTuningTaskResult(task) {
  const result = task?.result || {};
  if (!result.ok || completedTuningTaskId === task.task_id) return;
  completedTuningTaskId = task.task_id;
  const isReset = task.action === "reset_indexes";
  const rows = isReset ? (result.dropped_indexes || []) : (result.rows || []);
  const title = isReset ? "重置索引结果" : `${operationActionLabel(task.action)}执行结果`;
  const detail = isReset
    ? `已删除 ${result.dropped_count || 0} 个非主键索引。`
    : (result.message || "调优操作已完成。");
  renderTuningFeedback(
    title,
    `<p>${escapeHtml(detail)}</p>${renderRowsTable(rows)}${result.sql ? `<pre class="result-sql"><code>${escapeHtml(result.sql)}</code></pre>` : ""}`,
  );
  setLog(`${operationActionLabel(task.action)}已完成：${detail}`);
}

function renderTuningTask(task) {
  const busy = Boolean(task && (task.status === "queued" || task.status === "running"));
  setTuningOperationBusy(busy);
  if (!task) return;
  if (busy || task.status === "failed" || (activeOperationTask?.kind === "tuning" && activeOperationTask.taskId === task.task_id)) {
    showOperationProgress("tuning", task);
  }
  if (task.status === "succeeded") renderTuningTaskResult(task);
  if (busy) scheduleTuningTaskPoll();
}

function scheduleTuningTaskPoll() {
  if (tuningTaskPollTimer) return;
  tuningTaskPollTimer = window.setTimeout(async () => {
    tuningTaskPollTimer = null;
    const task = await loadTuningTask();
    if (task?.status === "succeeded") await loadTuningStatus();
  }, 1000);
}

async function loadTuningTask() {
  // Local runner performs ordinary DDL synchronously.  Its only long-running
  // operations (first seed initialization and config restart) are polled via
  // waitForLocalTask instead of the retired server tuning queue.
  return null;
}

async function loadTuningStatus(userInitiated = false) {
  if (!workspaceExecutionAvailable) {
    if (userInitiated) setLog("Mock 模式下数据库操作尚不可用。");
    return;
  }
  if (!dbParameterList) return;
  const queryId = selectedQuery;
  const refreshTask = userInitiated ? {
    task_id: `refresh-${queryId}`,
    action: "refresh_tuning_status",
    status: "running",
    progress_percent: 12,
    phase: "连接学生数据库",
    notes: "正在从本机 PostgreSQL 容器读取当前有效参数。",
    events: [{ phase: "开始读取", message: "刷新期间已暂时锁定数据库操作，避免看到混合状态。" }],
  } : null;
  if (refreshTask) {
    setTuningOperationBusy(true);
    showOperationProgress("notice", refreshTask);
  }
  try {
    const database = activeTpchDatabase();
    const data = await localRunnerJson(`/api/v1/catalog?database=${encodeURIComponent(database)}`);
    // A slower response for a previously selected query must not overwrite
    // the editor or parameter tables of the query now on screen.
    if (queryId !== selectedQuery) return data;
    renderTuningStatus(data);
    if (userInitiated) {
      setLog(`已刷新 ${queryId.toUpperCase()} 的 PostgreSQL 有效参数。`);
      showOperationProgress("notice", {
        ...refreshTask,
        status: "succeeded",
        progress_percent: 100,
        phase: "已完成",
      notes: `${queryId.toUpperCase()} 的有效会话参数已从本机容器读取。`,
        events: [
          ...(refreshTask?.events || []),
          { phase: "读取完成", message: "已读取并显示与后续 EXPLAIN、基准测试一致的有效会话值。" },
        ],
      });
    }
  } catch (error) {
    if (tuningStatusSource) tuningStatusSource.textContent = "读取失败";
    if (userInitiated) {
      const detail = error.message || String(error);
      setLog(`读取数据库参数失败：${detail}`);
      showOperationProgress("notice", {
        ...refreshTask,
        status: "failed",
        progress_percent: 12,
        phase: "读取失败",
        notes: "未能读取当前参数和索引，页面保留上一次成功读取的值。",
        error: detail,
        events: [...(refreshTask?.events || []), { phase: "读取失败", message: detail }],
      });
    }
  } finally {
    if (userInitiated) setTuningOperationBusy(false);
  }
}

function replaceTableOptions(select, tables, selected = "", includeAllTables = false) {
  if (!select) return;
  const current = selected || select.value;
  const options = includeAllTables ? ['<option value="__all__">全部表（整个当前数据库）</option>'] : [];
  options.push(...(tables || []).map((row) => {
    const name = typeof row === "string" ? row : row.table_name;
    return `<option value="${escapeHtml(name)}">${escapeHtml(name)}</option>`;
  }));
  select.innerHTML = options.join("");
  if ([...select.options].some((option) => option.value === current)) select.value = current;
}

function replaceColumnOptions(select, columns, selected = "") {
  if (!select) return;
  const current = selected || select.value;
  const options = ['<option value="">全部列</option>'];
  (columns || []).forEach((row) => {
    const name = typeof row === "string" ? row : row.column_name;
    options.push(`<option value="${escapeHtml(name)}">${escapeHtml(name)}</option>`);
  });
  select.innerHTML = options.join("");
  if ([...select.options].some((option) => option.value === current)) select.value = current;
}

function renderStatisticsStatus(statisticsRows) {
  if (!extendedStatisticsList) return;
  extendedStatisticsList.innerHTML = statisticsRows?.length
    ? statisticsRows.map((row) => `<tr><td>${escapeHtml(row.table_name || "")}</td><td>${escapeHtml(row.statistics_name || "")}</td><td>${escapeHtml(row.columns || "")}</td><td>${escapeHtml(row.kinds || "")}</td><td>${escapeHtml(row.definition || "")}</td></tr>`).join("")
    : '<tr><td colspan="5">当前数据库没有扩展统计信息。</td></tr>';
}

async function loadCatalog(resetTables = false) {
  if (!workspaceExecutionAvailable) return;
  const database = databaseForTuning();
  const indexTable = document.querySelector("#index-table");
  const selectedTable = resetTables ? "" : (indexTable?.value || "");
  try {
    const data = await localRunnerJson(`/api/v1/catalog?database=${encodeURIComponent(database)}`);
    if (database !== databaseForTuning()) return data;
    replaceTableOptions(indexTable, data.tables, selectedTable);
    renderIndexStatus(data.indexes || []);
    const label = document.querySelector("#index-catalog-label");
    if (label) label.textContent = `${courseMeta.tpch_label || database}：当前数据库的全部索引。`;
    return data;
  } catch (error) {
    setLog(`读取 PostgreSQL catalog 失败：${error.message || error}`);
    return null;
  }
}

async function refreshIndexCatalog(button) {
  const original = button.innerHTML;
  const label = document.querySelector("#index-catalog-label");
  button.disabled = true;
  button.classList.add("is-refreshing");
  if (label) label.textContent = "正在从本机 PostgreSQL 读取当前索引…";
  try {
    const data = await loadCatalog(true);
    if (!data) throw new Error("未能读取当前索引。");
    const checkedAt = new Intl.DateTimeFormat("zh-CN", { hour: "2-digit", minute: "2-digit", second: "2-digit" }).format(new Date());
    if (label) label.textContent = `${courseMeta.tpch_label || data.database}：已刷新全部索引（${checkedAt}）。`;
    setLog("当前索引已从本机 PostgreSQL 刷新。");
  } catch (error) {
    if (label) label.textContent = `索引刷新失败：${error.message || error}`;
    setLog(`刷新当前索引失败：${error.message || error}`);
  } finally {
    button.disabled = false;
    button.classList.remove("is-refreshing");
    button.innerHTML = original;
  }
}

function renderColumnStatistics(data) {
  if (!columnStatisticsOutput) return;
  const table = String(data.statistics_table || "");
  if (!table) {
    columnStatisticsOutput.value = "请选择数据库和表后查询 PostgreSQL pg_stats。";
    return;
  }
  const rows = data.column_statistics || [];
  const scope = data.statistics_column ? `列 ${data.statistics_column}` : "全部列";
  if (!rows.length) {
    columnStatisticsOutput.value = `${data.database}.${table} 的 ${scope} 尚无可见 pg_stats 记录。请先运行 ANALYZE 后重新查询。`;
    return;
  }
  const labels = [
    ["null_frac", "空值比例"], ["avg_width", "平均宽度"], ["n_distinct", "不同值估计"],
    ["most_common_vals", "高频值"], ["most_common_freqs", "高频值频率"],
    ["histogram_bounds", "直方图边界"], ["correlation", "相关性"],
    ["most_common_elems", "高频元素"], ["most_common_elem_freqs", "高频元素频率"],
    ["elem_count_histogram", "元素数量直方图"],
  ];
  const displayValue = (value) => {
    if (value === null || value === undefined || value === "") return "—";
    if (Array.isArray(value)) return value.map((item) => String(item)).join("； ");
    if (typeof value === "object") return JSON.stringify(value, null, 2);
    return String(value).replaceAll('\\"', '"');
  };
  const lines = [`数据库：${data.database}`, `表：${table}`, `范围：${scope}`, ""];
  rows.forEach((row, index) => {
    if (index) lines.push("");
    lines.push(`列：${row.column_name || "—"}`);
    labels.forEach(([key, label]) => lines.push(`${label}：${displayValue(row[key])}`));
  });
  columnStatisticsOutput.value = lines.join("\n");
}

async function loadStatisticsCatalog(resetTables = false, userInitiated = false) {
  if (!workspaceExecutionAvailable) return null;
  if (localRunnerCapabilities.column_statistics !== true) {
    const message = "当前 local-runner 不支持表/列统计信息查询。请下载并安装最新版，然后关闭旧的 DBQO Local Runner 进程并重新点击“一键连接本地容器”。";
    if (columnStatisticsOutput) columnStatisticsOutput.value = message;
    replaceColumnOptions(document.querySelector("#statistics-inspect-column"), [], "");
    if (userInitiated) setLog(message);
    return null;
  }
  const database = databaseForStatisticsInspection();
  const tableSelect = document.querySelector("#statistics-inspect-table");
  const columnSelect = document.querySelector("#statistics-inspect-column");
  const selectedTable = resetTables ? "" : (tableSelect?.value || "");
  const selectedColumn = resetTables ? "" : (columnSelect?.value || "");
  try {
    const params = new URLSearchParams({ database });
    if (selectedTable) params.set("statistics_table", selectedTable);
    if (selectedTable && selectedColumn) params.set("statistics_column", selectedColumn);
    const data = await localRunnerJson(`/api/v1/catalog?${params.toString()}`);
    if (database !== databaseForStatisticsInspection()) return data;
    replaceTableOptions(tableSelect, data.tables, selectedTable);
    if (!selectedTable && tableSelect?.value) return loadStatisticsCatalog(false, userInitiated);
    replaceColumnOptions(columnSelect, data.statistics_columns || [], selectedColumn);
    renderColumnStatistics(data);
    renderStatisticsStatus(data.statistics || []);
    if (userInitiated) setLog(`已读取 ${database}.${tableSelect?.value || ""} 的 PostgreSQL pg_stats。`);
    return data;
  } catch (error) {
    if (columnStatisticsOutput) columnStatisticsOutput.value = `读取统计信息失败：${error.message || error}`;
    setLog(`读取 PostgreSQL 统计信息失败：${error.message || error}`);
    return null;
  }
}

async function loadStatisticsWriteTables(resetTables = false) {
  if (!workspaceExecutionAvailable) return null;
  const database = databaseForStatistics();
  const analyzeTable = document.querySelector("#analyze-table");
  const selectedTable = resetTables ? "" : (analyzeTable?.value || "");
  try {
    const data = await localRunnerJson(`/api/v1/catalog?database=${encodeURIComponent(database)}`);
    if (database !== databaseForStatistics()) return data;
    replaceTableOptions(analyzeTable, data.tables, selectedTable, true);
    return data;
  } catch (error) {
    setLog(`读取可分析表失败：${error.message || error}`);
    return null;
  }
}

const parameterFieldSpec = {
  shared_buffers: { type: "mem", hint: "上限 1GB，如 512MB" },
  effective_cache_size: { type: "mem", hint: "上限 3GB，如 2GB" },
  work_mem: { type: "mem", hint: "上限 64MB，如 32MB" },
  maintenance_work_mem: { type: "mem", hint: "上限 512MB，如 256MB" },
  min_parallel_table_scan_size: { type: "mem", hint: "如 8MB" },
  min_parallel_index_scan_size: { type: "mem", hint: "如 512kB" },
  max_parallel_workers: { type: "int", hint: "0 ~ 2" },
  max_parallel_workers_per_gather: { type: "int", hint: "0 ~ 2" },
  default_statistics_target: { type: "int", hint: "10 ~ 1000" },
  effective_io_concurrency: { type: "int", hint: "0 ~ 256" },
  random_page_cost: { type: "float", hint: "如 1.1" },
  seq_page_cost: { type: "float", hint: "如 1.0" },
  cpu_tuple_cost: { type: "float", hint: "如 0.01" },
  cpu_index_tuple_cost: { type: "float", hint: "如 0.005" },
  cpu_operator_cost: { type: "float", hint: "如 0.0025" },
  parallel_setup_cost: { type: "float", hint: "如 100" },
  parallel_tuple_cost: { type: "float", hint: "如 0.01" },
  jit: { type: "bool" },
  enable_seqscan: { type: "bool" },
  enable_indexscan: { type: "bool" },
  enable_indexonlyscan: { type: "bool" },
  enable_bitmapscan: { type: "bool" },
  enable_hashjoin: { type: "bool" },
  enable_mergejoin: { type: "bool" },
  enable_nestloop: { type: "bool" },
  enable_parallel_append: { type: "bool" },
  enable_parallel_hash: { type: "bool" },
};

function formatPgSettingHuman(setting, unit) {
  const raw = String(setting ?? "").trim();
  const u = String(unit ?? "").trim();
  if (!u) return raw;
  const num = Number(raw);
  if (Number.isNaN(num)) return `${raw} ${u}`;
  if (u === "8kB") {
    const kb = num * 8;
    if (kb >= 1024 * 1024 && kb % (1024 * 1024) === 0) return `${kb / (1024 * 1024)}GB`;
    if (kb >= 1024 && kb % 1024 === 0) return `${kb / 1024}MB`;
    return `${kb}kB`;
  }
  if (u === "kB") {
    if (num >= 1024 * 1024 && num % (1024 * 1024) === 0) return `${num / (1024 * 1024)}GB`;
    if (num >= 1024 && num % 1024 === 0) return `${num / 1024}MB`;
    return `${num}kB`;
  }
  if (u === "MB") {
    if (num >= 1024 && num % 1024 === 0) return `${num / 1024}GB`;
    return `${num}MB`;
  }
  return `${raw}${u}`;
}

function formatPgSourceBadge(source) {
  const s = String(source || "").toLowerCase();
  if (s === "default") return '<span class="param-source-pill is-default">默认</span>';
  if (s.includes("configuration")) return '<span class="param-source-pill is-custom">配置文件</span>';
  return `<span class="param-source-pill">${escapeHtml(source || "-")}</span>`;
}

function parseConfigLinesToMap(confText) {
  const map = new Map();
  const lines = String(confText || "").split(/\r?\n/);
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const eq = trimmed.indexOf("=");
    if (eq <= 0) continue;
    const key = trimmed.slice(0, eq).trim().toLowerCase();
    const val = trimmed.slice(eq + 1).split("#")[0].trim().replace(/^['"]|['"]$/g, "");
    if (key && val) map.set(key, val);
  }
  return map;
}

function syncParameterEditsIntoConfigTextarea() {
  const textArea = document.querySelector("#postgres-config-text");
  if (!textArea) return;
  const merged = parseConfigLinesToMap(latestConfigTextFromCatalog || textArea.value);
  for (const [k, v] of parameterTableEdits.entries()) {
    const cleaned = String(v || "").trim();
    if (cleaned) merged.set(k.toLowerCase(), cleaned);
  }
  textArea.value = [...merged.entries()].map(([k, v]) => `${k} = ${v}`).join("\n");
}

function updateParameterTableDirtyUI() {
  const count = parameterTableEdits.size;
  const applyBtn = document.querySelector("#apply-parameter-table-btn");
  const resetBtn = document.querySelector("#reset-parameter-table-btn");
  const badge = document.querySelector("#parameter-dirty-badge");
  if (applyBtn) {
    applyBtn.disabled = count === 0 || !workspaceExecutionAvailable || tuningOperationBusy || executionValidationBusy;
    applyBtn.textContent = count > 0 ? `保存并应用表格修改 (${count})` : "保存并应用表格修改";
  }
  if (resetBtn) resetBtn.hidden = count === 0;
  if (badge) {
    badge.hidden = count === 0;
    badge.textContent = `已修改 ${count} 项（未保存）`;
  }
}

function resetParameterTableEdits() {
  parameterTableEdits.clear();
  const textArea = document.querySelector("#postgres-config-text");
  if (textArea) textArea.value = latestConfigTextFromCatalog || "";
  if (latestParameterRows.length) renderParameterRowsTable(latestParameterRows);
  updateParameterTableDirtyUI();
  setLog("已撤销参数表格中的未保存改动。");
}

async function applyParameterTableEdits(button) {
  if (!parameterTableEdits.size) {
    setLog("表格中尚无待保存的参数改动。");
    return;
  }
  syncParameterEditsIntoConfigTextarea();
  await applyPostgresConfig(button);
}

let activeFloatingParamTooltip = null;
function ensureParamFloatingTooltip() {
  if (activeFloatingParamTooltip) return activeFloatingParamTooltip;
  const tip = document.createElement("div");
  tip.id = "param-floating-tooltip";
  tip.className = "param-floating-tooltip";
  tip.setAttribute("role", "tooltip");
  tip.hidden = true;
  document.body.appendChild(tip);
  activeFloatingParamTooltip = tip;
  return tip;
}

function showParamFloatingTooltip(anchor) {
  const text = anchor?.getAttribute("data-param-help") || "";
  const name = anchor?.getAttribute("data-param-name") || "";
  if (!text) return;
  const tip = ensureParamFloatingTooltip();
  tip.innerHTML = `<strong>${escapeHtml(name)}</strong><span>${escapeHtml(text)}</span>`;
  tip.hidden = false;
  const rect = anchor.getBoundingClientRect();
  const tipRect = tip.getBoundingClientRect();
  const margin = 12;
  let left = rect.left - tipRect.width - 10;
  if (left < margin) left = Math.min(window.innerWidth - tipRect.width - margin, rect.right + 10);
  let top = rect.top + rect.height / 2 - tipRect.height / 2;
  if (top < margin) top = margin;
  if (top + tipRect.height > window.innerHeight - margin) top = window.innerHeight - tipRect.height - margin;
  tip.style.left = `${Math.max(margin, left)}px`;
  tip.style.top = `${Math.max(margin, top)}px`;
}

function hideParamFloatingTooltip() {
  if (activeFloatingParamTooltip) activeFloatingParamTooltip.hidden = true;
}

document.addEventListener("pointerenter", (event) => {
  const btn = event.target?.closest?.(".param-help-btn");
  if (btn) showParamFloatingTooltip(btn);
}, true);
document.addEventListener("pointerleave", (event) => {
  const btn = event.target?.closest?.(".param-help-btn");
  if (btn) hideParamFloatingTooltip();
}, true);
document.addEventListener("focusin", (event) => {
  const btn = event.target?.closest?.(".param-help-btn");
  if (btn) showParamFloatingTooltip(btn);
});
document.addEventListener("focusout", (event) => {
  const btn = event.target?.closest?.(".param-help-btn");
  if (btn) hideParamFloatingTooltip();
});
document.addEventListener("click", (event) => {
  const btn = event.target?.closest?.(".param-help-btn");
  if (btn) {
    event.preventDefault();
    showParamFloatingTooltip(btn);
  } else if (activeFloatingParamTooltip && !activeFloatingParamTooltip.hidden) {
    hideParamFloatingTooltip();
  }
});

function renderParameterRowsTable(rows) {
  if (!dbParameterList) return;
  dbParameterList.innerHTML = rows.length
    ? rows.map((row) => {
        const name = String(row.name || "");
        const description = settingDescription(name);
        const humanCurrent = formatPgSettingHuman(row.setting, row.unit);
        const spec = parameterFieldSpec[name] || { type: "text", hint: "" };
        const editedVal = parameterTableEdits.has(name) ? parameterTableEdits.get(name) : humanCurrent;
        const isModified = parameterTableEdits.has(name);
        let controlHtml = "";
        if (spec.type === "bool") {
          const curBool = String(editedVal).toLowerCase() === "off" || String(editedVal).toLowerCase() === "false" ? "off" : "on";
          controlHtml = `<select class="param-inline-control param-inline-select" data-param-edit="${escapeHtml(name)}" data-param-origin="${escapeHtml(humanCurrent)}" aria-label="修改 ${escapeHtml(name)}">
            <option value="on"${curBool === "on" ? " selected" : ""}>on（开启）</option>
            <option value="off"${curBool === "off" ? " selected" : ""}>off（关闭）</option>
          </select>`;
        } else {
          controlHtml = `<div class="param-inline-input-wrap">
            <input type="text" class="param-inline-control param-inline-input" data-param-edit="${escapeHtml(name)}" data-param-origin="${escapeHtml(humanCurrent)}" value="${escapeHtml(editedVal)}" placeholder="${escapeHtml(spec.hint || humanCurrent)}" aria-label="修改 ${escapeHtml(name)}" autocomplete="off" spellcheck="false">
            ${spec.hint ? `<span class="param-inline-hint">${escapeHtml(spec.hint)}</span>` : ""}
          </div>`;
        }
        return `<tr class="${isModified ? "is-param-modified" : ""}" data-param-row="${escapeHtml(name)}">
          <td class="param-name-cell"><span class="param-name-code">${escapeHtml(name)}</span></td>
          <td class="param-current-cell"><span class="param-current-val">${escapeHtml(humanCurrent)}</span></td>
          <td class="param-edit-cell">${controlHtml}</td>
          <td>${formatPgSourceBadge(row.source)}</td>
          <td class="param-restart-cell">${row.pending_restart ? '<span class="param-restart-yes">是</span>' : '<span class="param-restart-no">否</span>'}</td>
          <td class="param-help-col"><button type="button" class="param-help-btn" data-param-name="${escapeHtml(name)}" data-param-help="${escapeHtml(description)}" aria-label="${escapeHtml(name)} 参数说明">?</button></td>
        </tr>`;
      }).join("")
    : '<tr><td colspan="6">未读取到 PostgreSQL 参数。</td></tr>';

  dbParameterList.querySelectorAll("[data-param-edit]").forEach((ctrl) => {
    const handler = () => {
      const paramName = ctrl.getAttribute("data-param-edit") || "";
      const originVal = String(ctrl.getAttribute("data-param-origin") || "").trim();
      const nextVal = String(ctrl.value || "").trim();
      const tr = ctrl.closest("tr");
      if (nextVal && nextVal.toLowerCase() !== originVal.toLowerCase()) {
        parameterTableEdits.set(paramName, nextVal);
        if (tr) tr.classList.add("is-param-modified");
      } else {
        parameterTableEdits.delete(paramName);
        if (tr) tr.classList.remove("is-param-modified");
      }
      syncParameterEditsIntoConfigTextarea();
      updateParameterTableDirtyUI();
    };
    ctrl.addEventListener("input", handler);
    ctrl.addEventListener("change", handler);
  });
}

function renderTuningStatus(data) {
  if (tuningStatusSource) tuningStatusSource.textContent = data.source === "local-runner" ? "本地 runner" : (data.workspace?.container_name || "PostgreSQL 学生容器");
  const rows = data.settings || [];
  latestParameterRows = rows;
  if (typeof data.config_text === "string") {
    latestConfigTextFromCatalog = data.config_text;
    const textArea = document.querySelector("#postgres-config-text");
    if (textArea && parameterTableEdits.size === 0) {
      textArea.value = data.config_text;
    }
  }
  parameterTableEdits.clear();
  renderParameterRowsTable(rows);
  updateParameterTableDirtyUI();
}

async function loadLocalRunnerStatus() {
  if (!localRunnerStatus && !agentRunnerStatus) return;
  try {
    const data = await localRunnerJson("/api/v1/status");
    if (localRunnerStatus) {
      localRunnerStatus.innerHTML = `<strong>${data.execution_available ? "已连接" : "未连接"}</strong><small>${escapeHtml(data.message || "")}</small>`;
      localRunnerStatus.classList.toggle("valid", Boolean(data.execution_available));
    }
    setAgentRunnerStatus({ local_runner_available: Boolean(data.available || data.execution_available) });
  } catch (error) {
    if (localRunnerStatus) {
      localRunnerStatus.innerHTML = `<strong>读取失败</strong><small>${escapeHtml(error.message || error)}</small>`;
      localRunnerStatus.classList.remove("valid");
    }
    setAgentRunnerStatus({ local_runner_available: false });
  }
}

function setAgentRunnerStatus(status) {
  if (!agentRunnerStatus) return;
  const details = typeof status === "boolean" ? { local_runner_available: status } : (status || {});
  const workspaceAvailable = Boolean(details.workspace_available);
  const synced = Boolean(details.local_runner_available);
  const containerName = details.workspace_container_name || "本地 PostgreSQL 容器";
  agentRunnerStatus.textContent = workspaceAvailable
    ? `本地容器已连接 · ${containerName}`
    : (synced ? "local-runner 已连接" : "local-runner 未连接");
  agentRunnerStatus.classList.toggle("good", workspaceAvailable || synced);
  agentRunnerStatus.classList.toggle("neutral", !(workspaceAvailable || synced));
  if (agentRunnerIntro) {
    agentRunnerIntro.textContent = workspaceAvailable
      ? "已连接本机 PostgreSQL 容器。请描述你在执行计划、索引、参数或耗时中观察到的现象，我会依据本机真实状态引导你继续验证。"
      : (synced
        ? "local-runner 已连接。请描述你在执行计划、索引、参数或耗时中观察到的现象，我会依据真实证据引导你继续验证。"
        : "尚未连接本机容器。请启动 local-runner 并点击“连接本地容器”，我会结合真实的执行计划、索引、会话参数和基准数据引导你分析。");
  }
}

async function startLocalRunnerSession(button) {
  const original = button ? button.innerHTML : "";
  if (button) {
    button.disabled = true;
    button.textContent = "启动中...";
  }
  const form = new FormData();
  form.append("base_url", window.location.origin);
  try {
    const response = await fetch("/api/local-runner/session/start", { method: "POST", body: form });
    const data = await readApiJson(response);
    if (localRunnerCommand) {
      localRunnerCommand.textContent = data.initial_command;
      localRunnerCommand.hidden = false;
    }
    if (localRunnerRestartCommand) {
      localRunnerRestartCommand.textContent = data.restart_command;
      localRunnerRestartCommand.hidden = false;
    }
    setLog("本地同步会话已创建。首次运行授权命令；之后可使用短命令重新启动 local-runner。");
    await loadLocalRunnerStatus();
  } catch (error) {
    setLog(`启动本地同步失败：${error.message || error}`);
  } finally {
    if (button) {
      button.disabled = false;
      button.innerHTML = original;
    }
  }
}

async function stopLocalRunnerSession(button) {
  const original = button ? button.innerHTML : "";
  if (button) {
    button.disabled = true;
    button.textContent = "停止中...";
  }
  try {
    const response = await fetch("/api/local-runner/session/stop", { method: "POST" });
    const data = await readApiJson(response);
    setLog(data.message || "已请求停止本地同步。local-runner 会在下一次 heartbeat 后退出。");
    await loadLocalRunnerStatus();
  } catch (error) {
    setLog(`停止本地同步失败：${error.message || error}`);
  } finally {
    if (button) {
      button.disabled = false;
      button.innerHTML = original;
    }
  }
}

async function syncRunnerNow(button) {
  const original = button ? button.innerHTML : "";
  if (button) {
    button.disabled = true;
    button.textContent = "刷新中...";
  }
  try {
    await loadLocalRunnerStatus();
    await loadTuningStatus(true);
    setLog("已刷新平台侧最新 local-runner 快照；常驻 runner 会按周期自动上传本地变化。");
  } finally {
    if (button) {
      button.disabled = false;
      button.innerHTML = original;
    }
  }
}

function renderIndexStatus(indexes) {
  if (!dbIndexList) return;
  dbIndexList.innerHTML = indexes.length
    ? indexes.map((row) => {
        const indexName = String(row.name || row.index_name || "");
        const removeButton = /^idx_[A-Za-z0-9_]+$/.test(indexName)
          ? ` <button class="secondary-button compact-button" type="button" data-drop-index="${escapeHtml(indexName)}">删除</button>`
          : "";
        return `<tr>
        <td>${escapeHtml(row.table || row.table_name)}</td>
        <td>${escapeHtml(indexName)}${removeButton}</td>
        <td>${escapeHtml(row.access_method || "btree")}</td>
        <td>${row.is_unique ? "是" : "否"}</td>
        <td>${row.is_primary ? "是" : "否"}</td>
        <td>${row.is_valid === false || row.is_valid === "f" ? "否" : "是"}</td>
        <td>${escapeHtml(Array.isArray(row.columns) ? row.columns.join(", ") : row.columns || "")}</td>
        <td>${escapeHtml(row.indexdef || "")}</td>
        <td>${escapeHtml(row.size || "")}</td>
      </tr>`;
      }).join("")
    : '<tr><td colspan="9">未读取到索引。</td></tr>';
}

function byokStorageKey() {
  const agentRoot = document.querySelector("#agent");
  const sid = (agentRoot && agentRoot.dataset.studentId) || courseMeta.student_id || "student";
  return `dbqo.byok.v1.${sid}`;
}

function isMockLlmStreamMode() {
  const agentRoot = document.querySelector("#agent");
  if (agentRoot && agentRoot.dataset.mockLlmStream === "1") return true;
  return Boolean(courseMeta.mock_llm_stream);
}

function byokProviderCatalog() {
  if (Array.isArray(courseMeta.byok_providers) && courseMeta.byok_providers.length) {
    return courseMeta.byok_providers;
  }
  return [
    { id: "deepseek", label: "DeepSeek 官方", default_model: "deepseek-chat" },
    { id: "dashscope", label: "阿里云百炼 (DashScope)", default_model: "qwen-plus" },
    { id: "zhipu", label: "智谱 GLM", default_model: "glm-4-plus" },
    { id: "siliconflow", label: "硅基流动 (SiliconFlow)", default_model: "deepseek-ai/DeepSeek-V3" },
    { id: "openai", label: "OpenAI 官方", default_model: "gpt-4o-mini" },
    { id: "custom", label: "自定义 OpenAI 兼容 HTTPS", default_model: "" },
  ];
}

function loadByokConfig() {
  const fallback = { provider: "deepseek", model: "deepseek-chat", base_url: "", api_key: "" };
  try {
    const raw = window.localStorage.getItem(byokStorageKey());
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    if (!parsed || typeof parsed !== "object") return fallback;
    return {
      provider: String(parsed.provider || "deepseek"),
      model: String(parsed.model || ""),
      base_url: String(parsed.base_url || ""),
      api_key: String(parsed.api_key || ""),
    };
  } catch (_err) {
    return fallback;
  }
}

function saveByokConfig(cfg) {
  window.localStorage.setItem(byokStorageKey(), JSON.stringify(cfg));
}

function clearByokConfig() {
  window.localStorage.removeItem(byokStorageKey());
}

function updateByokBadgeUI(cfg) {
  const badge = document.querySelector("#agent-byok-badge");
  const summary = document.querySelector("#agent-byok-summary");
  const providers = byokProviderCatalog();
  const matched = providers.find((item) => item.id === cfg.provider) || providers[0];
  if (isMockLlmStreamMode()) {
    if (badge) {
      badge.className = "tag good";
      badge.textContent = cfg.api_key ? `模拟流式 (MOCK · ${matched.label})` : "模拟流式压测模式 (MOCK)";
    }
    if (summary) summary.textContent = "当前处于服务端模拟流式模式，可直接提问验证 SSE 流式对话。";
    return;
  }
  if (cfg.api_key && cfg.api_key.trim()) {
    const modelName = (cfg.model || matched.default_model || "").trim();
    if (badge) {
      badge.className = "tag good";
      badge.textContent = `已配置：${matched.label}${modelName ? ` · ${modelName}` : ""}`;
    }
    if (summary) summary.textContent = "Key 仅保存在当前浏览器 localStorage，绝不落平台数据库。";
  } else {
    if (badge) {
      badge.className = "tag warn";
      badge.textContent = "未配置 API Key（可选）";
    }
    if (summary) summary.textContent = "展开填写个人 API Key 即可启用 AI 助教；未配置不影响实验与评测。";
  }
}

(function initAgentByokPanel() {
  const form = document.querySelector("#agent-byok-form");
  if (!form) return;
  const providerEl = document.querySelector("#byok-provider");
  const modelEl = document.querySelector("#byok-model");
  const customUrlWrap = document.querySelector("#byok-custom-url-wrap");
  const baseUrlEl = document.querySelector("#byok-base-url");
  const apiKeyEl = document.querySelector("#byok-api-key");
  const keyToggleBtn = document.querySelector("#byok-key-toggle");
  const clearBtn = document.querySelector("#byok-clear");
  const statusEl = document.querySelector("#byok-status");
  const headerFeedbackEl = document.querySelector("#byok-header-feedback");
  const detailsEl = document.querySelector("#agent-byok-bar");
  let headerFeedbackTimer = null;

  const flashHeaderFeedback = (msg, isWarn = false) => {
    if (!headerFeedbackEl) return;
    headerFeedbackEl.textContent = msg;
    headerFeedbackEl.classList.toggle("is-warn", Boolean(isWarn));
    headerFeedbackEl.hidden = false;
    if (headerFeedbackTimer) window.clearTimeout(headerFeedbackTimer);
    headerFeedbackTimer = window.setTimeout(() => {
      headerFeedbackEl.hidden = true;
    }, 4500);
  };

  const providers = byokProviderCatalog();
  const findProvider = (id) => providers.find((item) => item.id === id) || providers[0];
  const syncCustomVisibility = (autoFillModel = false) => {
    const providerId = providerEl ? providerEl.value : "deepseek";
    const isCustom = providerId === "custom";
    const preset = findProvider(providerId);
    if (customUrlWrap) customUrlWrap.hidden = !isCustom;
    if (baseUrlEl) {
      baseUrlEl.disabled = !isCustom;
      if (!isCustom) baseUrlEl.value = "";
    }
    if (autoFillModel && modelEl && preset) {
      modelEl.value = preset.default_model || "";
    }
  };

  const initial = loadByokConfig();
  if (providerEl) providerEl.value = initial.provider || "deepseek";
  if (modelEl) modelEl.value = initial.model || findProvider(initial.provider).default_model || "";
  if (baseUrlEl) baseUrlEl.value = initial.provider === "custom" ? (initial.base_url || "") : "";
  if (apiKeyEl) apiKeyEl.value = initial.api_key || "";
  syncCustomVisibility(false);
  updateByokBadgeUI(initial);

  if (keyToggleBtn && apiKeyEl) {
    keyToggleBtn.addEventListener("click", () => {
      const reveal = apiKeyEl.type === "password";
      apiKeyEl.type = reveal ? "text" : "password";
      keyToggleBtn.textContent = reveal ? "隐藏" : "显示";
    });
  }

  if (providerEl) {
    providerEl.addEventListener("change", () => syncCustomVisibility(true));
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    try {
      const provider = providerEl ? providerEl.value : "deepseek";
      const model = (modelEl ? modelEl.value : "").trim() || findProvider(provider).default_model || "";
      const base_url = provider === "custom" ? (baseUrlEl ? baseUrlEl.value : "").trim() : "";
      const api_key = (apiKeyEl ? apiKeyEl.value : "").trim();
      if (provider === "custom") {
        if (!base_url.toLowerCase().startsWith("https://")) {
          if (statusEl) {
            statusEl.classList.add("is-error");
            statusEl.textContent = "保存失败：自定义接口必须以 https:// 开头。";
          }
          flashHeaderFeedback("自定义接口必须以 https:// 开头", true);
          return;
        }
        if (!model) {
          if (statusEl) {
            statusEl.classList.add("is-error");
            statusEl.textContent = "保存失败：自定义接口必须填写模型名称。";
          }
          flashHeaderFeedback("请填写自定义模型名称", true);
          return;
        }
      }
      const next = { provider, model, base_url, api_key };
      saveByokConfig(next);
      updateByokBadgeUI(next);
      if (statusEl) {
        statusEl.classList.remove("is-error");
        statusEl.textContent = api_key
          ? "✓ 已保存到本机浏览器 localStorage（绝不上传平台数据库）。"
          : "已保存服务商与模型，但尚未填写 API Key（请粘贴后再次保存）。";
      }
      if (api_key) {
        flashHeaderFeedback(`✓ 已保存到本机（${findProvider(provider).label}）`, false);
        if (detailsEl) detailsEl.open = false;
      } else {
        flashHeaderFeedback("尚未填写 API Key", true);
      }
    } catch (err) {
      const msg = `保存失败：${err?.message || err}`;
      if (statusEl) {
        statusEl.classList.add("is-error");
        statusEl.textContent = msg;
      }
      flashHeaderFeedback(msg, true);
    }
  });

  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      clearByokConfig();
      const reset = loadByokConfig();
      if (providerEl) providerEl.value = reset.provider;
      if (modelEl) modelEl.value = reset.model;
      if (baseUrlEl) baseUrlEl.value = "";
      if (apiKeyEl) apiKeyEl.value = "";
      syncCustomVisibility(false);
      updateByokBadgeUI(reset);
      if (statusEl) {
        statusEl.classList.remove("is-error");
        statusEl.textContent = "已从本机浏览器清除 API Key。";
      }
      flashHeaderFeedback("已清除本机密钥", true);
    });
  }
})();

function createAssistantStreamingMessage(queryId = "") {
  if (!agentThread) return null;
  const empty = agentThread.querySelector("#agent-empty-state");
  if (empty) empty.remove();
  const node = document.createElement("div");
  node.className = "message assistant streaming";
  if (queryId) node.dataset.queryId = queryId;
  node.innerHTML = "<p>正在连接模型并流式生成回答...</p>";
  agentThread.appendChild(node);
  node.scrollIntoView({ block: "nearest" });
  return node;
}

async function askAgent(button) {
  if (!agentInput || !agentThread) return;
  const prompt = agentInput.value.trim();
  if (!prompt) {
    setLog("请先输入要问调优智能体的问题。");
    return;
  }
  const byok = loadByokConfig();
  const mockMode = isMockLlmStreamMode();
  if (!mockMode && !byok.api_key.trim()) {
    const detailsEl = document.querySelector("#agent-byok-bar");
    const apiKeyEl = document.querySelector("#byok-api-key");
    if (detailsEl) detailsEl.open = true;
    if (apiKeyEl) apiKeyEl.focus();
    appendAgentMessage("assistant", "请先展开上方 **「模型配置 (BYOK)」** 填写您的个人 API Key 再向 AI 助教提问。未配置 AI 助教完全不影响本地调优工作台与官方评测。");
    setLog("请先在上方模型配置栏填写您的 BYOK API Key。");
    return;
  }
  if (!activeAgentConversationId) {
    const created = await createAgentConversation();
    if (!created) return;
  }
  appendAgentMessage("student", prompt);
  agentInput.value = "";
  const original = button.innerHTML;
  button.disabled = true;
  button.textContent = "生成中...";

  const form = new FormData();
  form.append("prompt", prompt);
  form.append("conversation_id", activeAgentConversationId);
  const querySelectEl = document.querySelector("#agent-query-select");
  if (querySelectEl && querySelectEl.value) {
    form.append("query_id", querySelectEl.value);
  }

  const headers = {
    "X-DBQO-LLM-Provider": byok.provider || "deepseek",
    "X-DBQO-LLM-Model": byok.model || "",
  };
  if (byok.provider === "custom" && byok.base_url) {
    headers["X-DBQO-LLM-Base-Url"] = byok.base_url;
  }
  if (byok.api_key) {
    headers["X-DBQO-LLM-Api-Key"] = byok.api_key;
  }

  let streamNode = null;
  let accumulated = "";
  let resolvedQueryId = "";

  try {
    const response = await fetch("/api/agent/ask-stream", { method: "POST", headers, body: form });
    if (!response.ok) {
      let detail = `HTTP ${response.status}`;
      try {
        const errorData = await response.json();
        detail = errorData.detail || errorData.error || detail;
      } catch (_parseError) {
        detail = `HTTP ${response.status}`;
      }
      throw new Error(detail);
    }

    streamNode = createAssistantStreamingMessage();
    const reader = response.body && response.body.getReader ? response.body.getReader() : null;
    if (!reader) {
      throw new Error("当前浏览器不支持流式响应读取。");
    }
    const decoder = new TextDecoder("utf-8");
    let buffer = "";
    let donePayload = null;
    let streamError = "";

    const handleSseBlock = (rawBlock) => {
      const lines = rawBlock.split(/\r?\n/);
      let eventName = "message";
      const dataLines = [];
      for (const line of lines) {
        if (line.startsWith("event:")) {
          eventName = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          dataLines.push(line.slice(5).trim());
        }
      }
      if (!dataLines.length) return;
      let payload = {};
      try {
        payload = JSON.parse(dataLines.join("\n"));
      } catch (_err) {
        return;
      }
      if (eventName === "meta") {
        activeAgentConversationId = payload.conversation_id || activeAgentConversationId;
        resolvedQueryId = payload.query_id || resolvedQueryId;
        if (streamNode && resolvedQueryId) streamNode.dataset.queryId = resolvedQueryId;
        if (payload.context_summary) {
          setAgentRunnerStatus({
            local_runner_available: Boolean(payload.context_summary.local_runner_available),
            workspace_available: Boolean(payload.context_summary.workspace_available),
            workspace_provider: payload.context_summary.workspace_provider || "",
            workspace_container_name: payload.context_summary.workspace_container_name || "",
          });
        }
      } else if (eventName === "delta") {
        accumulated += String(payload.content || "");
        if (streamNode) {
          streamNode.innerHTML = renderAgentMessage(accumulated);
          streamNode.scrollIntoView({ block: "nearest" });
        }
      } else if (eventName === "done") {
        donePayload = payload;
        if (payload.message && !accumulated) accumulated = String(payload.message);
        if (streamNode) {
          streamNode.classList.remove("streaming");
          streamNode.innerHTML = renderAgentMessage(accumulated || "智能体没有返回可显示文本。");
        }
      } else if (eventName === "error") {
        streamError = String(payload.error || "流式响应中断");
      }
    };

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const blocks = buffer.split(/\r?\n\r?\n/);
      buffer = blocks.pop() || "";
      for (const block of blocks) {
        if (block.trim()) handleSseBlock(block);
      }
    }
    if (buffer.trim()) handleSseBlock(buffer);

    if (streamError) {
      if (streamNode) {
        streamNode.classList.remove("streaming");
        streamNode.innerHTML = renderAgentMessage(
          accumulated ? `${accumulated}\n\n> 流式中断：${streamError}` : `智能体暂时未能回复：${streamError}`
        );
      }
      setLog(`智能体回复失败：${streamError}`);
    } else {
      if (streamNode) streamNode.classList.remove("streaming");
      const finalQid = (donePayload && donePayload.query_id) || resolvedQueryId || "";
      await loadAgentConversations(activeAgentConversationId, false);
      setLog(finalQid && finalQid !== "general" ? `调优智能体已流式回复 ${finalQid.toUpperCase()} 的问题。` : "调优智能体已完成流式回复。");
    }
  } catch (error) {
    if (streamNode) {
      streamNode.classList.remove("streaming");
      streamNode.innerHTML = renderAgentMessage(`智能体调用失败：${error.message || error}`);
    } else {
      appendAgentMessage("assistant", `智能体调用失败：${error.message || error}`);
    }
    setLog(`智能体调用失败：${error.message || error}`);
  } finally {
    button.disabled = false;
    button.innerHTML = original;
  }
}

function appendAgentMessage(role, text, queryId = "") {
  if (!agentThread) return;
  const empty = agentThread.querySelector("#agent-empty-state");
  if (empty) empty.remove();
  const node = document.createElement("div");
  node.className = `message ${role === "student" ? "student" : "assistant"}`;
  if (queryId) node.dataset.queryId = queryId;
  if (role === "assistant") {
    node.innerHTML = renderAgentMessage(text);
  } else {
    node.textContent = text;
  }
  agentThread.appendChild(node);
  node.scrollIntoView({ block: "nearest" });
}

function renderAgentConversationList(conversations) {
  if (!agentConversationList) return;
  agentConversationList.innerHTML = conversations.length
    ? conversations.map((conversation) => {
      const conversationId = escapeHtml(conversation.conversation_id);
      const title = escapeHtml(conversation.title || "新会话");
      return `<div class="agent-history-item${conversation.conversation_id === activeAgentConversationId ? " active" : ""}">
        <button class="agent-history-select" type="button" data-conversation-id="${conversationId}">
          <strong>${title}</strong>
          <small>${escapeHtml((conversation.last_query_id || "").toUpperCase())}${conversation.message_count ? ` · ${conversation.message_count} 条消息` : " · 尚未提问"}</small>
        </button>
        <button class="agent-history-delete" type="button" data-action="delete-agent-conversation" data-conversation-id="${conversationId}" title="删除会话" aria-label="删除会话 ${title}">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M9 7V4h6v3M7 7l1 13h8l1-13M10 11v5M14 11v5"/></svg>
        </button>
      </div>`;
    }).join("")
    : '<div class="agent-history-empty">暂无历史会话。点击右上角加号开始一次新对话。</div>';
}

async function loadAgentConversations(preferredId = "", loadSelection = true) {
  if (!agentConversationList) return [];
  try {
    const response = await fetch("/api/agent/conversations");
    const data = await readApiJson(response);
    const conversations = data.conversations || [];
    if (preferredId) activeAgentConversationId = preferredId;
    renderAgentConversationList(conversations);
    const active = conversations.find((row) => row.conversation_id === activeAgentConversationId);
    if (active && agentConversationTitle) agentConversationTitle.textContent = active.title || "新会话";
    if (loadSelection && conversations.length) {
      const selected = conversations.find((row) => row.conversation_id === activeAgentConversationId) || conversations[0];
      await selectAgentConversation(selected.conversation_id);
    }
    return conversations;
  } catch (error) {
    agentConversationList.innerHTML = `<div class="agent-history-empty">读取历史失败：${escapeHtml(error.message || error)}</div>`;
    return [];
  }
}

async function createAgentConversation(button = null) {
  const original = button ? button.innerHTML : "";
  if (button) button.disabled = true;
  try {
    const response = await fetch("/api/agent/conversations", { method: "POST" });
    const data = await readApiJson(response);
    activeAgentConversationId = data.conversation.conversation_id;
    await loadAgentConversations(activeAgentConversationId, true);
    if (agentInput) agentInput.focus();
    return data.conversation;
  } catch (error) {
    setLog(`新建智能体会话失败：${error.message || error}`);
    return null;
  } finally {
    if (button) {
      button.disabled = false;
      button.innerHTML = original;
    }
  }
}

async function selectAgentConversation(conversationId) {
  if (!agentThread || !conversationId) return;
  const response = await fetch(`/api/agent/conversations/${encodeURIComponent(conversationId)}`);
  const data = await readApiJson(response);
  activeAgentConversationId = conversationId;
  if (agentConversationTitle) agentConversationTitle.textContent = data.conversation.title || "新会话";
  agentThread.innerHTML = "";
  const messages = data.messages || [];
  if (!messages.length) {
    agentThread.innerHTML = '<div class="agent-empty-state" id="agent-empty-state"><strong>这是一个新会话</strong><p id="agent-runner-intro">可直接自由提问任意 PostgreSQL 调优概念、跨题对比，或在下方选择关联题目结合本机实测计划分析。</p></div>';
  } else {
    messages.forEach((message) => appendAgentMessage(message.role, message.content, message.query_id));
  }
  renderAgentConversationList((await loadAgentConversations("", false)) || []);
}

function resetAgentConversationView() {
  activeAgentConversationId = "";
  if (agentConversationTitle) agentConversationTitle.textContent = "新会话";
  if (agentThread) {
    agentThread.innerHTML = '<div class="agent-empty-state" id="agent-empty-state"><strong>欢迎向 PostgreSQL 17 调优助教自由提问</strong><p id="agent-runner-intro">支持任意数据库概念、跨题对比或本机执行计划诊断，无需强制写查询编号。</p></div>';
  }
}

async function deleteAgentConversation(conversationId) {
  if (!conversationId || !window.confirm("确定删除这个会话及其全部消息吗？")) return;
  try {
    const response = await fetch(`/api/agent/conversations/${encodeURIComponent(conversationId)}`, { method: "DELETE" });
    await readApiJson(response);
    if (activeAgentConversationId === conversationId) resetAgentConversationView();
    const conversations = await loadAgentConversations("", true);
    if (!conversations.length) resetAgentConversationView();
    setLog("智能体会话已删除。");
  } catch (error) {
    setLog(`删除智能体会话失败：${error.message || error}`);
  }
}

if (agentConversationList) {
  agentConversationList.addEventListener("click", async (event) => {
    const deleteButton = event.target.closest('[data-action="delete-agent-conversation"]');
    if (deleteButton) {
      event.preventDefault();
      event.stopPropagation();
      await deleteAgentConversation(deleteButton.dataset.conversationId);
      return;
    }
    const target = event.target.closest("[data-conversation-id]");
    if (target) await selectAgentConversation(target.dataset.conversationId);
  });
}

function renderAgentInlineMarkdown(value) {
  const codeSpans = [];
  const tokenized = String(value || "").replace(/`([^`\n]+)`/g, (_match, code) => {
    const token = `@@DBQO_CODE_${codeSpans.length}@@`;
    codeSpans.push(`<code>${escapeHtml(code)}</code>`);
    return token;
  });
  let rendered = escapeHtml(tokenized)
    .replace(/\*\*([^*\n]+)\*\*/g, "<strong>$1</strong>")
    .replace(/~~([^~\n]+)~~/g, "<del>$1</del>")
    .replace(/(^|[\s(（])\*([^*\n]+)\*(?=$|[\s,，。；;！!？?)）])/g, "$1<em>$2</em>");
  codeSpans.forEach((span, index) => {
    rendered = rendered.split(`@@DBQO_CODE_${index}@@`).join(span);
  });
  return rendered;
}

function renderAgentMessage(text) {
  const lines = String(text || "").replace(/\r\n?/g, "\n").split("\n");
  const output = [];
  let paragraph = [];
  let listType = "";
  let listItems = [];
  let codeLines = [];
  let inCodeFence = false;

  const flushParagraph = () => {
    if (!paragraph.length) return;
    output.push(`<p>${paragraph.map(renderAgentInlineMarkdown).join("<br>")}</p>`);
    paragraph = [];
  };
  const flushList = () => {
    if (!listItems.length) return;
    output.push(`<${listType}>${listItems.map((item) => `<li>${renderAgentInlineMarkdown(item)}</li>`).join("")}</${listType}>`);
    listType = "";
    listItems = [];
  };
  const flushCode = () => {
    output.push(`<pre><code>${escapeHtml(codeLines.join("\n"))}</code></pre>`);
    codeLines = [];
  };

  lines.forEach((rawLine) => {
    const trimmed = rawLine.trim();
    if (/^```/.test(trimmed)) {
      flushParagraph();
      flushList();
      if (inCodeFence) flushCode();
      inCodeFence = !inCodeFence;
      return;
    }
    if (inCodeFence) {
      codeLines.push(rawLine);
      return;
    }
    if (!trimmed) {
      flushParagraph();
      flushList();
      return;
    }

    const heading = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (heading) {
      flushParagraph();
      flushList();
      const level = Math.min(4, heading[1].length + 1);
      output.push(`<h${level}>${renderAgentInlineMarkdown(heading[2])}</h${level}>`);
      return;
    }
    if (/^([-*_])(?:\s*\1){2,}$/.test(trimmed)) {
      flushParagraph();
      flushList();
      output.push("<hr>");
      return;
    }

    const unordered = rawLine.match(/^\s*[-*+]\s+(.+)$/);
    const ordered = rawLine.match(/^\s*\d+[.)]\s+(.+)$/);
    if (unordered || ordered) {
      flushParagraph();
      const nextType = ordered ? "ol" : "ul";
      if (listType && listType !== nextType) flushList();
      listType = nextType;
      listItems.push((ordered || unordered)[1]);
      return;
    }

    const quote = rawLine.match(/^\s*>\s?(.*)$/);
    if (quote) {
      flushParagraph();
      flushList();
      output.push(`<blockquote>${renderAgentInlineMarkdown(quote[1])}</blockquote>`);
      return;
    }

    flushList();
    paragraph.push(trimmed);
  });

  flushParagraph();
  flushList();
  if (inCodeFence || codeLines.length) flushCode();
  return output.join("") || "<p>智能体没有返回可显示文本。</p>";
}

function submissionResultDetail(data, label) {
  if (data.status === "queued_official_judge") return data.message || `${label}已进入单线程官方评测队列。`;
  if (data.status === "pending_official_judge") return data.message || `${label}已记录，等待独立官方评测。`;
  if (data.status === "pending_baseline") return data.message || `${label}已记录，等待教师校准官方基线。`;
  if (data.best_updated) {
    const timing = data.candidate_tuned_seconds == null ? "" : `，官方中位耗时 ${Number(data.candidate_tuned_seconds).toFixed(3)} 秒`;
    return `${label}已通过官方评测并刷新历史最佳。候选得分 ${Number(data.query_score).toFixed(2)}${timing}，提交编号 ${data.submission_id}。`;
  }
  if (data.historical_best_retained) {
    const timing = data.candidate_tuned_seconds == null ? "" : `，官方中位耗时 ${Number(data.candidate_tuned_seconds).toFixed(3)} 秒`;
    return `${label}已完成官方评测并保留为提交记录，但未超过历史最佳。候选得分 ${Number(data.query_score).toFixed(2)}${timing}，历史最佳 ${Number(data.historical_best_score).toFixed(2)}。`;
  }
  return data.submission_id ? `${label}已提交，提交编号 ${data.submission_id}。` : `${label}提交成功。`;
}

function showSubmissionDialog(success, title, detail) {
  if (!submissionDialog) return;
  submissionDialog.classList.toggle("success", Boolean(success));
  submissionDialog.classList.toggle("failure", !success);
  if (submissionDialogTitle) submissionDialogTitle.textContent = title;
  if (submissionDialogDetail) submissionDialogDetail.textContent = detail;
  if (submissionDialogState) submissionDialogState.textContent = success ? "成功" : "失败";
  if (typeof submissionDialog.showModal === "function") submissionDialog.showModal();
  else submissionDialog.setAttribute("open", "");
}

async function refreshManifestDraftFromLocal(button) {
  const original = button?.innerHTML || "";
  if (button) {
    button.disabled = true;
    button.textContent = "正在读取本机状态...";
  }
  try {
    if (!workspaceExecutionAvailable || localRunnerIdentityMismatch) {
      throw new Error("请先连接与当前学号一致的本地 PostgreSQL 容器，再更新调优清单。");
    }
    const database = activeTpchDatabase();
    // This request is intentionally made at the instant the student clicks
    // “同步本地状态到提交草稿”. It is a live catalog snapshot, not the browser's
    // historical create/drop action list, so an index deleted locally is absent
    // from the server-side draft immediately.
    const snapshot = await localRunnerJson(`/api/v1/catalog?database=${encodeURIComponent(database)}`);
    if (String(snapshot?.workspace?.student_id || "") !== String(localRunnerStudentId || "")) {
      throw new Error("本地连接器身份与当前登录学号不一致，已拒绝更新调优清单。");
    }
    if (String(snapshot?.database || "") !== database) {
      throw new Error("本地连接器返回的数据库与当前查询不匹配。");
    }
    if (!Object.prototype.hasOwnProperty.call(snapshot || {}, "config_text")) {
      throw new Error("本地连接器版本过旧，无法读取当前 PostgreSQL 配置。请在“手动操作”中下载最新版，关闭旧连接器后重新启动，再更新调优清单。");
    }
    const form = new FormData();
    form.append("query_id", selectedQuery);
    form.append("rewrite_sql", getQuerySql().trim());
    form.append("snapshot_json", JSON.stringify(snapshot));
    if (button) button.textContent = "正在同步草稿...";
    const response = await fetch("/api/manifest/refresh-from-local", { method: "POST", body: form });
    const data = await readApiJson(response);
    if (data.saved) {
      if (manifestText) manifestText.value = String(data.text || "");
      manifestSyncedByQuery[selectedQuery] = Boolean(data.synced_from_local !== false);
      syncSubmitButtonGate();
      updateSubmitSummaryCards();
      const snapshotInfo = data.snapshot || {};
      const detail = `已从本地 PostgreSQL 实时读取 ${snapshotInfo.indexes || 0} 个学生索引、${snapshotInfo.statistics || 0} 个扩展统计信息${snapshotInfo.has_rewrite ? "和当前 SQL 改写" : ""}。`;
      updateManifestStatus(`${queryDisplayLabel(selectedQuery)} 草稿已同步`, data.message || detail, "valid");
      showSubmissionDialog(true, "提交草稿已同步", `${detail} 已删除的索引不会保留。请核对摘要后点击「提交当前查询到官方评测」。`);
      setLog(`${queryDisplayLabel(selectedQuery)} 已同步本地 PostgreSQL 实时状态到提交草稿；尚未进入官方评测队列。`);
    } else {
      const detail = (data.errors || [data.error || "无法保存调优清单"]).join("；");
      showSubmissionDialog(false, "同步提交草稿失败", detail);
      setLog(`同步提交草稿失败：${detail}`);
    }
  } catch (error) {
    showSubmissionDialog(false, "同步提交草稿失败", String(error));
    setLog(`同步提交草稿失败：${error}`);
  } finally {
    if (button) {
      button.disabled = false;
      button.innerHTML = original;
    }
  }
}

async function loadManifestDraft(queryId = selectedQuery) {
  if (!manifestText) return null;
  if (queryId === selectedQuery) {
    updateManifestStatus(`${queryDisplayLabel(queryId)} 调优清单加载中`, "正在读取该查询独立保存的服务器草稿。", "");
  }
  try {
    const response = await fetch(`/api/manifest/current?query_id=${encodeURIComponent(queryId)}`);
    const data = await readApiJson(response);
    if (queryId !== selectedQuery) return data;
    manifestText.value = String(data.text || "");
    manifestSyncedByQuery[queryId] = Boolean(data.synced_from_local);
    syncSubmitButtonGate();
    updateSubmitSummaryCards();
    if (data.draft && data.synced_from_local) {
      updateManifestStatus(`${queryDisplayLabel(queryId)} 已同步本地容器草稿`, data.updated_at ? `最近同步：${data.updated_at}（只读清单已就绪，可正式提交）` : "只读清单已就绪，可正式提交。", "valid");
    } else if (data.draft) {
      updateManifestStatus(`${queryDisplayLabel(queryId)} 需要重新从本地同步`, "请先点击「同步本地状态到提交草稿」自动生成最新只读清单后再提交。", "");
    } else {
      updateManifestStatus(`${queryDisplayLabel(queryId)} 尚未同步提交草稿`, "请先在 ②～⑤ 页签完成本地调优，再点击「同步本地状态到提交草稿」自动生成清单。", "");
    }
    return data;
  } catch (error) {
    setLog(`读取调优清单草稿失败：${error.message || error}`);
    return null;
  }
}

let judgeTaskPollTimer = null;
function renderJudgeTask(task) {
  const output = document.querySelector("#judge-task-status");
  if (!output) return;
  if (!task) {
    output.textContent = "当前查询尚未进入官方评测队列。";
    return;
  }
  const labels = { queued: "排队中", running: "评测中", succeeded: "已完成", failed: "评测失败" };
  output.textContent = `官方评测：${labels[task.status] || task.status} · ${task.progress_percent || 0}% · ${task.phase || ""}。${task.notes || task.error || ""}`;
}

async function loadJudgeTask(queryId = selectedQuery) {
  const output = document.querySelector("#judge-task-status");
  if (!output) return null;
  try {
    const response = await fetch(`/api/judge/tasks/current?query_id=${encodeURIComponent(queryId)}`);
    const data = await readApiJson(response);
    if (queryId !== selectedQuery) return data;
    renderJudgeTask(data.task || null);
    if (["queued", "running"].includes(String(data.task?.status || "")) && !judgeTaskPollTimer) {
      judgeTaskPollTimer = window.setTimeout(() => {
        judgeTaskPollTimer = null;
        loadJudgeTask(queryId);
      }, 2500);
    }
    return data;
  } catch (error) {
    output.textContent = `读取官方评测状态失败：${error.message || error}`;
    return null;
  }
}

async function submitCurrentQuery(button) {
  const original = button ? button.innerHTML : "";
  let cooldownSeconds = 0;
  if (button) {
    button.disabled = true;
    button.textContent = "提交中...";
  }
  const form = new FormData();
  form.append("query_id", selectedQuery);
  try {
    const response = await fetch("/api/manifest/submit-current-query", { method: "POST", body: form });
    const data = await readApiJson(response);
    cooldownSeconds = Number(data.retry_after_seconds || 0);
    if (data.generated_manifest && manifestText) {
      manifestText.value = data.generated_manifest;
    }
    const label = `${selectedQuery.toUpperCase()} 方案`;
    const pendingOfficial = ["pending_baseline", "pending_official_judge", "queued_official_judge"].includes(data.status);
    if (manifestStatus) {
      updateManifestStatus(
        data.accepted ? (pendingOfficial ? `${label}已提交，等待官方评测` : `${label}提交已接受`) : `${label}提交被阻止`,
        data.accepted ? (pendingOfficial ? data.message : data.submission_id) : (data.errors || [data.error || "提交失败"]).join("; "),
        data.accepted ? "valid" : "invalid",
      );
    }
    showSubmissionDialog(
      Boolean(data.accepted),
      data.accepted ? `${label}提交成功` : `${label}提交失败`,
      data.accepted ? submissionResultDetail(data, label) : (data.errors || [data.error || "提交失败"]).join("；"),
    );
    if (data.accepted && pendingOfficial) loadJudgeTask(selectedQuery);
    setLog(data.accepted ? (pendingOfficial ? `${label}已提交，等待独立官方评测：${data.submission_id}` : `${label}一键提交已接受：${data.submission_id}`) : `${label}一键提交被阻止：${(data.errors || [data.error || "提交失败"]).join("; ")}`);
  } catch (error) {
    if (manifestStatus) updateManifestStatus("请求失败", String(error), "invalid");
    showSubmissionDialog(false, `${selectedQuery.toUpperCase()} 方案提交失败`, String(error));
    setLog(`一键提交失败：${error}`);
  } finally {
    if (button) {
      applyOfficialSubmitCooldown(button, original, cooldownSeconds);
    }
  }
}

async function validateManifest(submit) {
  if (!manifestText) {
    setLog("请进入“调优清单”页面编辑、校验或提交 manifest。");
    return;
  }
  const endpoint = submit === "query" ? "/api/manifest/submit-query" : submit ? "/api/manifest/submit" : "/api/manifest/validate";
  const form = new FormData();
  form.append("text", manifestText.value);
  if (submit === "query") form.append("query_id", selectedQuery);
  const button = document.querySelector(`[data-action="${submit === "query" ? "submit-query" : submit ? "submit" : "validate"}"]`);
  const original = button ? button.innerHTML : "";
  let cooldownSeconds = 0;
  if (button) {
    button.disabled = true;
    button.textContent = submit ? "提交中..." : "校验中...";
  }
  updateManifestStatus("正在校验调优清单", "服务器正在执行策略校验。", "");
  try {
    const response = await fetch(endpoint, { method: "POST", body: form });
    if (response.status === 401) {
      updateManifestStatus("需要登录", "请先以学生账号登录后再校验或提交。", "invalid");
      setLog("调优清单操作前需要登录。");
      return;
    }
    const data = await response.json();
    cooldownSeconds = Number(data.retry_after_seconds || 0);
    if (submit) {
      const label = submit === "query" ? `${selectedQuery.toUpperCase()} 方案` : "清单";
      const pendingOfficial = ["pending_baseline", "pending_official_judge", "queued_official_judge"].includes(data.status);
      updateManifestStatus(
        data.accepted ? (pendingOfficial ? `${label}已提交，等待官方评测` : `${label}提交已接受`) : `${label}提交被阻止`,
        data.accepted ? (pendingOfficial ? data.message : data.submission_id) : data.errors.join("; "),
        data.accepted ? "valid" : "invalid",
      );
      showSubmissionDialog(
        Boolean(data.accepted),
        data.accepted ? `${label}提交成功` : `${label}提交失败`,
        data.accepted ? submissionResultDetail(data, label) : (data.errors || [data.error || "提交失败"]).join("；"),
      );
      if (data.accepted && pendingOfficial) loadJudgeTask(selectedQuery);
      setLog(data.accepted ? (pendingOfficial ? `${label}已提交，等待独立官方评测：${data.submission_id}` : `${label}提交已接受：${data.submission_id}`) : `${label}提交被阻止：${data.errors.join("; ")}`);
    } else {
      updateManifestStatus(data.valid ? "调优清单有效" : "调优清单无效", data.valid ? "可以继续运行 EXPLAIN ANALYZE 或提交。" : data.errors.join("; "), data.valid ? "valid" : "invalid");
      setLog(data.valid ? "调优清单通过当前 SQL 策略校验。" : `调优清单无效：${data.errors.join("; ")}`);
    }
  } catch (error) {
    updateManifestStatus("请求失败", String(error), "invalid");
    if (submit) showSubmissionDialog(false, "方案提交失败", String(error));
    setLog(`请求失败：${error}`);
  } finally {
    if (button) {
      applyOfficialSubmitCooldown(button, original, cooldownSeconds);
    }
  }
}

function applyOfficialSubmitCooldown(button, original, seconds) {
  const remaining = Math.max(0, Math.ceil(Number(seconds) || 0));
  if (!remaining) {
    button.disabled = false;
    button.innerHTML = original;
    return;
  }
  const deadline = Date.now() + remaining * 1000;
  const tick = () => {
    const left = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    if (!left) {
      button.disabled = false;
      button.innerHTML = original;
      return;
    }
    button.disabled = true;
    button.textContent = `提交限频 ${Math.ceil(left / 60)} 分钟`;
    window.setTimeout(tick, 1000);
  };
  tick();
}

configureLocalConnectorOnboarding();
restoreLocalRunnerAddressInput();
try {
  const savedTab = window.sessionStorage.getItem(workspaceTabStorageKey) || "diagnostics";
  switchWorkspaceTab(savedTab);
} catch (_error) {
  switchWorkspaceTab("diagnostics");
}
// The HTML starts with canonical Q4 for a no-JavaScript preview. Replace it
// once the browser-session draft has been restored so a refresh cannot make a
// staged Q4 look like the original query or execute the wrong SQL.
setQuerySql(querySqlFor(selectedQuery));
restoreExecutionPlan();
renderPlanHistoryBar();
updateSubmitSummaryCards();
syncSubmitButtonGate();
loadManifestDraft(selectedQuery);
loadJudgeTask(selectedQuery);
document.querySelector('a[href="/logout"]')?.addEventListener("click", clearExecutionPlanOnLogout);
loadWorkspaceStatus().then(() => {
  if (workspaceExecutionAvailable) {
    loadTuningTask();
    loadCatalog(true);
    loadStatisticsCatalog(true);
    loadStatisticsWriteTables(true);
    return loadTuningStatus();
  }
  return null;
});
loadAgentConversations();

document.addEventListener("click", (event) => {
  const quickBtn = event.target.closest("[data-agent-prompt]");
  if (!quickBtn || !agentInput) return;
  const preset = quickBtn.getAttribute("data-agent-prompt") || "";
  if (!preset) return;
  agentInput.value = preset;
  agentInput.focus();
});

function syncSubmitButtonGate() {
  const submitBtn = document.querySelector('[data-action="submit-query"]');
  if (!submitBtn) return;
  const ready = Boolean(manifestSyncedByQuery[selectedQuery]);
  submitBtn.disabled = !ready;
  submitBtn.title = ready
    ? "将当前由本地容器同步生成的只读调优清单提交到官方评测队列"
    : "请先在 ②～⑤ 页签完成调优并点击「同步本地状态到提交草稿」生成清单后再提交";
}

function updateManifestStatus(title, detail, state) {
  if (!manifestStatus) return;
  manifestStatus.classList.remove("valid", "invalid");
  if (state) manifestStatus.classList.add(state);
  const titleEl = manifestStatus.querySelector("strong");
  const detailEl = manifestStatus.querySelector("small");
  if (titleEl) titleEl.textContent = title;
  if (detailEl) detailEl.textContent = detail;
}
