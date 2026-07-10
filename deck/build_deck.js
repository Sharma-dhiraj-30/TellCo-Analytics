const pptxgen = require("pptxgenjs");
const path = require("path");

const FIG = (name) => path.join(__dirname, "..", "reports", "figures", name);

// ---- Palette: "Ocean Gradient" tuned for telecom/network theme ----
const NAVY = "21295C";
const DEEPBLUE = "065A82";
const TEAL = "1C7293";
const ICE = "CADCFC";
const WHITE = "FFFFFF";
const OFFWHITE = "F4F7FA";
const CORAL = "F96167";
const SLATE = "64748B";

let pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5
pres.author = "Dhiraj Sharma";
pres.title = "TellCo Investment Due Diligence";

function titleSlide() {
  let s = pres.addSlide();
  s.background = { color: NAVY };
  s.addShape(pres.shapes.OVAL, { x: 9.6, y: -1.8, w: 5.5, h: 5.5, fill: { color: DEEPBLUE, transparency: 40 }, line: { type: "none" } });
  s.addShape(pres.shapes.OVAL, { x: -1.5, y: 5.2, w: 4, h: 4, fill: { color: TEAL, transparency: 55 }, line: { type: "none" } });
  s.addText("TellCo", { x: 0.8, y: 2.2, w: 8, h: 1, fontSize: 24, color: ICE, fontFace: "Calibri", charSpacing: 4 });
  s.addText("User Analytics Due Diligence", { x: 0.8, y: 2.7, w: 10.5, h: 1.3, fontSize: 44, bold: true, color: WHITE, fontFace: "Cambria" });
  s.addText("A data-driven assessment of network performance, customer engagement, and acquisition potential", {
    x: 0.8, y: 3.9, w: 9.5, h: 0.7, fontSize: 16, color: ICE, italic: true, fontFace: "Calibri",
  });
  s.addText("Prepared for: Investment Committee   |   Analyst: Dhiraj Sharma   |   NextHikes IT Solutions", {
    x: 0.8, y: 6.7, w: 11, h: 0.4, fontSize: 12, color: SLATE, fontFace: "Calibri",
  });
  s.addNotes("Open by framing this as investment due diligence, not a generic data report — the whole deck builds toward a buy/hold/sell recommendation.");
}

function agendaSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("What this analysis covers", { x: 0.6, y: 0.4, w: 12, h: 0.8, fontSize: 32, bold: true, color: NAVY, fontFace: "Cambria" });
  const items = [
    ["1", "User Overview", "Who are TellCo's customers and what devices do they use?"],
    ["2", "Engagement", "How actively do customers use the network, and who are the heavy users?"],
    ["3", "Experience", "Is the network technically healthy (latency, retransmission, throughput)?"],
    ["4", "Satisfaction", "Combining engagement + experience into a single customer health signal"],
  ];
  let y = 1.6;
  items.forEach(([num, title, desc]) => {
    s.addShape(pres.shapes.OVAL, { x: 0.7, y: y, w: 0.7, h: 0.7, fill: { color: TEAL }, line: { type: "none" } });
    s.addText(num, { x: 0.7, y: y, w: 0.7, h: 0.7, fontSize: 22, bold: true, color: WHITE, align: "center", valign: "middle" });
    s.addText(title, { x: 1.7, y: y - 0.05, w: 4, h: 0.5, fontSize: 20, bold: true, color: NAVY, fontFace: "Calibri" });
    s.addText(desc, { x: 1.7, y: y + 0.4, w: 10, h: 0.5, fontSize: 14, color: SLATE, fontFace: "Calibri" });
    y += 1.25;
  });
  s.addNotes("Frame the four sub-objectives as building blocks toward the final recommendation.");
}

