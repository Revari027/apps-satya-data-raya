// Pencarian memfilter tabel yang sudah ditampilkan pada halaman ini.
document.querySelectorAll("[data-table-search]").forEach((field) => {
  const table = document.getElementById(field.getAttribute("aria-controls"));
  const rows = Array.from(table.querySelectorAll("tbody tr"));
  const status = document.getElementById("jumlah-hasil");
  field.closest("label").hidden = false;
  field.addEventListener("input", () => {
    const query = field.value.trim().toLocaleLowerCase("id");
    let visible = 0;
    rows.forEach((row) => {
      row.hidden = !row.textContent.toLocaleLowerCase("id").includes(query);
      if (!row.hidden) visible++;
    });
    status.textContent = query
      ? visible + " dari " + rows.length + " baris ditampilkan"
      : "";
  });
});

// Grafik dapat dijelajahi dengan pointer maupun keyboard.
document.querySelectorAll("[data-sort-bars]").forEach((button) => {
  const panel = button.closest("section");
  const container = panel.querySelector(".bar-chart");
  const rows = Array.from(container.querySelectorAll("[data-chart-row]"));
  button.addEventListener("click", () => {
    const sorted = button.getAttribute("aria-pressed") !== "true";
    button.setAttribute("aria-pressed", String(sorted));
    button.textContent = sorted ? "Urutan semula" : "Urutkan nilai";
    const ordered = sorted
      ? [...rows].sort((a, b) => Number(b.dataset.value) - Number(a.dataset.value))
      : rows;
    ordered.forEach((row) => container.appendChild(row));
  });
});

document.querySelectorAll(".trend-chart").forEach((chart) => {
  const points = Array.from(chart.querySelectorAll("[data-trend-point]"));
  const readout = chart.parentElement.querySelector("[data-trend-readout]");
  if (!readout || !points.length) return;
  const initial = readout.textContent;
  let selected = null;
  const describe = (point) => `${point.dataset.day}: rata-rata ${point.dataset.value} dari 100`;
  points.forEach((point) => {
    point.addEventListener("mouseenter", () => { readout.textContent = describe(point); });
    point.addEventListener("focus", () => { readout.textContent = describe(point); });
    point.addEventListener("mouseleave", () => { readout.textContent = selected ? describe(selected) : initial; });
    point.addEventListener("blur", () => { readout.textContent = selected ? describe(selected) : initial; });
    point.addEventListener("click", () => {
      selected = selected === point ? null : point;
      points.forEach((item) => item.setAttribute("aria-pressed", String(item === selected)));
      readout.textContent = selected ? describe(selected) : initial;
    });
  });
});

document.querySelectorAll(".donut-layout").forEach((panel) => {
  const buttons = Array.from(panel.querySelectorAll("[data-legend-item]"));
  const number = panel.querySelector("[data-donut-number]");
  const label = panel.querySelector("[data-donut-label]");
  if (!number || !label) return;
  const original = [number.textContent, label.textContent];
  buttons.forEach((button) => button.addEventListener("click", () => {
    const active = button.getAttribute("aria-pressed") !== "true";
    buttons.forEach((item) => item.setAttribute("aria-pressed", "false"));
    button.setAttribute("aria-pressed", String(active));
    number.textContent = active ? button.dataset.count : original[0];
    label.textContent = active ? button.dataset.label : original[1];
    panel.querySelector(".donut").classList.toggle("is-selected", active);
  }));
});
