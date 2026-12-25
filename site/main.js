// Draws the page from data.json, which build_data.py generates from the saved results.

const get = (id) => document.getElementById(id);

function h(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  node.append(...children);
  return node;
}

function s(tag, props = {}, ...children) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(props)) node.setAttribute(name, value);
  node.append(...children);
  return node;
}

const count = (value) => value.toLocaleString("en");
const percent = (value, digits = 0) => `${(100 * value).toFixed(digits)}%`;
const dollars = (value) => `$${value.toFixed(2)}`;

function entry(title, text, ...figure) {
  return h("section", { className: "entry" }, h("div", {}, h("h3", {}, title), h("p", {}, text)), h("div", {}, ...figure));
}

const caption = (text) => h("p", { className: "caption" }, text);

// Bars start at zero and share one scale: the largest value of the chart unless `full` is given.
function bars(rows, format, full = Math.max(...rows.map((row) => row.value))) {
  return h("div", { className: "bars" }, ...rows.map(({ name, value, point }) => {
    const mark = h("i");
    mark.style.width = `${(100 * value) / full}%`;
    return h("div", { className: `bar${point ? " point" : ""}` }, h("span", {}, name), h("span", { className: "track" }, mark), h("span", { className: "value" }, format(value)));
  }));
}

function fares({ cross_validation, chosen, test_scores, test }) {
  return entry(
    "Most taxi fares are easy to guess. Long rides are not.",
    `On ${count(test)} New York rides kept for testing, the best model is off by ${dollars(test_scores.mae)} on average. For the ${percent(test_scores.share_above_22_dollars, 1)} of rides above $22.25 the error is ${dollars(test_scores.mae_above_22_dollars)}, against ${dollars(test_scores.mae_up_to_22_dollars)} for the others. The file is published as Uber data, but starts in 2009, two years before Uber opened in the city.`,
    caption("Average error per ride, in cross-validation. Shorter is better."),
    bars(Object.entries(cross_validation).map(([name, { mae }]) => ({ name, value: mae[0], point: name === chosen })), dollars),
  );
}

function spam({ cross_validation, chosen, test_scores, copies_removed, test }) {
  const [[, falseAlarms], [missed]] = test_scores.confusion;
  return entry(
    "Word counts are enough to catch most spam.",
    `On ${count(test)} test emails, the chosen model finds ${percent(test_scores.recall)} of the spam. It misses ${missed} messages and flags ${falseAlarms} good ones. The file held ${copies_removed} exact copies. They were removed first, because a copy in both training and test makes any model look better than it is.`,
    caption("F1 score in cross-validation, which rewards finding spam without false alarms. Longer is better."),
    bars(Object.entries(cross_validation).map(([name, { f1 }]) => ({ name, value: f1[0], point: name === chosen })), (v) => v.toFixed(3), 1),
  );
}

// One square per customer who left. The ones the model missed are in the accent colour.
function churn({ test_scores, test }) {
  const [, [missed, found]] = test_scores.confusion;
  const total = missed + found;
  const perLine = 37;
  const squares = Array.from({ length: total }, (_, i) => s("rect", { x: (i % perLine) * 10, y: Math.floor(i / perLine) * 10, width: 8, height: 8, class: i < found ? "" : "missed" }));
  return entry(
    `${percent(test_scores.accuracy)} accurate, and it misses half of the customers who leave.`,
    `Four in five customers of this bank stay, so always answering “stays” is already right ${percent(test_scores.always_no_accuracy)} of the time. Accuracy hides what matters here: of ${total} leaving customers among ${count(test)} in the test, the best model finds ${found}.`,
    caption(`The ${total} customers who left: ${found} found, ${missed} missed (in red).`),
    s("svg", { class: "people", viewBox: `0 0 ${perLine * 10} ${Math.ceil(total / perLine) * 10}`, role: "img", "aria-label": `${found} of ${total} leaving customers were found` }, ...squares),
  );
}

function diabetes({ cross_validation, chosen, test_scores, zeros_treated_as_missing, test }) {
  return entry(
    "More neighbours help, but a simpler model does as well.",
    `Judging a patient by the single most similar record is unreliable. From about 20 neighbours on, the score levels off, and logistic regression matches it. In this file a zero often means “not measured”: ${zeros_treated_as_missing.Insulin} of 768 insulin values are zero. The study treats those as missing. On ${test} test records the chosen model scores ${test_scores.roc_auc.toFixed(2)}.`,
    caption("ROC AUC in cross-validation, where 0.5 is guessing and 1 is perfect. From 11 neighbours on, the models differ by less than their spread across folds, about 0.03."),
    bars(Object.entries(cross_validation).map(([name, { roc_auc }]) => ({ name, value: roc_auc[0], point: name === chosen })), (v) => v.toFixed(3), 1),
  );
}

