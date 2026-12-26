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
