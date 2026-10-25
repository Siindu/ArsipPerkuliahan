/* ============================================================
   Self Checkout System — Application Logic
   Vanilla JS | No frameworks | Single-page navigation
   ============================================================ */

/* ----------------------------------------------------------
   1. CONFIG & DATA
   ---------------------------------------------------------- */

/** UI translations — id (Bahasa Indonesia) & en (English) */
const translations = {
  id: {
    appBrand: 'Self Checkout',
    changeLanguage: 'Ganti Bahasa',
    adminLogin: 'Login Admin',
    welcomeTitle: 'Sistem Self Checkout',
    welcomeSubtitle: 'Self-checkout cashless cepat dengan keamanan EAS terintegrasi.<br>Scan barang, bayar via QRIS, dan keluar dengan aman.',
    startCheckout: 'Mulai Checkout',
    scanTitle: 'Scan Produk',
    scanInstruction: 'Silakan scan barang menggunakan barcode scanner',
    scannerConnected: 'Scanner Terhubung',
    waitingScan: 'Menunggu scan…',
    scanned: 'Terscan',
    cart: 'Keranjang Belanja',
    product: 'Produk',
    price: 'Harga',
    qty: 'Qty',
    subtotal: 'Subtotal',
    cartEmpty: 'Belum ada barang. Scan produk untuk memulai.',
    grandTotal: 'Total Keseluruhan',
    checkout: 'Checkout',
    delete: 'Hapus',
    decrease: 'Kurangi',
    increase: 'Tambah',
    payment: 'Pembayaran',
    paymentSubtitle: 'Pilih metode pembayaran cashless',
    paymentSummary: 'Ringkasan Pembayaran',
    totalItems: 'Total Item',
    paymentMethod: 'Metode Pembayaran',
    qris: 'QRIS',
    debitCard: 'Kartu Debit',
    creditCard: 'Kartu Kredit',
    cancel: 'Batal',
    payNow: 'Bayar Sekarang',
    qrisInstruction: 'Scan QR code menggunakan e-wallet / mobile banking',
    scanToPay: 'Scan untuk Bayar',
    simulatePayment: 'Simulasi Pembayaran Berhasil',
    cardNumber: 'Nomor Kartu',
    cardHolder: 'Nama Pemegang Kartu',
    expiryDate: 'Tanggal Kadaluarsa',
    cvv: 'CVV',
    installmentNote: 'Opsi cicilan tersedia (simulasi saja)',
    selectPaymentMethod: 'Silakan pilih metode pembayaran terlebih dahulu',
    cardFormIncomplete: 'Mohon lengkapi semua data kartu pembayaran',
    cancelPaymentConfirm: 'Apakah Anda yakin ingin membatalkan pembayaran?',
    paymentSuccess: 'Pembayaran Berhasil',
    transactionId: 'ID Transaksi',
    proceedSdc: 'Lanjut ke SDC',
    sdcTitle: 'Verifikasi SDC',
    sdcStep1: 'Mendeteksi tag EAS',
    sdcStep2: 'Menonaktifkan tag',
    sdcStep3: 'Memverifikasi tag',
    sdcSuccess: 'Berhasil — Semua tag dinonaktifkan',
    continueExit: 'Lanjut ke Pintu Keluar',
    exitTitle: 'Verifikasi Keamanan Lulus',
    exitMessage: 'Anda dapat keluar dari toko. Terima kasih!',
    startNewSession: 'Mulai Sesi Baru',
    sdcInstruction: 'Silakan masukkan tas belanja Anda ke<br><strong>Smart Deactivation Chamber (SDC)</strong>',
    loginError: 'Username atau password salah',
  },
  en: {
    appBrand: 'Self Checkout',
    changeLanguage: 'Change Language',
    adminLogin: 'Admin Login',
    welcomeTitle: 'Self Checkout System',
    welcomeSubtitle: 'Fast, cashless self-checkout with integrated EAS security.<br>Scan items, pay via QRIS, and exit securely.',
    startCheckout: 'Start Checkout',
    scanTitle: 'Scan Product',
    scanInstruction: 'Please scan your item using barcode scanner',
    scannerConnected: 'Scanner Connected',
    waitingScan: 'Waiting for scan…',
    scanned: 'Scanned',
    cart: 'Shopping Cart',
    product: 'Product',
    price: 'Price',
    qty: 'Qty',
    subtotal: 'Subtotal',
    cartEmpty: 'No items yet. Scan a product to begin.',
    grandTotal: 'Grand Total',
    checkout: 'Checkout',
    delete: 'Delete',
    decrease: 'Decrease',
    increase: 'Increase',
    payment: 'Payment',
    paymentSubtitle: 'Choose a cashless payment method',
    paymentSummary: 'Payment Summary',
    totalItems: 'Total Items',
    paymentMethod: 'Payment Method',
    qris: 'QRIS',
    debitCard: 'Debit Card',
    creditCard: 'Credit Card',
    cancel: 'Cancel',
    payNow: 'Pay Now',
    qrisInstruction: 'Scan QR code using e-wallet / mobile banking',
    scanToPay: 'Scan to Pay',
    simulatePayment: 'Simulate Payment Success',
    cardNumber: 'Card Number',
    cardHolder: 'Card Holder Name',
    expiryDate: 'Expiry Date',
    cvv: 'CVV',
    installmentNote: 'Installment option available (simulation only)',
    selectPaymentMethod: 'Please select a payment method first',
    cardFormIncomplete: 'Please complete all card payment fields',
    cancelPaymentConfirm: 'Are you sure you want to cancel payment?',
    paymentSuccess: 'Payment Successful',
    transactionId: 'Transaction ID',
    proceedSdc: 'Proceed to SDC',
    sdcTitle: 'SDC Verification',
    sdcStep1: 'Detecting EAS tags',
    sdcStep2: 'Deactivating tags',
    sdcStep3: 'Verifying tags',
    sdcSuccess: 'Success — All tags deactivated',
    continueExit: 'Continue to Exit Gate',
    exitTitle: 'Security Verification Passed',
    exitMessage: 'You may now exit the store. Thank you for shopping!',
    startNewSession: 'Start New Session',
    sdcInstruction: 'Please place your shopping bag into<br><strong>Smart Deactivation Chamber (SDC)</strong>',
    loginError: 'Incorrect username or password',
  },
};

