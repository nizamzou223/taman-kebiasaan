"""
TUMBUH — Pelacak Kebiasaan (Habit Tracker)
==========================================
Seluruh logika ditulis dalam PYTHON MURNI dan dieksekusi langsung di browser
lewat PyScript (Pyodide/WebAssembly). Tidak ada server backend.

Konsep: setiap habit adalah "tanaman" yang tumbuh sesuai panjang streak
harian. Data disimpan di memori selama sesi browser berjalan (tidak persist
setelah reload — sesuai batasan environment artifact/demo ini).

Author: nizamzou
"""

from datetime import date, timedelta
from pyscript import document
from pyodide.ffi import create_proxy


# =========================================================
# 1. STATE APLIKASI
# =========================================================
# Setiap habit: {id, nama, emoji, tanggal_selesai: set of date-strings}

state = {
    "habits": [],
    "next_id": 1,
}

HARI_LABEL = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]


# =========================================================
# 2. HELPER TANGGAL
# =========================================================

def tanggal_ke_str(d):
    return d.isoformat()


def tujuh_hari_terakhir():
    """Mengembalikan list 7 objek date, dari Senin minggu ini sampai hari ini posisi terakhir."""
    hari_ini = date.today()
    senin_minggu_ini = hari_ini - timedelta(days=hari_ini.weekday())
    return [senin_minggu_ini + timedelta(days=i) for i in range(7)]


def hitung_streak(tanggal_selesai_set):
    """
    Menghitung streak (hari beruntun hingga hari ini) berdasarkan set tanggal
    yang sudah ditandai selesai. Streak putus jika ada hari yang terlewat.
    """
    if not tanggal_selesai_set:
        return 0

    streak = 0
    cursor = date.today()

    while tanggal_ke_str(cursor) in tanggal_selesai_set:
        streak += 1
        cursor -= timedelta(days=1)

    return streak


# =========================================================
# 3. VISUALISASI TANAMAN (SVG berubah sesuai streak)
# =========================================================
# Tahapan: 0 hari = pot kosong/tanah, 1-2 = bibit, 3-6 = tunas kecil,
# 7-13 = tanaman daun, 14-29 = tanaman berbunga, 30+ = pohon kecil rimbun

def svg_pot(warna_tanah="#c0694f"):
    return f'<path d="M 30 95 L 90 95 L 82 118 L 38 118 Z" fill="{warna_tanah}" stroke="#8a4632" stroke-width="2"/>'


