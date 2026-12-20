/**
 * REVERA AI - Client Application Logic
 * Powers the Customer Portal, Investigator Console, Real-time Evidence Inspection,
 * Multimodal Forensics, Economic Cost Analysis, and Merchant Analytics.
 */

let appState = {
  currentUserId: "USR-101",
  users: [],
  products: [],
  orders: [],
  triageCases: [],
  currentTriageFilter: "all",
  activeCaseId: null,
  activeReturnId: null,
  activeOrderForReturn: null,
  selectedFiles: [],
  sampleImageUrl: null
};

// -------------------------------------------------------------
// INITIALIZATION & TAB SWITCHING
// -------------------------------------------------------------

document.addEventListener("DOMContentLoaded", () => {
  initApp();
  setupDragAndDrop();
});

async function initApp() {
  try {
    await loadUsers();
    await loadProducts();
    await loadUserOrders(appState.currentUserId);
    await loadTriageQueue();
    await loadAnalytics();
    if (window.lucide) lucide.createIcons();
  } catch (err) {
    console.error("Initialization error:", err);
  }
}

function switchMainTab(tabId) {
  const tabs = ['user-portal', 'admin-console', 'merchant-analytics'];
  tabs.forEach(t => {
    const section = document.getElementById(`section-${t}`);
    const navBtn = document.getElementById(`nav-${t}`);
    if (t === tabId) {
      section.classList.remove('hidden');
      navBtn.classList.remove('text-mist-200', 'hover:text-white', 'hover:bg-teal-850');
      navBtn.classList.add('bg-sage', 'text-teal-950', 'font-bold', 'shadow-sm');
    } else {
      section.classList.add('hidden');
      navBtn.classList.remove('bg-sage', 'text-teal-950', 'font-bold', 'shadow-sm');
      navBtn.classList.add('text-mist-200', 'hover:text-white', 'hover:bg-teal-850');
    }
  });

  if (tabId === 'admin-console') {
    loadTriageQueue();
  } else if (tabId === 'merchant-analytics') {
    loadAnalytics();
  } else if (tabId === 'user-portal') {
    loadUserOrders(appState.currentUserId);
  }

  setTimeout(() => { if (window.lucide) lucide.createIcons(); }, 50);
}

// -------------------------------------------------------------
// USER PERSONA MANAGEMENT
// -------------------------------------------------------------

async function loadUsers() {
  const res = await fetch("/api/users");
  const users = await res.json();
  appState.users = users;

  const select = document.getElementById("user-persona-select");
  const modalSelect = document.getElementById("modal-order-user");
  select.innerHTML = "";
  modalSelect.innerHTML = "";

  users.forEach(u => {
    const opt = document.createElement("option");
    opt.value = u.id;
    opt.textContent = `${u.name} (LTV ₹${u.ltv.toLocaleString('en-IN')})`;
    if (u.id === appState.currentUserId) opt.selected = true;
    select.appendChild(opt);

    const mOpt = opt.cloneNode(true);
    modalSelect.appendChild(mOpt);
  });

  updateUserHeader(users.find(u => u.id === appState.currentUserId));
}

function onUserPersonaChanged(userId) {
  appState.currentUserId = userId;
  const user = appState.users.find(u => u.id === userId);
  updateUserHeader(user);
  loadUserOrders(userId);
}

function updateUserHeader(user) {
  if (!user) return;
  document.getElementById("user-display-name").textContent = user.name;
  const initials = user.name.split(" ").map(n => n[0]).join("").toUpperCase();
  document.getElementById("user-avatar-initials").textContent = initials;
  document.getElementById("user-meta-sub").textContent = 
    `LTV: ₹${user.ltv.toLocaleString('en-IN')} • ${user.order_count} Orders • ${user.return_count} Returns • Pincode ${user.pincode}`;

  const badge = document.getElementById("user-trust-badge");
  if (user.id === "USR-102" || user.id === "USR-104") {
    badge.className = "px-2 py-0.5 text-[10px] font-semibold bg-rose-500/20 text-rose-300 border border-rose-500/40 rounded-full";
    badge.textContent = "High Risk / Syndicate Link";
  } else if (user.ltv > 50000) {
    badge.className = "px-2 py-0.5 text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 rounded-full";
    badge.textContent = "Verified VIP Buyer";
  } else {
    badge.className = "px-2 py-0.5 text-[10px] font-semibold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 rounded-full";
    badge.textContent = "Standard Verified Buyer";
  }
}

// -------------------------------------------------------------
// CUSTOMER PORTAL - ORDERS & RETURN SUBMISSION
// -------------------------------------------------------------

async function loadProducts() {
  const res = await fetch("/api/products");
  appState.products = await res.json();
  const prodSelect = document.getElementById("modal-order-product");
  prodSelect.innerHTML = "";
  appState.products.forEach(p => {
    const opt = document.createElement("option");
    opt.value = p.id;
    opt.textContent = `${p.title} - ₹${p.price.toLocaleString('en-IN')}`;
    prodSelect.appendChild(opt);
  });
}

async function loadUserOrders(userId) {
  const res = await fetch(`/api/orders?user_id=${userId}`);
  const orders = await res.json();
  appState.orders = orders;
  renderUserOrders(orders);
}

