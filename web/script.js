const API = "http://localhost:8080/api/medicines";
let medicines = [];
let currentFilter = "all";

const $ = id => document.getElementById(id);

function showMessage(message) {
    const box = $("message");
    box.textContent = message;
    box.classList.add("show");
    setTimeout(() => box.classList.remove("show"), 2500);
}

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options
    });

    if (!response.ok) {
        const error = await response.text();
        throw new Error(error || `Request failed: ${response.status}`);
    }

    if (response.status === 204) return null;
    return response.json();
}

function getStatus(medicine) {
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const expiry = new Date(medicine.expiryDate + "T00:00:00");
    const days = Math.ceil((expiry - today) / 86400000);

    if (days < 0) return "expired";
    if (days <= 30) return "expiring";
    return "safe";
}

// Calculate remaining days until expiry
function getRemainingDays(expiryDate) {
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const expiry = new Date(expiryDate + "T00:00:00");

    const days = Math.round(
        (expiry - today) / 86400000
    );

    if (days < 0) {
        return `Expired ${Math.abs(days)} day(s) ago`;
    }

    if (days === 0) {
        return "Expires today";
    }

    return `${days} day(s) left`;
}

async function loadMedicines() {
    try {
        medicines = await apiRequest(API);
        if (!Array.isArray(medicines)) medicines = [];

        updateDashboard();
        renderMedicines();
    } catch (error) {
        showMessage("Cannot connect to Java server. Start it first.");
        console.error(error);
    }
}

function updateDashboard() {
    $("totalMedicines").textContent = medicines.length;

    $("totalStock").textContent =
        medicines.reduce((sum, m) => sum + Number(m.quantity), 0);

    $("expiredMedicines").textContent =
        medicines.filter(m => getStatus(m) === "expired").length;

    $("expiringMedicines").textContent =
        medicines.filter(m => getStatus(m) === "expiring").length;

    $("safeMedicines").textContent =
        medicines.filter(m => getStatus(m) === "safe").length;
}