const ADMIN_CREDENTIALS = {  username: 'admin',
  password: 'admin123',
};

/** Product catalog — keyed by demo scan key (1–4) */
const PRODUCTS = {
  '1': { key: '1', name: 'Milk',   price: 25000, barcode: '8991002101234' },
  '2': { key: '2', name: 'Bread',  price: 18000, barcode: '8991002105678' },
  '3': { key: '3', name: 'Water',  price: 8000,  barcode: '8991002109012' },
  '4': { key: '4', name: 'Snack',  price: 12000, barcode: '8991002103456' },
};

/** Dummy admin data */
const ADMIN_DATA = {
  products: [
    { barcode: '8991002101234', name: 'Milk',            price: 25000, eas: true,  stock: 48 },
    { barcode: '8991002105678', name: 'Bread',           price: 18000, eas: true,  stock: 32 },
    { barcode: '8991002109012', name: 'Water 600ml',     price: 8000,  eas: false, stock: 120 },
    { barcode: '8991002103456', name: 'Potato Snack',    price: 12000, eas: true,  stock: 65 },
    { barcode: '8991002107890', name: 'Instant Noodles', price: 5500,  eas: false, stock: 200 },
    { barcode: '8991002102345', name: 'Orange Juice',    price: 15000, eas: true,  stock: 24 },
  ],
  transactions: [
    { id: 'TXN-20250622-1042', date: '22 Jun 2025, 14:32', items: 3, total: 51000,  payment: 'QRIS', sdc: 'OK' },
    { id: 'TXN-20250622-1041', date: '22 Jun 2025, 14:18', items: 5, total: 87000,  payment: 'QRIS', sdc: 'OK' },
    { id: 'TXN-20250622-1040', date: '22 Jun 2025, 13:55', items: 2, total: 43000,  payment: 'QRIS', sdc: 'OK' },
    { id: 'TXN-20250621-0987', date: '21 Jun 2025, 18:04', items: 6, total: 112000, payment: 'QRIS', sdc: 'OK' },
    { id: 'TXN-20250621-0986', date: '21 Jun 2025, 17:50', items: 2, total: 36000,  payment: 'QRIS', sdc: 'FAIL' },
    { id: 'TXN-20250621-0985', date: '21 Jun 2025, 17:33', items: 4, total: 72000,  payment: 'QRIS', sdc: 'OK' },
  ],
  alerts: [
    { type: 'danger',  title: 'EAS Tag Not Deactivated', message: 'Gate alarm triggered at Exit 1 — manual check required.', time: '13:48' },
    { type: 'warning', title: 'SDC Chamber Offline',     message: 'SDC Unit #2 lost connection. Failover active.',           time: '11:20' },
    { type: 'warning', title: 'Low Stock Alert',          message: 'Milk stock below threshold (48 remaining).',            time: '09:05' },
  ],
};