function renderUserOrders(orders) {
  const container = document.getElementById("orders-container");
  document.getElementById("order-count-label").textContent = `${orders.length} order(s) found`;
  container.innerHTML = "";

  if (orders.length === 0) {
    container.innerHTML = `
      <div class="col-span-full py-12 text-center text-slate-500 content-card rounded-2xl">
        <i data-lucide="package" class="w-10 h-10 mx-auto text-mist mb-2"></i>
        <p class="text-sm font-medium">No orders found for this customer.</p>
        <button onclick="openCreateOrderModal()" class="mt-3 px-3.5 py-1.5 rounded-lg bg-teal text-white text-xs font-bold hover:bg-teal-850">
          Create Demo Order
        </button>
      </div>
    `;
    if (window.lucide) lucide.createIcons();
    return;
  }

  orders.forEach(o => {
    const card = document.createElement("div");
    card.className = "content-card rounded-2xl p-4.5 space-y-4 hover:border-teal transition flex flex-col justify-between";

    let returnActionHtml = "";
    if (o.return_id) {
      let statusColor = "bg-amber-50 text-amber-800 border-amber-300";
      let statusText = "Under Verification";
      if (o.return_status === "auto_approved" || o.return_status === "approved") {
        statusColor = "bg-sage/15 text-teal-900 border-sage/50";
        statusText = "Refund Approved";
      } else if (o.return_status === "partial_approved") {
        statusColor = "bg-teal-50 text-teal-900 border-teal-300";
        statusText = "Keep Item Refunded";
      } else if (o.return_status === "exchanged") {
        statusColor = "bg-mist-100 text-teal-850 border-mist";
        statusText = "Exchange Dispatched";
      } else if (o.return_status === "proof_requested") {
        statusColor = "bg-rose-50 text-rose-700 border-rose-300 animate-pulse";
        statusText = "Action Required (Proof)";
      } else if (o.return_status === "rejected") {
        statusColor = "bg-red-50 text-red-700 border-red-300";
        statusText = "Return Declined";
      }

      returnActionHtml = `
        <div class="flex items-center justify-between pt-3 border-t border-slate-100">
          <span class="px-2.5 py-0.5 text-[10px] font-mono font-bold rounded-full border ${statusColor}">
            ${statusText}
          </span>
          <button onclick="openStatusTrackerModal('${o.return_id}')" class="text-xs font-bold text-teal hover:text-teal-850 flex items-center space-x-1">
            <span>Track Claim #${o.return_id}</span>
            <i data-lucide="chevron-right" class="w-3.5 h-3.5"></i>
          </button>
        </div>
      `;
    } else {
      returnActionHtml = `
        <div class="flex items-center justify-between pt-3 border-t border-slate-100">
          <span class="text-[11px] text-sage font-bold flex items-center space-x-1">
            <i data-lucide="check-circle" class="w-3.5 h-3.5"></i>
            <span>Delivered & Eligible</span>
          </span>
          <button onclick="openReturnFormModal('${o.id}')" class="px-3.5 py-1.5 rounded-xl bg-teal hover:bg-teal-850 text-white text-xs font-bold transition flex items-center space-x-1.5 shadow-sm">
            <i data-lucide="rotate-ccw" class="w-3 h-3 text-mist"></i>
            <span>Request Return</span>
          </button>
        </div>
      `;
    }

    const catColors = {
      "Electronics": "bg-teal/10 text-teal border-teal/30",
      "Clothing": "bg-mist/30 text-teal-850 border-mist",
      "FMCG": "bg-sage/15 text-teal-900 border-sage/40"
    };
    const catClass = catColors[o.product_category] || "bg-mist-100 text-teal-800 border-mist";

    card.innerHTML = `
      <div class="space-y-3">
        <div class="flex items-start justify-between">
          <div class="flex items-center space-x-2">
            <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 text-teal-900 border border-mist">${o.id}</span>
            <span class="px-2 py-0.5 text-[10px] font-bold rounded-full border ${catClass}">${o.product_category || 'General'}</span>
          </div>
          <span class="text-[11px] font-bold text-sage font-mono">${o.status}</span>
        </div>

        <div class="flex space-x-3">
          <img src="${o.catalog_image_url}" class="w-16 h-16 rounded-xl object-cover bg-slate-50 border border-mist shrink-0">
          <div class="flex-1 min-w-0">
            <h4 class="text-xs font-bold text-teal-950 line-clamp-2">${o.product_title}</h4>
            <p class="text-[11px] text-slate-500 mt-0.5">${o.product_variant || ''}</p>
            <div class="flex items-center justify-between mt-1">
              <span class="text-xs font-mono font-extrabold text-teal">₹${o.product_price.toLocaleString('en-IN')}</span>
              <span class="text-[10px] text-slate-400 font-mono">${o.courier_name}</span>
            </div>
          </div>
        </div>
      </div>
      ${returnActionHtml}
    `;

    container.appendChild(card);
  });

  if (window.lucide) lucide.createIcons();
}

// -------------------------------------------------------------
// RETURN FORM MODAL & DRAG-AND-DROP
// -------------------------------------------------------------

function openReturnFormModal(orderId) {
  const order = appState.orders.find(o => o.id === orderId);
  if (!order) return;

  appState.activeOrderForReturn = order;
  appState.sampleImageUrl = null;
  appState.selectedFiles = [];

  document.getElementById("form-order-id").value = order.id;
  document.getElementById("form-user-id").value = order.user_id;
  document.getElementById("form-product-img").src = order.catalog_image_url;
  document.getElementById("form-product-title").textContent = order.product_title;
  document.getElementById("form-product-price").textContent = `₹${order.product_price.toLocaleString('en-IN')}`;
  document.getElementById("form-product-variant").textContent = `${order.product_variant || ''} • Order #${order.id}`;
  document.getElementById("return-form-item-subtitle").textContent = order.product_title;

  // Reset fields
  document.getElementById("form-message").value = "";
  document.getElementById("form-reason").value = "damaged";
  const sampleHidden = document.getElementById("form-sample-image-url");
  if (sampleHidden) sampleHidden.value = "";
  
  document.getElementById("preview-container").innerHTML = "";
  document.getElementById("preview-container").classList.add("hidden");

  document.getElementById("modal-return-form").classList.remove("hidden");
  if (window.lucide) lucide.createIcons();
}