def render_tanaman_svg(streak):
    pot = svg_pot()

    if streak == 0:
        isi = '<ellipse cx="60" cy="95" rx="26" ry="5" fill="#7a5a3a"/>'
    elif streak <= 2:
        # bibit kecil
        isi = '''
            <ellipse cx="60" cy="95" rx="26" ry="5" fill="#7a5a3a"/>
            <line x1="60" y1="95" x2="60" y2="78" stroke="#5a8c5a" stroke-width="3" stroke-linecap="round"/>
            <ellipse cx="55" cy="76" rx="7" ry="4" fill="#6fa86f" transform="rotate(-30 55 76)"/>
            <ellipse cx="65" cy="76" rx="7" ry="4" fill="#6fa86f" transform="rotate(30 65 76)"/>
        '''
    elif streak <= 6:
        # tunas kecil dengan 2-3 daun
        isi = '''
            <ellipse cx="60" cy="95" rx="26" ry="5" fill="#7a5a3a"/>
            <path d="M 60 95 Q 58 70 60 55" stroke="#5a8c5a" stroke-width="4" fill="none" stroke-linecap="round"/>
            <ellipse cx="48" cy="78" rx="10" ry="6" fill="#6fa86f" transform="rotate(-35 48 78)"/>
            <ellipse cx="72" cy="70" rx="10" ry="6" fill="#5a8c5a" transform="rotate(35 72 70)"/>
            <ellipse cx="60" cy="58" rx="8" ry="9" fill="#6fa86f"/>
        '''
    elif streak <= 13:
        # tanaman berdaun lebih rimbun
        isi = '''
            <ellipse cx="60" cy="95" rx="26" ry="5" fill="#7a5a3a"/>
            <path d="M 60 95 Q 56 60 60 38" stroke="#3f6b3f" stroke-width="5" fill="none" stroke-linecap="round"/>
            <ellipse cx="42" cy="75" rx="13" ry="8" fill="#5a8c5a" transform="rotate(-30 42 75)"/>
            <ellipse cx="78" cy="68" rx="13" ry="8" fill="#6fa86f" transform="rotate(30 78 68)"/>
            <ellipse cx="46" cy="52" rx="12" ry="7" fill="#6fa86f" transform="rotate(-20 46 52)"/>
            <ellipse cx="74" cy="46" rx="12" ry="7" fill="#5a8c5a" transform="rotate(20 74 46)"/>
            <ellipse cx="60" cy="36" rx="10" ry="11" fill="#3f6b3f"/>
        '''
    elif streak <= 29:
        # tanaman berbunga
        isi = '''
            <ellipse cx="60" cy="95" rx="26" ry="5" fill="#7a5a3a"/>
            <path d="M 60 95 Q 54 55 60 30" stroke="#3f6b3f" stroke-width="5" fill="none" stroke-linecap="round"/>
            <ellipse cx="40" cy="72" rx="14" ry="8" fill="#5a8c5a" transform="rotate(-30 40 72)"/>
            <ellipse cx="80" cy="64" rx="14" ry="8" fill="#6fa86f" transform="rotate(30 80 64)"/>
            <ellipse cx="44" cy="48" rx="12" ry="7" fill="#6fa86f" transform="rotate(-20 44 48)"/>
            <ellipse cx="76" cy="42" rx="12" ry="7" fill="#5a8c5a" transform="rotate(20 76 42)"/>
            <g transform="translate(60,26)">
                <circle cx="0" cy="-6" r="5" fill="#d4a04c"/>
                <circle cx="6" cy="-2" r="5" fill="#e8b85f"/>
                <circle cx="4" cy="5" r="5" fill="#d4a04c"/>
                <circle cx="-4" cy="5" r="5" fill="#e8b85f"/>
                <circle cx="-6" cy="-2" r="5" fill="#d4a04c"/>
                <circle cx="0" cy="0" r="4" fill="#c0694f"/>
            </g>
        '''
    else:
        # pohon kecil rimbun (30+ hari) — pencapaian tertinggi
        isi = '''
            <ellipse cx="60" cy="95" rx="26" ry="5" fill="#7a5a3a"/>
            <path d="M 60 95 L 58 50" stroke="#5a4632" stroke-width="6" fill="none" stroke-linecap="round"/>
            <circle cx="60" cy="42" r="26" fill="#5a8c5a"/>
            <circle cx="42" cy="50" r="17" fill="#6fa86f"/>
            <circle cx="78" cy="50" r="17" fill="#3f6b3f"/>
            <circle cx="60" cy="24" r="16" fill="#6fa86f"/>
            <circle cx="50" cy="38" r="4" fill="#d4a04c"/>
            <circle cx="72" cy="34" r="4" fill="#e8b85f"/>
            <circle cx="64" cy="55" r="4" fill="#d4a04c"/>
        '''

    return f'<svg width="120" height="130" viewBox="0 0 120 130">{isi}{pot}</svg>'


def label_tahap(streak):
    if streak == 0:
        return "Belum ditanam"
    elif streak <= 2:
        return "Bibit baru tumbuh"
    elif streak <= 6:
        return "Tunas kecil"
    elif streak <= 13:
        return "Tanaman berdaun"
    elif streak <= 29:
        return "Sudah berbunga!"
    else:
        return "Pohon rimbun 🌳"


# =========================================================
# 4. RENDER: kartu habit
# =========================================================

