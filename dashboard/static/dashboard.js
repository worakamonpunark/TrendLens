/* Draws the plotly charts from /sentiment/api/chart/<name> and reacts to the filters on the page.
   - <div class="chart" id="x" data-chart="by_country" data-params='{"metric":"xlmr_mean"}'>
   - <select data-charts="x y" data-param="metric"> or <button class="chip" data-charts="x" data-param="category" data-value="Gaming">
   - data-panels="group" on a control also shows the panel <div class="panel" data-group="group" data-key="Gaming">
*/
(function () {
  const api = document.body.dataset.api;
  const config = {responsive: true, displaylogo: false, modeBarButtonsToRemove: ["lasso2d", "select2d", "autoScale2d"]};
  const charts = {};

  function paramsOf(el) { try { return JSON.parse(el.dataset.params || "{}"); } catch (e) { return {}; } }

  async function draw(el) {
    const q = new URLSearchParams(el._params).toString();
    try {
      const res = await fetch(api + el.dataset.chart + (q ? "?" + q : ""));
      const fig = await res.json();
      Plotly.react(el, fig.data, fig.layout, config);
    } catch (e) {
      el.innerHTML = '<p class="muted small">This chart could not be loaded. Is the dashboard still running?</p>';
    }
  }

  function showPanels(group, key) {
    document.querySelectorAll('.panel[data-group="' + group + '"]').forEach(p => p.classList.toggle("active", p.dataset.key === key));
    window.dispatchEvent(new Event("resize"));
  }

  function apply(control, value) {
    (control.dataset.charts || "").split(/\s+/).filter(Boolean).forEach(id => {
      const el = charts[id]; if (!el) return;
      el._params[control.dataset.param] = value; draw(el);
    });
    if (control.dataset.panels) showPanels(control.dataset.panels, value);
  }

  document.querySelectorAll(".chart").forEach(el => { el._params = paramsOf(el); charts[el.id] = el; });

  document.querySelectorAll("select[data-param]").forEach(sel => {
    (sel.dataset.charts || "").split(/\s+/).filter(Boolean).forEach(id => { if (charts[id]) charts[id]._params[sel.dataset.param] = sel.value; });
    if (sel.dataset.panels) showPanels(sel.dataset.panels, sel.value);
    sel.addEventListener("change", () => apply(sel, sel.value));
  });

  document.querySelectorAll(".chips").forEach(group => {
    const chips = group.querySelectorAll(".chip");
    chips.forEach(chip => {
      if (chip.classList.contains("active")) {
        (chip.dataset.charts || "").split(/\s+/).filter(Boolean).forEach(id => { if (charts[id]) charts[id]._params[chip.dataset.param] = chip.dataset.value; });
        if (chip.dataset.panels) showPanels(chip.dataset.panels, chip.dataset.value);
        if (chip.dataset.rows) filterRows(chip.dataset.rows, chip.dataset.attr, chip.dataset.value);
      }
      chip.addEventListener("click", () => {
        chips.forEach(c => c.classList.remove("active")); chip.classList.add("active");
        if (chip.dataset.charts) apply(chip, chip.dataset.value);
        if (chip.dataset.panels && !chip.dataset.charts) showPanels(chip.dataset.panels, chip.dataset.value);
        if (chip.dataset.rows) filterRows(chip.dataset.rows, chip.dataset.attr, chip.dataset.value);
      });
    });
  });

  function filterRows(containerId, attr, value) {
    document.querySelectorAll("#" + containerId + " [data-" + attr + "]").forEach(row => {
      row.style.display = (value === "all" || row.dataset[attr] === value) ? "" : "none";
    });
  }

  document.querySelectorAll(".tabs").forEach(tabs => {
    tabs.querySelectorAll(".tab").forEach(tab => tab.addEventListener("click", () => {
      const scope = tabs.parentElement;
      tabs.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t === tab));
      scope.querySelectorAll(":scope > .tabpane").forEach(p => p.classList.toggle("active", p.dataset.tab === tab.dataset.tab));
    }));
  });

  Object.values(charts).forEach(draw);
})();