/* ----------------------------------------------------------
   2. APPLICATION STATE
   ---------------------------------------------------------- */

const state = {
  cart: [],
  transactionId: null,
  isLoggedIn: false,
  language: null,     // 'id' | 'en'
  payment: {
    method: null,
    status: null,
  },
};
/* ----------------------------------------------------------
   3. DOM REFERENCES
   ---------------------------------------------------------- */

const screens       = document.querySelectorAll('.screen');
const topbar        = document.getElementById('topbar');
const cartList      = document.getElementById('cart-list');
const cartTable     = document.getElementById('cart-table');
const cartEmpty     = document.getElementById('cart-empty');
const cartTotal     = document.getElementById('cart-total');
const btnCheckout   = document.getElementById('btn-go-payment');
const paymentTotal      = document.getElementById('payment-total');
const paymentItemCount  = document.getElementById('payment-item-count');
const paymentMethodLabel = document.getElementById('payment-method-label');
const paymentPanel      = document.getElementById('payment-panel');
const btnPayNow         = document.getElementById('btn-pay-now');
const btnCancelPayment  = document.getElementById('btn-cancel-payment');
const transactionId     = document.getElementById('transaction-id');
const loginForm         = document.getElementById('login-form');

/* ----------------------------------------------------------
   4. INTERNATIONALIZATION (i18n)
   ---------------------------------------------------------- */

/** Get translated string for current language */
function t(key) {
  const lang = state.language || 'en';
  return translations[lang][key] ?? translations.en[key] ?? key;
}

/** Apply translations to all elements with data-i18n attributes */
function applyTranslations() {
  const lang = state.language || 'en';
  document.documentElement.lang = lang;

  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.dataset.i18n;
    const value = translations[lang][key] ?? translations.en[key];
    if (value === undefined) return;

    if (value.includes('<br>') || value.includes('<strong>')) {
      el.innerHTML = value;
    } else {
      el.textContent = value;
    }
  });

  // Re-render cart labels (delete button, etc.)
  if (state.language) renderCart();

  // Refresh payment method label if one is selected
  if (state.payment.method) {
    paymentMethodLabel.textContent = getPaymentMethodLabel(state.payment.method);
  }

  // Update change language button to show the opposite language
  const btnChangeLang = document.getElementById('btn-change-language');
  if (btnChangeLang) {
    if (lang === 'en') {
      btnChangeLang.textContent = 'Ganti Bahasa';
    } else {
      btnChangeLang.textContent = 'Change Language';
    }
  }
}

/** Select language and navigate to scan screen */
function selectLanguage(lang) {
  state.language = lang;
  applyTranslations();
  resetSession();
  showScreen('screen-scan');
}

/** Open language selection screen */
function openLanguageScreen() {
  showScreen('screen-language');
}

/** Toggle language directly between id and en */
function toggleLanguage() {
  const nextLang = (state.language === 'id') ? 'en' : 'id';
  state.language = nextLang;
  applyTranslations();
}

/** Get localized payment method label */
function getPaymentMethodLabel(method) {
  const keys = { qris: 'qris', debit: 'debitCard', credit: 'creditCard' };
  return t(keys[method]);
}