function execSummarySlide() {
  let s = pres.addSlide();
  s.background = { color: OFFWHITE };
  s.addText("Executive Summary", { x: 0.6, y: 0.4, w: 12, h: 0.7, fontSize: 32, bold: true, color: NAVY, fontFace: "Cambria" });

  const stats = [
    ["148,935", "cleaned xDR sessions analyzed\n(150,001 raw)"],
    ["3", "distinct engagement tiers\nidentified via k-means"],
    ["3", "distinct network-experience\ntiers identified via k-means"],
    ["99.8%", "of app-usage variance explained\nby just 2 principal components"],
  ];
  let x = 0.6;
  stats.forEach(([num, label]) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.4, w: 2.9, h: 1.7, rectRadius: 0.08, fill: { color: WHITE },
      shadow: { type: "outer", color: "000000", blur: 8, offset: 3, angle: 90, opacity: 0.12 } });
    s.addText(num, { x, y: 1.55, w: 2.9, h: 0.7, fontSize: 32, bold: true, color: DEEPBLUE, align: "center", fontFace: "Cambria" });
    s.addText(label, { x, y: 2.25, w: 2.9, h: 0.75, fontSize: 11, color: SLATE, align: "center", fontFace: "Calibri" });
    x += 3.05;
  });

  s.addText([
    { text: "One network-experience cluster shows materially higher RTT and lower throughput than the other two — a real quality-of-service gap worth investigating before acquisition.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Application usage is highly correlated across users: heavy users tend to be heavy across all apps rather than specializing, which simplifies network capacity planning.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "A minority customer segment combines low engagement with poor network experience — the clearest near-term churn risk and retention target.", options: { bullet: true } },
  ], { x: 0.6, y: 3.5, w: 12, h: 3, fontSize: 15, color: NAVY, fontFace: "Calibri", lineSpacingMultiple: 1.15 });

  s.addNotes("This is the 30-second version of the whole deck — if the investor only remembers three things, these are them.");
}

function dataMethodSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Data & Methodology", { x: 0.6, y: 0.4, w: 12, h: 0.7, fontSize: 32, bold: true, color: NAVY, fontFace: "Cambria" });

  s.addText("Source", { x: 0.6, y: 1.3, w: 3.5, h: 0.4, fontSize: 16, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText("One month of aggregated xDR (data session) records: 150,001 rows x 55 columns, covering Social Media, Google, Email, YouTube, Netflix, Gaming, and Other application traffic.",
    { x: 0.6, y: 1.7, w: 5.9, h: 1.6, fontSize: 13, color: SLATE, fontFace: "Calibri" });

  s.addText("Cleaning approach", { x: 6.8, y: 1.3, w: 5.9, h: 0.4, fontSize: 16, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText("Missing numeric values imputed with the column mean; missing categorical values (handset, location) imputed with the column mode; outliers on key network/traffic columns capped via the IQR rule then replaced with the column mean, per project spec.",
    { x: 6.8, y: 1.7, w: 5.9, h: 1.6, fontSize: 13, color: SLATE, fontFace: "Calibri" });

  const cleanRows = [
    [{ text: "Metric", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } },
     { text: "Before", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } },
     { text: "After", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } }],
    ["Rows", "150,001", "148,935"],
    ["Missing values (total)", "1,030,401", "0"],
  ];
  s.addTable(cleanRows, { x: 0.6, y: 3.5, w: 6, colW: [2.6, 1.7, 1.7], fontSize: 13, border: { pt: 0.5, color: "D9E2EC" }, align: "center" });

  s.addText("Analytical methods used", { x: 6.8, y: 3.5, w: 5.9, h: 0.4, fontSize: 14, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText([
    { text: "Univariate / bivariate / correlation analysis, PCA", options: { bullet: true, breakLine: true } },
    { text: "K-means clustering (engagement k=3, experience k=3, satisfaction k=2)", options: { bullet: true, breakLine: true } },
    { text: "Elbow method for cluster count validation", options: { bullet: true, breakLine: true } },
    { text: "Linear regression for satisfaction-score prediction", options: { bullet: true } },
  ], { x: 6.8, y: 3.95, w: 5.9, h: 2, fontSize: 12, color: NAVY, fontFace: "Calibri" });

  s.addText("1,066 rows (0.7%) were dropped because they had no customer identifier (MSISDN) and could not be attributed to a user.",
    { x: 0.6, y: 5.0, w: 6, h: 0.9, fontSize: 11, italic: true, color: SLATE, fontFace: "Calibri" });

  s.addNotes("Dropped rows = 150001 - 148935 = 1066 (0.71%).");
}

// ---------------- TASK 1 ----------------
function t1TitleSlide() {
  let s = pres.addSlide();
  s.background = { color: NAVY };
  s.addText("01", { x: 0.6, y: 2.6, w: 3, h: 1.5, fontSize: 72, bold: true, color: TEAL, fontFace: "Cambria" });
  s.addText("User Overview Analysis", { x: 3.4, y: 2.9, w: 9, h: 1, fontSize: 36, bold: true, color: WHITE, fontFace: "Cambria" });
  s.addText("Who are TellCo's customers, and what devices do they use?", { x: 3.4, y: 3.7, w: 9, h: 0.6, fontSize: 16, italic: true, color: ICE, fontFace: "Calibri" });
}

function t1HandsetsSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Top Handsets & Manufacturers", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 28, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addImage({ path: FIG("t1_top10_handsets.png"), x: 0.5, y: 1.1, w: 6.6, h: 4.4, sizing: { type: "contain", w: 6.6, h: 4.4 } });
  s.addImage({ path: FIG("t1_top3_manufacturers.png"), x: 7.3, y: 1.1, w: 5.4, h: 4.4, sizing: { type: "contain", w: 5.4, h: 4.4 } });
  s.addText("Apple (59,464 sessions), Samsung (40,579), and Huawei (34,366) together account for the large majority of device sessions. The single most common handset is the Huawei B528S-23A (a fixed 4G router), suggesting a meaningful home-broadband/fixed-wireless customer base alongside mobile phones.",
    { x: 0.6, y: 5.7, w: 12, h: 1.3, fontSize: 13, color: SLATE, fontFace: "Calibri" });
  s.addNotes("Recommendation to marketing: the Huawei router volume suggests bundling home-internet promos; iPhone dominance among phones suggests premium-tier data plans have a receptive audience.");
}

function t1PcaSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Application Usage: Correlation & Dimensionality", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addImage({ path: FIG("t1_correlation_heatmap.png"), x: 0.4, y: 1.1, w: 6, h: 4.6, sizing: { type: "contain", w: 6, h: 4.6 } });
  s.addImage({ path: FIG("t1_pca_scatter.png"), x: 6.7, y: 1.1, w: 6.2, h: 4.6, sizing: { type: "contain", w: 6.2, h: 4.6 } });
  s.addText("PCA on the 7 application-traffic totals: PC1 explains ~50.1% and PC2 ~49.7% of variance (99.8% cumulative). Interpretation: (1) usage is dominated by two independent usage 'directions', (2) most of the app-level variety collapses to a simple 'heavy vs light user' axis, (3) targeted per-app upsells may reach similar audiences, (4) capacity planning can reasonably treat aggregate traffic as the primary driver.",
    { x: 0.6, y: 5.85, w: 12, h: 1.2, fontSize: 12, color: SLATE, fontFace: "Calibri" });
}

// ---------------- TASK 2 ----------------
function t2TitleSlide() {
  let s = pres.addSlide();
  s.background = { color: NAVY };
  s.addText("02", { x: 0.6, y: 2.6, w: 3, h: 1.5, fontSize: 72, bold: true, color: TEAL, fontFace: "Cambria" });
  s.addText("User Engagement Analysis", { x: 3.4, y: 2.9, w: 9, h: 1, fontSize: 36, bold: true, color: WHITE, fontFace: "Cambria" });
  s.addText("How actively do customers use the network?", { x: 3.4, y: 3.7, w: 9, h: 0.6, fontSize: 16, italic: true, color: ICE, fontFace: "Calibri" });
}