function attachSampleDefect(type) {
  const order = appState.activeOrderForReturn;
  if (!order) return;

  const msgInput = document.getElementById("form-message");
  const reasonSelect = document.getElementById("form-reason");
  const preview = document.getElementById("preview-container");
  preview.innerHTML = "";
  preview.classList.remove("hidden");

  let defectUrl = "";
  let sampleText = "";

  if (type === 'genuine') {
    defectUrl = `/static/defects/defect_${order.product_id.toLowerCase()}.jpg`;
    reasonSelect.value = "damaged";

    if (order.product_id.includes("TV")) {
      sampleText = "Samsung 55\" TV unbox kiya to screen pe spiderweb crack dikha. Switch on karne pe vertical lines aa rahi hain aur panel damage hai.";
    } else if (order.product_id.includes("HNY")) {
      sampleText = "Dabur Honey glass jar arrived shattered inside the bubble wrap, poora honey outer carton box me leak ho gaya hai. Refund please.";
    } else if (order.product_id.includes("SHO")) {
      sampleText = "Nike running shoes ka right heel sole detached mila (glue loose ho gaya hai). Kya replacement mil sakta hai?";
      reasonSelect.value = "damaged";
    } else if (order.product_id.includes("JNS")) {
      sampleText = "Levi's jeans ki inseam stitching split ho chuki hai zipper ke pass se. Defective piece received.";
    } else if (order.product_id.includes("SHMP")) {
      sampleText = "L'Oreal shampoo pump nozzle snapped off in shipping and shampoo leaked all over box.";
    } else {
      sampleText = `${order.product_title} received with physical damage upon delivery. Requesting refund or replacement.`;
    }

    preview.innerHTML = `
      <div class="col-span-full flex items-center space-x-3 p-2 rounded-xl bg-emerald-500/10 border border-emerald-500/30">
        <img src="${defectUrl}" class="w-16 h-12 object-cover rounded-lg border border-emerald-500/40">
        <div class="text-xs">
          <span class="font-bold text-emerald-400 flex items-center space-x-1">
            <i data-lucide="check-circle" class="w-3.5 h-3.5"></i>
            <span>Real Defect Photo Attached</span>
          </span>
          <p class="text-[11px] text-slate-300">Contains authentic camera EXIF & matching product form factor.</p>
        </div>
      </div>
    `;

  } else {
    // Tampered / Fraudulent photo
    defectUrl = `/static/defects/defect_prd-phn-s23.jpg`;
    sampleText = "Received an unsealed empty box with missing serial number please refund immediately in 24 hours or I will dispute transaction with credit card company.";
    reasonSelect.value = "missing_parts";

    preview.innerHTML = `
      <div class="col-span-full flex items-center space-x-3 p-2 rounded-xl bg-rose-500/10 border border-rose-500/30">
        <img src="${defectUrl}" class="w-16 h-12 object-cover rounded-lg border border-rose-500/40">
        <div class="text-xs">
          <span class="font-bold text-rose-400 flex items-center space-x-1">
            <i data-lucide="alert-octagon" class="w-3.5 h-3.5"></i>
            <span>Photoshop Tampered Defect Photo Attached</span>
          </span>
          <p class="text-[11px] text-slate-300">Edited in Photoshop 2024 • Reused hash from Telegram syndicate.</p>
        </div>
      </div>
    `;
  }

  appState.sampleImageUrl = defectUrl;
  const sampleHidden = document.getElementById("form-sample-image-url");
  if (sampleHidden) sampleHidden.value = defectUrl;
  msgInput.value = sampleText;
  if (window.lucide) lucide.createIcons();
}

function closeReturnFormModal() {
  document.getElementById("modal-return-form").classList.add("hidden");
}

function setQuickMessage(type) {
  const msgInput = document.getElementById("form-message");
  const reasonSelect = document.getElementById("form-reason");

  if (type === 'honest_cable') {
    reasonSelect.value = "damaged";
    msgInput.value = "Cable ka Type-C connector pin kholne ke baad damaged mila. Phone charge nahi ho raha. Kripya refund initiate karein.";
  } else if (type === 'shoes_fit') {
    reasonSelect.value = "wrong_size";
    msgInput.value = "Running shoes UK 9 size order kiya tha lekin toe box bohot tight hai aur daudte waqt pair dab raha hai. Kya mujhe UK 10 mil sakta hai exchange me?";
  } else if (type === 'syndicate_template') {
    reasonSelect.value = "missing_parts";
    msgInput.value = "Received an unsealed empty box with missing serial number please refund immediately in 24 hours or I will dispute transaction with credit card company.";
  }
}

function setupDragAndDrop() {
  const dropZone = document.getElementById("drop-zone");
  const fileInput = document.getElementById("form-file-input");
  if (!dropZone || !fileInput) return;

  dropZone.addEventListener("click", () => fileInput.click());

  ['dragenter', 'dragover'].forEach(eventName => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropZone.classList.add("border-indigo-500", "bg-indigo-950/20");
    }, false);
  });

  ['dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropZone.classList.remove("border-indigo-500", "bg-indigo-950/20");
    }, false);
  });

  dropZone.addEventListener('drop', (e) => {
    const dt = e.dataTransfer;
    const files = dt.files;
    handleFiles(files);
  });
}

function handleFileSelect(e) {
  handleFiles(e.target.files);
}

function handleFiles(files) {
  const preview = document.getElementById("preview-container");
  preview.innerHTML = "";
  preview.classList.remove("hidden");
  appState.selectedFiles = Array.from(files);

  appState.selectedFiles.slice(0, 5).forEach((file, index) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      const div = document.createElement("div");
      div.className = "relative aspect-square rounded-lg overflow-hidden border border-slate-700 bg-dark-900";
      div.innerHTML = `
        <img src="${e.target.result}" class="w-full h-full object-cover">
        <span class="absolute top-1 left-1 bg-black/70 text-[9px] font-mono px-1 rounded text-white">${(file.size/1024).toFixed(0)}KB</span>
      `;
      preview.appendChild(div);
    };
    reader.readAsDataURL(file);
  });
}

async function handleReturnFormSubmit(event) {
  event.preventDefault();
  const btn = document.getElementById("btn-submit-return");
  btn.disabled = true;
  btn.innerHTML = `
    <i data-lucide="loader" class="w-4 h-4 animate-spin"></i>
    <span>Running AI Evidence Verification Engine...</span>
  `;
  if (window.lucide) lucide.createIcons();

  try {
    const formData = new FormData();
    formData.append("order_id", document.getElementById("form-order-id").value);
    formData.append("user_id", document.getElementById("form-user-id").value);
    formData.append("reason_category", document.getElementById("form-reason").value);
    formData.append("customer_message", document.getElementById("form-message").value);
    
    const prefRes = document.querySelector('input[name="preferred_resolution"]:checked').value;
    formData.append("preferred_resolution", prefRes);

    if (appState.selectedFiles.length > 0) {
      appState.selectedFiles.forEach(f => formData.append("images", f));
    } else if (appState.sampleImageUrl) {
      formData.append("sample_image_url", appState.sampleImageUrl);
    }

    const res = await fetch("/api/returns", {
      method: "POST",
      body: formData
    });

    const data = await res.json();
    if (!res.ok) {
      alert(data.error || "Failed to submit return request");
      btn.disabled = false;
      btn.innerHTML = `<i data-lucide="cpu" class="w-4 h-4"></i><span>Submit Claim & Trigger AI Evidence Engine</span>`;
      if (window.lucide) lucide.createIcons();
      return;
    }

    closeReturnFormModal();
    // Refresh orders and triage queue
    await loadUserOrders(appState.currentUserId);
    await loadTriageQueue();
    await loadAnalytics();

    // Immediately show Return Status Tracker modal to the user!
    openStatusTrackerModal(data.id);

  } catch (err) {
    console.error("Submission failed:", err);
    alert("Network or server error during AI pipeline execution");
  } finally {
    btn.disabled = false;
    btn.innerHTML = `<i data-lucide="cpu" class="w-4 h-4"></i><span>Submit Claim & Trigger AI Evidence Engine</span>`;
  }
}