/* ----------------------------------------------------------
   5. UTILITIES
   ---------------------------------------------------------- */
/** Format number as Indonesian Rupiah */
function formatRupiah(amount) {
  return 'Rp ' + amount.toLocaleString('id-ID');
}

/** Calculate subtotal for a single cart item */
function getItemSubtotal(item) {
  return item.price * item.quantity;
}

/** Calculate grand total of entire cart */
function getCartTotal() {
  return state.cart.reduce((sum, item) => sum + getItemSubtotal(item), 0);
}

/** Calculate total item count (sum of quantities) */
function getTotalItemCount() {
  return state.cart.reduce((sum, item) => sum + item.quantity, 0);
}

/** Generate a unique transaction ID */
function generateTransactionId() {
  const date = new Date().toISOString().slice(0, 10).replace(/-/g, '');
  const seq  = String(Math.floor(Math.random() * 9000) + 1000);
  return `TXN-${date}-${seq}`;
}

/* ----------------------------------------------------------
   6. NAVIGATION
   ---------------------------------------------------------- */
/**
 * Show a screen by id and toggle navbar visibility.
 * Screens with data-hide-navbar="true" hide the top bar.
 */
function showScreen(screenId) {
  screens.forEach(s => s.classList.remove('active', 'has-navbar'));

  const target = document.getElementById(screenId);
  if (!target) return;

  target.classList.add('active');

  const hideNavbar = target.dataset.hideNavbar === 'true';
  topbar.classList.toggle('visible', !hideNavbar);

  if (!hideNavbar) {
    target.classList.add('has-navbar');
  }
}

/* ----------------------------------------------------------
   7. CART MANAGEMENT
   ---------------------------------------------------------- */
/** Re-render cart table and grand total */
function renderCart() {
  cartList.innerHTML = '';

  const isEmpty = state.cart.length === 0;
  cartEmpty.classList.toggle('hidden', !isEmpty);
  cartTable.classList.toggle('hidden', isEmpty);
  btnCheckout.disabled = isEmpty;
  cartTotal.textContent = formatRupiah(getCartTotal());

  state.cart.forEach(item => {
    const tr = document.createElement('tr');
    tr.dataset.key = item.key;
    tr.innerHTML = `
      <td>
        <span class="cart-product-name">${item.name}</span>
        <span class="cart-product-barcode">${item.barcode}</span>
      </td>
      <td class="cart-unit-price">${formatRupiah(item.price)}</td>
      <td>
        <div class="qty-controls">
          <button class="btn-qty btn-qty-minus" data-key="${item.key}" aria-label="${t('decrease')}">−</button>
          <span class="qty-value">${item.quantity}</span>
          <button class="btn-qty btn-qty-plus" data-key="${item.key}" aria-label="${t('increase')}">+</button>
        </div>
      </td>
      <td class="cart-subtotal">${formatRupiah(getItemSubtotal(item))}</td>
      <td>
        <button class="btn-delete" data-key="${item.key}">${t('delete')}</button>      </td>
    `;
    cartList.appendChild(tr);
  });
}

/**
 * Add product to cart (barcode scan simulation).
 * Default quantity = 1; re-scanning same product increments quantity.
 */
function addToCart(productKey) {
  const product = PRODUCTS[productKey];
  if (!product) return;

  const existing = state.cart.find(item => item.key === productKey);

  if (existing) {
    existing.quantity += 1;
  } else {
    state.cart.push({ ...product, quantity: 1 });
  }

  renderCart();
  showScanFeedback(product.name);
}

/** Increase quantity by 1 */
function increaseQuantity(productKey) {
  const item = state.cart.find(i => i.key === productKey);
  if (item) {
    item.quantity += 1;
    renderCart();
  }
}

/** Decrease quantity by 1; remove item when quantity reaches 0 */
function decreaseQuantity(productKey) {
  const index = state.cart.findIndex(i => i.key === productKey);
  if (index === -1) return;

  state.cart[index].quantity -= 1;

  if (state.cart[index].quantity <= 0) {
    state.cart.splice(index, 1);
  }

  renderCart();
}