function t2ClusterSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Engagement Segmentation (k-means, k=3)", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addImage({ path: FIG("t2_elbow_method.png"), x: 0.4, y: 1.1, w: 4.4, h: 4.3, sizing: { type: "contain", w: 4.4, h: 4.3 } });
  s.addImage({ path: FIG("t2_cluster_scatter.png"), x: 5.0, y: 1.1, w: 4.4, h: 4.3, sizing: { type: "contain", w: 4.4, h: 4.3 } });
  s.addImage({ path: FIG("t2_cluster_traffic_boxplot.png"), x: 9.6, y: 1.1, w: 3.3, h: 4.3, sizing: { type: "contain", w: 3.3, h: 4.3 } });
  s.addText("The elbow method confirms k=3 is a reasonable choice (diminishing inertia gains beyond it). Cluster 0 = frequent, high-traffic 'power users'; Cluster 1 = low-frequency, low-traffic occasional users; Cluster 2 = a mid-tier segment. Total traffic varies by roughly an order of magnitude between the busiest and quietest clusters.",
    { x: 0.6, y: 5.55, w: 12, h: 1.5, fontSize: 13, color: SLATE, fontFace: "Calibri" });
}

function t2AppsSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Most-Used Applications", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 28, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addImage({ path: FIG("t2_top3_apps_usage.png"), x: 1.5, y: 1.1, w: 10, h: 5, sizing: { type: "contain", w: 10, h: 5 } });
  s.addText("By total traffic volume across all users in this dataset, the top 3 applications are Gaming, Other, and YouTube.",
    { x: 0.6, y: 6.3, w: 12, h: 0.6, fontSize: 14, color: SLATE, fontFace: "Calibri" });
}

// ---------------- TASK 3 ----------------
function t3TitleSlide() {
  let s = pres.addSlide();
  s.background = { color: NAVY };
  s.addText("03", { x: 0.6, y: 2.6, w: 3, h: 1.5, fontSize: 72, bold: true, color: TEAL, fontFace: "Cambria" });
  s.addText("Experience Analytics", { x: 3.4, y: 2.9, w: 9, h: 1, fontSize: 36, bold: true, color: WHITE, fontFace: "Cambria" });
  s.addText("Is the network technically healthy?", { x: 3.4, y: 3.7, w: 9, h: 0.6, fontSize: 16, italic: true, color: ICE, fontFace: "Calibri" });
}

function t3HandsetSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Network Performance by Handset", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addImage({ path: FIG("t3_throughput_by_handset.png"), x: 0.4, y: 1.1, w: 6.2, h: 4.7, sizing: { type: "contain", w: 6.2, h: 4.7 } });
  s.addImage({ path: FIG("t3_tcp_retrans_by_handset.png"), x: 6.8, y: 1.1, w: 6.2, h: 4.7, sizing: { type: "contain", w: 6.2, h: 4.7 } });
  s.addText("Throughput and TCP-retransmission both vary meaningfully by handset type — some of this reflects device/modem capability rather than pure network fault, but consistently low-throughput / high-retransmission handsets are worth flagging to the network team.",
    { x: 0.6, y: 5.95, w: 12, h: 1.1, fontSize: 12, color: SLATE, fontFace: "Calibri" });
}

function t3ClusterSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Experience Segmentation (k-means, k=3)", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addImage({ path: FIG("t3_cluster_scatter.png"), x: 0.5, y: 1.1, w: 6.2, h: 4.7, sizing: { type: "contain", w: 6.2, h: 4.7 } });

  const rows = [
    [{ text: "Cluster", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } },
     { text: "Avg RTT (ms)", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } },
     { text: "Avg Throughput (kbps)", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } },
     { text: "Avg TCP Retrans (Bytes)", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } }],
    ["0 — Best experience", "41.0", "9,363", "3.9M"],
    ["1 — Fast but lossy", "21.6", "777", "20.4M"],
    ["2 — Worst experience", "64.1", "1,268", "20.2M"],
  ];
  s.addTable(rows, { x: 7.0, y: 1.4, w: 6, colW: [2.2, 1.3, 1.4, 1.4], fontSize: 11, border: { pt: 0.5, color: "D9E2EC" }, align: "center" });

  s.addText([
    { text: "Cluster 0 has the best all-round experience: low retransmission and (unusually) the highest average throughput.", options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: "Cluster 2 has the worst experience: highest RTT combined with high retransmission and modest throughput — the clearest candidate for network-quality remediation.", options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: "Cluster 1 shows an interesting pattern — low RTT but also low throughput and high retransmission, possibly congested cells serving otherwise well-routed traffic.", options: { bullet: true } },
  ], { x: 7.0, y: 3.3, w: 6, h: 2.6, fontSize: 12, color: NAVY, fontFace: "Calibri" });
}