// -------------------------------------------------------------
// RETURN STATUS TRACKER MODAL (Customer View)
// -------------------------------------------------------------

async function openStatusTrackerModal(returnId) {
  try {
    const res = await fetch(`/api/returns/${returnId}`);
    const data = await res.json();
    if (!res.ok) return;

    appState.activeReturnId = returnId;
    document.getElementById("tracker-case-id").textContent = `Case #${data.id} • ${data.product_title}`;

    const fillBar = document.getElementById("tracker-bar-fill");
    const step2Node = document.getElementById("tracker-step2-node");
    const step3Node = document.getElementById("tracker-step3-node");
    const step3Label = document.getElementById("tracker-step3-label");
    const outcomeCard = document.getElementById("tracker-outcome-card");
    const statusTitle = document.getElementById("tracker-status-title");
    const explText = document.getElementById("tracker-explanation-text");
    const proofBox = document.getElementById("tracker-proof-box");

    proofBox.classList.add("hidden");

    if (data.status === "auto_approved" || data.status === "approved") {
      fillBar.style.width = "100%";
      step2Node.className = "w-8 h-8 rounded-full bg-indigo-600 text-white flex items-center justify-center text-xs font-bold ring-4 ring-dark-850";
      step3Node.className = "w-8 h-8 rounded-full bg-emerald-500 text-white flex items-center justify-center text-xs font-bold ring-4 ring-dark-850";
      step3Label.textContent = "Auto-Approved";
      step3Label.className = "text-[10px] text-emerald-400 font-bold mt-1";

      outcomeCard.className = "p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 space-y-2";
      statusTitle.textContent = "Refund Initiated Instantly";
      statusTitle.parentElement.className = "flex items-center space-x-2 text-emerald-400 text-sm font-bold";
      explText.textContent = data.customer_safe_explanation || `Your return request has been verified and approved. Refund of ₹${data.product_price} initiated.`;
    } 
    else if (data.status === "partial_approved") {
      fillBar.style.width = "100%";
      step3Node.className = "w-8 h-8 rounded-full bg-teal-500 text-white flex items-center justify-center text-xs font-bold ring-4 ring-dark-850";
      step3Label.textContent = "Keep Item Refund";
      step3Label.className = "text-[10px] text-teal-400 font-bold mt-1";

      outcomeCard.className = "p-4 rounded-xl bg-teal-500/10 border border-teal-500/30 space-y-2";
      statusTitle.textContent = "100% Refund Issued (Keep The Item)";
      statusTitle.parentElement.className = "flex items-center space-x-2 text-teal-400 text-sm font-bold";
      explText.textContent = data.customer_safe_explanation || "We have refunded your item in full. Please feel free to keep or donate the item!";
    }
    else if (data.status === "exchanged") {
      fillBar.style.width = "100%";
      step3Node.className = "w-8 h-8 rounded-full bg-indigo-500 text-white flex items-center justify-center text-xs font-bold ring-4 ring-dark-850";
      step3Label.textContent = "Size Exchange";
      step3Label.className = "text-[10px] text-indigo-400 font-bold mt-1";

      outcomeCard.className = "p-4 rounded-xl bg-indigo-500/10 border border-indigo-500/30 space-y-2";
      statusTitle.textContent = "Replacement Exchange Dispatched";
      statusTitle.parentElement.className = "flex items-center space-x-2 text-indigo-400 text-sm font-bold";
      explText.textContent = data.customer_safe_explanation || "Replacement reserved and scheduled for delivery handover!";
    }
    else if (data.status === "proof_requested") {
      fillBar.style.width = "75%";
      step3Node.className = "w-8 h-8 rounded-full bg-amber-500 text-white flex items-center justify-center text-xs font-bold ring-4 ring-dark-850 animate-bounce";
      step3Label.textContent = "Action Required";
      step3Label.className = "text-[10px] text-amber-400 font-bold mt-1";

      outcomeCard.className = "p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 space-y-2";
      statusTitle.textContent = "Additional Proof Requested";
      statusTitle.parentElement.className = "flex items-center space-x-2 text-amber-400 text-sm font-bold";
      explText.textContent = data.customer_safe_explanation;
      proofBox.classList.remove("hidden");
    }
    else if (data.status === "rejected") {
      fillBar.style.width = "100%";
      step3Node.className = "w-8 h-8 rounded-full bg-rose-500 text-white flex items-center justify-center text-xs font-bold ring-4 ring-dark-850";
      step3Label.textContent = "Declined";
      step3Label.className = "text-[10px] text-rose-400 font-bold mt-1";

      outcomeCard.className = "p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 space-y-2";
      statusTitle.textContent = "Return Request Declined";
      statusTitle.parentElement.className = "flex items-center space-x-2 text-rose-400 text-sm font-bold";
      explText.textContent = data.customer_safe_explanation || "Claim could not be validated against dispatch logs.";
    }
    else {
      // Manual review
      fillBar.style.width = "60%";
      step3Node.className = "w-8 h-8 rounded-full bg-slate-700 text-slate-300 flex items-center justify-center text-xs font-bold ring-4 ring-dark-850";
      step3Label.textContent = "Under Review";
      step3Label.className = "text-[10px] text-slate-400 font-medium mt-1";

      outcomeCard.className = "p-4 rounded-xl bg-slate-800/80 border border-slate-700 space-y-2";
      statusTitle.textContent = "Under Specialist Review";
      statusTitle.parentElement.className = "flex items-center space-x-2 text-slate-200 text-sm font-bold";
      explText.textContent = data.customer_safe_explanation || "Our senior audit team is cross-referencing courier weight and photo logs. Resolution expected within 2-4 hours.";
    }

    document.getElementById("modal-status-tracker").classList.remove("hidden");
    if (window.lucide) lucide.createIcons();
  } catch (err) {
    console.error("Tracker fetch error:", err);
  }
}