/** Remove product from cart entirely */
function removeFromCart(productKey) {
  state.cart = state.cart.filter(item => item.key !== productKey);
  renderCart();
}

/** Brief visual feedback after a successful scan */
function showScanFeedback(productName) {
  const hint = document.querySelector('.barcode-hint');
  if (!hint) return;

  hint.textContent = `${t('scanned')}: ${productName}`;
  hint.style.color = '#27ae60';

  setTimeout(() => {
    hint.textContent = t('waitingScan');
    hint.style.color = '';
  }, 1500);}

/** Reset cart and transaction for a new kiosk session */
function resetSession() {
  state.cart = [];
  state.transactionId = null;
  resetPaymentState();
  renderCart();
}

/* ----------------------------------------------------------
   8. AUTH — Admin Login / Logout
   ---------------------------------------------------------- */
function openLoginScreen() {
  loginForm.reset();
  showScreen('screen-login');
}

function handleLogin(event) {
  event.preventDefault();

  const username = document.getElementById('login-username').value.trim();
  const password = document.getElementById('login-password').value;

  if (
    username === ADMIN_CREDENTIALS.username &&
    password === ADMIN_CREDENTIALS.password
  ) {
    state.isLoggedIn = true;
    populateAdminData();
    switchAdminTab('products');
    showScreen('screen-admin');
  } else {
    alert(t('loginError'));  }
}

function handleLogout() {
  state.isLoggedIn = false;
  loginForm.reset();
  if (state.language) applyTranslations();
  showScreen('screen-welcome');
}

/* ----------------------------------------------------------
   9. BARCODE SCANNER SIMULATION
   ---------------------------------------------------------- */
document.addEventListener('keydown', (e) => {
  const scanScreen = document.getElementById('screen-scan');
  if (!scanScreen.classList.contains('active')) return;

  if (PRODUCTS[e.key]) {
    e.preventDefault();
    addToCart(e.key);
  }
});

/* ----------------------------------------------------------
   10. PAYMENT MODULE
   ---------------------------------------------------------- */

/** Reset payment selection when leaving payment screen */function resetPaymentState() {
  state.payment.method = null;
  state.payment.status = null;
}

/** Reset payment UI controls to default state */
function resetPaymentUI() {
  paymentMethodLabel.textContent = '—';

  document.querySelectorAll('.payment-option').forEach(btn => {
    btn.classList.remove('active');
    btn.setAttribute('aria-pressed', 'false');
  });

  paymentPanel.classList.add('hidden');
  paymentPanel.innerHTML = '';
  btnPayNow.classList.add('hidden');
}

/** Populate summary and reset method selection */
function initPaymentScreen() {
  resetPaymentState();

  paymentItemCount.textContent = getTotalItemCount();
  paymentTotal.textContent = formatRupiah(getCartTotal());
  resetPaymentUI();
}

/** Show or hide Pay Now based on selected method */
function updatePayNowVisibility(method) {
  const showPayNow = method === 'debit' || method === 'credit';
  btnPayNow.classList.toggle('hidden', !showPayNow);
}

/** Highlight selected method and render its panel */
function selectPaymentMethod(method) {
  state.payment.method = method;

  document.querySelectorAll('.payment-option').forEach(btn => {
    const isActive = btn.dataset.method === method;
    btn.classList.toggle('active', isActive);
    btn.setAttribute('aria-pressed', String(isActive));
  });

  paymentMethodLabel.textContent = getPaymentMethodLabel(method);  renderPaymentPanel(method);
  updatePayNowVisibility(method);
}