function renderMedicines() {
    const search = $("searchInput").value.toLowerCase();

    let list = medicines.filter(m =>
        (m.name || "").toLowerCase().includes(search) ||
        (m.category || "").toLowerCase().includes(search)
    );

    if (currentFilter !== "all" && currentFilter !== "stock") {
        list = list.filter(m => getStatus(m) === currentFilter);
    }

    const sort = $("sortSelect").value;

    if (sort === "name") {
        list.sort((a, b) => a.name.localeCompare(b.name));
    } else if (sort === "expiry") {
        list.sort((a, b) => a.expiryDate.localeCompare(b.expiryDate));
    } else if (sort === "quantity") {
        list.sort((a, b) => Number(a.quantity) - Number(b.quantity));
    }

    $("medicineTableBody").innerHTML = "";

    $("emptyMessage").style.display = list.length ? "none" : "block";

    list.forEach(m => {
        const status = getStatus(m);
        const remainingDays = getRemainingDays(m.expiryDate);
        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${escapeHTML(m.name)}</td>
            <td>${escapeHTML(m.category)}</td>
            <td>${Number(m.quantity)}</td>
            <td>${escapeHTML(m.expiryDate)}</td>
            <td>${escapeHTML(remainingDays)}</td>
            <td><span class="status ${status}">
                ${status === "expiring" ? "Expiring Soon" :
                  status.charAt(0).toUpperCase() + status.slice(1)}
            </span></td>
            <td>
                <button class="action-btn" data-action="edit"
                    data-id="${escapeHTML(m.id)}">Edit</button>
                <button class="action-btn sell-btn" data-action="sell"
                    data-id="${escapeHTML(m.id)}">Sell</button>
                <button class="action-btn delete-btn" data-action="delete"
                    data-id="${escapeHTML(m.id)}">Delete</button>
            </td>
        `;

        $("medicineTableBody").appendChild(row);
    });
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function openMedicineModal(medicine = null) {
    $("medicineForm").reset();
    $("medicineId").value = medicine ? medicine.id : "";
    $("modalTitle").textContent = medicine ? "Edit Medicine" : "Add Medicine";

    if (medicine) {
        $("medicineName").value = medicine.name;
        $("medicineCategory").value = medicine.category;
        $("medicineQuantity").value = medicine.quantity;
        $("medicineExpiry").value = medicine.expiryDate;
    }

    $("medicineModal").classList.add("show");
}

function closeMedicineModal() {
    $("medicineModal").classList.remove("show");
}

function closeSellModal() {
    $("sellModal").classList.remove("show");
}

// Navigation
document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", () => {
        const page = link.dataset.page;

        document.querySelectorAll(".nav-link").forEach(item =>
            item.classList.remove("active")
        );

        link.classList.add("active");

        document.querySelectorAll(".page").forEach(item =>
            item.classList.remove("active")
        );

        if (page === "add") {
            openMedicineModal();
            $("dashboard").classList.add("active");
        } else {
            $(page).classList.add("active");
        }
    });
});

// Add medicine buttons
$("addMedicineBtn").addEventListener("click", () => openMedicineModal());
$("dashboardAddBtn").addEventListener("click", () => openMedicineModal());

// Close medicine modal
$("closeModal").addEventListener("click", closeMedicineModal);
$("cancelBtn").addEventListener("click", closeMedicineModal);

// Save or update medicine through Java
$("medicineForm").addEventListener("submit", async event => {
    event.preventDefault();

    const id = $("medicineId").value;

    const medicine = {
        name: $("medicineName").value.trim(),
        category: $("medicineCategory").value.trim(),
        quantity: Number($("medicineQuantity").value),
        expiryDate: $("medicineExpiry").value
    };

    if (!medicine.name || !medicine.category ||
        !medicine.expiryDate || medicine.quantity < 0) {
        showMessage("Please enter valid medicine details.");
        return;
    }

    try {
        if (id) {
            await apiRequest(`${API}/${encodeURIComponent(id)}`, {
                method: "PUT",
                body: JSON.stringify(medicine)
            });
            showMessage("Medicine updated successfully.");
        } else {
            await apiRequest(API, {
                method: "POST",
                body: JSON.stringify(medicine)
            });
            showMessage("Medicine added successfully.");
        }

        closeMedicineModal();
        await loadMedicines();

    } catch (error) {
        showMessage(error.message);
    }
});

// Inventory actions
$("medicineTableBody").addEventListener("click", async event => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;

    const id = button.dataset.id;
    const action = button.dataset.action;
    const medicine = medicines.find(m => String(m.id) === id);

    if (!medicine) return;

    if (action === "edit") {
        openMedicineModal(medicine);
    }

    if (action === "delete") {
        if (!confirm(`Delete ${medicine.name}?`)) return;

        try {
            await apiRequest(`${API}/${encodeURIComponent(id)}`, {
                method: "DELETE"
            });
            showMessage("Medicine deleted.");
            await loadMedicines();
        } catch (error) {
            showMessage(error.message);
        }
    }

    if (action === "sell") {

        // Prevent selling expired medicines
        if (getStatus(medicine) === "expired") {
            showMessage("You can't sell expired medicine.");
            return;
        }

        $("sellMedicineId").value = id;
        $("sellMedicineName").value = medicine.name;
        $("availableQuantity").value = medicine.quantity;
        $("sellQuantity").value = "";
        $("sellQuantity").max = medicine.quantity;
        $("sellModal").classList.add("show");
    }
});

// Sell medicine through Java
$("sellForm").addEventListener("submit", async event => {
    event.preventDefault();

    const id = $("sellMedicineId").value;
    const quantity = Number($("sellQuantity").value);

    const medicine = medicines.find(m => String(m.id) === id);

    if (!medicine) return;

    // Check expiry again before submitting sale
    if (getStatus(medicine) === "expired") {
        closeSellModal();
        showMessage("You can't sell expired medicine.");
        return;
    }

    if (quantity <= 0 ||
        quantity > Number(medicine.quantity)) {
        showMessage("Enter a valid sale quantity.");
        return;
    }

    try {
        await apiRequest(`${API}/${encodeURIComponent(id)}/sell`, {
            method: "POST",
            body: JSON.stringify({ quantity })
        });

        closeSellModal();
        showMessage("Stock updated successfully.");
        await loadMedicines();

    } catch (error) {
        showMessage(error.message);
    }
});

$("cancelSellBtn").addEventListener("click", closeSellModal);
$("closeSellModal").addEventListener("click", closeSellModal);

// Search and sorting
$("searchInput").addEventListener("input", renderMedicines);
$("sortSelect").addEventListener("change", renderMedicines);

// Refresh: clear search and filters, then show all medicines
$("refreshBtn").addEventListener("click", async () => {
    $("searchInput").value = "";
    currentFilter = "all";

    await loadMedicines();
});

// Dashboard category filters
document.querySelectorAll(".stat-card").forEach(card => {
    card.addEventListener("click", () => {
        currentFilter = card.dataset.filter || "all";

        document.querySelectorAll(".page").forEach(page =>
            page.classList.remove("active")
        );

        $("inventory").classList.add("active");

        document.querySelectorAll(".nav-link").forEach(link =>
            link.classList.toggle(
                "active", link.dataset.page === "inventory"
            )
        );

        renderMedicines();
    });
});

// Initial loading
loadMedicines();