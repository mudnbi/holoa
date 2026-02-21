// Translations Dictionary
const translations = {
    en: {
        appTitle: "Smart Park",
        navHome: "Dashboard",
        navManage: "Manage Cars",
        navPayment: "Payments",
        pageTitle: "Dashboard",
        availableSlots: "Available Slots",
        gateStatus: "Gate Status",
        liveLog: "Recent Parking Logs",
        colID: "ID",
        colPlate: "Plate Number",
        colEntry: "Entry Time",
        colExit: "Exit Time",
        colDuration: "Duration (min)",
        colBill: "Bill ($)",
        colOwner: "Owner Name",
        colPhone: "Phone Number",
        colTotalUnpaid: "Total Unpaid ($)",
        colActions: "Actions",
        searchPlaceholder: "Search (ID, Plate, Date)...",
        addCarBtn: "Add New Car",
        payBtn: "Mark Paid"
    },
    ku: {
        appTitle: "پارکەرێ زیرەک",
        navHome: "سەرەکی",
        navManage: "بەڕێوەبردنی ئۆتۆمبێلەکان",
        navPayment: "پارەدان",
        pageTitle: "سەرەکی",
        availableSlots: "شوێنی بەتاڵ",
        gateStatus: "دۆخی دەرگا",
        liveLog: "تۆماری خێرای پارککردن",
        colID: "ژمارە",
        colPlate: "ژمارەی تابلۆ",
        colEntry: "کاتی چوونە ژوورەوە",
        colExit: "کاتی دەرچوون",
        colDuration: "ماوە (خولەک)",
        colBill: "پسووڵە ($)",
        colOwner: "ناوی خاوەن",
        colPhone: "ژمارەی مۆبایل",
        colTotalUnpaid: "کۆی پارەی نەدراو ($)",
        colActions: "کردارەکان",
        searchPlaceholder: "گەڕان...",
        addCarBtn: "زیادکردنی ئۆتۆمبێلی نوێ",
        payBtn: "پێدراوە"
    }
};

let currentLang = 'en';

function applyTranslations(lang) {
    document.documentElement.lang = lang;
    currentLang = lang;
    document.getElementById('currentLang').textContent = lang.toUpperCase();
    
    // Switch text direction if Kurdish
    if(lang === 'ku') {
        document.body.dir = 'rtl';
        document.querySelector('.main-content').style.marginLeft = '0';
        document.querySelector('.main-content').style.marginRight = '250px';
        document.querySelector('.sidebar').style.right = '0';
        document.querySelector('.sidebar').style.left = 'auto';
        document.querySelector('.sidebar').style.borderRight = 'none';
        document.querySelector('.sidebar').style.borderLeft = '1px solid var(--glass-border)';
    } else {
        document.body.dir = 'ltr';
        document.querySelector('.main-content').style.marginRight = '0';
        document.querySelector('.main-content').style.marginLeft = '250px';
        document.querySelector('.sidebar').style.left = '0';
        document.querySelector('.sidebar').style.right = 'auto';
        document.querySelector('.sidebar').style.borderLeft = 'none';
        document.querySelector('.sidebar').style.borderRight = '1px solid var(--glass-border)';
    }

    const elements = document.querySelectorAll('[data-i18n]');
    elements.forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (translations[lang][key]) {
            el.textContent = translations[lang][key];
        }
    });

    const placeholders = document.querySelectorAll('[data-i18n-placeholder]');
    placeholders.forEach(el => {
        const key = el.getAttribute('data-i18n-placeholder');
        if (translations[lang][key]) {
            el.placeholder = translations[lang][key];
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    // Live Clock
    const clockEl = document.getElementById('liveClock');
    setInterval(() => {
        const now = new Date();
        clockEl.textContent = now.toLocaleTimeString();
    }, 1000);

    // Language Toggle
    const langBtn = document.getElementById('langToggle');
    langBtn.addEventListener('click', () => {
        const newLang = currentLang === 'en' ? 'ku' : 'en';
        applyTranslations(newLang);
    });
});
