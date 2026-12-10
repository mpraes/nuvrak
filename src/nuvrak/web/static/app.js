(() => {
  "use strict";

  const STORAGE_KEYS = {
    favorites: "nuvrak:favorites",
    recentItems: "nuvrak:recentItems",
    recentSearches: "nuvrak:recentSearches",
    sidebarWidth: "nuvrak:sidebarWidth",
  };

  function loadStorageJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      if (!raw) return fallback;
      const parsed = JSON.parse(raw);
      return parsed ?? fallback;
    } catch {
      return fallback;
    }
  }

  function saveStorageJson(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // Ignore storage quota or private-mode errors.
    }
  }

  const state = {
    catalog: [],
    catalogById: new Map(),
    allFacets: { technologies: [], types: [], categories: [], statuses: [] },
    activeFacets: { technologies: [], types: [], categories: [], statuses: [] },
    query: "",
    technology: "",
    type: "",
    category: "",
    favoritesOnly: false,
    favorites: new Set(loadStorageJson(STORAGE_KEYS.favorites, [])),
    recentItems: loadStorageJson(STORAGE_KEYS.recentItems, []),
    recentSearches: loadStorageJson(STORAGE_KEYS.recentSearches, []),
    filtered: [],
    filteredById: new Map(),
    selectedId: null,
    initialSelectedId: null,
    detailCache: new Map(),
    activeDetail: null,
    viewMode: "code", // "code" | "raw" | "markdown"
    fetchToken: 0,
    searchToken: 0,
    searchController: null,
    searchDebounceTimer: null,
    lastTerms: [],
    lastFuzzy: false,
    popoverOpen: false,
  };

  const els = {
    workspace: document.getElementById("workspace"),
    splitResizer: document.getElementById("split-resizer"),
    searchInput: document.getElementById("search-input"),
    clearSearchBtn: document.getElementById("clear-search-btn"),
    helpBtn: document.getElementById("help-btn"),
    searchPopover: document.getElementById("search-popover"),
    recentSearchesSection: document.getElementById("recent-searches-section"),
    recentSearchesList: document.getElementById("recent-searches-list"),
    clearRecentSearchesBtn: document.getElementById("clear-recent-searches-btn"),
    statsPill: document.getElementById("stats-pill"),
    reloadBtn: document.getElementById("reload-btn"),
    favFilterBtn: document.getElementById("fav-filter-btn"),
    favCount: document.getElementById("fav-count"),
    techChips: document.getElementById("tech-chips"),
    typeChips: document.getElementById("type-chips"),
    categorySelect: document.getElementById("category-select"),
    resetFiltersBtn: document.getElementById("reset-filters-btn"),
    resultsCount: document.getElementById("results-count"),
    searchSpeed: document.getElementById("search-speed"),
    resultsList: document.getElementById("results-list"),
    detailPane: document.getElementById("detail-pane"),
    statusMessage: document.getElementById("status-message"),
    toast: document.getElementById("toast"),
  };

  let toastTimer = null;

  function showToast(message) {
    els.toast.textContent = message;
    els.toast.classList.add("visible");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      els.toast.classList.remove("visible");
    }, 1800);
  }

  function escapeHtml(text) {
    return String(text ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function escapeRegex(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  function highlightMatches(text, terms) {
    const safe = escapeHtml(text);
    if (!terms || !terms.length) return safe;
    const valid = terms.filter((t) => t && t.length >= 2);
    if (!valid.length) return safe;
    const pattern = valid.map(escapeRegex).join("|");
    if (!pattern) return safe;
    const regex = new RegExp(`(${pattern})`, "gi");
    return safe.replace(regex, "<mark>$1</mark>");
  }

  function prepareCatalog(items) {
    const prepared = items.map((item) => ({
      ...item,
      _name: item.name.toLowerCase(),
    }));
    const byId = new Map();
    for (const item of prepared) {
      byId.set(item.id, item);
    }
    state.catalogById = byId;
    return prepared;
  }

  // URL state persistence
  function readUrlState() {
    const params = new URLSearchParams(window.location.search);
    state.query = params.get("q") || "";
    state.technology = params.get("tech") || "";
    state.type = params.get("type") || "";
    state.category = params.get("cat") || "";
    state.favoritesOnly = params.get("fav") === "1";
    state.initialSelectedId = params.get("id") || null;
    els.searchInput.value = state.query;
  }

  function syncUrlState() {
    const params = new URLSearchParams();
    if (state.query.trim()) params.set("q", state.query.trim());
    if (state.technology) params.set("tech", state.technology);
    if (state.type) params.set("type", state.type);
    if (state.category) params.set("cat", state.category);
    if (state.favoritesOnly) params.set("fav", "1");
    if (state.selectedId) params.set("id", state.selectedId);

    const qs = params.toString();
    const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
    if (nextUrl !== `${window.location.pathname}${window.location.search}`) {
      window.history.replaceState(null, "", nextUrl);
    }
  }

  // Favorites & recent tracking
  function saveFavorites() {
    saveStorageJson(STORAGE_KEYS.favorites, [...state.favorites]);
  }

  function updateFavFilterUI() {
    const validCount = [...state.favorites].filter((id) => state.catalogById.has(id)).length;
    els.favCount.textContent = String(validCount);
    els.favFilterBtn.classList.toggle("active", state.favoritesOnly);
  }

  function toggleFavorite(resourceId) {
    if (!resourceId) return;
    if (state.favorites.has(resourceId)) {
      state.favorites.delete(resourceId);
      showToast("Removed from favorites");
    } else {
      state.favorites.add(resourceId);
      showToast("Saved to favorites");
    }
    saveFavorites();
    updateFavFilterUI();

    if (state.favoritesOnly) {
      runSearch();
    } else {
      renderResultsList(state.lastTerms);
    }

    if (state.activeDetail && state.activeDetail.id === resourceId) {
      renderDetail(state.activeDetail);
    }
  }

  function recordRecentItem(resourceId) {
    if (!resourceId || !state.catalogById.has(resourceId)) return;
    state.recentItems = [
      resourceId,
      ...state.recentItems.filter((id) => id !== resourceId),
    ].slice(0, 10);
    saveStorageJson(STORAGE_KEYS.recentItems, state.recentItems);
  }

  function recordRecentSearch(query) {
    const trimmed = query.trim();
    if (!trimmed || trimmed.length < 2) return;
    state.recentSearches = [
      trimmed,
      ...state.recentSearches.filter((q) => q.toLowerCase() !== trimmed.toLowerCase()),
    ].slice(0, 8);
    saveStorageJson(STORAGE_KEYS.recentSearches, state.recentSearches);
    renderRecentSearches();
  }

  function renderRecentSearches() {
    if (!state.recentSearches.length) {
      els.recentSearchesSection.classList.add("hidden");
      return;
    }
    els.recentSearchesSection.classList.remove("hidden");
    els.recentSearchesList.innerHTML = "";
    for (const q of state.recentSearches) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "recent-chip";
      btn.textContent = q;
      btn.addEventListener("click", () => {
        state.query = q;
        els.searchInput.value = q;
        setPopoverOpen(false);
        runSearch();
        els.searchInput.focus();
      });
      els.recentSearchesList.appendChild(btn);
    }
  }

  function setPopoverOpen(open) {
    state.popoverOpen = open;
    els.searchPopover.classList.toggle("hidden", !open);
    els.helpBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) {
      renderRecentSearches();
    }
  }

  // Clipboard helpers
  async function copyTextToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch {
        // Fall back to textarea copy below.
      }
    }

    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.top = "-9999px";
    textarea.style.left = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch {
      ok = false;
    }
    document.body.removeChild(textarea);
    return ok;
  }

  function flashCopyButton(button, labelText = "Copied!") {
    if (!button) return;
    const labelEl = button.querySelector(".copy-label") || button;
    const original = labelEl.dataset.originalLabel || labelEl.textContent;
    labelEl.dataset.originalLabel = original;
    labelEl.textContent = labelText;
    button.classList.add("copied");
    setTimeout(() => {
      labelEl.textContent = original;
      button.classList.remove("copied");
    }, 1500);
  }

  async function fetchResourceDetail(resourceId) {
    const cached = state.detailCache.get(resourceId);
    if (cached) return cached;
    const response = await fetch(`/api/resources/${encodeURIComponent(resourceId)}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const detail = await response.json();
    state.detailCache.set(resourceId, detail);
    return detail;
  }

  function getActiveCopyPayload(detail, { preferCode = false } = {}) {
    if (!detail) return null;
    if (detail.type === "reference" && detail.url) {
      return { text: detail.url, label: "URL copied to clipboard" };
    }
    if (!preferCode && state.viewMode === "raw" && detail.raw_content != null) {
      return { text: detail.raw_content, label: "Full file copied to clipboard" };
    }
    if (detail.code) {
      return { text: detail.code, label: "Code copied to clipboard" };
    }
    if (detail.raw_content) {
      return { text: detail.raw_content, label: "Content copied to clipboard" };
    }
    return null;
  }

  async function quickCopyResource(resourceId, buttonEl = null) {
    try {
      const detail = await fetchResourceDetail(resourceId);
      const isCurrent = state.activeDetail && state.activeDetail.id === resourceId;
      const payload = getActiveCopyPayload(detail, { preferCode: !isCurrent });
      if (!payload) {
        showToast("Nothing to copy");
        return false;
      }
      const ok = await copyTextToClipboard(payload.text);
      if (ok) {
        if (buttonEl) flashCopyButton(buttonEl, "Copied!");
        const headerBtn = document.getElementById("header-copy-btn");
        const toolbarBtn = document.getElementById("primary-copy-btn");
        if (isCurrent && !buttonEl) {
          flashCopyButton(headerBtn, "Copied!");
          flashCopyButton(toolbarBtn, "Copied!");
        }
        showToast(`${detail.name}: ${payload.label}`);
        recordRecentItem(resourceId);
        if (state.query.trim()) recordRecentSearch(state.query);
        return true;
      }
      showToast("Could not access clipboard");
      return false;
    } catch {
      showToast("Failed to copy resource");
      return false;
    }
  }

  // Facets & filters
  function computeLocalFacets() {
    const baseItems = state.favoritesOnly
      ? state.catalog.filter((item) => state.favorites.has(item.id))
      : state.catalog;

    const countBy = (items, getter) => {
      const map = new Map();
      for (const item of items) {
        const val = getter(item);
        map.set(val, (map.get(val) || 0) + 1);
      }
      return [...map.entries()].map(([value, count]) => ({ value, count }));
    };

    const forTech = baseItems.filter(
      (i) =>
        (!state.type || i.type === state.type) &&
        (!state.category || i.category === state.category),
    );
    const forType = baseItems.filter(
      (i) =>
        (!state.technology || i.technology === state.technology) &&
        (!state.category || i.category === state.category),
    );
    const forCat = baseItems.filter(
      (i) =>
        (!state.technology || i.technology === state.technology) &&
        (!state.type || i.type === state.type),
    );

    return {
      technologies: countBy(forTech, (i) => i.technology).sort(
        (a, b) => b.count - a.count || a.value.localeCompare(b.value),
      ),
      types: countBy(forType, (i) => i.type).sort(
        (a, b) => b.count - a.count || a.value.localeCompare(b.value),
      ),
      categories: countBy(forCat, (i) => i.category).sort((a, b) =>
        a.value.localeCompare(b.value),
      ),
    };
  }

  function renderChips(container, entries, activeValue, onSelect) {
    container.innerHTML = "";

    const allBtn = document.createElement("button");
    allBtn.type = "button";
    allBtn.className = `chip${activeValue === "" ? " active" : ""}`;
    allBtn.textContent = "All";
    allBtn.addEventListener("click", () => onSelect(""));
    container.appendChild(allBtn);

    const list = [...entries];
    if (activeValue && !list.some((e) => e.value === activeValue)) {
      list.unshift({ value: activeValue, count: 0 });
    }

    for (const entry of list) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `chip${activeValue === entry.value ? " active" : ""}`;
      btn.innerHTML = `${escapeHtml(entry.value)} <span class="chip-count">${entry.count}</span>`;
      btn.addEventListener("click", () => {
        onSelect(activeValue === entry.value ? "" : entry.value);
      });
      container.appendChild(btn);
    }
  }

  function renderCategorySelect(categories) {
    const current = state.category;
    const sorted = [...categories].sort((a, b) => a.value.localeCompare(b.value));

    els.categorySelect.innerHTML = '<option value="">All categories</option>';
    let foundCurrent = false;
    for (const entry of sorted) {
      const opt = document.createElement("option");
      opt.value = entry.value;
      opt.textContent = `${entry.value} (${entry.count})`;
      if (entry.value === current) {
        opt.selected = true;
        foundCurrent = true;
      }
      els.categorySelect.appendChild(opt);
    }

    if (current && !foundCurrent) {
      const opt = document.createElement("option");
      opt.value = current;
      opt.textContent = `${current} (0)`;
      opt.selected = true;
      els.categorySelect.appendChild(opt);
    }
  }

  function renderFilters(facets = null) {
    const active = facets || state.activeFacets || state.allFacets;
    state.activeFacets = active;

    updateFavFilterUI();

    renderChips(els.techChips, active.technologies || [], state.technology, (val) => {
      state.technology = val;
      runSearch();
    });

    renderChips(els.typeChips, active.types || [], state.type, (val) => {
      state.type = val;
      runSearch();
    });

    renderCategorySelect(active.categories || []);

    const hasFilters = Boolean(
      state.query || state.technology || state.type || state.category || state.favoritesOnly,
    );
    els.resetFiltersBtn.classList.toggle("hidden", !hasFilters);
    els.clearSearchBtn.classList.toggle("hidden", !state.query);
  }

  function isUnfilteredHomeView() {
    return (
      !state.query.trim() &&
      !state.technology &&
      !state.type &&
      !state.category &&
      !state.favoritesOnly
    );
  }

  function applySearchResults(matched, terms, elapsedLabel, { fuzzy = false, facets = null } = {}) {
    state.filtered = matched;
    state.filteredById = new Map(matched.map((entry) => [entry.item.id, entry]));
    state.lastTerms = terms;
    state.lastFuzzy = fuzzy;

    renderFilters(facets || computeLocalFacets());

    const countText = `${matched.length} ${matched.length === 1 ? "result" : "results"}`;
    els.resultsCount.textContent = fuzzy && matched.length > 0 ? `${countText} (fuzzy)` : countText;
    els.searchSpeed.textContent = elapsedLabel;

    renderResultsList(terms);

    if (matched.length === 0) {
      state.selectedId = null;
      state.activeDetail = null;
      syncUrlState();
      renderEmptyDetail(
        "No matching resources",
        "Try fewer words, check operators (tech:, tag:, -exclude), or clear active filters.",
      );
      return;
    }

    let nextId = null;
    if (state.initialSelectedId && state.catalogById.has(state.initialSelectedId)) {
      nextId = state.initialSelectedId;
      state.initialSelectedId = null;
    } else if (state.selectedId && state.filteredById.has(state.selectedId)) {
      nextId = state.selectedId;
    } else {
      nextId = matched[0].item.id;
    }

    selectResource(nextId, { scrollIntoView: false, trackRecent: false });
  }

  async function runSearch() {
    if (state.searchDebounceTimer) {
      clearTimeout(state.searchDebounceTimer);
      state.searchDebounceTimer = null;
    }

    const trimmedQuery = state.query.trim();

    if (!trimmedQuery) {
      if (state.searchController) {
        state.searchController.abort();
        state.searchController = null;
      }
      state.searchToken += 1;

      const t0 = performance.now();
      let items = [];
      for (const item of state.catalog) {
        if (state.favoritesOnly && !state.favorites.has(item.id)) continue;
        if (state.technology && item.technology !== state.technology) continue;
        if (state.type && item.type !== state.type) continue;
        if (state.category && item.category !== state.category) continue;
        items.push(item);
      }
      items.sort((a, b) => a._name.localeCompare(b._name));

      let matched;
      if (isUnfilteredHomeView()) {
        // Group Favorites and Recent at the top for instant daily access.
        const favEntries = [];
        const recentEntries = [];
        const usedIds = new Set();

        for (const item of items) {
          if (state.favorites.has(item.id)) {
            favEntries.push({ item, score: null, section: "favorites" });
            usedIds.add(item.id);
          }
        }
        for (const id of state.recentItems) {
          if (usedIds.has(id)) continue;
          const found = state.catalogById.get(id);
          if (found) {
            recentEntries.push({ item: found, score: null, section: "recent" });
            usedIds.add(id);
            if (recentEntries.length >= 5) break;
          }
        }
        const restEntries = items
          .filter((item) => !usedIds.has(item.id))
          .map((item) => ({ item, score: null, section: "all" }));

        matched = [...favEntries, ...recentEntries, ...restEntries];
      } else {
        matched = items.map((item) => ({ item, score: null, section: null }));
      }

      const elapsed = `${(performance.now() - t0).toFixed(2)} ms`;
      applySearchResults(matched, [], elapsed, {
        fuzzy: false,
        facets: computeLocalFacets(),
      });
      return;
    }

    if (state.searchController) {
      state.searchController.abort();
    }
    const controller = new AbortController();
    state.searchController = controller;
    const token = ++state.searchToken;

    const params = new URLSearchParams();
    params.set("q", trimmedQuery);
    if (state.technology) params.set("technology", state.technology);
    if (state.type) params.set("type", state.type);
    if (state.category) params.set("category", state.category);

    const t0 = performance.now();
    try {
      const response = await fetch(`/api/search?${params.toString()}`, {
        signal: controller.signal,
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();

      if (token !== state.searchToken) return;

      let items = data.items || [];
      if (state.favoritesOnly) {
        items = items.filter((item) => state.favorites.has(item.id));
      }

      const matched = items.map((item) => ({
        item,
        score: item.score ?? null,
        section: null,
      }));
      const serverMs =
        typeof data.elapsed_ms === "number"
          ? data.elapsed_ms.toFixed(1)
          : (performance.now() - t0).toFixed(1);

      applySearchResults(matched, data.terms || [], `${serverMs} ms`, {
        fuzzy: Boolean(data.fuzzy),
        facets: data.facets || null,
      });
    } catch (err) {
      if (err && err.name === "AbortError") return;
      if (token !== state.searchToken) return;
      els.statusMessage.textContent = `Search error: ${err.message || err}`;
    }
  }

  function scheduleSearch(delayMs = 60) {
    if (state.searchDebounceTimer) {
      clearTimeout(state.searchDebounceTimer);
    }
    if (!state.query.trim()) {
      runSearch();
      return;
    }
    state.searchDebounceTimer = setTimeout(() => {
      state.searchDebounceTimer = null;
      runSearch();
    }, delayMs);
  }

  function renderResultsList(terms) {
    const fragment = document.createDocumentFragment();

    if (state.filtered.length === 0) {
      const li = document.createElement("li");
      li.className = "empty-state";
      li.innerHTML =
        '<p class="empty-title">No results</p><p class="empty-sub">Adjust your query or filters.</p>';
      fragment.appendChild(li);
      els.resultsList.innerHTML = "";
      els.resultsList.appendChild(fragment);
      return;
    }

    const sectionLabels = {
      favorites: "★ Favorites",
      recent: "Recently viewed",
      all: "All resources",
    };
    const hasGroupedSections = state.filtered.some(
      (entry) => entry.section === "favorites" || entry.section === "recent",
    );
    let currentSection = null;

    for (const { item, score, section } of state.filtered) {
      if (hasGroupedSections && section && section !== currentSection) {
        currentSection = section;
        const header = document.createElement("li");
        header.className = "results-section-header";
        header.setAttribute("role", "presentation");
        header.textContent = sectionLabels[section] || section;
        fragment.appendChild(header);
      }

      const li = document.createElement("li");
      li.className = `result-item${item.id === state.selectedId ? " selected" : ""}`;
      li.dataset.id = item.id;
      li.setAttribute("role", "option");
      li.setAttribute("aria-selected", item.id === state.selectedId ? "true" : "false");

      const isFav = state.favorites.has(item.id);
      const favDotHtml = isFav ? '<span class="card-fav-dot" title="Saved favorite">&#9733;</span>' : "";
      const titleHtml = highlightMatches(item.name, terms);
      const scoreHtml = score !== null ? `<span class="result-score">${score}</span>` : "";

      const snippetHtml = item.match_snippet
        ? `<div class="result-snippet">${item.match_line ? `<span class="snippet-line">L${escapeHtml(item.match_line)}</span>` : ""}<code>${highlightMatches(item.match_snippet, terms)}</code></div>`
        : "";

      // Show description only when there isn't already a code snippet preview (keeps cards scannable).
      const descHtml =
        !snippetHtml && item.description
          ? `<p class="result-desc">${highlightMatches(item.description, terms)}</p>`
          : "";

      // Hide redundant badges when the exact filter is already active.
      const badges = [];
      if (!state.technology) {
        badges.push(`<span class="badge badge-tech">${escapeHtml(item.technology)}</span>`);
      }
      if (!state.type) {
        badges.push(
          `<span class="badge badge-type-${escapeHtml(item.type)}">${escapeHtml(item.type)}</span>`,
        );
      }
      if (!state.category) {
        badges.push(`<span class="badge">${escapeHtml(item.category)}</span>`);
      }

      const matchedIn = item.matched_in || [];
      if (matchedIn.includes("code")) {
        badges.push('<span class="badge badge-code-hit">code</span>');
      }
      if (item.fuzzy) {
        badges.push('<span class="badge badge-fuzzy">fuzzy</span>');
      }

      const matchingTags = terms.length
        ? (item.tags || []).filter((tag) =>
            terms.some((term) => tag.toLowerCase().includes(term)),
          )
        : [];
      for (const tag of matchingTags.slice(0, 2)) {
        badges.push(`<span class="badge">#${highlightMatches(tag, terms)}</span>`);
      }

      const copyActionLabel = item.type === "reference" ? "URL" : "Copy";

      li.innerHTML = `
        <div class="result-title-row">
          <div class="result-title-left">
            ${favDotHtml}
            <span class="result-title">${titleHtml}</span>
          </div>
          <div class="result-title-right">
            ${scoreHtml}
            <button type="button" class="card-copy-btn" title="Copy ${copyActionLabel.toLowerCase()} instantly">
              <span class="copy-label">${copyActionLabel}</span>
            </button>
          </div>
        </div>
        ${badges.length ? `<div class="result-meta">${badges.join("")}</div>` : ""}
        ${snippetHtml}
        ${descHtml}
      `;

      const cardCopyBtn = li.querySelector(".card-copy-btn");
      if (cardCopyBtn) {
        cardCopyBtn.addEventListener("click", (event) => {
          event.stopPropagation();
          quickCopyResource(item.id, cardCopyBtn);
        });
      }

      li.addEventListener("click", () => {
        if (state.query.trim()) recordRecentSearch(state.query);
        selectResource(item.id, { scrollIntoView: false, trackRecent: true });
      });

      fragment.appendChild(li);
    }

    els.resultsList.innerHTML = "";
    els.resultsList.appendChild(fragment);
  }

  function updateSelectedListItem(resourceId, scrollIntoView) {
    const prev = els.resultsList.querySelector(".result-item.selected");
    if (prev) {
      prev.classList.remove("selected");
      prev.setAttribute("aria-selected", "false");
    }

    const next = els.resultsList.querySelector(
      `.result-item[data-id="${CSS.escape(resourceId)}"]`,
    );
    if (next) {
      next.classList.add("selected");
      next.setAttribute("aria-selected", "true");
      if (scrollIntoView) {
        next.scrollIntoView({ block: "nearest" });
      }
    }
  }

  async function selectResource(
    resourceId,
    { scrollIntoView = true, trackRecent = true } = {},
  ) {
    state.selectedId = resourceId;
    updateSelectedListItem(resourceId, scrollIntoView);
    syncUrlState();
    if (trackRecent) recordRecentItem(resourceId);

    const cached = state.detailCache.get(resourceId);
    if (cached) {
      state.activeDetail = cached;
      state.viewMode = defaultViewMode(cached);
      renderDetail(cached);
      return;
    }

    const token = ++state.fetchToken;
    try {
      const detail = await fetchResourceDetail(resourceId);
      if (token !== state.fetchToken || state.selectedId !== resourceId) return;
      state.activeDetail = detail;
      state.viewMode = defaultViewMode(detail);
      renderDetail(detail);
    } catch (err) {
      if (token !== state.fetchToken) return;
      renderEmptyDetail("Failed to load resource", String(err.message || err));
    }
  }

  function defaultViewMode(detail) {
    if (detail.markdown_html) return "markdown";
    if (detail.code) return "code";
    return "raw";
  }

  function isSafeHttpUrl(url) {
    if (!url) return false;
    try {
      const parsed = new URL(url);
      return parsed.protocol === "http:" || parsed.protocol === "https:";
    } catch {
      return false;
    }
  }

  function renderEmptyDetail(title, subtitle) {
    els.detailPane.innerHTML = `
      <div class="empty-state">
        <p class="empty-title">${escapeHtml(title)}</p>
        <p class="empty-sub">${escapeHtml(subtitle)}</p>
      </div>
    `;
  }

  function highlightMatchedCodeLine(resourceId) {
    if (state.viewMode !== "code") return;
    const hitEntry = state.filteredById.get(resourceId);
    const matchLine = hitEntry?.item?.match_line;
    if (!matchLine || matchLine < 1) return;

    const lines = els.detailPane.querySelectorAll(".code-body .code-line");
    const targetLine = lines[matchLine - 1];
    if (!targetLine) return;

    targetLine.classList.add("match-highlight");
    requestAnimationFrame(() => {
      targetLine.scrollIntoView({ block: "center", behavior: "smooth" });
    });
  }

  function renderRelatedSection(related) {
    if (!related || !related.length) return "";
    const cards = related
      .map(
        (rel) => `
        <button type="button" class="related-card" data-related-id="${escapeHtml(rel.id)}">
          <span class="related-card-title">${escapeHtml(rel.name)}</span>
          <span class="related-card-meta">
            <span class="badge badge-type-${escapeHtml(rel.type)}">${escapeHtml(rel.type)}</span>
            <span class="badge badge-tech">${escapeHtml(rel.technology)}</span>
            <span class="badge">${escapeHtml(rel.category)}</span>
          </span>
        </button>
      `,
      )
      .join("");

    return `
      <section class="related-section" aria-label="Related resources">
        <h2 class="related-heading">Related resources</h2>
        <div class="related-grid">${cards}</div>
      </section>
    `;
  }

  function renderDetail(detail) {
    const isFav = state.favorites.has(detail.id);
    const tagsHtml = (detail.tags || [])
      .map(
        (tag) =>
          `<button type="button" class="tag-btn" data-tag="${escapeHtml(tag)}">#${escapeHtml(tag)}</button>`,
      )
      .join("");

    const statusClass =
      detail.status === "tested"
        ? "badge-status-tested"
        : detail.status === "deprecated"
          ? "badge-status-deprecated"
          : "";

    const headerCopyLabel = detail.type === "reference" ? "Copy URL" : "Copy code";
    const copyIconSvg = `
      <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
        <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
      </svg>
    `;

    let bodyHtml = "";

    if (detail.type === "reference" && detail.url) {
      const safeUrl = isSafeHttpUrl(detail.url) ? detail.url : null;
      const urlDisplay = safeUrl
        ? `<a class="reference-url" href="${escapeHtml(safeUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(detail.url)}</a>`
        : `<span class="reference-url">${escapeHtml(detail.url)}</span>`;
      const openBtn = safeUrl
        ? `<a class="btn-primary" href="${escapeHtml(safeUrl)}" target="_blank" rel="noopener noreferrer">Open Reference &nearr;</a>`
        : "";

      bodyHtml = `
        <div class="reference-card">
          <div class="reference-label">External Reference URL</div>
          ${urlDisplay}
          <div class="reference-actions">
            ${openBtn}
            <button type="button" id="primary-copy-btn" class="btn-copy">
              ${copyIconSvg}
              <span class="copy-label">Copy URL</span>
            </button>
          </div>
        </div>
      `;
    } else if (detail.markdown_html) {
      const isMd = state.viewMode === "markdown";
      bodyHtml = `
        <div class="code-card">
          <div class="code-toolbar">
            <div class="code-toolbar-left">
              <span class="lang-badge">markdown</span>
              ${detail.file_path ? `<span class="file-path">${escapeHtml(detail.file_path)}</span>` : ""}
              <span class="line-count">${detail.line_count} lines</span>
            </div>
            <div class="code-toolbar-right">
              <div class="segmented" role="group" aria-label="View mode">
                <button type="button" data-mode="markdown" class="${isMd ? "active" : ""}">Rendered</button>
                <button type="button" data-mode="raw" class="${!isMd ? "active" : ""}">Raw</button>
              </div>
              <button type="button" id="primary-copy-btn" class="btn-copy">
                ${copyIconSvg}
                <span class="copy-label">Copy</span>
              </button>
            </div>
          </div>
          ${
            isMd
              ? `<div class="markdown-body">${detail.markdown_html}</div>`
              : `<div class="code-body">${detail.raw_html}</div>`
          }
        </div>
      `;
    } else if (detail.raw_content != null) {
      const showingCode = state.viewMode === "code" && Boolean(detail.code);
      const renderedHtml = showingCode ? detail.code_html : detail.raw_html;
      const rawLineCount = detail.raw_content
        ? detail.raw_content.replace(/\r?\n$/, "").split(/\r?\n/).length
        : 0;
      const shownLines = showingCode ? detail.line_count : rawLineCount;

      const toggleHtml = detail.has_stripped_header
        ? `
          <div class="segmented" role="group" aria-label="Code view mode">
            <button type="button" data-mode="code" class="${showingCode ? "active" : ""}" ${!detail.code ? "disabled" : ""}>Code only</button>
            <button type="button" data-mode="raw" class="${!showingCode ? "active" : ""}">Full file</button>
          </div>
        `
        : "";

      const emptyBodyBanner =
        !detail.code && detail.has_stripped_header
          ? '<div class="empty-notice" style="margin-bottom: 10px;">This snippet currently only contains its metadata header (no code body yet). Showing full file below.</div>'
          : "";

      bodyHtml = `
        ${emptyBodyBanner}
        <div class="code-card">
          <div class="code-toolbar">
            <div class="code-toolbar-left">
              <span class="lang-badge">${escapeHtml(detail.language || "text")}</span>
              ${detail.file_path ? `<span class="file-path">${escapeHtml(detail.file_path)}</span>` : ""}
              <span class="line-count">${shownLines} ${shownLines === 1 ? "line" : "lines"}</span>
            </div>
            <div class="code-toolbar-right">
              ${toggleHtml}
              <button type="button" id="primary-copy-btn" class="btn-copy">
                ${copyIconSvg}
                <span class="copy-label">${showingCode ? "Copy code" : "Copy file"}</span>
              </button>
            </div>
          </div>
          <div class="code-body">${renderedHtml}</div>
        </div>
      `;
    } else {
      bodyHtml = '<div class="empty-notice">No content file associated with this resource.</div>';
    }

    const relatedHtml = renderRelatedSection(detail.related);

    els.detailPane.innerHTML = `
      <header class="detail-header">
        <div class="detail-top-row">
          <h1 class="detail-title">${escapeHtml(detail.name)}</h1>
          <div class="detail-quick-actions">
            <button type="button" id="detail-fav-btn" class="btn-fav${isFav ? " active" : ""}" title="Toggle favorite (f)" aria-pressed="${isFav ? "true" : "false"}">
              <span aria-hidden="true">${isFav ? "&#9733;" : "&#9734;"}</span>
            </button>
            <button type="button" id="header-copy-btn" class="btn-primary" title="Copy immediately (Enter or c)">
              ${copyIconSvg}
              <span class="copy-label">${headerCopyLabel}</span>
            </button>
          </div>
        </div>
        <div class="detail-meta-row">
          <div class="detail-badges">
            <span class="badge badge-tech">${escapeHtml(detail.technology)}</span>
            <span class="badge badge-type-${escapeHtml(detail.type)}">${escapeHtml(detail.type)}</span>
            <span class="badge">${escapeHtml(detail.category)}</span>
            <span class="badge ${statusClass}">${escapeHtml(detail.status)}</span>
          </div>
          ${tagsHtml ? `<div class="detail-tags">${tagsHtml}</div>` : ""}
        </div>
        ${detail.description ? `<p class="detail-description">${escapeHtml(detail.description)}</p>` : ""}
      </header>
      ${bodyHtml}
      ${relatedHtml}
    `;

    // Wire favorite toggle
    const favBtn = document.getElementById("detail-fav-btn");
    if (favBtn) {
      favBtn.addEventListener("click", () => toggleFavorite(detail.id));
    }

    // Wire header + toolbar copy buttons
    const wireCopy = (btn) => {
      if (!btn) return;
      btn.addEventListener("click", async () => {
        const payload = getActiveCopyPayload(detail);
        if (!payload) return;
        const ok = await copyTextToClipboard(payload.text);
        if (ok) {
          flashCopyButton(btn, "Copied!");
          showToast(payload.label);
          recordRecentItem(detail.id);
        } else {
          showToast("Could not access clipboard");
        }
      });
    };
    wireCopy(document.getElementById("header-copy-btn"));
    wireCopy(document.getElementById("primary-copy-btn"));

    // Wire tag click -> search by tag operator
    els.detailPane.querySelectorAll(".tag-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tag = (btn.dataset.tag || "").trim();
        state.query = tag ? (/\s/.test(tag) ? `tag:"${tag}"` : `tag:${tag}`) : "";
        els.searchInput.value = state.query;
        runSearch();
        els.searchInput.focus();
      });
    });

    // Wire view mode toggles
    els.detailPane.querySelectorAll(".segmented button[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (btn.disabled) return;
        state.viewMode = btn.dataset.mode;
        renderDetail(detail);
      });
    });

    // Wire per-block copy buttons inside rendered Markdown cheatsheets
    els.detailPane.querySelectorAll(".md-copy-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const codeText = btn.dataset.copyText || "";
        const ok = await copyTextToClipboard(codeText);
        if (ok) {
          flashCopyButton(btn, "Copied!");
          showToast("Code block copied to clipboard");
        } else {
          showToast("Could not access clipboard");
        }
      });
    });

    // Wire related resource cards
    els.detailPane.querySelectorAll(".related-card").forEach((btn) => {
      btn.addEventListener("click", () => {
        const relatedId = btn.dataset.relatedId;
        if (relatedId) {
          selectResource(relatedId, { scrollIntoView: true, trackRecent: true });
          els.detailPane.scrollTop = 0;
        }
      });
    });

    highlightMatchedCodeLine(detail.id);
  }

  function moveSelection(delta) {
    if (!state.filtered.length) return;
    const currentIndex = state.filtered.findIndex((entry) => entry.item.id === state.selectedId);
    let nextIndex = currentIndex + delta;
    if (currentIndex === -1) {
      nextIndex = delta > 0 ? 0 : state.filtered.length - 1;
    } else {
      nextIndex = Math.max(0, Math.min(state.filtered.length - 1, nextIndex));
    }
    const nextItem = state.filtered[nextIndex]?.item;
    if (nextItem && nextItem.id !== state.selectedId) {
      selectResource(nextItem.id, { scrollIntoView: true, trackRecent: false });
    }
  }

  // Resizable split sidebar
  function initSidebarResizer() {
    const saved = Number(loadStorageJson(STORAGE_KEYS.sidebarWidth, 350));
    if (saved >= 240 && saved <= 560) {
      els.workspace.style.setProperty("--sidebar-width", `${saved}px`);
    }

    let dragging = false;

    const setWidth = (px) => {
      const clamped = Math.max(240, Math.min(560, Math.round(px)));
      els.workspace.style.setProperty("--sidebar-width", `${clamped}px`);
      saveStorageJson(STORAGE_KEYS.sidebarWidth, clamped);
    };

    els.splitResizer.addEventListener("mousedown", (event) => {
      event.preventDefault();
      dragging = true;
      els.workspace.classList.add("resizing");
    });

    document.addEventListener("mousemove", (event) => {
      if (!dragging) return;
      setWidth(event.clientX);
    });

    document.addEventListener("mouseup", () => {
      if (!dragging) return;
      dragging = false;
      els.workspace.classList.remove("resizing");
    });

    els.splitResizer.addEventListener("keydown", (event) => {
      const current = parseInt(
        getComputedStyle(els.workspace).getPropertyValue("--sidebar-width") || "350",
        10,
      );
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        setWidth(current - 20);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        setWidth(current + 20);
      }
    });
  }

  async function loadCatalog(endpoint = "/api/resources", method = "GET") {
    els.statusMessage.textContent = "Loading index...";
    const t0 = performance.now();
    try {
      const response = await fetch(endpoint, { method });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();

      state.catalog = prepareCatalog(data.items || []);
      state.allFacets = data.facets || state.allFacets;
      state.activeFacets = state.allFacets;
      state.detailCache.clear();

      const ms = (performance.now() - t0).toFixed(1);
      els.statsPill.textContent = `${data.total} resources`;
      els.statusMessage.textContent = `Indexed ${data.total} resources in ${ms} ms`;

      renderFilters(state.allFacets);
      runSearch();
    } catch (err) {
      els.statsPill.textContent = "Offline";
      els.statusMessage.textContent = `Error: ${err.message}`;
      renderEmptyDetail("Could not load knowledge base", String(err.message || err));
    }
  }

  // Event listeners
  els.searchInput.addEventListener("input", (event) => {
    state.query = event.target.value;
    scheduleSearch();
  });

  els.searchInput.addEventListener("keydown", async (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      setPopoverOpen(false);
      if (state.selectedId) {
        await quickCopyResource(state.selectedId);
      }
    }
  });

  els.clearSearchBtn.addEventListener("click", () => {
    state.query = "";
    els.searchInput.value = "";
    runSearch();
    els.searchInput.focus();
  });

  els.helpBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    setPopoverOpen(!state.popoverOpen);
  });

  els.searchPopover.querySelectorAll(".op-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const snippet = btn.dataset.insert || "";
      const existing = els.searchInput.value;
      const prefix = existing && !existing.endsWith(" ") ? `${existing} ` : existing;
      state.query = `${prefix}${snippet}`;
      els.searchInput.value = state.query;
      setPopoverOpen(false);
      runSearch();
      els.searchInput.focus();
    });
  });

  els.clearRecentSearchesBtn.addEventListener("click", () => {
    state.recentSearches = [];
    saveStorageJson(STORAGE_KEYS.recentSearches, []);
    renderRecentSearches();
  });

  document.addEventListener("click", (event) => {
    if (
      state.popoverOpen &&
      !els.searchPopover.contains(event.target) &&
      event.target !== els.helpBtn
    ) {
      setPopoverOpen(false);
    }
  });

  els.favFilterBtn.addEventListener("click", () => {
    state.favoritesOnly = !state.favoritesOnly;
    runSearch();
  });

  els.categorySelect.addEventListener("change", (event) => {
    state.category = event.target.value;
    runSearch();
  });

  els.resetFiltersBtn.addEventListener("click", () => {
    state.query = "";
    state.technology = "";
    state.type = "";
    state.category = "";
    state.favoritesOnly = false;
    els.searchInput.value = "";
    runSearch();
    els.searchInput.focus();
  });

  els.reloadBtn.addEventListener("click", async () => {
    await loadCatalog("/api/reload", "POST");
    showToast(`Reloaded ${state.catalog.length} resources`);
  });

  document.addEventListener("keydown", async (event) => {
    const activeTag = document.activeElement?.tagName;
    const isTyping = activeTag === "INPUT" || activeTag === "TEXTAREA" || activeTag === "SELECT";

    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      els.searchInput.focus();
      els.searchInput.select();
      return;
    }

    if ((event.metaKey || event.ctrlKey) && event.shiftKey && event.key.toLowerCase() === "c") {
      if (state.selectedId) {
        event.preventDefault();
        await quickCopyResource(state.selectedId);
      }
      return;
    }

    if (event.key === "/" && !isTyping) {
      event.preventDefault();
      els.searchInput.focus();
      els.searchInput.select();
      return;
    }

    if (event.key === "?" && !isTyping) {
      event.preventDefault();
      setPopoverOpen(!state.popoverOpen);
      return;
    }

    if (event.key === "ArrowDown") {
      event.preventDefault();
      moveSelection(1);
      return;
    }

    if (event.key === "ArrowUp") {
      event.preventDefault();
      moveSelection(-1);
      return;
    }

    if (event.key === "Escape") {
      if (state.popoverOpen) {
        setPopoverOpen(false);
        return;
      }
      if (document.activeElement === els.searchInput) {
        els.searchInput.blur();
        return;
      }
      if (state.query) {
        state.query = "";
        els.searchInput.value = "";
        runSearch();
      }
      return;
    }

    if (!isTyping && !event.metaKey && !event.ctrlKey && !event.altKey) {
      if (event.key === "j") {
        event.preventDefault();
        moveSelection(1);
      } else if (event.key === "k") {
        event.preventDefault();
        moveSelection(-1);
      } else if (event.key === "c") {
        if (state.selectedId) {
          event.preventDefault();
          await quickCopyResource(state.selectedId);
        }
      } else if (event.key === "f") {
        if (state.selectedId) {
          event.preventDefault();
          toggleFavorite(state.selectedId);
        }
      }
    }
  });

  // Boot
  readUrlState();
  initSidebarResizer();
  els.searchInput.focus();
  loadCatalog();
})();
