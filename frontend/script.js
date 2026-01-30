// ================= KONFIGURASI API =================
const API_URL = "http://127.0.0.1:8000/api/plants/";
const AUTH_TOKEN = "Token 4731618cd19863aef26e13093eda1f1e59c093a7";

let plants = [];
let transaksi = JSON.parse(localStorage.getItem("transaksi")) || [];

// ================= 1. FUNGSI LOGIN =================
function login() {
    const user = document.getElementById("username").value.trim();
    const pass = document.getElementById("password").value.trim();

    // Sesuai permintaan: MariaBanilo & 12345
    if (user === "MariaBanilo" && pass === "12345") {
        document.getElementById("login-card").classList.add("hidden");
        document.getElementById("main-dashboard").classList.remove("hidden");
        document.getElementById("logout-btn").classList.remove("hidden");
        
        fetchPlants(); // Ambil data dari server
        renderTransaksi();
    } else {
        alert("Username atau password salah! (Cek huruf besar/kecil)");
    }
}

// ================= 2. AMBIL DATA (GET) =================
async function fetchPlants() {
    try {
        const response = await fetch(API_URL, {
            method: 'GET',
            headers: { 
                'Authorization': AUTH_TOKEN,
                'Accept': 'application/json'
            }
        });

        if (response.ok) {
            plants = await response.json();
            renderPlants();
        } else {
            console.error("Gagal mengambil data dari server.");
        }
    } catch (error) {
        console.error("Error Koneksi:", error);
    }
}

// ================= 3. TAMBAH DATA (POST) =================
async function addPlant() {
    const pop = document.getElementById("add-pop").value;
    const sci = document.getElementById("add-sci").value;
    const stok = document.getElementById("add-stok").value;

    if (!pop || !sci || !stok) {
        alert("Semua kolom (Nama Populer, Ilmiah, Stok) wajib diisi!");
        return;
    }

    // DISESUAIKAN DENGAN SKEMA SWAGGER TERBARU KAMU
    const plantData = {
        "scientific_name": sci,
        "popular_name": pop,
        "stock": parseInt(stok),       // Harus Integer
        "price": "50000.0",            // Harus String (sesuai skema)
        "supplier": 1,                 // Harus Integer
        "care_instructions": [ 1 ]     // Harus Array
    };

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': AUTH_TOKEN,
                'Accept': 'application/json'
            },
            body: JSON.stringify(plantData)
        });

        if (response.status === 201 || response.ok) {
            const result = await response.json();
            console.log("Berhasil:", result);
            
            // Catat transaksi
            transaksi.push(`➕ Berhasil menambahkan <b>${pop}</b> ke Server`);
            saveData();
            
            // Refresh tampilan
            fetchPlants(); 
            renderTransaksi();

            // Reset Input
            document.getElementById("add-pop").value = "";
            document.getElementById("add-sci").value = "";
            document.getElementById("add-stok").value = "";
        } else {
            const errorDetail = await response.json();
            console.error("Detail Error:", errorDetail);
            alert("Gagal POST! Cek console F12 untuk detail field yang salah.");
        }
    } catch (error) {
        console.error("Koneksi Error:", error);
        alert("Server tidak merespon.");
    }
}

// ================= 4. HAPUS DATA (DELETE) =================
async function deletePlant(id) {
    if (!confirm("Yakin ingin menghapus tanaman ini?")) return;

    try {
        const response = await fetch(`${API_URL}${id}/`, {
            method: 'DELETE',
            headers: { 'Authorization': AUTH_TOKEN }
        });

        if (response.ok) {
            transaksi.push(`🗑️ Menghapus tanaman ID: ${id}`);
            saveData();
            fetchPlants(); // Refresh list
            renderTransaksi();
        } else {
            alert("Gagal menghapus dari server.");
        }
    } catch (error) {
        console.error("Error Delete:", error);
    }
}

// ================= 5. RENDER & STORAGE =================
function renderPlants() {
    const list = document.getElementById("plant-list");
    list.innerHTML = "";

    // Sesuaikan p.popular_name & p.scientific_name dengan key JSON dari server
    plants.forEach(p => {
        list.innerHTML += `
        <tr>
            <td>${p.popular_name}<br><small class="text-muted">${p.scientific_name || "-"}</small></td>
            <td>${p.stock}</td>
            <td>
                <button class="btn btn-danger btn-sm" onclick="deletePlant(${p.id})">Hapus</button>
            </td>
        </tr>`;
    });
}

function renderTransaksi() {
    const log = document.getElementById("transaksi-list");
    log.innerHTML = transaksi.map(t => `<div class="mb-1 small border-bottom pb-1">${t}</div>`).join("");
}

function saveData() {
    localStorage.setItem("transaksi", JSON.stringify(transaksi));
}

function logout() {
    if(confirm("Keluar dari sistem?")) {
        location.reload(); 
    }
}