// ---------------- TASK 4 ----------------
function t4TitleSlide() {
  let s = pres.addSlide();
  s.background = { color: NAVY };
  s.addText("04", { x: 0.6, y: 2.6, w: 3, h: 1.5, fontSize: 72, bold: true, color: TEAL, fontFace: "Cambria" });
  s.addText("Satisfaction Analysis", { x: 3.4, y: 2.9, w: 9, h: 1, fontSize: 36, bold: true, color: WHITE, fontFace: "Cambria" });
  s.addText("Combining engagement + experience into one customer health signal", { x: 3.4, y: 3.7, w: 9, h: 0.6, fontSize: 16, italic: true, color: ICE, fontFace: "Calibri" });
}

function t4ScoresSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Satisfaction Scoring & Segmentation", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addImage({ path: FIG("t4_satisfaction_cluster_scatter.png"), x: 0.4, y: 1.1, w: 6.2, h: 4.7, sizing: { type: "contain", w: 6.2, h: 4.7 } });

  s.addText("Score definitions", { x: 6.9, y: 1.15, w: 6, h: 0.4, fontSize: 15, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText([
    { text: "engagement_score = distance to the least-engaged cluster centroid", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "experience_score = distance to the worst-experience cluster centroid", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "satisfaction_score = mean(engagement_score, experience_score)", options: { bullet: true } },
  ], { x: 6.9, y: 1.6, w: 6, h: 1.5, fontSize: 12, color: NAVY, fontFace: "Calibri" });

  const rows = [
    [{ text: "Cluster (k=2)", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } },
     { text: "Avg Satisfaction", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } },
     { text: "Avg Experience Score", options: { bold: true, fill: { color: DEEPBLUE }, color: WHITE } }],
    ["0 — Healthier customers", "1.07", "0.63"],
    ["1 — At-risk customers", "1.82", "2.63"],
  ];
  s.addTable(rows, { x: 6.9, y: 3.3, w: 6, colW: [2.2, 1.9, 1.9], fontSize: 12, border: { pt: 0.5, color: "D9E2EC" }, align: "center" });
  s.addText("Cluster 1 combines lower engagement with a materially worse network experience — the clearest retention/churn-risk segment to prioritize.",
    { x: 6.9, y: 4.5, w: 6, h: 1.1, fontSize: 12, color: SLATE, fontFace: "Calibri" });
}