function orders({ silhouette, silhouette_without_groups: shuffled, best_k, rows }) {
  const width = innerWidth < 576 ? 380 : 560; // keeps the labels readable on phones
  const height = 250;
  const real = silhouette["k-means"];
  const ks = Object.keys(real).map(Number);
  const x = (k) => 50 + ((k - ks[0]) / (ks.at(-1) - ks[0])) * (width - 80);
  const y = (value) => 12 + ((0.5 - value) / 0.5) * (height - 45);
  const line = (values, name) => [
    s("path", { class: `line ${name}`, d: ks.map((k, i) => `${i ? "L" : "M"}${x(k)} ${y(values[k])}`).join("") }),
    ...ks.map((k) => s("circle", { class: `dot ${name}`, cx: x(k), cy: y(values[k]), r: 5 })),
  ];
  return entry(
    "These sales orders have no clear groups.",
    `Any method will split ${count(rows)} order lines into groups if asked. With three groups the split scores ${real[3].toFixed(2)}, but the same data with its columns shuffled, which cannot have groups, scores ${shuffled[3].toFixed(2)}. Only a plain split into ${best_k} groups, small and large orders, stands out a little.`,
    caption("Separation of the groups (silhouette score), by number of groups."),
    s(
      "svg",
      { viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": `Silhouette score by number of groups. ${ks.map((k) => `${k}: orders ${real[k].toFixed(2)}, shuffled ${shuffled[k].toFixed(2)}`).join("; ")}` },
      ...[0, 0.1, 0.2, 0.3, 0.4, 0.5].flatMap((v) => [s("line", { class: "grid", x1: 38, x2: width, y1: y(v), y2: y(v) }), s("text", { x: 30, y: y(v) + 4, "text-anchor": "end" }, v.toFixed(1))]),
      ...ks.map((k) => s("text", { x: x(k), y: height - 6, "text-anchor": "middle" }, k)),
      ...line(shuffled, "shuffled"),
      ...line(real, "real"),
      s("text", { class: "strong", x: x(2) + 14, y: y(real[2]) - 8 }, "Orders"),
      s("text", { x: x(2) + 4, y: y(shuffled[2]) + 24 }, "Shuffled"),
    ),
  );
}

function quicksort({ n, rows }) {
  const full = Math.max(...rows.flatMap((row) => [row.last, row.random]));
  const titles = { shuffled: "Shuffled numbers", "already sorted": "Already sorted numbers", "all equal": "The same number everywhere" };
  const worst = rows.find((row) => row.input === "already sorted");
  return entry(
    "A random pivot rescues quick sort, except when all values are equal.",
    `Splitting around the last value is fine for shuffled input. If the input is already sorted, it needs ${Math.round(worst.last / worst.random)} times as many comparisons as splitting around a random one. Neither choice helps this version with ${count(n)} equal values.`,
    caption(`Comparisons needed to sort ${count(n)} values. Shorter is better.`),
    ...rows.map((row) => h("div", { className: "group" }, h("h4", {}, titles[row.input]), bars([{ name: "Last value as pivot", value: row.last }, { name: "Random pivot", value: row.random, point: true }], count, full))),
  );
}

function fibonacci(entries) {
  const last = entries.at(-1);
  return entry(
    `${last.n} additions, or ${Math.round(last.calls / 1e6)} million calls.`,
    `Both ways compute the ${last.n}th Fibonacci number. The loop remembers the last two values. The plain recursion works everything out again each time, so ten more steps cost over a hundred times as many calls.`,
    caption("Calls made by the recursive version"),
    bars(entries.map(({ n, calls }) => ({ name: `Number ${n}`, value: calls, point: n === last.n })), count),
  );
}

function others() {
  return entry(
    "Three more, checked against brute force.",
    "Each program is run on random small cases and compared with an answer found in a simpler, slower or independent way.",
    h(
      "dl",
      {},
      h("dt", {}, "Knapsack"),
      h("dd", {}, "Picks the most valuable items that fit. Compared with trying every combination."),
      h("dt", {}, "Huffman codes"),
      h("dd", {}, "Gives frequent symbols shorter codes. Checked to be decodable and as short as possible."),
      h("dt", {}, "N queens"),
      h("dd", {}, "Places queens so that none attacks another. Compared with the known counts: 92 ways on a normal chessboard."),
    ),
  );
}

try {
  const response = await fetch("data.json");
  if (!response.ok) throw new Error(`data.json: HTTP ${response.status}`);
  const data = await response.json();
  get("studies").replaceChildren(fares(data.fares), spam(data.spam), churn(data.churn), diabetes(data.diabetes), orders(data.orders));
  get("algorithms").replaceChildren(quicksort(data.quicksort), fibonacci(data.fibonacci), others());
} catch (error) {
  console.error(error);
  get("studies").replaceChildren(h("p", {}, "The results could not be loaded. Reload the page, or read the same numbers in the README on GitHub."));
}
