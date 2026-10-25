/**
 * Customer Self-Checkout Touchscreen Kiosk Controller
 * Manages the 7-screen wizard flow, English/Indonesian localization,
 * single & bulk RFID scanning simulations, progress bar payment verification,
 * and the animated optional Exit Gate Simulator.
 */

document.addEventListener('DOMContentLoaded', () => {
    // --- STATE VARIABLES ---
    let currentLanguage = 'en';
    let selectedPaymentMethod = null;
    let scanMode = 'single'; // 'single' or 'bulk'
    let nextProductIndex = 0;
    let kioskCart = [];
    
    // Timers
    let idleTimer = null;
    let successAutoResetTimer = null;
    const IDLE_TIMEOUT_MS = 60000; // 60 seconds auto-timeout

    // --- TRANSLATION DICTIONARY ---
    const translations = {
        'brand-title': { en: 'RFID Self Checkout', id: 'Self-Checkout RFID' },
        'touch-start': { en: 'Touch to Start', id: 'Sentuh untuk Mulai' },
        'scan-antenna': { en: 'RFID Antenna', id: 'Antena RFID' },
        'place-items': { en: 'Place items on the scanner area', id: 'Letakkan barang di area scanner' },
        'simulation-mode': { en: 'Simulation Mode', id: 'Mode Simulasi' },
        'scan-products': { en: 'Scan Products', id: 'Scan Barang' },
        'detected-items': { en: 'Detected Merchandise', id: 'Barang Terdeteksi' },
        'grand-total': { en: 'Grand Total', id: 'Total Keseluruhan' },
        'continue-pay': { en: 'Continue to Payment', id: 'Lanjut ke Pembayaran' },
        'select-payment': { en: 'Choose Payment Method', id: 'Pilih Metode Pembayaran' },
        'tap-method': { en: 'Tap your preferred digital payment channel', id: 'Sentuh metode pembayaran digital Anda' },
        'total-amount': { en: 'Total Amount Due', id: 'Total Tagihan' },
        'debit-card': { en: 'Debit Card', id: 'Kartu Debit' },
        'credit-card': { en: 'Credit Card', id: 'Kartu Kredit' },
        'back': { en: 'Back', id: 'Kembali' },
        'pay-now': { en: 'Pay Now', id: 'Bayar Sekarang' },
        'pay-success': { en: 'Payment Successful', id: 'Pembayaran Berhasil' },
        'tags-deactivated': { en: 'RFID Tags Updated to PAID', id: 'Tag RFID Diperbarui ke PAID' },
        'auto-reset': { en: 'Returning to start screen in 5 seconds...', id: 'Kembali ke layar utama dalam 5 detik...' },
        'sim-gate': { en: 'Simulate Exit Gate', id: 'Simulasi Keluar Gate' },
        'gate-title': { en: 'RFID Security Gate', id: 'Gate Keamanan RFID' },
        'gate-subtitle': { en: 'Passing through the physical RFID security gate', id: 'Melewati gate keamanan RFID fisik' },
        'gate-success-title': { en: 'Access Granted', id: 'Akses Diberikan' },
        'gate-opened-msg': { en: 'Security Gate Opened', id: 'Gate Keamanan Terbuka' }
    };

    // Goodbye messages (Screen 5)
    const goodbyeMessages = {
        en: 'Thank you for shopping with us. Payment successful. You may now exit through the security gate. Have a wonderful day.',
        id: 'Terima kasih telah berbelanja. Pembayaran Anda berhasil. Silakan keluar melalui gate keamanan. Semoga hari Anda menyenangkan.'
    };

    // Processing steps (Bilingual - Screen 4)
    const processingSteps = {
        en: [
            { pct: 25, title: 'Processing Payment...', sub: 'Connecting to secure banking gateway...' },
            { pct: 50, title: 'Verifying Transaction...', sub: 'Authorizing transaction amount...' },
            { pct: 75, title: 'Updating RFID Status...', sub: 'Deactivating security tags in local registry...' },
            { pct: 100, title: 'Syncing to Oracle Cloud...', sub: 'Committing transaction ledger to MySQL Database...' }
        ],
        id: [
            { pct: 25, title: 'Memproses Pembayaran...', sub: 'Menghubungkan ke gateway perbankan aman...' },
            { pct: 50, title: 'Memverifikasi Transaksi...', sub: 'Mengotorisasi nominal transaksi...' },
            { pct: 75, title: 'Memperbarui Status RFID...', sub: 'Menonaktifkan tag keamanan di registri lokal...' },
            { pct: 100, title: 'Sinkronisasi ke Oracle Cloud...', sub: 'Menyimpan riwayat transaksi ke Database MySQL...' }
        ]
    };

    // --- DOM ELEMENTS ---
    const kioskHeader = document.getElementById('kiosk-header');
    const kioskClock = document.getElementById('kiosk-clock');
    
    // Screens
    const screens = {
        splash: document.getElementById('screen-splash'),
        lang: document.getElementById('screen-lang'),
        scan: document.getElementById('screen-scan'),
        pay: document.getElementById('screen-pay'),
        processing: document.getElementById('screen-processing'),
        success: document.getElementById('screen-success'),
        gate: document.getElementById('screen-gate')
    };

    // Buttons
    const btnSplashStart = document.getElementById('btn-splash-start');
    const btnLangId = document.getElementById('btn-lang-id');
    const btnLangEn = document.getElementById('btn-lang-en');
    const btnSimSingle = document.getElementById('btn-sim-single');
    const btnSimBulk = document.getElementById('btn-sim-bulk');
    const btnTriggerScan = document.getElementById('btn-trigger-scan');
    const btnScanContinue = document.getElementById('btn-scan-continue');
    const btnPayBack = document.getElementById('btn-pay-back');
    const btnPayExecute = document.getElementById('btn-pay-execute');
    const btnSuccessSimGate = document.getElementById('btn-success-sim-gate');

    // Display Elements
    const scanCountBadge = document.getElementById('scan-count-badge');
    const scannedItemsList = document.getElementById('scanned-items-list');
    const scanTotalAmount = document.getElementById('scan-total-amount');
    const payTotalAmount = document.getElementById('pay-total-amount');
    const payItemsCount = document.getElementById('pay-items-count');
    const payMethodRows = document.querySelectorAll('.pay-method-row');
    
    // Processing Elements
    const processingMainText = document.getElementById('processing-main-text');
    const processingSubText = document.getElementById('processing-sub-text');
    const processingProgress = document.getElementById('processing-progress');
    
    // Success Elements
    const successGoodbyeMessage = document.getElementById('success-goodbye-message');

    // Gate Elements
    const gateSimulationBox = document.getElementById('gate-simulation-box');
    const gateScannerWaves = document.getElementById('gate-scanner-waves');
    const gatePostL = document.getElementById('gate-post-l');
    const gatePostR = document.getElementById('gate-post-r');
    const customerAvatar = document.getElementById('customer-avatar');
    const gateProgressStatus = document.getElementById('gate-progress-status');
    const gateResultBox = document.getElementById('gate-result-box');
    const gateGoodbyeMessage = document.getElementById('gate-goodbye-message');

    // Initialize Lucide Icons
    lucide.createIcons();

    // --- 1. CLOCK & LOBBY SYSTEM ---
    function updateClock() {
        const now = new Date();
        kioskClock.textContent = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true });
    }
    setInterval(updateClock, 1000);
    updateClock();

    // --- 2. SCREEN TRANSITIONS ---
    function showScreen(targetScreenId) {
        // Clear any success auto-reset timers
        if (successAutoResetTimer) {
            clearTimeout(successAutoResetTimer);
            successAutoResetTimer = null;
        }

        // Hide all screens
        Object.keys(screens).forEach(key => {
            screens[key].classList.remove('active');
        });

        // Show target screen
        screens[targetScreenId].classList.add('active');

        // Toggle Header visibility (hidden on Splash, visible elsewhere)
        if (targetScreenId === 'splash') {
            kioskHeader.style.display = 'none';
            stopIdleTimer();
        } else {
            kioskHeader.style.display = 'flex';
            resetIdleTimer();
        }
    }

    // --- 3. IDLE TIMEOUT ---
    function resetIdleTimer() {
        stopIdleTimer();
        idleTimer = setTimeout(() => {
            resetKioskToLobby();
        }, IDLE_TIMEOUT_MS);
    }

    function stopIdleTimer() {
        if (idleTimer) {
            clearTimeout(idleTimer);
            idleTimer = null;
        }
    }

    function resetKioskToLobby() {
        kioskCart = [];
        nextProductIndex = 0;
        selectedPaymentMethod = null;
        saveCurrentCart(kioskCart);
        showScreen('splash');
    }

    // Capture user taps to reset idle timer
    document.addEventListener('click', () => {
        if (!screens.splash.classList.contains('active') && !screens.gate.classList.contains('active') && !screens.processing.classList.contains('active')) {
            resetIdleTimer();
        }
    });

    // --- 4. TRANSLATION / LOCALIZATION ---
    function setLanguage(lang) {
        currentLanguage = lang;
        
        // Translate all elements with data-key
        const translatableElements = document.querySelectorAll('[data-key]');
        translatableElements.forEach(el => {
            const key = el.getAttribute('data-key');
            if (translations[key] && translations[key][lang]) {
                el.textContent = translations[key][lang];
            }
        });

        // Update Scan simulation buttons based on language
        btnSimSingle.textContent = lang === 'en' ? 'Single-Item' : 'Satu Barang';
        btnSimBulk.textContent = lang === 'en' ? 'Bulk (Multi)' : 'Banyak Barang';
    }

    // --- 5. RFID SCANNING LOGIC ---
    
    // Toggle Simulator Mode (Class Toggles for Fixed Readability)
    btnSimSingle.addEventListener('click', () => {
        scanMode = 'single';
        btnSimSingle.classList.add('active');
        btnSimBulk.classList.remove('active');
    });

    btnSimBulk.addEventListener('click', () => {
        scanMode = 'bulk';
        btnSimBulk.classList.add('active');
        btnSimSingle.classList.remove('active');
    });

    btnTriggerScan.addEventListener('click', () => {
        // Scan Animation Feedback
        const radarIcon = document.querySelector('.scan-left-panel i[data-lucide="radar"]');
        if (radarIcon) {
            radarIcon.style.color = 'var(--success)';
            radarIcon.parentElement.style.borderColor = 'var(--success)';
            setTimeout(() => {
                radarIcon.style.color = 'var(--accent)';
                radarIcon.parentElement.style.borderColor = 'var(--accent)';
            }, 500);
        }

        if (scanMode === 'single') {
            // Scan one item sequentially
            const nextProduct = PRODUCT_CATALOG[nextProductIndex % PRODUCT_CATALOG.length];
            nextProductIndex++;
            addOrIncrementCartItem(nextProduct);
        } else {
            // Bulk Scan: scan 3 items at once
            for (let i = 0; i < 3; i++) {
                const nextProduct = PRODUCT_CATALOG[nextProductIndex % PRODUCT_CATALOG.length];
                nextProductIndex++;
                addOrIncrementCartItem(nextProduct);
            }
        }

        renderScanningCart();
    });

    function addOrIncrementCartItem(product) {
        const existing = kioskCart.find(item => item.id === product.id);
        if (existing) {
            existing.quantity++;
        } else {
            kioskCart.push({
                id: product.id,
                name: product.name,
                rfid: product.rfid,
                price: product.price,
                quantity: 1
            });
        }
    }

    function renderScanningCart() {
        scannedItemsList.innerHTML = '';
        
        if (kioskCart.length === 0) {
            scanCountBadge.textContent = currentLanguage === 'en' ? '0 Items' : '0 Barang';
            scanTotalAmount.textContent = formatRupiah(0);
            btnScanContinue.disabled = true;
            return;
        }

        let totalQty = 0;
        let totalAmount = 0;

        kioskCart.forEach(item => {
            totalQty += item.quantity;
            totalAmount += item.price * item.quantity;

            const card = document.createElement('div');
            card.className = 'scanned-item-card';
            card.innerHTML = `
                <div class="scanned-item-info">
                    <span style="font-weight:700; font-size:0.95rem;">${item.name}</span>
                    <span style="font-family:monospace; color:#64748b; font-size:0.75rem;">RFID: ${item.rfid}</span>
                </div>
                <div style="display:flex; align-items:center; gap:16px;">
                    <span style="font-weight:600; color:#64748b; font-size:0.85rem;">x${item.quantity}</span>
                    <span style="font-weight:700; color:var(--accent); font-family:var(--font-heading); font-size:0.95rem;">${formatRupiah(item.price * item.quantity)}</span>
                </div>
            `;
            scannedItemsList.appendChild(card);
        });

        const badgeLabel = currentLanguage === 'en' ? 'Items' : 'Barang';
        scanCountBadge.textContent = `${totalQty} ${badgeLabel}`;
        scanTotalAmount.textContent = formatRupiah(totalAmount);
        btnScanContinue.disabled = false;
        
        saveCurrentCart(kioskCart);
    }

    // --- 6. WIZARD NAVIGATION HANDLERS ---

    // Splash -> Language Select
    btnSplashStart.addEventListener('click', () => {
        kioskCart = [];
        nextProductIndex = 0;
        selectedPaymentMethod = null;
        renderScanningCart();
        showScreen('lang');
    });

    // Language -> Scanning
    btnLangId.addEventListener('click', () => {
        setLanguage('id');
        renderScanningCart();
        showScreen('scan');
    });

    btnLangEn.addEventListener('click', () => {
        setLanguage('en');
        renderScanningCart();
        showScreen('scan');
    });

    // Scanning -> Payment
    btnScanContinue.addEventListener('click', () => {
        const totalAmount = kioskCart.reduce((sum, item) => sum + item.price * item.quantity, 0);
        const totalQty = kioskCart.reduce((sum, item) => sum + item.quantity, 0);
        
        payTotalAmount.textContent = formatRupiah(totalAmount);
        
        const badgeLabel = currentLanguage === 'en' ? 'Items' : 'Barang';
        payItemsCount.textContent = `${totalQty} ${badgeLabel}`;
        
        // Reset payment selection
        payMethodRows.forEach(row => row.classList.remove('selected'));
        selectedPaymentMethod = null;
        btnPayExecute.disabled = true;

        showScreen('pay');
    });

    // Payment -> Scanning (Back)
    btnPayBack.addEventListener('click', () => {
        showScreen('scan');
    });

    // Payment Selection
    payMethodRows.forEach(row => {
        row.addEventListener('click', () => {
            payMethodRows.forEach(r => r.classList.remove('selected'));
            row.classList.add('selected');
            selectedPaymentMethod = row.getAttribute('data-method');
            btnPayExecute.disabled = false;
        });
    });

    // Payment -> Processing
    btnPayExecute.addEventListener('click', () => {
        if (!selectedPaymentMethod) return;
        
        showScreen('processing');
        runSimulatedPaymentProgress();
    });

    // --- 7. SIMULATED PAYMENT PROGRESS BAR ---
    function runSimulatedPaymentProgress() {
        let progress = 0;
        processingProgress.style.width = '0%';
        
        const steps = processingSteps[currentLanguage];
        let currentStepIdx = 0;
        
        processingMainText.textContent = steps[0].title;
        processingSubText.textContent = steps[0].sub;

        const interval = setInterval(() => {
            progress += 5;
            processingProgress.style.width = `${progress}%`;

            if (progress >= 25 && progress < 50 && currentStepIdx === 0) {
                currentStepIdx = 1;
                processingMainText.textContent = steps[1].title;
                processingSubText.textContent = steps[1].sub;
            } else if (progress >= 50 && progress < 75 && currentStepIdx === 1) {
                currentStepIdx = 2;
                processingMainText.textContent = steps[2].title;
                processingSubText.textContent = steps[2].sub;
            } else if (progress >= 75 && progress < 100 && currentStepIdx === 2) {
                currentStepIdx = 3;
                processingMainText.textContent = steps[3].title;
                processingSubText.textContent = steps[3].sub;
            }

            if (progress >= 100) {
                clearInterval(interval);
                finalizePayment();
            }
        }, 120);
    }

    function finalizePayment() {
        // 1. Commit transaction in shared database
        addTransaction(selectedPaymentMethod, kioskCart);

        // 2. Clear Kiosk Cart in localStorage
        clearCurrentCart();
        
        // 3. Set Goodbye Message
        successGoodbyeMessage.textContent = goodbyeMessages[currentLanguage];
        
        // 4. Transition to Success Screen
        showScreen('success');

        // 5. Automatic redirect to Splash Screen after 5 seconds (can be cancelled by clicking Screen 6)
        successAutoResetTimer = setTimeout(() => {
            resetKioskToLobby();
        }, 5000);
    }

    // --- 8. SCREEN 6: OPTIONAL EXIT GATE SIMULATION (FULLY IMPLEMENTED VISUAL SEQUENCE) ---
    btnSuccessSimGate.addEventListener('click', () => {
        // Cancel the Screen 5 auto-reset timer
        if (successAutoResetTimer) {
            clearTimeout(successAutoResetTimer);
            successAutoResetTimer = null;
        }

        showScreen('gate');
        runExitGateSimulation();
    });

    function runExitGateSimulation() {
        // Reset Gate UI elements
        gateSimulationBox.classList.remove('open');
        gatePostL.classList.remove('authorized');
        gatePostR.classList.remove('authorized');
        gateScannerWaves.classList.add('active');
        gateResultBox.style.display = 'none';
        gateProgressStatus.style.display = 'block';
        
        // Reset avatar to bottom
        customerAvatar.style.transform = 'translateY(0)';
        
        // Begin avatar moving animation (move up towards the gate)
        setTimeout(() => {
            customerAvatar.style.transform = 'translateY(-120px)'; // move avatar to gate
        }, 100);

        // STEP 1 (2 sec): Scanning RFID
        const step1Text = currentLanguage === 'en' ? 'Scanning RFID...' : 'Memindai RFID...';
        gateProgressStatus.textContent = step1Text;

        // STEP 2 (1.5 sec): Validating Payment Status
        setTimeout(() => {
            const step2Text = currentLanguage === 'en' ? 'Validating Payment Status...' : 'Memvalidasi Status Pembayaran...';
            gateProgressStatus.textContent = step2Text;
        }, 2000);

        // STEP 3: Validation Complete & Gate Panels Slide Open
        setTimeout(() => {
            // Stop scanning waves
            gateScannerWaves.classList.remove('active');
            
            // Slide open panels (left/right translateX) & LED lights turn green
            gateSimulationBox.classList.add('open');
            gatePostL.classList.add('authorized');
            gatePostR.classList.add('authorized');
            
            // Hide progress text
            gateProgressStatus.style.display = 'none';
            
            // Set localized success goodbye message
            const goodbyeMsg = currentLanguage === 'en' 
                ? 'Validation successful. All items are paid. Please exit. Thank you for shopping with us.'
                : 'Validasi berhasil. Semua barang telah dibayar. Silakan keluar. Terima kasih telah berbelanja.';
            gateGoodbyeMessage.textContent = goodbyeMsg;
            gateResultBox.style.display = 'block';

            // Auto-return to Splash Screen after 3 seconds
            setTimeout(() => {
                resetKioskToLobby();
            }, 3000);
        }, 3500); // 2.0s + 1.5s = 3.5s total validation time
    }
});