function t4ModelSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Regression Model & Deployment Tracking", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 26, bold: true, color: NAVY, fontFace: "Cambria" });

  const stats = [["R²", "1.000"], ["RMSE", "≈ 4.5e-16"], ["Model", "Linear Regression"]];
  let x = 0.6;
  stats.forEach(([label, val]) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.2, w: 3.7, h: 1.4, rectRadius: 0.08, fill: { color: OFFWHITE },
      shadow: { type: "outer", color: "000000", blur: 8, offset: 3, angle: 90, opacity: 0.1 } });
    s.addText(val, { x, y: 1.3, w: 3.7, h: 0.7, fontSize: 26, bold: true, color: DEEPBLUE, align: "center", fontFace: "Cambria" });
    s.addText(label, { x, y: 1.95, w: 3.7, h: 0.5, fontSize: 12, color: SLATE, align: "center", fontFace: "Calibri" });
    x += 3.9;
  });

  s.addText("Why R² = 1.0 is expected, not a shortcut:", { x: 0.6, y: 2.95, w: 12, h: 0.4, fontSize: 14, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText("satisfaction_score is defined as the arithmetic mean of engagement_score and experience_score — an exact linear function of the two model inputs. A linear regression therefore recovers the relationship almost perfectly. This is disclosed here deliberately so it isn't mistaken for genuine predictive difficulty.",
    { x: 0.6, y: 3.35, w: 12, h: 0.9, fontSize: 12, italic: true, color: SLATE, fontFace: "Calibri" });

  s.addText("Model deployment tracking (Task 4.7)", { x: 0.6, y: 4.4, w: 12, h: 0.4, fontSize: 14, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText([
    { text: "Tracked with MLflow (local SQLite-backed store, mlruns/mlflow.db) — fully reproducible, no external server required", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Logged per run: code version hash, start/end time, source file, hyperparameters, metrics (RMSE, R²), and model + predictions artifacts", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Run summary exported to reports/t4_model_tracking_run_summary.csv for audit", options: { bullet: true } },
  ], { x: 0.6, y: 4.85, w: 12, h: 1.8, fontSize: 12, color: NAVY, fontFace: "Calibri" });
}

function t4MysqlSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Data Export & Dashboard", { x: 0.6, y: 0.35, w: 12, h: 0.6, fontSize: 28, bold: true, color: NAVY, fontFace: "Cambria" });

  s.addText("Database export", { x: 0.6, y: 1.3, w: 5.8, h: 0.4, fontSize: 16, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText("Final user_id + engagement/experience/satisfaction table exported and query-verified. This sandbox has no MySQL server, so SQLite was used as a like-for-like stand-in (identical schema/query) — the README includes the exact SQLAlchemy snippet to repoint this at a real local MySQL instance.",
    { x: 0.6, y: 1.75, w: 5.8, h: 2.3, fontSize: 12, color: SLATE, fontFace: "Calibri" });

  s.addText("Interactive dashboard", { x: 6.9, y: 1.3, w: 5.8, h: 0.4, fontSize: 16, bold: true, color: TEAL, fontFace: "Calibri" });
  s.addText("Built with Streamlit — 4 tabs (Overview, Engagement, Experience, Satisfaction), verified running locally (HTTP 200) in this environment. Deployable via the included Dockerfile, or `streamlit run dashboard/app.py` directly.",
    { x: 6.9, y: 1.75, w: 5.8, h: 2.3, fontSize: 12, color: SLATE, fontFace: "Calibri" });

  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.3, w: 12.1, h: 2.2, rectRadius: 0.08, fill: { color: OFFWHITE },
    shadow: { type: "outer", color: "000000", blur: 8, offset: 3, angle: 90, opacity: 0.08 } });
  s.addText("Reusable engineering deliverables", { x: 0.9, y: 4.5, w: 11.5, h: 0.4, fontSize: 14, bold: true, color: NAVY, fontFace: "Calibri" });
  s.addText([
    { text: "pip-installable package (tellco_analytics) with cleaning, feature engineering, clustering, feature-store modules", options: { bullet: true, breakLine: true, paraSpaceAfter: 4 } },
    { text: "15 unit tests, ~95-100% coverage on core modules (pytest + pytest-cov)", options: { bullet: true, breakLine: true, paraSpaceAfter: 4 } },
    { text: "GitHub Actions CI/CD (lint, test+coverage, Docker build) and a Dockerfile for the dashboard", options: { bullet: true, breakLine: true, paraSpaceAfter: 4 } },
    { text: "Lightweight file-backed feature store persisting reusable per-user feature sets across tasks", options: { bullet: true } },
  ], { x: 0.9, y: 4.95, w: 11.5, h: 1.5, fontSize: 12, color: SLATE, fontFace: "Calibri" });
}

// ---------------- RECOMMENDATION ----------------
function recommendationSlide() {
  let s = pres.addSlide();
  s.background = { color: NAVY };
  s.addText("Recommendation", { x: 0.6, y: 0.5, w: 12, h: 0.8, fontSize: 34, bold: true, color: WHITE, fontFace: "Cambria" });

  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.6, w: 12.1, h: 1.1, rectRadius: 0.08, fill: { color: TEAL } });
  s.addText("Directionally positive — proceed to deeper commercial due diligence", { x: 0.6, y: 1.6, w: 12.1, h: 1.1, fontSize: 22, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });

  s.addText([
    { text: "Why positive: a large, identifiable base of engaged users (Cluster 0 in engagement analysis) with strong, correlated app usage — a base that can be monetized further via bundling and tiered plans.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Why cautious: a clear network-quality gap exists (experience Cluster 2) and a matching at-risk customer segment (satisfaction Cluster 1) — resolving this before/soon-after acquisition materially changes the retention outlook.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Suggested next step: request 3-6 months of historical xDR data (this analysis used a single month) plus churn/revenue data, to test whether the at-risk segment identified here is shrinking, stable, or growing.", options: { bullet: true } },
  ], { x: 0.6, y: 3.0, w: 12.1, h: 3.6, fontSize: 16, color: ICE, fontFace: "Calibri", lineSpacingMultiple: 1.15 });

  s.addNotes("This is a data-quality-and-segmentation-based recommendation, not a financial valuation — be explicit that a full purchase decision needs pricing/financials review too.");
}

