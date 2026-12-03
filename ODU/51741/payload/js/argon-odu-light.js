/*
 * NetCraft JODU51741 — Official OpenWrt Argon v3.2.0 Light Theme Enhancer
 * Namespace: window.JioArgonLightTheme
 *
 * Strictly presentation-only:
 * - Applies official Argon v3.2.0 Light layout classes and NetCraft branding on
 *   friendly brand elements only (never touches JODU51741 model, IMEI, serials,
 *   dynamic hostnames, SSID, CGI/API endpoints, forms, or cookies).
 */
(function (window, document) {
    "use strict";

    if (window.JioArgonLightTheme && window.JioArgonLightTheme.initialized &&
        window.JioArgonLightTheme.version === "3.0.0-argon-v3.2.0-netcraft-typo") {
        return;
    }

    var THEME_CSS_HREF = "/css/argon-odu-light.css?v=3.2.0-nc2";

    // Inline NetCraft Indigo Argon-inspired brand mark SVG (no external URLs)
    var NETCRAFT_MARK_SVG =
        "data:image/svg+xml," +
        encodeURIComponent(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' +
            '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">' +
            '<stop offset="0%" stop-color="#5e72e4"/><stop offset="100%" stop-color="#825ee4"/>' +
            '</linearGradient></defs>' +
            '<rect width="64" height="64" rx="14" fill="url(#g)"/>' +
            '<path d="M18 46V18h6l16 18V18h6v28h-6L24 28v18h-6z" fill="#ffffff"/>' +
            '<circle cx="48" cy="18" r="3.5" fill="#11cdef"/>' +
            '</svg>'
        );

    function ensureStylesheet() {
        if (!document.head) {
            return;
        }
        var links = document.getElementsByTagName("link");
        var existing = null;
        for (var i = 0; i < links.length; i++) {
            var href = links[i].getAttribute("href") || "";
            if (href.indexOf("argon-odu-light.css") !== -1) {
                existing = links[i];
                break;
            }
        }
        if (!existing) {
            var link = document.createElement("link");
            link.rel = "stylesheet";
            link.href = THEME_CSS_HREF;
            link.setAttribute("data-argon-theme", "light");
            document.head.appendChild(link);
        } else if (existing.parentNode === document.head && existing !== document.head.lastElementChild) {
            document.head.appendChild(existing);
        }
    }

    function applyRootClasses() {
        if (document.documentElement) {
            document.documentElement.classList.add("argon-light-theme");
            document.documentElement.style.colorScheme = "light";
            document.documentElement.setAttribute("data-argon-mode", "light");
        }
        if (!document.body) {
            return;
        }
        document.body.classList.add("argon-light-theme");

        if (document.getElementById("_login_frame")) {
            var path = (window.location && window.location.pathname) || "";
            if (path.indexOf("update_pw") !== -1) {
                document.body.classList.add("argon-update-pw-page");
            } else if (path.indexOf("puk_blocked") !== -1) {
                document.body.classList.add("argon-puk-page");
            } else {
                document.body.classList.add("argon-login-page");
            }
        } else if (document.getElementById("_myNavMenu")) {
            document.body.classList.add("argon-shell-page");
        }
    }

    function applyNetCraftBranding() {
        // 1. Update browser tab title if it shows the legacy brand
        if (document.title) {
            if (/^\s*JioODU\s*$/i.test(document.title)) {
                document.title = "NetCraft \u2014 JODU51741";
            } else if (document.title.indexOf("NetCraft") === -1) {
                document.title = document.title + " \u2014 NetCraft";
            }
        }

        // 2. Replace visible friendly sidebar/mobile brand text (.spdDeviceType) without touching .spdModelName (JODU51741)
        var brandNodes = document.querySelectorAll(".spdDeviceType");
        for (var i = 0; i < brandNodes.length; i++) {
            if (brandNodes[i].textContent.trim() === "JioODU") {
                brandNodes[i].textContent = "NetCraft";
            }
        }

        // 3. Replace login page friendly product wordmark
        var loginTitle = document.querySelector("#_login_frame ._product_font");
        if (loginTitle && loginTitle.textContent.trim() === "JioODU") {
            loginTitle.textContent = "NetCraft";
        }

        // 4. Replace orange Jio logo images with NetCraft Indigo Argon emblem SVG
        var logos = document.querySelectorAll(
            'img[src*="jioLogoMarigold"], img[src*="menuJioLogoMarigold"], img[src*="mobileJioLogoMarigold"]'
        );
        for (var j = 0; j < logos.length; j++) {
            if (logos[j].getAttribute("data-netcraft-logo") !== "1") {
                logos[j].src = NETCRAFT_MARK_SVG;
                logos[j].alt = "NetCraft";
                logos[j].setAttribute("data-netcraft-logo", "1");
            }
        }

        // 5. On net-odu.html ONLY, replace hardcoded friendly Product Name cell 'Jio ODU' -> 'NetCraft'
        var prodCells = document.querySelectorAll(".productName");
        for (var k = 0; k < prodCells.length; k++) {
            if (prodCells[k].textContent.trim() === "Jio ODU") {
                prodCells[k].textContent = "NetCraft";
            }
        }
    }

    function syncActiveNavigation() {
        var menuUl = document.getElementById("_myNavbarMenuUl");
        if (!menuUl) {
            return;
        }
        var subLinks = menuUl.querySelectorAll(".collapse.navbar-nav li > a.nav-link");
        var activeGroupCollapse = null;
        for (var i = 0; i < subLinks.length; i++) {
            var link = subLinks[i];
            var dot = link.firstElementChild;
            var isVisible = false;
            if (dot && dot.style && dot.style.visibility === "visible") {
                isVisible = true;
            } else if (window.location && link.getAttribute("href")) {
                var target = link.getAttribute("href").split("/").pop();
                if (target && window.location.pathname.indexOf(target) !== -1) {
                    isVisible = true;
                }
            }
            if (isVisible) {
                link.classList.add("argon-nav-active");
                activeGroupCollapse = link.closest(".collapse.navbar-nav");
            } else {
                link.classList.remove("argon-nav-active");
            }
        }
        var groupLinks = menuUl.querySelectorAll(":scope > li.nav-item > a.nav-link");
        for (var g = 0; g < groupLinks.length; g++) {
            var gLink = groupLinks[g];
            if (activeGroupCollapse && gLink.nextElementSibling === activeGroupCollapse) {
                gLink.classList.add("argon-group-active");
            } else {
                gLink.classList.remove("argon-group-active");
            }
        }
    }

    function wrapResponsiveTables() {
        var tables = document.querySelectorAll(".mainContent table.cardViewTable");
        for (var i = 0; i < tables.length; i++) {
            var tbl = tables[i];
            if (tbl.parentElement && !tbl.parentElement.classList.contains("argon-table-wrap")) {
                if (tbl.parentElement.classList.contains("fxCardViewBorder") ||
                    tbl.parentElement.classList.contains("card-body")) {
                    var wrap = document.createElement("div");
                    wrap.className = "argon-table-wrap";
                    tbl.parentNode.insertBefore(wrap, tbl);
                    wrap.appendChild(tbl);
                }
            }
        }
    }

    var STATUS_CLASS_ALL = [
        "argon-status-badge",
        "argon-status-success",
        "argon-status-warning",
        "argon-status-danger",
        "argon-status-neutral"
    ];

    function classifyStatusText(text) {
        var t = (text || "").trim().toLowerCase();
        if (!t || t === "na" || t === "n/a" || t === "-") {
            return "argon-status-neutral";
        }
        if (/^(attached|connected|excellent|very good|good|active|ready|registered|up|enabled|on|ok|pass)$/.test(t)) {
            return "argon-status-success";
        }
        if (/^(roaming|connecting|scanning|fair|warning|standby|initializing)$/.test(t)) {
            return "argon-status-warning";
        }
        if (/^(no sim|no network|disconnected|poor|pin lock|puk lock|blocked|failed|error|down|disabled|off|inactive)$/.test(t)) {
            return "argon-status-danger";
        }
        return null;
    }

    function enhanceStatusBadges() {
        var selectors = [
            ".simState",
            ".signalStrength",
            ".RRCstate",
            ".RRCstate_sec",
            ".ethState",
            ".wanState",
            ".cardViewText span"
        ];
        var nodes = document.querySelectorAll(selectors.join(","));
        for (var i = 0; i < nodes.length; i++) {
            var el = nodes[i];
            if (el.children.length > 0) {
                continue;
            }
            var cls = classifyStatusText(el.textContent);
            for (var c = 0; c < STATUS_CLASS_ALL.length; c++) {
                el.classList.remove(STATUS_CLASS_ALL[c]);
            }
            if (cls) {
                el.classList.add("argon-status-badge", cls);
            }
        }
    }

    function refreshPresentation() {
        applyRootClasses();
        ensureStylesheet();
        applyNetCraftBranding();
        syncActiveNavigation();
        wrapResponsiveTables();
        enhanceStatusBadges();
    }

    var observeScheduled = false;
    function setupMutationObserver() {
        if (typeof MutationObserver === "undefined" || !document.body) {
            return;
        }
        var observer = new MutationObserver(function () {
            if (observeScheduled) {
                return;
            }
            observeScheduled = true;
            window.requestAnimationFrame(function () {
                observeScheduled = false;
                applyNetCraftBranding();
                syncActiveNavigation();
                enhanceStatusBadges();
            });
        });
        observer.observe(document.body, {
            childList: true,
            subtree: true,
            characterData: true
        });
    }

    function init() {
        refreshPresentation();
        setupMutationObserver();
    }

    applyRootClasses();
    ensureStylesheet();

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
    window.addEventListener("load", refreshPresentation);

    window.JioArgonLightTheme = {
        initialized: true,
        version: "3.0.0-argon-v3.2.0-netcraft-typo",
        refresh: refreshPresentation
    };
})(window, document);
