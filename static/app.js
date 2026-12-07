/* ============================================================
   Frontend Kocokin (Kelompok PBO)
   Berkomunikasi dengan Flask JSON API (/api/*).
   ============================================================ */

let appState = null;

function formatRupiah(angka) {
  return "Rp" + Number(angka || 0).toLocaleString("id-ID");
}

function escapeHtml(nilai) {
  return String(nilai ?? "").replace(/[&<>"']/g, (karakter) => {
    const peta = {
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    };
    return peta[karakter];
  });
}

function showToast(pesan, isError = false) {
  const toast = document.getElementById("toast");
  toast.textContent = pesan;
  toast.className = isError ? "toast error show" : "toast show";
  setTimeout(() => {
    toast.classList.remove("show");
  }, 3500);
}

function switchTab(tabName) {
  document.querySelectorAll(".tab-view").forEach((el) => {
    el.style.display = "none";
  });
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.remove("active");
  });

  const view = document.getElementById("view-" + tabName);
  const nav = document.querySelector(`.nav-item[data-tab="${tabName}"]`);
  if (view) view.style.display = "block";
  if (nav) nav.classList.add("active");
}

async function apiFetch(url, options = {}) {
  let res;
  try {
    res = await fetch(url, options);
  } catch (err) {
    showToast("Tidak dapat menghubungi server.", true);
    return null;
  }

  if (res.status === 401) {
    window.location.href = "/login";
    return null;
  }

  let json;
  try {
    json = await res.json();
  } catch (err) {
    showToast("Respons server tidak valid.", true);
    return null;
  }

  if (!res.ok || !json.ok) {
    showToast(json.error || "Terjadi kesalahan.", true);
    return null;
  }
  return json;
}

function renderUI(data) {
  appState = data;

  // 1. Header & Ringkasan Beranda
  document.getElementById("arisan-title").textContent = data.nama_arisan;
  document.getElementById("arisan-pengurus").textContent =
    `Pengurus: ${data.pengurus_nama} (${data.jabatan})`;

  const pill = document.getElementById("arisan-status");
  if (data.selesai) {
    pill.textContent = "Arisan selesai";
    pill.className = "status-pill selesai";
  } else if (data.lunas) {
    pill.textContent = "Siap diundi";
    pill.className = "status-pill siap";
  } else {
    pill.textContent = "Sedang berjalan";
    pill.className = "status-pill";
  }

  document.getElementById("stat-putaran").textContent =
    `${data.putaran_sekarang} dari ${data.total_putaran}`;
  document.getElementById("stat-iuran").textContent = formatRupiah(data.iuran);
  document.getElementById("stat-pot").textContent = formatRupiah(data.total_pot);

  const jumlahBelum = data.belum_setor.length;
  document.getElementById("stat-belum-setor").textContent = `${jumlahBelum} anggota`;
  const cardBelum = document.getElementById("card-belum-setor");
  if (jumlahBelum === 0) {
    cardBelum.classList.remove("alert-card");
  } else {
    cardBelum.classList.add("alert-card");
  }

  const btnTambah = document.getElementById("btn-tambah-anggota");
  const arisanSudahAdaTransaksi = data.transaksi.length > 0;
  btnTambah.disabled = arisanSudahAdaTransaksi || data.selesai;
  btnTambah.title = btnTambah.disabled
    ? "Anggota hanya dapat ditambah sebelum transaksi pertama."
    : "Tambah anggota baru";

  // 2. Tabel Anggota
  document.getElementById("th-setoran-putaran").textContent =
    `Setoran putaran ${data.putaran_sekarang}`;
  const tbodyAnggota = document.getElementById("tbody-anggota");
  tbodyAnggota.innerHTML = "";

  if (data.anggota.length === 0) {
    tbodyAnggota.innerHTML = `
      <tr>
        <td colspan="7" class="empty-cell">Belum ada anggota. Tambahkan anggota pertama.</td>
      </tr>`;
  }

  data.anggota.forEach((anggota) => {
    const tr = document.createElement("tr");
    const badgeSetor = anggota.setor_putaran_ini
      ? `<span class="badge badge-lunas">Lunas</span>`
      : `<span class="badge badge-belum">Belum</span>`;

    let kolomAksi;
    if (data.selesai) {
      kolomAksi = `<span class="muted">Selesai</span>`;
    } else if (anggota.setor_putaran_ini) {
      kolomAksi = `<span class="muted">Tercatat</span>`;
    } else {
      kolomAksi = `<button class="btn-primary btn-sm" onclick="catatSetoran(${Number(anggota.id)})">Catat setoran</button>`;
    }

    const statusMenang = anggota.sudah_menang ? "Sudah menang" : "Belum";
    const statusMenangClass = anggota.sudah_menang ? "badge-lunas" : "badge-belum";

    tr.innerHTML = `
      <td>${Number(anggota.id)}</td>
      <td><strong>${escapeHtml(anggota.nama)}</strong></td>
      <td>${Number(anggota.umur)}</td>
      <td>${badgeSetor}</td>
      <td>${formatRupiah(anggota.total_setoran)}</td>
      <td><span class="badge ${statusMenangClass}">${statusMenang}</span></td>
      <td>${kolomAksi}</td>
    `;
    tbodyAnggota.appendChild(tr);
  });

  // 3. Halaman Undian
  document.getElementById("undian-title").textContent =
    `Undian Putaran ${data.putaran_sekarang}`;
  const banner = document.getElementById("undian-status-banner");
  const btnUndian = document.getElementById("btn-jalankan-undian");

  if (data.selesai) {
    banner.className = "alert-banner";
    banner.textContent = "Semua anggota sudah pernah menang. Siklus arisan selesai.";
    btnUndian.disabled = true;
  } else if (data.kandidat.length === 0) {
    banner.className = "alert-banner";
    banner.textContent = "Tidak ada kandidat yang belum menang.";
    btnUndian.disabled = true;
  } else if (jumlahBelum > 0) {
    banner.className = "alert-banner";
    banner.textContent =
      `Belum bisa diundi: ${data.belum_setor.join(", ")} belum setor putaran ${data.putaran_sekarang}.`;
    btnUndian.disabled = true;
  } else {
    banner.className = "alert-banner ready";
    banner.textContent =
      `Semua anggota sudah melunasi setoran putaran ${data.putaran_sekarang}. Undian siap dijalankan!`;
    btnUndian.disabled = false;
  }

  const listKandidat = document.getElementById("list-kandidat");
  listKandidat.innerHTML = "";
  if (data.kandidat.length === 0) {
    listKandidat.innerHTML =
      `<span class="muted">Tidak ada kandidat tersisa.</span>`;
  } else {
    data.kandidat.forEach((nama) => {
      const span = document.createElement("span");
      span.className = "chip";
      span.textContent = nama;
      listKandidat.appendChild(span);
    });
  }

  const pencairan = data.pencairan_terakhir;
  document.getElementById("winner-payout").textContent =
    `Pencairan: ${formatRupiah(pencairan ? pencairan.jumlah : data.total_pot)}`;
  if (data.pemenang_terakhir) {
    document.getElementById("winner-avatar").textContent =
      data.pemenang_terakhir.charAt(0).toUpperCase();
    document.getElementById("winner-name").textContent = data.pemenang_terakhir;
  } else {
    document.getElementById("winner-avatar").textContent = "?";
    document.getElementById("winner-name").textContent =
      "Pemenang akan muncul di sini";
  }

  // 4. Halaman Laporan Kas
  document.getElementById("lap-total-setoran").textContent =
    formatRupiah(data.rekap.total_setoran);
  document.getElementById("lap-total-pencairan").textContent =
    formatRupiah(data.rekap.total_pencairan);
  document.getElementById("lap-saldo").textContent =
    formatRupiah(data.rekap.saldo);
  document.getElementById("lap-pemenang").textContent =
    `${data.rekap.jumlah_pemenang} dari ${data.total_putaran}`;

  const tbodyLaporan = document.getElementById("tbody-laporan");
  tbodyLaporan.innerHTML = "";
  if (data.transaksi.length === 0) {
    tbodyLaporan.innerHTML = `
      <tr>
        <td colspan="5" class="empty-cell">Belum ada transaksi.</td>
      </tr>`;
  }

  data.transaksi.forEach((trx) => {
    const tr = document.createElement("tr");
    const isPencairan = trx.jenis === "Pencairan";
    if (isPencairan) tr.classList.add("row-highlight");

    const badgeJenis = isPencairan
      ? `<span class="badge badge-belum">Pencairan</span>`
      : `<span class="badge badge-lunas">Setoran</span>`;

    tr.innerHTML = `
      <td>${escapeHtml(trx.tanggal)}</td>
      <td>${badgeJenis}</td>
      <td>${escapeHtml(trx.anggota)}</td>
      <td>${Number(trx.putaran)}</td>
      <td style="text-align: right; font-weight: 600;">${formatRupiah(trx.jumlah)}</td>
    `;
    tbodyLaporan.appendChild(tr);
  });
}