function closeStatusTrackerModal() {
  document.getElementById("modal-status-tracker").classList.add("hidden");
}

// -------------------------------------------------------------
// INVESTIGATOR CONSOLE - TRIAGE QUEUE & CASE FILE
// -------------------------------------------------------------

async function loadTriageQueue() {
  const filter = appState.currentTriageFilter || "all";
  const res = await fetch(`/api/admin/returns?filter=${filter}`);
  const cases = await res.json();
  appState.triageCases = cases;
  renderTriageQueue(cases);
}

function filterTriageQueue(filterType) {
  appState.currentTriageFilter = filterType;
  const filters = ['all', 'needs_review', 'high_value', 'auto_approved', 'resolved'];
  filters.forEach(f => {
    const btn = document.getElementById(`filter-${f}`);
    if (btn) {
      if (f === filterType) {
        btn.className = "px-3 py-1.5 rounded-lg font-semibold bg-indigo-600 text-white transition";
      } else {
        btn.className = "px-3 py-1.5 rounded-lg font-semibold text-slate-400 hover:text-white hover:bg-slate-800 transition";
      }
    }
  });
  loadTriageQueue();
}

function onTriageSearch(query) {
  const q = (query || "").toLowerCase();
  const filtered = appState.triageCases.filter(c => 
    c.case_id.toLowerCase().includes(q) ||
    c.customer_name.toLowerCase().includes(q) ||
    c.product_title.toLowerCase().includes(q)
  );
  renderTriageQueue(filtered);
}