/** Render method-specific payment UI into the panel */
function renderPaymentPanel(method) {
  paymentPanel.classList.remove('hidden');

  if (method === 'qris') {
    paymentPanel.innerHTML = `
      <div class="qris-panel">
        <p class="qris-instruction">${t('qrisInstruction')}</p>
        <div class="qr-area">
          <div class="qr-placeholder" aria-label="QRIS payment QR code">
            <div class="qr-grid"></div>
            <div class="qr-corner tl"></div>
            <div class="qr-corner tr"></div>
            <div class="qr-corner bl"></div>
            <p class="qr-label">${t('scanToPay')}</p>
          </div>
        </div>
        <button type="button" class="btn btn-primary btn-lg btn-block" id="btn-simulate-qris">
          ${t('simulatePayment')}
        </button>
      </div>
    `;    document.getElementById('btn-simulate-qris')
      .addEventListener('click', completePayment);
    return;
  }

  const isCredit = method === 'credit';
  const title = isCredit ? t('creditCard') : t('debitCard');
  const note = isCredit ? `<p class="card-form-note">${t('installmentNote')}</p>` : '';

  paymentPanel.innerHTML = `
    <div class="card-form-panel">
      <h3 class="card-form-title">${title}</h3>
      ${note}
      <form id="card-payment-form" class="card-form" novalidate>
        <div class="form-group">
          <label for="card-number">${t('cardNumber')}</label>
          <input type="text" id="card-number" placeholder="1234 5678 9012 3456" maxlength="19" autocomplete="cc-number">
        </div>
        <div class="form-group">
          <label for="card-holder">${t('cardHolder')}</label>
          <input type="text" id="card-holder" placeholder="JOHN DOE" autocomplete="cc-name">
        </div>
        <div class="card-form-row">
          <div class="form-group">
            <label for="card-expiry">${t('expiryDate')}</label>
            <input type="text" id="card-expiry" placeholder="MM/YY" maxlength="5" autocomplete="cc-exp">
          </div>
          <div class="form-group">
            <label for="card-cvv">${t('cvv')}</label>
            <input type="password" id="card-cvv" placeholder="123" maxlength="4" autocomplete="cc-csc">
          </div>
        </div>
      </form>
    </div>
  `;
}
/** Validate card form — all fields required */
function validateCardForm() {
  const fields = ['card-number', 'card-holder', 'card-expiry', 'card-cvv'];
  const values = fields.map(id => document.getElementById(id)?.value.trim());

  if (values.some(v => !v)) {
    alert(t('cardFormIncomplete'));    return false;
  }
  return true;
}

/** Mark payment successful and navigate to success screen */
function completePayment() {
  state.payment.status = 'success';
  state.transactionId = generateTransactionId();
  transactionId.textContent = state.transactionId;
  showScreen('screen-success');
}

/** Handle Pay Now — requires method selection and valid card data */
function handlePayNow() {
  if (!state.payment.method) {
    alert(t('selectPaymentMethod'));    return;
  }

  if (state.payment.method === 'debit' || state.payment.method === 'credit') {
    if (!validateCardForm()) return;
    completePayment();
  }
}

/** Cancel payment and return to scan page */
function handleCancelPayment() {
  const confirmed = confirm(t('cancelPaymentConfirm'));  if (!confirmed) return;

  resetPaymentState();
  resetPaymentUI();
  showScreen('screen-scan');
}

/* ----------------------------------------------------------
   11. SDC VERIFICATION ANIMATION
   ---------------------------------------------------------- */
function runSdcVerification() {
  const progress = document.getElementById('sdc-progress');
  const steps    = document.querySelectorAll('.sdc-step');
  const spinner  = document.getElementById('sdc-spinner');
  const result   = document.getElementById('sdc-result');

  progress.style.width = '0%';
  steps.forEach(s => s.classList.remove('active', 'done'));
  spinner.classList.remove('hidden');
  result.classList.add('hidden');

  const durations = [2000, 2500, 2000];
  const targets   = [33, 66, 100];
  let step = 0;

  function advance() {
    if (step > 0) {
      steps[step - 1].classList.remove('active');
      steps[step - 1].classList.add('done');
    }

    if (step >= steps.length) {
      spinner.classList.add('hidden');
      result.classList.remove('hidden');
      return;
    }

    steps[step].classList.add('active');
    progress.style.width = targets[step] + '%';

    setTimeout(() => { step++; advance(); }, durations[step]);
  }

  advance();
}

/* ----------------------------------------------------------
   12. ADMIN DASHBOARD
   ---------------------------------------------------------- */
