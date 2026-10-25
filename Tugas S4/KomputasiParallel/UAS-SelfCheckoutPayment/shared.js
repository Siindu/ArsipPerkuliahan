/**
 * Shared state management for IoT RFID Self-Checkout System
 * Synchronizes data between Kiosk (index.html) and Admin Dashboard (admin.html)
 * using HTML5 localStorage and storage events.
 */

// Database version for forcing clean updates
const DB_VERSION = '3.0';

// Product Catalog (with requested default stock levels)
const PRODUCT_CATALOG = [
    { id: 'PR001', name: 'Nike Air Max', rfid: 'RFID001', price: 899000, category: 'Shoes', baseStock: 50 },
    { id: 'PR002', name: 'Adidas Hoodie', rfid: 'RFID002', price: 599000, category: 'Clothing', baseStock: 35 },
    { id: 'PR003', name: 'Premium Leather Bag', rfid: 'RFID003', price: 1299000, category: 'Bags', baseStock: 20 },
    { id: 'PR004', name: 'Sony WH-1000XM4', rfid: 'RFID004', price: 3499000, category: 'Accessories', baseStock: 15 },
    { id: 'PR005', name: 'Apple AirTag', rfid: 'RFID005', price: 449000, category: 'Accessories', baseStock: 40 }
];

// Clean state for demo start
const DEFAULT_TRANSACTIONS = [];
const DEFAULT_ALERTS = [];

// Initialize database in localStorage
function initDatabase(forceReset = false) {
    const currentVersion = localStorage.getItem('rfid_db_version');
    
    if (forceReset || currentVersion !== DB_VERSION) {
        localStorage.clear();
        localStorage.setItem('rfid_db_version', DB_VERSION);
        localStorage.setItem('rfid_inventory', JSON.stringify(PRODUCT_CATALOG));
        localStorage.setItem('rfid_transactions', JSON.stringify(DEFAULT_TRANSACTIONS));
        localStorage.setItem('rfid_alerts', JSON.stringify(DEFAULT_ALERTS));
        localStorage.setItem('rfid_current_cart', JSON.stringify([]));
        notifyStorageChange();
    } else {
        if (!localStorage.getItem('rfid_inventory')) {
            localStorage.setItem('rfid_inventory', JSON.stringify(PRODUCT_CATALOG));
        }
        if (!localStorage.getItem('rfid_transactions')) {
            localStorage.setItem('rfid_transactions', JSON.stringify(DEFAULT_TRANSACTIONS));
        }
        if (!localStorage.getItem('rfid_alerts')) {
            localStorage.setItem('rfid_alerts', JSON.stringify(DEFAULT_ALERTS));
        }
        if (!localStorage.getItem('rfid_current_cart')) {
            localStorage.setItem('rfid_current_cart', JSON.stringify([]));
        }
    }
}

// Reset Database helper for presentation ease
function resetDatabaseToDefault() {
    initDatabase(true);
}

// Getters
function getInventory() {
    return JSON.parse(localStorage.getItem('rfid_inventory')) || PRODUCT_CATALOG;
}

function getTransactions() {
    return JSON.parse(localStorage.getItem('rfid_transactions')) || DEFAULT_TRANSACTIONS;
}

function getAlerts() {
    return JSON.parse(localStorage.getItem('rfid_alerts')) || DEFAULT_ALERTS;
}

function getCurrentCart() {
    return JSON.parse(localStorage.getItem('rfid_current_cart')) || [];
}

// Setters & Actions
function saveInventory(inventory) {
    localStorage.setItem('rfid_inventory', JSON.stringify(inventory));
    notifyStorageChange();
}

function saveCurrentCart(cart) {
    localStorage.setItem('rfid_current_cart', JSON.stringify(cart));
    notifyStorageChange();
}

// Clear current cart completely
function clearCurrentCart() {
    saveCurrentCart([]);
}

function addTransaction(paymentMethod, cartItems) {
    const transactions = getTransactions();
    const subtotal = cartItems.reduce((sum, item) => sum + item.price * item.quantity, 0);
    
    // Generate new Transaction
    const newTxn = {
        id: 'TXN' + String(transactions.length + 1).padStart(3, '0'),
        customerId: 'CUST' + String(transactions.length + 1).padStart(3, '0'),
        itemsCount: cartItems.reduce((sum, item) => sum + item.quantity, 0),
        paymentMethod: paymentMethod,
        total: subtotal,
        status: 'Success',
        timestamp: new Date().toISOString()
    };
    
    transactions.unshift(newTxn); // Add to the top
    localStorage.setItem('rfid_transactions', JSON.stringify(transactions));
    
    // Deduct inventory stock
    const inventory = getInventory();
    cartItems.forEach(cartItem => {
        const item = inventory.find(i => i.id === cartItem.id);
        if (item) {
            item.baseStock = Math.max(0, item.baseStock - cartItem.quantity);
        }
    });
    localStorage.setItem('rfid_inventory', JSON.stringify(inventory));
    
    notifyStorageChange();
    return newTxn;
}

function addAlert(message, severity = 'warning') {
    const alerts = getAlerts();
    const newAlert = {
        id: 'ALT' + String(alerts.length + 1).padStart(3, '0'),
        message: message,
        severity: severity,
        timestamp: new Date().toISOString()
    };
    alerts.unshift(newAlert);
    localStorage.setItem('rfid_alerts', JSON.stringify(alerts));
    notifyStorageChange();
    return newAlert;
}

// Calculate Summary Statistics
function getDashboardStats() {
    const inventory = getInventory();
    const transactions = getTransactions();
    const alerts = getAlerts();
    
    const totalInventory = inventory.reduce((sum, item) => sum + item.baseStock, 0);
    
    const successTxns = transactions.filter(t => t.status === 'Success');
    const transactionsTodayCount = successTxns.length;
    const revenueToday = successTxns.reduce((sum, t) => sum + t.total, 0);
    
    const activeAlertsCount = alerts.length;
    
    return {
        totalInventory,
        transactionsToday: transactionsTodayCount,
        revenueToday,
        securityAlerts: activeAlertsCount
    };
}

// Custom event to notify the same window of storage changes
function notifyStorageChange() {
    window.dispatchEvent(new Event('local-database-updated'));
}

// Utility to format currency
function formatRupiah(number) {
    return new Intl.NumberFormat('id-ID', {
        style: 'currency',
        currency: 'IDR',
        maximumFractionDigits: 0
    }).format(number);
}

// Format date-time helper
function formatTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true });
}

function formatDate(isoString) {
    const date = new Date(isoString);
    return date.toLocaleDateString('en-US', { day: 'numeric', month: 'short', year: 'numeric' });
}

// Initialize on script load
initDatabase();