function renderTriageQueue(cases) {
  const tbody = document.getElementById("triage-table-body");
  tbody.innerHTML = "";

  let manualCount = 0;
  cases.forEach(c => {
    if (c.status === "manual_review") manualCount++;
  });

  const countBadge = document.getElementById("badge-manual-count");
  if (countBadge) countBadge.textContent = manualCount;
  const bellDot = document.getElementById("bell-dot");
  if (bellDot) bellDot.style.display = manualCount > 0 ? "block" : "none";

  if (cases.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="8" class="text-center py-8 text-slate-500">
          No cases match the selected queue filter.
        </td>
      </tr>
    `;
    return;
  }

  cases.forEach(c => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-mist/30 transition cursor-pointer border-b border-slate-100";
    tr.onclick = (e) => {
      if (e.target.tagName !== 'BUTTON') {
        openCaseDetailModal(c.case_id);
      }
    };

    // Risk bar
    const riskPct = Math.round((c.risk_score || 0.1) * 100);
    let riskColor = "bg-sage text-teal-800";
    if (riskPct >= 65) riskColor = "bg-rose-500 text-rose-600";
    else if (riskPct >= 25) riskColor = "bg-amber-400 text-amber-700";

    // Rec action badge
    let recBadge = `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-mist-100 text-teal-900 border border-mist uppercase font-bold">${c.ai_recommendation || 'review'}</span>`;
    if (c.ai_recommendation === 'auto_approve') {
      recBadge = `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-sage/20 text-teal-950 border border-sage/50 uppercase font-bold">Auto-Approve</span>`;
    } else if (c.ai_recommendation === 'offer_exchange') {
      recBadge = `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-teal/10 text-teal border border-teal/30 uppercase font-bold">Offer Exchange</span>`;
    }

    // Status badge
    let statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono bg-slate-100 text-slate-700 border border-mist font-bold">${c.status}</span>`;
    if (c.status === "auto_approved" || c.status === "approved") {
      statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono bg-sage/20 text-teal-950 border border-sage/50 font-bold">Approved</span>`;
    } else if (c.status === "manual_review") {
      statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono bg-rose-50 text-rose-700 border border-rose-300 font-bold animate-pulse">Needs Review</span>`;
    } else if (c.status === "proof_requested") {
      statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono bg-amber-50 text-amber-800 border border-amber-300 font-bold">Proof Requested</span>`;
    } else if (c.status === "rejected") {
      statusBadge = `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono bg-red-50 text-red-700 border border-red-300 font-bold">Rejected</span>`;
    }

    tr.innerHTML = `
      <td class="px-4 py-3 font-mono font-bold text-teal">${c.case_id}</td>
      <td class="px-4 py-3 font-bold text-teal-950">${c.customer_name}</td>
      <td class="px-4 py-3 max-w-[200px] truncate text-slate-600 font-medium" title="${c.product_title}">${c.product_title}</td>
      <td class="px-4 py-3 font-mono font-bold text-teal-950">₹${c.order_value ? c.order_value.toLocaleString('en-IN') : '0'}</td>
      <td class="px-4 py-3">
        <div class="flex items-center space-x-2">
          <div class="w-16 h-1.5 rounded-full bg-slate-200 overflow-hidden">
            <div class="h-full ${riskColor.split(' ')[0]}" style="width: ${riskPct}%"></div>
          </div>
          <span class="font-mono text-[11px] ${riskColor.split(' ')[1]} font-bold">${riskPct}%</span>
        </div>
      </td>
      <td class="px-4 py-3">${recBadge}</td>
      <td class="px-4 py-3">${statusBadge}</td>
      <td class="px-4 py-3 text-right">
        <button onclick="openCaseDetailModal('${c.case_id}')" class="px-3 py-1 rounded-lg bg-teal hover:bg-teal-850 text-white font-bold transition shadow-sm">
          Inspect Case
        </button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

// -------------------------------------------------------------
// CASE FILE DETAIL VIEW (Investigator Core Screen - Under 60s)
// -------------------------------------------------------------

async function openCaseDetailModal(caseId) {
  try {
    const res = await fetch(`/api/admin/returns/${caseId}`);
    const data = await res.json();
    if (!res.ok) return;

    appState.activeCaseId = caseId;

    // Header info
    document.getElementById("detail-case-badge").textContent = `CASE #${data.id}`;
    document.getElementById("detail-case-title").textContent = data.product_title;
    document.getElementById("detail-case-meta").textContent = 
      `Claimed: ${data.reason_category} • Order #${data.order_id} • Value: ₹${data.product_price.toLocaleString('en-IN')} • Customer: ${data.user_name}`;

    const riskPct = Math.round((data.risk_score || 0.1) * 100);
    const riskBadge = document.getElementById("detail-risk-badge");
    riskBadge.textContent = `${riskPct}% ${riskPct >= 65 ? 'CRITICAL' : riskPct >= 30 ? 'ELEVATED' : 'LOW RISK'}`;
    riskBadge.className = `font-mono font-extrabold text-xs ${riskPct >= 65 ? 'text-rose-400' : riskPct >= 30 ? 'text-amber-400' : 'text-emerald-400'}`;

    // 1. 3-Way Image Viewer
    document.getElementById("detail-img-catalog").src = data.catalog_image_url;
    document.getElementById("detail-catalog-caption").textContent = `SKU: ${data.sku} | ${data.product_variant || ''}`;

    document.getElementById("detail-img-delivery").src = data.delivery_photo_url || data.catalog_image_url;
    document.getElementById("detail-delivery-caption").textContent = `${data.courier_name} | OTP Verified | Pod Photo`;

    const uploadedUrls = data.uploaded_image_urls || [];
    const defectImg = uploadedUrls.length > 0 ? uploadedUrls[0] : data.catalog_image_url;
    document.getElementById("detail-img-defect").src = defectImg;
    document.getElementById("detail-defect-caption").textContent = `Uploaded: ${new Date(data.created_at).toLocaleTimeString('en-IN')}`;

    // Forensics Strip
    const forensics = data.forensics_json || {};
    const exif = forensics.exif || {};
    const reuse = forensics.reuse || {};

    const exifBadge = document.getElementById("badge-exif-status");
    const exifSub = document.getElementById("text-exif-sub");
    if (exif.is_tampered) {
      exifBadge.innerHTML = `<i data-lucide="alert-octagon" class="w-4 h-4 text-rose-500"></i><span>${exif.software}</span>`;
      exifBadge.className = "flex items-center space-x-1.5 text-xs font-bold text-rose-400";
      exifSub.textContent = "Tampered / Edited with Software";
    } else if (exif.is_stripped) {
      exifBadge.innerHTML = `<i data-lucide="help-circle" class="w-4 h-4 text-amber-500"></i><span>EXIF Stripped</span>`;
      exifBadge.className = "flex items-center space-x-1.5 text-xs font-bold text-amber-400";
      exifSub.textContent = "Screenshot / Web Download";
    } else {
      exifBadge.innerHTML = `<i data-lucide="check-circle" class="w-4 h-4 text-emerald-500"></i><span>Camera Verified</span>`;
      exifBadge.className = "flex items-center space-x-1.5 text-xs font-bold text-emerald-400";
      exifSub.textContent = exif.camera || "Original Camera RAW";
    }

    const reuseBadge = document.getElementById("badge-reuse-status");
    const reuseSub = document.getElementById("text-reuse-sub");
    const watermark = document.getElementById("detail-tamper-watermark");
    if (reuse.is_reused) {
      reuseBadge.innerHTML = `<i data-lucide="copy" class="w-4 h-4 text-rose-500"></i><span>Reused: ${reuse.matched_case_id}</span>`;
      reuseBadge.className = "flex items-center space-x-1.5 text-xs font-bold text-rose-400";
      reuseSub.textContent = `Distance: ${reuse.min_hamming_distance} (Telegram Template)`;
      watermark.classList.remove("hidden");
    } else {
      reuseBadge.innerHTML = `<i data-lucide="shield-check" class="w-4 h-4 text-emerald-500"></i><span>Unique Hash</span>`;
      reuseBadge.className = "flex items-center space-x-1.5 text-xs font-bold text-emerald-400";
      reuseSub.textContent = "No duplicate claim match";
      watermark.classList.add("hidden");
    }

    // Weight check
    const dispatchW = data.dispatch_weight_grams || 0;
    const returnW = data.return_weight_grams || dispatchW;
    const deltaW = Math.abs(dispatchW - returnW);
    const weightBadge = document.getElementById("badge-weight-status");
    const weightSub = document.getElementById("text-weight-sub");
    if (deltaW > 150) {
      weightBadge.innerHTML = `<i data-lucide="scale" class="w-4 h-4 text-rose-500"></i><span>Δ ${deltaW}g Discrepancy</span>`;
      weightBadge.className = "flex items-center space-x-1.5 text-xs font-bold text-rose-400";
      weightSub.textContent = `Dispatch ${dispatchW}g vs Hub ${returnW}g`;
    } else {
      weightBadge.innerHTML = `<i data-lucide="check-circle" class="w-4 h-4 text-emerald-500"></i><span>Weight Matched</span>`;
      weightBadge.className = "flex items-center space-x-1.5 text-xs font-bold text-emerald-400";
      weightSub.textContent = `${dispatchW}g verified at warehouse`;
    }

    // Catalog Match
    const matchScore = forensics.product_match_score || 0.85;
    const matchBadge = document.getElementById("badge-match-status");
    matchBadge.innerHTML = `<i data-lucide="check-circle" class="w-4 h-4 text-emerald-500"></i><span>${Math.round(matchScore*100)}% Consistency</span>`;

    // Customer Profile
    document.getElementById("detail-customer-name").textContent = data.user_name;
    document.getElementById("detail-customer-ltv").textContent = `₹${(data.user_ltv || 0).toLocaleString('en-IN')}`;
    const retRate = Math.round(((data.user_return_count || 0) / Math.max(1, data.user_order_count || 1)) * 100);
    const catNorm = Math.round((data.category_avg_return_rate || 0.12) * 100);
    document.getElementById("detail-customer-return-rate").textContent = `${retRate}% (Category Norm: ${catNorm}%)`;
    document.getElementById("detail-customer-address").textContent = `${data.user_address || ''} (${data.order_pincode})`;

    // Network Ring Box
    const net = data.network_graph || {};
    const netBox = document.getElementById("detail-network-box");
    const ringTitle = document.getElementById("detail-ring-title");
    const ringDesc = document.getElementById("detail-ring-desc");
    if (net.is_ring_suspect || net.has_linked_accounts) {
      netBox.className = "p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 space-y-1.5 text-xs";
      ringTitle.textContent = "Syndicated Account Cluster Detected";
      ringTitle.className = "text-rose-400 font-bold";
      ringDesc.textContent = net.graph_summary || `Linked to ${net.linked_users_count} accounts sharing device or phone.`;
    } else {
      netBox.className = "p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30 space-y-1.5 text-xs";
      ringTitle.textContent = "Clean Account Node (No Links)";
      ringTitle.className = "text-emerald-400 font-bold";
      ringDesc.textContent = "Zero shared devices, addresses, or phone numbers detected across the merchant graph.";
    }

    // AI Reasoning Panel: Supporting, Contradicting, Missing Evidence
    renderEvidenceList("detail-supporting-list", data.supporting_evidence, "emerald");
    renderEvidenceList("detail-contradicting-list", data.contradicting_evidence, "rose");
    renderEvidenceList("detail-missing-list", data.missing_evidence, "amber");

    // Economic Cost Math
    const eco = data.expected_cost_json || {};
    document.getElementById("detail-cost-approve-val").textContent = `₹${(eco.cost_approve || 0).toLocaleString('en-IN')}`;
    document.getElementById("detail-cost-investigate-val").textContent = `₹${(eco.cost_investigate || 0).toLocaleString('en-IN')}`;
    
    const costVerdict = document.getElementById("detail-cost-verdict");
    if (eco.cost_approve < eco.cost_investigate) {
      costVerdict.textContent = `Cost(Approve) is ${(eco.cost_investigate/Math.max(1, eco.cost_approve)).toFixed(1)}x Cheaper than Investigating!`;
      costVerdict.className = "text-xs font-bold text-emerald-400 font-mono";
    } else {
      costVerdict.textContent = `Cost(Investigate) is ${(eco.cost_approve/Math.max(1, eco.cost_investigate)).toFixed(1)}x Cheaper than Auto-Approve!`;
      costVerdict.className = "text-xs font-bold text-rose-400 font-mono";
    }

    // Customer safe message
    document.getElementById("detail-customer-msg").value = data.customer_safe_explanation || "";

    // Recommended Pill
    const recPill = document.getElementById("detail-recommended-pill");
    recPill.textContent = `AI Recommends: ${data.ai_recommendation.toUpperCase()}`;

    document.getElementById("modal-case-detail").classList.remove("hidden");
    if (window.lucide) lucide.createIcons();
  } catch (err) {
    console.error("Failed to open case detail:", err);
  }
}