def render_habit_grid():
    grid = document.getElementById("habitGrid")
    grid.innerHTML = ""

    empty_el = document.getElementById("emptyState")
    if not state["habits"]:
        empty_el.className = "empty-state"
        return
    empty_el.className = "empty-state is-hidden"

    minggu_ini = tujuh_hari_terakhir()
    hari_ini_str = tanggal_ke_str(date.today())

    for habit in state["habits"]:
        streak = hitung_streak(habit["tanggal_selesai"])

        card = document.createElement("div")
        card.className = "habit-card"

        # --- header: nama + tombol hapus ---
        top = document.createElement("div")
        top.className = "habit-card__top"

        nama = document.createElement("div")
        nama.className = "habit-card__name"
        nama.textContent = f"{habit['emoji']} {habit['nama']}"

        delete_btn = document.createElement("button")
        delete_btn.className = "habit-card__delete"
        delete_btn.textContent = "✕"
        delete_btn.title = "Hapus kebiasaan"

        def buat_delete_handler(habit_id):
            def handler(event):
                hapus_habit(habit_id)
            return handler

        delete_proxy = create_proxy(buat_delete_handler(habit["id"]))
        delete_btn.addEventListener("click", delete_proxy)

        top.appendChild(nama)
        top.appendChild(delete_btn)

        # --- info streak ---
        streak_el = document.createElement("div")
        streak_el.className = "habit-card__streak"
        streak_el.innerHTML = f"<strong>{streak} hari</strong> beruntun · {label_tahap(streak)}"

        # --- visual tanaman ---
        plant_wrap = document.createElement("div")
        plant_wrap.className = "plant-pot"
        plant_wrap.innerHTML = render_tanaman_svg(streak)

        # --- baris 7 hari ---
        week_row = document.createElement("div")
        week_row.className = "week-row"
        for i, d in enumerate(minggu_ini):
            d_str = tanggal_ke_str(d)
            dot_wrap = document.createElement("div")
            dot_wrap.className = "day-dot"

            label = document.createElement("span")
            label.className = "day-dot__label"
            label.textContent = HARI_LABEL[i]

            circle = document.createElement("span")
            circle_class = "day-dot__circle"
            if d_str in habit["tanggal_selesai"]:
                circle_class += " is-done"
            if d_str == hari_ini_str:
                circle_class += " is-today"
            circle.className = circle_class

            dot_wrap.appendChild(label)
            dot_wrap.appendChild(circle)
            week_row.appendChild(dot_wrap)

        # --- tombol centang hari ini ---
        sudah_hari_ini = hari_ini_str in habit["tanggal_selesai"]
        check_btn = document.createElement("button")
        check_btn.className = "check-btn " + ("is-done" if sudah_hari_ini else "is-pending")
        check_btn.textContent = "✓ Sudah hari ini" if sudah_hari_ini else "Tandai selesai hari ini"

        def buat_check_handler(habit_id):
            def handler(event):
                toggle_hari_ini(habit_id)
            return handler

        check_proxy = create_proxy(buat_check_handler(habit["id"]))
        check_btn.addEventListener("click", check_proxy)

        card.appendChild(top)
        card.appendChild(streak_el)
        card.appendChild(plant_wrap)
        card.appendChild(week_row)
        card.appendChild(check_btn)

        grid.appendChild(card)


# =========================================================
# 5. LOGIKA: tambah, hapus, toggle habit
# =========================================================

def tambah_habit(nama, emoji):
    nama = nama.strip()
    if not nama:
        return

    state["habits"].append({
        "id": state["next_id"],
        "nama": nama,
        "emoji": emoji,
        "tanggal_selesai": set(),
    })
    state["next_id"] += 1
    render_habit_grid()


def hapus_habit(habit_id):
    state["habits"] = [h for h in state["habits"] if h["id"] != habit_id]
    render_habit_grid()


def toggle_hari_ini(habit_id):
    hari_ini_str = tanggal_ke_str(date.today())

    for habit in state["habits"]:
        if habit["id"] == habit_id:
            if hari_ini_str in habit["tanggal_selesai"]:
                habit["tanggal_selesai"].discard(hari_ini_str)
            else:
                habit["tanggal_selesai"].add(hari_ini_str)
            break

    render_habit_grid()


# =========================================================
# 6. EVENT HANDLER: form tambah habit
# =========================================================

def on_submit_form(event):
    event.preventDefault()

    input_el = document.getElementById("habitInput")
    emoji_el = document.getElementById("habitEmoji")

    tambah_habit(input_el.value, emoji_el.value)
    input_el.value = ""


# =========================================================
# 7. DATA AWAL (contoh, agar tampilan tidak kosong saat pertama dibuka)
# =========================================================

def seed_data_contoh():
    hari_ini = date.today()

    habit1 = {
        "id": state["next_id"],
        "nama": "Minum 2L air",
        "emoji": "💧",
        "tanggal_selesai": {
            tanggal_ke_str(hari_ini - timedelta(days=i)) for i in range(4)
        },
    }
    state["next_id"] += 1

    habit2 = {
        "id": state["next_id"],
        "nama": "Baca 10 halaman",
        "emoji": "📖",
        "tanggal_selesai": {
            tanggal_ke_str(hari_ini - timedelta(days=i)) for i in range(12)
        },
    }
    state["next_id"] += 1

    habit3 = {
        "id": state["next_id"],
        "nama": "Jalan pagi",
        "emoji": "🏃",
        "tanggal_selesai": set(),
    }
    state["next_id"] += 1

    state["habits"] = [habit1, habit2, habit3]


# =========================================================
# 8. INISIALISASI
# =========================================================

def init():
    seed_data_contoh()
    render_habit_grid()

    form_proxy = create_proxy(on_submit_form)
    document.getElementById("addForm").addEventListener("submit", form_proxy)

    status_el = document.getElementById("pyStatus")
    status_el.className = "topbar__status is-ready"
    status_el.innerHTML = ""
    dot = document.createElement("span")
    dot.className = "topbar__statusDot"
    status_el.appendChild(dot)
    status_el.appendChild(document.createTextNode("Python aktif — Pyodide siap"))


init()