// ================= EVENT HANDLERS KE CONTROLLER =================
async function loadInitialState() {
  const json = await apiFetch("/api/state");
  if (json) renderUI(json.data);
}

async function catatSetoran(idAnggota) {
  const json = await apiFetch(`/api/setoran/${idAnggota}`, { method: "POST" });
  if (json) {
    renderUI(json.data);
    showToast(json.message);
  }
}

function bukaModalAnggota() {
  if (appState && (appState.selesai || appState.transaksi.length > 0)) {
    showToast(
      "Anggota hanya dapat ditambah sebelum transaksi pertama.",
      true
    );
    return;
  }
  document.getElementById("modal-anggota").classList.add("show");
  document.getElementById("input-nama").focus();
}

function tutupModalAnggota() {
  document.getElementById("modal-anggota").classList.remove("show");
  document.getElementById("input-nama").value = "";
  document.getElementById("input-umur").value = "";
}

async function submitTambahAnggota(event) {
  event.preventDefault();
  const nama = document.getElementById("input-nama").value;
  const umur = document.getElementById("input-umur").value;

  const json = await apiFetch("/api/anggota", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nama, umur }),
  });
  if (json) {
    tutupModalAnggota();
    renderUI(json.data);
    showToast(json.message);
  }
}

async function jalankanUndian() {
  const terpilih = document.querySelector('input[name="metode-undian"]:checked');
  const metode = terpilih ? terpilih.value : "acak";

  const json = await apiFetch("/api/undian", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ metode }),
  });
  if (json) {
    renderUI(json.data);
    showToast(json.message);
    switchTab("undian");
  }
}

async function resetDemoData() {
  if (!confirm("Reset semua data arisan ke kondisi demo? Akun login tetap disimpan.")) {
    return;
  }
  const json = await apiFetch("/api/reset", { method: "POST" });
  if (json) {
    renderUI(json.data);
    showToast(json.message);
    switchTab("beranda");
  }
}

document.addEventListener("DOMContentLoaded", loadInitialState);