function renderEvidenceList(elementId, items, color) {
  const el = document.getElementById(elementId);
  el.innerHTML = "";
  if (!items || items.length === 0) {
    el.innerHTML = `<li class="text-slate-400 italic text-[11px]">None detected.</li>`;
    return;
  }
  const dotColor = color === 'emerald' ? 'bg-sage' : (color === 'rose' ? 'bg-rose-500' : 'bg-amber-500');
  items.forEach(it => {
    const li = document.createElement("li");
    li.className = "flex items-start space-x-1.5 leading-tight";
    li.innerHTML = `
      <span class="w-1.5 h-1.5 rounded-full ${dotColor} mt-1.5 shrink-0"></span>
      <span class="text-slate-700 font-medium">${it}</span>
    `;
    el.appendChild(li);
  });
}

function closeCaseDetailModal() {
  document.getElementById("modal-case-detail").classList.add("hidden");
}

async function takeAdminAction(decision) {
  if (!appState.activeCaseId) return;

  const notes = `Analyst 1-click decision: ${decision} executed via Investigator Console`;
  const customerMsg = document.getElementById("detail-customer-msg").value;

  try {
    const res = await fetch(`/api/admin/returns/${appState.activeCaseId}/decision`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        decision: decision,
        notes: notes,
        customer_safe_explanation: customerMsg
      })
    });

    const data = await res.json();
    if (!res.ok) {
      alert("Failed to record decision");
      return;
    }

    // Close modal, refresh queues and analytics
    closeCaseDetailModal();
    await loadTriageQueue();
    await loadUserOrders(appState.currentUserId);
    await loadAnalytics();

    // Show temporary toast / feedback alert
    alert(`Decision '${decision}' successfully applied! Customer status has updated in real time.`);

  } catch (err) {
    console.error("Action error:", err);
  }
}

// -------------------------------------------------------------
// MERCHANT ANALYTICS TAB
// -------------------------------------------------------------