function populateAdminData() {
  document.getElementById('admin-products-table').innerHTML =
    ADMIN_DATA.products.map(p => `
      <tr>
        <td>${p.barcode}</td>
        <td>${p.name}</td>
        <td>${formatRupiah(p.price)}</td>
        <td>${p.stock}</td>
        <td><span class="badge ${p.eas ? 'badge-warning' : 'badge-success'}">${p.eas ? 'Tagged' : 'None'}</span></td>
      </tr>
    `).join('');

  document.getElementById('admin-tx-table').innerHTML =
    ADMIN_DATA.transactions.map(tx => `
      <tr>
        <td>${tx.id}</td>
        <td>${tx.date}</td>
        <td>${tx.items}</td>
        <td>${formatRupiah(tx.total)}</td>
        <td>${tx.payment}</td>
        <td><span class="badge ${tx.sdc === 'OK' ? 'badge-success' : 'badge-danger'}">${tx.sdc}</span></td>
      </tr>
    `).join('');

  document.getElementById('admin-alerts-list').innerHTML =
    ADMIN_DATA.alerts.map(a => `
      <div class="alert-item">
        <div class="alert-item-icon ${a.type}">${a.type === 'danger' ? '🚨' : '⚠️'}</div>
        <div class="alert-item-body">
          <h4>${a.title}</h4>
          <p>${a.message}</p>
        </div>
        <span class="alert-item-time">${a.time}</span>
      </div>
    `).join('');
}

function switchAdminTab(tabName) {
  document.querySelectorAll('.admin-nav-item').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.adminTab === tabName);
  });
  document.querySelectorAll('.admin-tab').forEach(tab => {
    tab.classList.toggle('active', tab.id === `admin-tab-${tabName}`);
  });
}

/* ----------------------------------------------------------
   13. EVENT LISTENERS
   ---------------------------------------------------------- */

// — Language selection —
document.getElementById('btn-lang-id').addEventListener('click', () => selectLanguage('id'));
document.getElementById('btn-lang-en').addEventListener('click', () => selectLanguage('en'));
document.getElementById('btn-change-language').addEventListener('click', toggleLanguage);

// — Kiosk flow —
document.getElementById('btn-start-checkout').addEventListener('click', () => {
  resetSession();
  showScreen('screen-scan');
});

document.getElementById('btn-go-payment').addEventListener('click', () => {
  initPaymentScreen();
  showScreen('screen-payment');
});

// — Payment —
document.getElementById('payment-methods').addEventListener('click', (e) => {
  const option = e.target.closest('.payment-option');
  if (!option) return;
  selectPaymentMethod(option.dataset.method);
});

btnPayNow.addEventListener('click', handlePayNow);
btnCancelPayment.addEventListener('click', handleCancelPayment);

document.getElementById('btn-go-sdc').addEventListener('click', () => {
  showScreen('screen-sdc');
  runSdcVerification();
});

document.getElementById('btn-go-exit').addEventListener('click', () => {
  showScreen('screen-exit');
});

document.getElementById('btn-finish').addEventListener('click', () => {
  resetSession();
  openLanguageScreen();
});
// — Cart quantity controls (event delegation) —
cartList.addEventListener('click', (e) => {
  const key = e.target.dataset.key;
  if (!key) return;

  if (e.target.classList.contains('btn-qty-plus'))  increaseQuantity(key);
  if (e.target.classList.contains('btn-qty-minus'))  decreaseQuantity(key);
  if (e.target.classList.contains('btn-delete'))   removeFromCart(key);
});

// — Admin auth —
document.getElementById('btn-admin-login-welcome').addEventListener('click', openLoginScreen);
document.getElementById('btn-admin-login-nav').addEventListener('click', openLoginScreen);
document.getElementById('btn-login-back').addEventListener('click', () => showScreen('screen-welcome'));
document.getElementById('btn-admin-logout').addEventListener('click', handleLogout);
loginForm.addEventListener('submit', handleLogin);

// — Admin sidebar tabs —
document.querySelectorAll('.admin-nav-item').forEach(btn => {
  btn.addEventListener('click', () => switchAdminTab(btn.dataset.adminTab));
});

/* ----------------------------------------------------------
   14. INITIALISE
   ---------------------------------------------------------- */
renderCart();
// Language screen is shown first (active in HTML); translations apply after user selects language