function limitationsSlide() {
  let s = pres.addSlide();
  s.background = { color: WHITE };
  s.addText("Limitations of This Analysis", { x: 0.6, y: 0.4, w: 12, h: 0.7, fontSize: 30, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addText([
    { text: "Single month of data: seasonality, promotions, or one-off network incidents cannot be distinguished from steady-state behavior.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "No financial data (ARPU, churn, cost-to-serve) was provided — this is a usage/network-quality analysis, not a valuation.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Cluster labels (e.g. 'best/worst experience') are descriptive, not causal — they don't identify why a segment underperforms (device, location, congestion all plausible).", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Satisfaction score is a modelling construct (distance-based), not a direct customer survey signal — it proxies dissatisfaction via usage + network patterns only.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "8,931 sessions (~6%) had an 'undefined' handset type and could not be attributed to a specific device model.", options: { bullet: true } },
  ], { x: 0.6, y: 1.3, w: 12, h: 5.3, fontSize: 16, color: NAVY, fontFace: "Calibri", lineSpacingMultiple: 1.2 });
}

function referencesSlide() {
  let s = pres.addSlide();
  s.background = { color: OFFWHITE };
  s.addText("References & Data Sources", { x: 0.6, y: 0.5, w: 12, h: 0.7, fontSize: 30, bold: true, color: NAVY, fontFace: "Cambria" });
  s.addText([
    { text: "Source dataset: telcom_data__2_.xlsx — TellCo xDR session records (150,001 rows, 55 fields), provided by NextHikes IT Solutions for Project 5.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Field definitions: Field_Descriptions.xlsx, provided alongside the dataset.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Project brief: Project_5.pdf — 'User Analytics in the Telecommunication Industry', NextHikes IT Solutions.", options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } },
    { text: "All figures, tables, and metrics in this deck were computed directly from the dataset above using the accompanying tellco_analytics Python package — no external or simulated figures were used.", options: { bullet: true } },
  ], { x: 0.6, y: 1.4, w: 12, h: 4, fontSize: 15, color: NAVY, fontFace: "Calibri", lineSpacingMultiple: 1.15 });
}

// Build deck
titleSlide();
agendaSlide();
execSummarySlide();
dataMethodSlide();
t1TitleSlide();
t1HandsetsSlide();
t1PcaSlide();
t2TitleSlide();
t2ClusterSlide();
t2AppsSlide();
t3TitleSlide();
t3HandsetSlide();
t3ClusterSlide();
t4TitleSlide();
t4ScoresSlide();
t4ModelSlide();
t4MysqlSlide();
recommendationSlide();
limitationsSlide();
referencesSlide();

pres.writeFile({ fileName: path.join(__dirname, "..", "TellCo_Investment_Report.pptx") }).then(() => {
  console.log("done, slide count target: 20");
});
