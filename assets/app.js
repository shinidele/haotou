/* 好投 HAOTOU — 300 家国家级名单公司导航 */
(function () {
  "use strict";

  const DATA = window.HAOTOU_DATA;
  if (!DATA || !Array.isArray(DATA.companies)) {
    document.body.innerHTML = '<p style="padding:40px;font-family:sans-serif">数据加载失败，请刷新页面。</p>';
    return;
  }

  const COMPANIES = DATA.companies;
  const INDUSTRIES = DATA.industries;
  const COMPANY_MAP = new Map(COMPANIES.map((company) => [company.id, company]));
  const INDUSTRY_MAP = new Map(INDUSTRIES.map((industry) => [industry.id, industry]));
  const OWNERSHIPS = [
    { id: "state", name: "央国企", color: "#B42318", desc: "国务院国资委央企名录，及国有资本控股企业。" },
    { id: "private", name: "私企", color: "#1D4ED8", desc: "全国工商联 2025 中国民营企业 500 强。" },
    { id: "foreign", name: "外企", color: "#0F766E", desc: "重点外商投资企业补充名单。" }
  ];
  const OWNERSHIP_MAP = new Map(OWNERSHIPS.map((item) => [item.id, item]));
  const STORAGE_KEY = "haotou.applications.v1";
  const PAGE_SIZE = 12;
  const STATUS = {
    wish: { label: "想投" },
    applied: { label: "已投递" },
    written: { label: "笔试" },
    interview: { label: "面试中" },
    offer: { label: "Offer" },
    closed: { label: "已结束" }
  };
  const STATUS_ORDER = ["wish", "applied", "written", "interview", "offer", "closed"];

  const state = {
    query: "",
    industry: "all",
    ownership: "all",
    internOnly: false,
    autumnOnly: false,
    savedOnly: false,
    groupBy: "industry",
    sort: "default",
    trackerFilter: "all",
    expanded: new Set(),
    tracker: loadTracker()
  };

  const els = {
    searchForm: document.getElementById("search-form"),
    searchInput: document.getElementById("search-input"),
    searchClear: document.getElementById("search-clear"),
    industryFilter: document.getElementById("industry-filter"),
    ownershipFilter: document.getElementById("ownership-filter"),
    filterIntern: document.getElementById("filter-intern"),
    filterAutumn: document.getElementById("filter-autumn"),
    filterSaved: document.getElementById("filter-saved"),
    resetFilters: document.getElementById("reset-filters"),
    sortSelect: document.getElementById("sort-select"),
    groups: document.getElementById("company-groups"),
    emptyState: document.getElementById("empty-state"),
    emptyReset: document.getElementById("empty-reset"),
    resultCount: document.querySelector("[data-result-count]"),
    resultLabel: document.querySelector("[data-result-label]"),
    activeFilters: document.getElementById("active-filters"),
    filterCount: document.querySelector("[data-filter-count]"),
    filterPanel: document.getElementById("filter-panel"),
    filterBackdrop: document.getElementById("filter-backdrop"),
    groupSwitch: document.querySelector(".group-switch"),
    trackerDrawer: document.getElementById("tracker-drawer"),
    drawerBackdrop: document.getElementById("drawer-backdrop"),
    trackerList: document.getElementById("tracker-list"),
    trackerTabs: document.getElementById("tracker-tabs"),
    exportTracker: document.getElementById("export-tracker"),
    clearTracker: document.getElementById("clear-tracker"),
    toast: document.getElementById("toast"),
    toastMessage: document.getElementById("toast-message"),
    toastAction: document.getElementById("toast-action"),
    backToTop: document.getElementById("back-to-top"),
    randomCompany: document.getElementById("random-company")
  };

  let searchTimer = null;
  let toastTimer = null;
  let drawerCloseTimer = null;
  let filterCloseTimer = null;
  let clearTimer = null;
  let clearArmed = false;
  let lastFocused = null;
  let filterLastFocused = null;
  let noteTimer = null;

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function normalize(value) {
    return String(value || "").toLowerCase().replace(/\s+/g, " ").trim();
  }

  function track(eventName, props) {
    if (typeof window.haotouTrack === "function") {
      window.haotouTrack(eventName, props || {});
    }
  }

  function industryOf(company) {
    return INDUSTRY_MAP.get(company.industry) || { name: "其他", color: "#94A3B8" };
  }

  function ownershipOf(company) {
    return OWNERSHIP_MAP.get(company.ownership) || { name: company.ownershipDetail || "其他", color: "#64748B" };
  }

  function linkLabel(company) {
    if (company.linkType === "careers") return "直达招聘页";
    if (company.linkType === "official_home") return "官网入口";
    return "官方入口";
  }

  function companySearchText(company) {
    const industry = industryOf(company);
    const ownership = ownershipOf(company);
    return normalize([
      company.name,
      company.shortName,
      industry.name,
      ownership.name,
      company.ownershipDetail,
      company.sourceLabel,
      company.linkType
    ].join(" "));
  }

  function matchesQuery(company) {
    const tokens = normalize(state.query).split(" ").filter(Boolean);
    if (!tokens.length) return true;
    const haystack = companySearchText(company);
    return tokens.every((token) => haystack.includes(token));
  }

  function getFiltered() {
    return COMPANIES.filter((company) => {
      if (state.industry !== "all" && company.industry !== state.industry) return false;
      if (state.ownership !== "all" && company.ownership !== state.ownership) return false;
      if (state.internOnly && !company.intern) return false;
      if (state.autumnOnly && !company.autumn) return false;
      if (state.savedOnly && !state.tracker[company.id]) return false;
      return matchesQuery(company);
    });
  }

  function sortCompanies(list) {
    return list.slice().sort((a, b) => {
      if (state.sort === "name") return a.name.localeCompare(b.name, "zh-Hans-CN");
      return a.order - b.order;
    });
  }

  function loadTracker() {
    try {
      const parsed = JSON.parse(window.localStorage.getItem(STORAGE_KEY) || "{}");
      const clean = {};
      Object.keys(parsed).forEach((id) => {
        if (!COMPANY_MAP.has(id) || !parsed[id] || !STATUS[parsed[id].status]) return;
        clean[id] = {
          status: parsed[id].status,
          updatedAt: parsed[id].updatedAt || new Date().toISOString(),
          note: typeof parsed[id].note === "string" ? parsed[id].note.slice(0, 240) : ""
        };
      });
      return clean;
    } catch (error) {
      return {};
    }
  }

  function saveTracker() {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state.tracker));
    } catch (error) {
      showToast("浏览器没有开放本地存储，进度可能无法保留");
    }
  }

  function trackerEntries() {
    return Object.keys(state.tracker)
      .map((id) => ({ company: COMPANY_MAP.get(id), entry: state.tracker[id] }))
      .filter((item) => item.company && item.entry);
  }

  function updateChrome() {
    const entries = Object.values(state.tracker);
    const total = entries.length;
    const active = entries.filter((entry) => ["applied", "written", "interview"].includes(entry.status)).length;
    const offers = entries.filter((entry) => entry.status === "offer").length;
    document.querySelectorAll("[data-tracker-count]").forEach((el) => { el.textContent = String(total); });
    document.querySelectorAll("[data-tracker-total]").forEach((el) => { el.textContent = String(total); });
    document.querySelectorAll("[data-tracker-active]").forEach((el) => { el.textContent = String(active); });
    document.querySelectorAll("[data-tracker-offer]").forEach((el) => { el.textContent = String(offers); });
    document.querySelectorAll("[data-saved-count]").forEach((el) => { el.textContent = String(total); });

    const count = state.industry !== "all" ? 1 : 0;
    const ownershipCount = state.ownership !== "all" ? 1 : 0;
    const quickCount = (state.internOnly ? 1 : 0) + (state.autumnOnly ? 1 : 0) + (state.savedOnly ? 1 : 0);
    const queryCount = state.query.trim() ? 1 : 0;
    const totalFilters = count + ownershipCount + quickCount + queryCount;
    if (els.filterCount) {
      els.filterCount.textContent = String(totalFilters);
      els.filterCount.hidden = totalFilters === 0;
    }
  }

  function updateInputs() {
    els.searchInput.value = state.query;
    els.searchClear.hidden = !state.query;
    els.filterIntern.checked = state.internOnly;
    els.filterAutumn.checked = state.autumnOnly;
    els.filterSaved.checked = state.savedOnly;
    els.sortSelect.value = state.sort;
    els.groupSwitch.querySelectorAll("[data-group-by]").forEach((button) => {
      const active = button.dataset.groupBy === state.groupBy;
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", String(active));
    });
  }

  function renderIndustryFilter() {
    const counts = new Map();
    COMPANIES.forEach((company) => counts.set(company.industry, (counts.get(company.industry) || 0) + 1));
    const items = [`<button type="button" class="industry-item${state.industry === "all" ? " is-active" : ""}" data-industry="all" aria-pressed="${state.industry === "all"}">
      <span class="industry-dot" style="--dot:#173F32"></span><span>全部行业</span><em>${COMPANIES.length}</em>
    </button>`];
    INDUSTRIES.forEach((industry) => {
      const active = state.industry === industry.id;
      const count = counts.get(industry.id) || 0;
      if (!count) return;
      items.push(`<button type="button" class="industry-item${active ? " is-active" : ""}" data-industry="${industry.id}" aria-pressed="${active}">
        <span class="industry-dot" style="--dot:${industry.color}"></span><span>${escapeHtml(industry.name)}</span><em>${count}</em>
      </button>`);
    });
    els.industryFilter.innerHTML = items.join("");
  }

  function renderOwnershipFilter() {
    els.ownershipFilter.querySelectorAll("[data-ownership]").forEach((button) => {
      const id = button.dataset.ownership;
      const active = state.ownership === id;
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", String(active));
      const count = button.querySelector("[data-ownership-count]");
      if (count) {
        count.textContent = id === "all"
          ? String(COMPANIES.length)
          : String(COMPANIES.filter((company) => company.ownership === id).length);
      }
    });
  }

  function resultLabel() {
    const parts = [];
    if (state.industry !== "all") parts.push(industryOf({ industry: state.industry }).name);
    if (state.ownership !== "all") parts.push(ownershipOf({ ownership: state.ownership }).name);
    if (!parts.length) parts.push("全部公司");
    if (state.query.trim()) {
      const query = state.query.trim();
      parts.push(`搜索「${query.length > 12 ? query.slice(0, 12) + "…" : query}」`);
    }
    return parts.join(" · ");
  }

  function activeChips() {
    const chips = [];
    if (state.query.trim()) chips.push({ clear: "query", label: `搜索：${state.query.trim()}` });
    if (state.industry !== "all") chips.push({ clear: "industry", label: industryOf({ industry: state.industry }).name });
    if (state.ownership !== "all") chips.push({ clear: "ownership", label: ownershipOf({ ownership: state.ownership }).name });
    if (state.internOnly) chips.push({ clear: "intern", label: "有实习入口" });
    if (state.autumnOnly) chips.push({ clear: "autumn", label: "有秋招入口" });
    if (state.savedOnly) chips.push({ clear: "saved", label: "只看已收藏" });
    if (!chips.length) {
      els.activeFilters.hidden = true;
      els.activeFilters.innerHTML = "";
      return;
    }
    els.activeFilters.hidden = false;
    els.activeFilters.innerHTML = chips.map((chip) => `<span class="filter-chip">${escapeHtml(chip.label)}
      <button type="button" data-clear-filter="${chip.clear}" aria-label="移除筛选：${escapeHtml(chip.label)}">
        <svg class="icon" aria-hidden="true"><use href="#i-x"></use></svg>
      </button></span>`).join("");
  }

  function statusChip(company) {
    const entry = state.tracker[company.id];
    if (!entry || entry.status === "wish") return "";
    return `<span class="status-chip" data-status="${entry.status}">${STATUS[entry.status].label}</span>`;
  }

  function cardTemplate(company) {
    const industry = industryOf(company);
    const ownership = ownershipOf(company);
    const saved = Boolean(state.tracker[company.id]);
    const tracked = saved;
    const badges = [];
    if (company.intern) badges.push('<span class="recruit-badge is-intern">实习入口</span>');
    if (company.autumn) badges.push('<span class="recruit-badge is-autumn">秋招入口</span>');
    return `<article class="company-card" id="company-${company.id}" data-company-id="${company.id}" style="--brand:${ownership.color}">
      <div class="company-head">
        <span class="company-logo" aria-hidden="true">${escapeHtml(company.mark)}</span>
        <div class="company-identity">
          <h3>${escapeHtml(company.shortName)}</h3>
          <p>${escapeHtml(company.name)}</p>
        </div>
        <div class="company-badges">
          <span class="ownership-badge" data-ownership="${company.ownership}">${escapeHtml(company.ownershipDetail)}</span>
          <button type="button" class="save-button${saved ? " is-saved" : ""}" data-save="${company.id}" aria-pressed="${saved}" aria-label="${saved ? "取消收藏" : "收藏"}${escapeHtml(company.name)}">
            <svg class="icon" aria-hidden="true"><use href="#i-bookmark"></use></svg>
          </button>
        </div>
      </div>
      <p class="company-source"><span class="source-dot"></span>${escapeHtml(industry.name)} · ${escapeHtml(company.sourceLabel)}${company.status === "review" ? '<span class="review-flag">入口待复核</span>' : ""}</p>
      <div class="company-tags">${badges.join("")}</div>
      <div class="company-foot">
        ${company.url ? `<a class="apply-link" href="${escapeHtml(company.url)}" target="_blank" rel="noopener noreferrer">${linkLabel(company)}<svg class="icon" aria-hidden="true"><use href="#i-arrow-up-right"></use></svg></a>` : '<span class="apply-link is-disabled">入口待补</span>'}
        <div class="company-foot-right">
          ${statusChip(company)}
          <button type="button" class="track-button${tracked ? " is-tracked" : ""}" data-track="${company.id}" aria-label="${tracked ? "查看" : "加入"}${escapeHtml(company.name)}的投递进度">
            ${tracked ? '<svg class="icon" aria-hidden="true"><use href="#i-check"></use></svg>已在看板' : '<svg class="icon" aria-hidden="true"><use href="#i-bookmark"></use></svg>加入看板'}
          </button>
        </div>
      </div>
    </article>`;
  }

  function groupDefinitions() {
    if (state.groupBy === "ownership") {
      return OWNERSHIPS.map((item) => ({
        key: `ownership:${item.id}`,
        id: item.id,
        name: item.name,
        desc: item.desc,
        color: item.color,
        index: OWNERSHIPS.indexOf(item) + 1
      }));
    }
    return INDUSTRIES.map((industry, index) => ({
      key: `industry:${industry.id}`,
      id: industry.id,
      name: industry.name,
      desc: industry.desc || "按行业查看公司。",
      color: industry.color,
      index: index + 1
    }));
  }

  function groupTemplate(group, companies) {
    const expanded = state.expanded.has(group.key);
    const visible = expanded ? companies : companies.slice(0, PAGE_SIZE);
    const hasMore = companies.length > visible.length;
    return `<section class="industry-group" id="group-${group.key.replace(":", "-")}" data-group="${group.key}">
      <div class="group-head">
        <div class="group-title">
          <span class="group-index">${String(group.index).padStart(2, "0")}</span>
          <span class="industry-dot" style="--dot:${group.color}"></span>
          <h2>${escapeHtml(group.name)}</h2>
          <span class="group-count">${companies.length}</span>
        </div>
        <p class="group-desc">${escapeHtml(group.desc)}</p>
      </div>
      <div class="company-grid">${visible.map(cardTemplate).join("")}</div>
      ${hasMore ? `<button class="group-expand" type="button" data-expand="${group.key}">展开本组全部 ${companies.length} 家 <svg class="icon" aria-hidden="true"><use href="#i-chevron-down"></use></svg></button>` : ""}
    </section>`;
  }

  function render() {
    const filtered = getFiltered();
    const groups = groupDefinitions();
    const buckets = new Map();
    filtered.forEach((company) => {
      const key = state.groupBy === "industry" ? `industry:${company.industry}` : `ownership:${company.ownership}`;
      if (!buckets.has(key)) buckets.set(key, []);
      buckets.get(key).push(company);
    });

    const sections = groups
      .filter((group) => (buckets.get(group.key) || []).length)
      .map((group) => groupTemplate(group, sortCompanies(buckets.get(group.key))));

    els.groups.innerHTML = sections.join("");
    els.resultCount.textContent = String(filtered.length);
    els.resultLabel.textContent = resultLabel();
    els.emptyState.hidden = filtered.length !== 0;
    activeChips();
    updateChrome();
    syncUrl();
  }

  function syncCard(companyId) {
    const card = document.getElementById(`company-${companyId}`);
    if (!card) return;
    const company = COMPANY_MAP.get(companyId);
    if (!company) return;
    const entry = state.tracker[companyId];
    const tracked = Boolean(entry);
    const saveButton = card.querySelector("[data-save]");
    if (saveButton) {
      saveButton.classList.toggle("is-saved", tracked);
      saveButton.setAttribute("aria-pressed", String(tracked));
      saveButton.setAttribute("aria-label", `${tracked ? "取消收藏" : "收藏"}${company.name}`);
    }
    const trackButton = card.querySelector("[data-track]");
    if (trackButton) {
      trackButton.classList.toggle("is-tracked", tracked);
      trackButton.setAttribute("aria-label", `${tracked ? "查看" : "加入"}${company.name}的投递进度`);
      trackButton.innerHTML = tracked
        ? '<svg class="icon" aria-hidden="true"><use href="#i-check"></use></svg>已在看板'
        : '<svg class="icon" aria-hidden="true"><use href="#i-bookmark"></use></svg>加入看板';
    }
    const footRight = card.querySelector(".company-foot-right");
    if (footRight) {
      const existing = footRight.querySelector(".status-chip");
      if (existing) existing.remove();
      if (entry && entry.status !== "wish") {
        footRight.insertAdjacentHTML("afterbegin", `<span class="status-chip" data-status="${entry.status}">${STATUS[entry.status].label}</span>`);
      }
    }
  }

  function resetFilters(close) {
    state.query = "";
    state.industry = "all";
    state.ownership = "all";
    state.internOnly = false;
    state.autumnOnly = false;
    state.savedOnly = false;
    state.sort = "default";
    state.expanded.clear();
    updateInputs();
    renderIndustryFilter();
    renderOwnershipFilter();
    render();
    if (close) closeFilters();
  }

  function removeFilter(kind) {
    if (kind === "query") {
      state.query = "";
      updateInputs();
      els.searchInput.focus();
    } else if (kind === "industry") {
      state.industry = "all";
      renderIndustryFilter();
    } else if (kind === "ownership") {
      state.ownership = "all";
      renderOwnershipFilter();
    } else if (kind === "intern") {
      state.internOnly = false;
      updateInputs();
    } else if (kind === "autumn") {
      state.autumnOnly = false;
      updateInputs();
    } else if (kind === "saved") {
      state.savedOnly = false;
      updateInputs();
    }
    state.expanded.clear();
    render();
  }

  function randomCompany() {
    const filtered = getFiltered();
    if (!filtered.length) {
      showToast("当前筛选下没有公司，先放宽一点条件");
      return;
    }
    const company = filtered[Math.floor(Math.random() * filtered.length)];
    state.expanded.add(state.groupBy === "industry" ? `industry:${company.industry}` : `ownership:${company.ownership}`);
    render();
    const card = document.getElementById(`company-${company.id}`);
    if (!card) return;
    card.scrollIntoView({ behavior: "smooth", block: "center" });
    card.classList.remove("is-flash");
    void card.offsetWidth;
    card.classList.add("is-flash");
    window.setTimeout(() => card.classList.remove("is-flash"), 1600);
    track("random_company", { company_id: company.id, industry_id: company.industry });
    showToast(`随机看看：${company.name}`);
  }

  function restoreFromUrl() {
    try {
      const params = new URLSearchParams(window.location.search);
      if (params.get("q")) state.query = params.get("q").slice(0, 80);
      if (params.get("industry") && INDUSTRY_MAP.has(params.get("industry"))) state.industry = params.get("industry");
      if (["state", "private", "foreign"].includes(params.get("ownership"))) state.ownership = params.get("ownership");
      if (params.get("intern") === "1") state.internOnly = true;
      if (params.get("autumn") === "1") state.autumnOnly = true;
      if (params.get("saved") === "1") state.savedOnly = true;
      if (["industry", "ownership"].includes(params.get("group"))) state.groupBy = params.get("group");
      if (["default", "name"].includes(params.get("sort"))) state.sort = params.get("sort");
    } catch (error) { /* ignore */ }
  }

  function syncUrl() {
    try {
      const params = new URLSearchParams();
      if (state.query.trim()) params.set("q", state.query.trim());
      if (state.industry !== "all") params.set("industry", state.industry);
      if (state.ownership !== "all") params.set("ownership", state.ownership);
      if (state.internOnly) params.set("intern", "1");
      if (state.autumnOnly) params.set("autumn", "1");
      if (state.savedOnly) params.set("saved", "1");
      if (state.groupBy !== "industry") params.set("group", state.groupBy);
      if (state.sort !== "default") params.set("sort", state.sort);
      const query = params.toString();
      window.history.replaceState(null, "", window.location.pathname + (query ? `?${query}` : "") + window.location.hash);
    } catch (error) { /* file:// */ }
  }

  /* Tracker */
  function trackerItemsForFilter() {
    const entries = trackerEntries().sort((a, b) => new Date(b.entry.updatedAt) - new Date(a.entry.updatedAt));
    if (state.trackerFilter === "all") return entries;
    if (state.trackerFilter === "applied") return entries.filter((item) => ["applied", "written"].includes(item.entry.status));
    return entries.filter((item) => item.entry.status === state.trackerFilter);
  }

  function trackerEmptyMarkup() {
    return `<div class="tracker-empty">
      <span class="tracker-empty-mark"><svg class="icon" aria-hidden="true"><use href="#i-bookmark"></use></svg></span>
      <h3>${state.trackerFilter === "all" ? "看板还是空的" : "这里还没有记录"}</h3>
      <p>看到感兴趣的公司，点一下「加入看板」。状态和备注会自动保存在这台设备上。</p>
      <button class="btn btn-dark" type="button" data-empty-browse>去公司地图看看</button>
    </div>`;
  }

  function trackerItemMarkup(company, entry) {
    const industry = industryOf(company);
    return `<div class="tracker-item" data-tracker-id="${company.id}">
      <div class="tracker-item-main">
        <span class="tracker-logo" style="--brand:${ownershipOf(company).color}" aria-hidden="true">${escapeHtml(company.mark)}</span>
        <div class="tracker-identity"><h4>${escapeHtml(company.name)}</h4><p>${escapeHtml(industry.name)} · ${escapeHtml(company.ownershipDetail)}</p></div>
        <select class="status-select" data-status-select="${company.id}" data-status="${entry.status}" aria-label="更新${escapeHtml(company.name)}的投递状态">
          ${STATUS_ORDER.map((status) => `<option value="${status}"${entry.status === status ? " selected" : ""}>${STATUS[status].label}</option>`).join("")}
        </select>
      </div>
      <div class="tracker-item-meta">
        <span>更新于 ${new Date(entry.updatedAt).toLocaleDateString("zh-CN", { month: "2-digit", day: "2-digit" })}</span>
        ${company.url ? `<a href="${escapeHtml(company.url)}" target="_blank" rel="noopener noreferrer">官网 ↗</a>` : ""}
        <button type="button" class="remove-track" data-remove-track="${company.id}">移除</button>
      </div>
      <details class="note-details"${entry.note ? " open" : ""}>
        <summary>备注</summary>
        <textarea data-note="${company.id}" maxlength="240" placeholder="比如：已投，等笔试；需要补作品集">${escapeHtml(entry.note || "")}</textarea>
      </details>
    </div>`;
  }

  function renderTracker() {
    updateChrome();
    const items = trackerItemsForFilter();
    const scrollTop = els.trackerList.scrollTop;
    els.trackerList.innerHTML = items.length ? items.map((item) => trackerItemMarkup(item.company, item.entry)).join("") : trackerEmptyMarkup();
    els.trackerTabs.querySelectorAll("[data-status-filter]").forEach((tab) => {
      const active = tab.dataset.statusFilter === state.trackerFilter;
      tab.classList.toggle("is-active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    els.trackerList.scrollTop = scrollTop;
  }

  function addToTracker(companyId, options) {
    const opts = options || {};
    if (!state.tracker[companyId]) {
      state.tracker[companyId] = { status: "wish", updatedAt: new Date().toISOString(), note: "" };
      saveTracker();
      track("favorite_add", { company_id: companyId, source: opts.source || "card" });
    }
    updateChrome();
    if (state.savedOnly) render();
    else syncCard(companyId);
    if (opts.openDrawer) openTracker();
    else if (opts.toast !== false) showToast(`已加入看板：${COMPANY_MAP.get(companyId).name}`, "打开看板", openTracker);
  }

  function removeFromTracker(companyId) {
    if (!state.tracker[companyId]) return;
    delete state.tracker[companyId];
    saveTracker();
    track("favorite_remove", { company_id: companyId });
    updateChrome();
    renderTracker();
    if (state.savedOnly) render();
    else syncCard(companyId);
    showToast("已从看板移除");
  }

  function openTracker() {
    if (els.trackerDrawer.classList.contains("is-open")) return;
    closeFilters(true);
    track("tracker_open", { item_count: Object.keys(state.tracker).length });
    lastFocused = document.activeElement;
    window.clearTimeout(drawerCloseTimer);
    renderTracker();
    els.trackerDrawer.hidden = false;
    els.drawerBackdrop.hidden = false;
    document.body.classList.add("is-locked");
    window.requestAnimationFrame(() => {
      els.trackerDrawer.classList.add("is-open");
      els.drawerBackdrop.classList.add("is-open");
    });
    window.setTimeout(() => {
      const closeButton = els.trackerDrawer.querySelector("[data-close-tracker]");
      if (closeButton) closeButton.focus();
    }, 60);
  }

  function closeTracker() {
    if (!els.trackerDrawer.classList.contains("is-open")) return;
    els.trackerDrawer.classList.remove("is-open");
    els.drawerBackdrop.classList.remove("is-open");
    document.body.classList.remove("is-locked");
    window.clearTimeout(drawerCloseTimer);
    drawerCloseTimer = window.setTimeout(() => {
      els.trackerDrawer.hidden = true;
      els.drawerBackdrop.hidden = true;
    }, 380);
    if (lastFocused) lastFocused.focus({ preventScroll: true });
  }

  function setFilterExpanded(value) {
    document.querySelectorAll("[data-open-filters]").forEach((button) => button.setAttribute("aria-expanded", String(value)));
  }

  function openFilters() {
    if (!window.matchMedia("(max-width: 900px)").matches) return;
    closeTracker();
    filterLastFocused = document.activeElement;
    window.clearTimeout(filterCloseTimer);
    els.filterBackdrop.hidden = false;
    els.filterPanel.classList.add("is-open");
    els.filterPanel.removeAttribute("inert");
    setFilterExpanded(true);
    document.body.classList.add("is-locked");
    window.requestAnimationFrame(() => els.filterBackdrop.classList.add("is-open"));
    window.setTimeout(() => {
      const closeButton = els.filterPanel.querySelector("[data-close-filters]");
      if (closeButton) closeButton.focus();
    }, 60);
  }

  function closeFilters(immediate) {
    if (!els.filterPanel.classList.contains("is-open")) {
      if (immediate) {
        els.filterBackdrop.hidden = true;
        els.filterPanel.classList.remove("is-open");
      }
      return;
    }
    els.filterPanel.classList.remove("is-open");
    els.filterBackdrop.classList.remove("is-open");
    setFilterExpanded(false);
    document.body.classList.remove("is-locked");
    window.clearTimeout(filterCloseTimer);
    filterCloseTimer = window.setTimeout(() => {
      els.filterBackdrop.hidden = true;
      if (window.matchMedia("(max-width: 900px)").matches) els.filterPanel.setAttribute("inert", "");
    }, immediate ? 0 : 360);
    if (filterLastFocused) filterLastFocused.focus({ preventScroll: true });
  }

  function exportCsv() {
    const items = trackerEntries();
    if (!items.length) {
      showToast("看板还是空的，先收藏几家公司");
      return;
    }
    const rows = [["公司", "行业", "所有制", "状态", "官网", "更新时间", "备注"]];
    items.forEach((item) => {
      rows.push([
        item.company.name,
        industryOf(item.company).name,
        item.company.ownershipDetail,
        STATUS[item.entry.status].label,
        item.company.url || "",
        new Date(item.entry.updatedAt).toLocaleString("zh-CN"),
        item.entry.note || ""
      ]);
    });
    const csv = rows.map((row) => row.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(",")).join("\r\n");
    const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `haotou-companies-${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    track("export_csv", { item_count: items.length });
    showToast("已导出 CSV");
  }

  function armClearTracker() {
    if (!Object.keys(state.tracker).length) {
      showToast("看板已经是空的");
      return;
    }
    if (!clearArmed) {
      clearArmed = true;
      els.clearTracker.classList.add("is-armed");
      els.clearTracker.querySelector("span").textContent = "再点一次确认清空";
      clearTimer = window.setTimeout(() => {
        clearArmed = false;
        els.clearTracker.classList.remove("is-armed");
        els.clearTracker.querySelector("span").textContent = "清空看板";
      }, 3200);
      return;
    }
    window.clearTimeout(clearTimer);
    clearArmed = false;
    els.clearTracker.classList.remove("is-armed");
    els.clearTracker.querySelector("span").textContent = "清空看板";
    state.tracker = {};
    saveTracker();
    renderTracker();
    render();
    showToast("看板已清空");
  }

  function hideToast() {
    els.toast.classList.remove("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => { els.toast.hidden = true; }, 260);
  }

  function showToast(message, actionLabel, action) {
    window.clearTimeout(toastTimer);
    els.toast.hidden = false;
    els.toastMessage.textContent = message;
    if (actionLabel && typeof action === "function") {
      els.toastAction.hidden = false;
      els.toastAction.textContent = actionLabel;
      els.toastAction.onclick = () => { hideToast(); action(); };
    } else {
      els.toastAction.hidden = true;
      els.toastAction.onclick = null;
    }
    window.requestAnimationFrame(() => els.toast.classList.add("is-visible"));
    toastTimer = window.setTimeout(hideToast, actionLabel ? 4200 : 2800);
  }

  function trapFocus(event, container) {
    if (event.key !== "Tab") return;
    const focusable = Array.from(container.querySelectorAll('a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])'))
      .filter((el) => el.offsetWidth > 0 || el.offsetHeight > 0);
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  function bind() {
    els.searchInput.addEventListener("input", () => {
      state.query = els.searchInput.value;
      els.searchClear.hidden = !state.query;
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(() => {
        state.expanded.clear();
        render();
        if (state.query.trim().length >= 2) {
          track("search", { query: state.query.trim().slice(0, 40), result_count: getFiltered().length });
        }
      }, 140);
    });
    els.searchForm.addEventListener("submit", (event) => {
      event.preventDefault();
      state.query = els.searchInput.value;
      state.expanded.clear();
      render();
      document.getElementById("companies").scrollIntoView({ behavior: "smooth", block: "start" });
    });
    els.searchClear.addEventListener("click", () => {
      state.query = "";
      els.searchInput.value = "";
      els.searchClear.hidden = true;
      state.expanded.clear();
      render();
      els.searchInput.focus();
    });

    els.industryFilter.addEventListener("click", (event) => {
      const button = event.target.closest("[data-industry]");
      if (!button) return;
      state.industry = button.dataset.industry;
      state.expanded.clear();
      renderIndustryFilter();
      render();
      track("filter_change", { filter_name: "industry", filter_value: state.industry, result_count: getFiltered().length });
    });
    els.ownershipFilter.addEventListener("click", (event) => {
      const button = event.target.closest("[data-ownership]");
      if (!button) return;
      state.ownership = button.dataset.ownership;
      state.expanded.clear();
      renderOwnershipFilter();
      render();
      track("filter_change", { filter_name: "ownership", filter_value: state.ownership, result_count: getFiltered().length });
    });
    els.filterIntern.addEventListener("change", () => {
      state.internOnly = els.filterIntern.checked;
      state.expanded.clear();
      render();
      track("filter_change", { filter_name: "intern", filter_value: String(state.internOnly), result_count: getFiltered().length });
    });
    els.filterAutumn.addEventListener("change", () => {
      state.autumnOnly = els.filterAutumn.checked;
      state.expanded.clear();
      render();
      track("filter_change", { filter_name: "autumn", filter_value: String(state.autumnOnly), result_count: getFiltered().length });
    });
    els.filterSaved.addEventListener("change", () => {
      state.savedOnly = els.filterSaved.checked;
      state.expanded.clear();
      render();
      track("filter_change", { filter_name: "saved", filter_value: String(state.savedOnly), result_count: getFiltered().length });
    });
    els.resetFilters.addEventListener("click", () => resetFilters(false));
    els.emptyReset.addEventListener("click", () => resetFilters(false));
    els.sortSelect.addEventListener("change", () => {
      state.sort = els.sortSelect.value;
      render();
      track("filter_change", { filter_name: "sort", filter_value: state.sort, result_count: getFiltered().length });
    });
    els.groupSwitch.addEventListener("click", (event) => {
      const button = event.target.closest("[data-group-by]");
      if (!button) return;
      state.groupBy = button.dataset.groupBy;
      state.expanded.clear();
      updateInputs();
      render();
      track("group_change", { group_by: state.groupBy });
    });
    els.activeFilters.addEventListener("click", (event) => {
      const button = event.target.closest("[data-clear-filter]");
      if (button) removeFilter(button.dataset.clearFilter);
    });

    els.groups.addEventListener("click", (event) => {
      const save = event.target.closest("[data-save]");
      if (save) {
        const id = save.dataset.save;
        if (state.tracker[id]) removeFromTracker(id);
        else addToTracker(id);
        return;
      }
      const trackButton = event.target.closest("[data-track]");
      if (trackButton) {
        const id = trackButton.dataset.track;
        if (state.tracker[id]) openTracker();
        else addToTracker(id);
        return;
      }
      const applyLink = event.target.closest(".apply-link[href]");
      if (applyLink) {
        const card = applyLink.closest("[data-company-id]");
        const company = card ? COMPANY_MAP.get(card.dataset.companyId) : null;
        if (company) {
          track("outbound_click", {
            company_id: company.id,
            industry_id: company.industry,
            ownership: company.ownership,
            link_type: company.linkType
          });
        }
        return;
      }
      const expand = event.target.closest("[data-expand]");
      if (expand) {
        state.expanded.add(expand.dataset.expand);
        render();
        track("group_expand", { group: expand.dataset.expand });
      }
    });
    els.randomCompany.addEventListener("click", randomCompany);

    document.querySelectorAll("[data-open-tracker]").forEach((button) => button.addEventListener("click", openTracker));
    document.querySelectorAll("[data-close-tracker]").forEach((button) => button.addEventListener("click", closeTracker));
    els.drawerBackdrop.addEventListener("click", closeTracker);
    document.querySelectorAll("[data-open-filters]").forEach((button) => button.addEventListener("click", openFilters));
    document.querySelectorAll("[data-close-filters]").forEach((button) => button.addEventListener("click", () => closeFilters()));
    els.filterBackdrop.addEventListener("click", () => closeFilters());

    els.trackerTabs.addEventListener("click", (event) => {
      const tab = event.target.closest("[data-status-filter]");
      if (!tab) return;
      state.trackerFilter = tab.dataset.statusFilter;
      renderTracker();
    });
    els.trackerList.addEventListener("change", (event) => {
      const select = event.target.closest("[data-status-select]");
      if (!select) return;
      const id = select.dataset.statusSelect;
      if (!state.tracker[id]) return;
      state.tracker[id].status = select.value;
      state.tracker[id].updatedAt = new Date().toISOString();
      saveTracker();
      renderTracker();
      syncCard(id);
      track("status_change", { company_id: id, to_status: select.value });
      showToast(`已更新为「${STATUS[select.value].label}」`);
    });
    els.trackerList.addEventListener("input", (event) => {
      const textarea = event.target.closest("[data-note]");
      if (!textarea) return;
      const id = textarea.dataset.note;
      if (!state.tracker[id]) return;
      state.tracker[id].note = textarea.value.slice(0, 240);
      window.clearTimeout(noteTimer);
      noteTimer = window.setTimeout(saveTracker, 260);
    });
    els.trackerList.addEventListener("click", (event) => {
      const remove = event.target.closest("[data-remove-track]");
      if (remove) removeFromTracker(remove.dataset.removeTrack);
      const browse = event.target.closest("[data-empty-browse]");
      if (browse) {
        closeTracker();
        window.setTimeout(() => document.getElementById("companies").scrollIntoView({ behavior: "smooth", block: "start" }), 200);
      }
    });
    els.exportTracker.addEventListener("click", exportCsv);
    els.clearTracker.addEventListener("click", armClearTracker);

    document.addEventListener("keydown", (event) => {
      const target = event.target;
      const typing = target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.tagName === "SELECT" || target.isContentEditable);
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        els.searchInput.focus();
        els.searchInput.select();
        return;
      }
      if (event.key === "/" && !typing) {
        event.preventDefault();
        els.searchInput.focus();
        return;
      }
      if (event.key === "Escape") {
        if (els.trackerDrawer.classList.contains("is-open")) { closeTracker(); return; }
        if (els.filterPanel.classList.contains("is-open")) { closeFilters(); return; }
        if (document.activeElement === els.searchInput && state.query) {
          state.query = "";
          els.searchInput.value = "";
          els.searchClear.hidden = true;
          render();
        }
        return;
      }
      if (els.trackerDrawer.classList.contains("is-open")) trapFocus(event, els.trackerDrawer);
      else if (els.filterPanel.classList.contains("is-open")) trapFocus(event, els.filterPanel);
    });

    els.backToTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
    let ticking = false;
    window.addEventListener("scroll", () => {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(() => {
        els.backToTop.classList.toggle("is-visible", window.scrollY > 720);
        ticking = false;
      });
    }, { passive: true });
    window.addEventListener("resize", () => {
      if (!window.matchMedia("(max-width: 900px)").matches) {
        closeFilters(true);
        els.filterPanel.removeAttribute("inert");
        document.body.classList.remove("is-locked");
      } else if (!els.filterPanel.classList.contains("is-open")) {
        els.filterPanel.setAttribute("inert", "");
      }
    });
  }

  function init() {
    document.querySelectorAll("[data-total-companies]").forEach((el) => { el.textContent = String(COMPANIES.length); });
    document.querySelectorAll("[data-total-industries]").forEach((el) => { el.textContent = String(INDUSTRIES.length); });
    restoreFromUrl();
    bind();
    updateInputs();
    renderIndustryFilter();
    renderOwnershipFilter();
    render();
    renderTracker();
    if (window.matchMedia("(max-width: 900px)").matches) els.filterPanel.setAttribute("inert", "");
    document.querySelectorAll("[data-open-filters]").forEach((button) => {
      button.setAttribute("aria-controls", "filter-panel");
      button.setAttribute("aria-expanded", "false");
    });
    track("page_view", { total_companies: COMPANIES.length, group_by: state.groupBy });
  }

  init();
})();
