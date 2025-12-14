console.log("Dashboard loaded.");
// ========== ACTIVE TAB HANDLING ==========

// Run only inside dashboard page
const dashboardRoot = document.querySelector(".dashboard-page");
if (dashboardRoot) {

    // Select all nav buttons inside dashboard
    const navButtons = dashboardRoot.querySelectorAll(".nav-btn");

    navButtons.forEach(btn => {
        btn.addEventListener("click", () => {

            // Remove active from all buttons
            navButtons.forEach(b => b.classList.remove("active"));

            // Add active to the clicked one
            btn.classList.add("active");
        });
    });
}
const productSelect = document.getElementById("product-select");
const priceField = document.getElementById("price-field");

if (productSelect && priceField) {
    function updatePrice() {
        const selected = productSelect.options[productSelect.selectedIndex];
        const price = selected.dataset.price || 0;
        priceField.value = price;
    }

    // Update when item changes
    productSelect.addEventListener("change", updatePrice);

    // Update on page load
    updatePrice();
}
// Open modal
function openConfirmModal(onConfirm) {
    const modal = document.getElementById("confirmModal");
    modal.style.display = "flex";

    document.getElementById("confirmYes").onclick = () => {
        modal.style.display = "none";
        onConfirm();
    };

    document.getElementById("confirmNo").onclick = () => {
        modal.style.display = "none";
    };
}

// Button click -> show modal
const recordBtn = document.getElementById("recordBtn");
if (recordBtn) {
    recordBtn.addEventListener("click", function (e) {
        e.preventDefault();
        openConfirmModal(() => {
            document.getElementById("purchaseForm").submit();
        });
    });
}
function filterInventory() {
    let input = document.getElementById("searchInput").value.toLowerCase();
    let table = document.getElementById("inventoryTable");
    let rows = table.getElementsByTagName("tr");

    for (let i = 1; i < rows.length; i++) {
        let productCell = rows[i].getElementsByTagName("td")[0];
        if (productCell) {
            let text = productCell.textContent.toLowerCase();
            rows[i].style.display = text.includes(input) ? "" : "none";
        }
    }
}

function clearSearch() {
    document.getElementById("searchInput").value = "";
    filterTable();
}


document.addEventListener('DOMContentLoaded', function () {
  // Elements
  const editModal = document.getElementById('editModal');
  const editForm = document.getElementById('editForm');
  const editName = document.getElementById('editName');
  const editStock = document.getElementById('editStock');
  const editPrice = document.getElementById('editPrice');
  const editCancel = document.getElementById('editCancel');

  // Open modal when any edit button clicked (event delegation)
  document.addEventListener('click', function (e) {
    const btn = e.target.closest('.edit-btn');
    if (!btn) return;

    const id = btn.dataset.id;
    const name = btn.dataset.name || '';
    const stock = btn.dataset.stock || '';
    const price = btn.dataset.price || '';

    // populate form
    editName.value = name;
    editStock.value = stock;
    editPrice.value = price;

    // set form action to the update route
    editForm.action = `/inventory/update/${id}`;

    // show modal
    editModal.style.display = 'flex';
  });

  // Cancel button closes modal
  editCancel.addEventListener('click', function () {
    editModal.style.display = 'none';
  });

  // close modal when click outside the box
  editModal.addEventListener('click', function (ev) {
    if (ev.target === editModal) editModal.style.display = 'none';
  });
});
// ======================== DELETE MODAL ========================
 const deleteModal = document.getElementById("deleteModal");
    const deleteForm = document.getElementById("deleteForm");
    const deleteCancel = document.getElementById("deleteCancel");

    // Open DELETE modal
    document.addEventListener("click", function (e) {
        const btn = e.target.closest(".delete-btn");
        if (!btn) return;

        const id = btn.dataset.id;

        deleteForm.action = `/inventory/delete/${id}`;

        deleteModal.style.display = "flex";
    });

    // Close DELETE modal
    deleteCancel.addEventListener("click", () => {
        deleteModal.style.display = "none";
    });

    deleteModal.addEventListener("click", (e) => {
        if (e.target === deleteModal) deleteModal.style.display = "none";
    });