async function loadAnalytics() {
  try {
    const res = await fetch("/api/analytics");
    const data = await res.json();
    if (!res.ok) return;

    // Update KPIs
    const kpis = data.kpis || {};
    const autoRateEl = document.getElementById("kpi-auto-rate");
    if (autoRateEl) autoRateEl.textContent = `${kpis.auto_approval_rate_pct}%`;
    const agreeEl = document.getElementById("kpi-ai-agreement");
    if (agreeEl) agreeEl.textContent = `${kpis.ai_human_agreement_pct}%`;
    const savingsEl = document.getElementById("kpi-savings");
    if (savingsEl) savingsEl.textContent = `₹${(kpis.estimated_savings_inr || 0).toLocaleString('en-IN')}`;
    const manualCountEl = document.getElementById("kpi-manual-count");
    if (manualCountEl) manualCountEl.textContent = `${kpis.manual_review_pending || 0}`;

    // Render High-Return SKUs
    const skuContainer = document.getElementById("analytics-sku-list");
    if (skuContainer) {
      skuContainer.innerHTML = "";
      (data.top_returned_skus || []).forEach(s => {
        const div = document.createElement("div");
        div.className = "p-3 rounded-xl bg-slate-50 border border-mist space-y-1";
        div.innerHTML = `
          <div class="flex justify-between items-center text-xs">
            <span class="font-bold text-teal-950 truncate max-w-[180px]">${s.title}</span>
            <span class="font-mono text-teal font-extrabold">${s.return_count} Returns</span>
          </div>
          <div class="flex items-center space-x-2 text-[10px] text-slate-500 font-medium">
            <span class="text-amber-700 font-bold">Sizing: ${s.size_issues}</span>
            <span>•</span>
            <span class="text-rose-600 font-bold">Damaged: ${s.damage_issues}</span>
            <span>•</span>
            <span class="text-teal font-bold">Quality: ${s.quality_issues}</span>
          </div>
        `;
        skuContainer.appendChild(div);
      });
    }

    // Render Courier Transit Damage
    const courierContainer = document.getElementById("analytics-courier-list");
    if (courierContainer) {
      courierContainer.innerHTML = "";
      (data.courier_damage_rates || []).forEach(c => {
        const div = document.createElement("div");
        div.className = "p-3 rounded-xl bg-slate-50 border border-mist space-y-1.5";
        const rate = c.damage_rate_pct || 0;
        let color = rate > 20 ? "text-rose-600" : "text-sage";
        div.innerHTML = `
          <div class="flex justify-between items-center text-xs">
            <span class="font-bold text-teal-950">${c.courier_name}</span>
            <span class="font-mono font-extrabold ${color}">${rate}% Damage</span>
          </div>
          <div class="w-full bg-slate-200 h-1.5 rounded-full overflow-hidden">
            <div class="${rate > 20 ? 'bg-rose-500' : 'bg-sage'} h-full" style="width: ${Math.min(100, rate*2)}%"></div>
          </div>
          <div class="flex justify-between text-[10px] text-slate-500 font-medium">
            <span>${c.damaged_count} damaged in transit</span>
            <span>${c.total_shipments} total shipments</span>
          </div>
        `;
        courierContainer.appendChild(div);
      });
    }

    // Render Abuse Hotspot Pincodes
    const pinContainer = document.getElementById("analytics-pincode-list");
    if (pinContainer) {
      pinContainer.innerHTML = "";
      (data.high_abuse_pincodes || []).forEach(p => {
        const div = document.createElement("div");
        div.className = "p-3 rounded-xl bg-slate-50 border border-mist space-y-1";
        div.innerHTML = `
          <div class="flex justify-between items-center text-xs">
            <span class="font-mono font-bold text-teal-950">Pincode ${p.pincode}</span>
            <span class="font-mono text-rose-600 font-bold">${p.flagged_fraud_count} Flags</span>
          </div>
          <div class="flex justify-between text-[10px] text-slate-500 font-medium">
            <span>Avg Risk: ${p.avg_risk_pct}%</span>
            <span>${p.total_claims} Total Claims</span>
          </div>
        `;
        pinContainer.appendChild(div);
      });
    }

  } catch (err) {
    console.error("Analytics fetch error:", err);
  }
}

// -------------------------------------------------------------
// 1-CLICK DEMO SCENARIO PRESETS
// -------------------------------------------------------------

async function loadScenario(num) {
  if (num === 1) {
    // Scenario 1: FMCG / Grocery (Dabur Honey Leaked Jar ₹399 -> Auto-Approved)
    appState.currentUserId = "USR-101";
    document.getElementById("user-persona-select").value = "USR-101";
    updateUserHeader(appState.users.find(u => u.id === "USR-101"));
    await loadUserOrders("USR-101");
    switchMainTab("user-portal");
    openStatusTrackerModal("RET-4001");
  } 
  else if (num === 2) {
    // Scenario 2: Electronics (Samsung 55" 4K TV Screen Crack ₹44,990 -> Manual Insight Required)
    appState.currentUserId = "USR-102";
    document.getElementById("user-persona-select").value = "USR-102";
    updateUserHeader(appState.users.find(u => u.id === "USR-102"));
    switchMainTab("admin-console");
    await loadTriageQueue();
    openCaseDetailModal("RET-4002");
  } 
  else if (num === 3) {
    // Scenario 3: Clothing / Footwear (Nike Running Shoe Sole Detached ₹4,495 -> Offer Exchange)
    appState.currentUserId = "USR-103";
    document.getElementById("user-persona-select").value = "USR-103";
    updateUserHeader(appState.users.find(u => u.id === "USR-103"));
    switchMainTab("admin-console");
    await loadTriageQueue();
    openCaseDetailModal("RET-4003");
  }
  else if (num === 4) {
    // Scenario 4: Fraud Ring / Tampered (Galaxy S23 ₹54,999)
    appState.currentUserId = "USR-102";
    document.getElementById("user-persona-select").value = "USR-102";
    updateUserHeader(appState.users.find(u => u.id === "USR-102"));
    await loadUserOrders("USR-102");
    switchMainTab("user-portal");
    openReturnFormModal("ORD-2002");
    attachSampleDefect("tampered");
  }
}

async function resetDemoState() {
  if (!confirm("Reset all test scenarios back to initial seeded state?")) return;
  try {
    const res = await fetch("/api/reset_demo", { method: "POST" });
    const data = await res.json();
    alert(data.message);
    await initApp();
  } catch (err) {
    console.error("Reset error:", err);
  }
}

// -------------------------------------------------------------
// CREATE DEMO ORDER MODAL
// -------------------------------------------------------------

function openCreateOrderModal() {
  document.getElementById("modal-create-order").classList.remove("hidden");
  if (window.lucide) lucide.createIcons();
}

function closeCreateOrderModal() {
  document.getElementById("modal-create-order").classList.add("hidden");
}

async function submitCreateDemoOrder() {
  const userId = document.getElementById("modal-order-user").value;
  const productId = document.getElementById("modal-order-product").value;
  const courier = document.getElementById("modal-order-courier").value;

  try {
    const res = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: userId,
        product_id: productId,
        courier_name: courier
      })
    });

    const data = await res.json();
    if (!res.ok) {
      alert("Failed to create order");
      return;
    }

    closeCreateOrderModal();
    // Switch to that user and reload orders
    appState.currentUserId = userId;
    document.getElementById("user-persona-select").value = userId;
    updateUserHeader(appState.users.find(u => u.id === userId));
    await loadUserOrders(userId);
    switchMainTab("user-portal");

  } catch (err) {
    console.error("Create order error:", err);
  }
}
