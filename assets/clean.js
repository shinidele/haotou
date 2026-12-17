(function () {
  "use strict";

  var DATA = window.HAOTOU_DATA;
  if (!DATA || !Array.isArray(DATA.companies)) {
    document.getElementById("company-list").innerHTML =
      '<div class="empty-state"><p>公司数据加载失败，请刷新页面。</p></div>';
    return;
  }

  var COMPANIES = DATA.companies;
  var INDUSTRIES = DATA.industries || [];
  var INDUSTRY_MAP = {};
  INDUSTRIES.forEach(function (item) { INDUSTRY_MAP[item.id] = item.name; });
  var OWNERSHIP = {
    state: "央国企",
    private: "私企",
    foreign: "外企"
  };
  var STATUS = {
    wish: "想投",
    applied: "已投",
    written: "笔试",
    interview: "面试",
    offer: "Offer",
    closed: "已结束"
  };
  var STATUS_ORDER = ["wish", "applied", "written", "interview", "offer", "closed"];
  var STORAGE_KEY = "haotou.applications.v1";

  var state = {
    query: "",
    industry: "all",
    ownership: "all",
    savedOnly: false,
    limit: 60,
    tracker: loadTracker()
  };

  var els = {
    total: document.getElementById("total-count"),
    trackerCount: document.getElementById("tracker-count"),
    search: document.getElementById("search-input"),
    searchClear: document.getElementById("search-clear"),
    industry: document.getElementById("industry-filter"),
    ownership: document.getElementById("ownership-filter"),
    saved: document.getElementById("filter-saved"),
    reset: document.getElementById("reset-filters"),
    list: document.getElementById("company-list"),
    empty: document.getElementById("empty-state"),
    emptyReset: document.getElementById("empty-reset"),
    loadMoreWrap: document.getElementById("load-more-wrap"),
    loadMore: document.getElementById("load-more"),
    loadMoreNote: document.getElementById("load-more-note"),
    resultCount: document.getElementById("result-count"),
    resultSummary: document.getElementById("result-summary"),
    openTracker: document.getElementById("open-tracker"),
    closeTracker: document.getElementById("close-tracker"),
    panel: document.getElementById("tracker-panel"),
    backdrop: document.getElementById("drawer-backdrop"),
    trackerList: document.getElementById("tracker-list")
  };

  function track(name, props) {
    if (typeof window.haotouTrack === "function") {
      window.haotouTrack(name, props || {});
    }
  }

  function escapeHtml(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (char) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char];
    });
  }

  function safeUrl(value) {
    return /^https?:\/\//i.test(value || "") ? value : "";
  }

  function loadTracker() {
    try {
      var raw = JSON.parse(window.localStorage.getItem(STORAGE_KEY) || "{}");
      var clean = {};
      Object.keys(raw || {}).forEach(function (id) {
        var entry = raw[id];
        if (!entry || !STATUS[entry.status]) return;
        clean[id] = {
          status: entry.status,
          updatedAt: entry.updatedAt || new Date().toISOString(),
          note: String(entry.note || "")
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
      // private mode / full storage: keep working without persistence
    }
  }

  function industryName(company) {
    return INDUSTRY_MAP[company.industry] || company.industry || "其他";
  }

  function filtered() {
    var query = state.query.trim().toLowerCase();
    return COMPANIES.filter(function (company) {
      if (state.industry !== "all" && company.industry !== state.industry) return false;
      if (state.ownership !== "all" && company.ownership !== state.ownership) return false;
      if (state.savedOnly && !state.tracker[company.id]) return false;
      if (!query) return true;
      return [
        company.name,
        company.shortName,
        industryName(company),
        OWNERSHIP[company.ownership] || ""
      ].join(" ").toLowerCase().indexOf(query) !== -1;
    });
  }

  function card(company) {
    var saved = Boolean(state.tracker[company.id]);
    var url = safeUrl(company.url);
    var tags = [];
    if (company.intern) tags.push('<span class="tag tag-intern">实习入口</span>');
    if (company.autumn) tags.push('<span class="tag tag-autumn">秋招入口</span>');
    if (company.status === "linked") tags.push('<span class="tag tag-review">待复核</span>');
    return '<article class="company-card" data-company-id="' + escapeHtml(company.id) + '">' +
      '<div class="card-top"><div>' +
      '<h3>' + escapeHtml(company.shortName || company.name) + '</h3>' +
      '<p class="full-name">' + escapeHtml(company.name) + '</p>' +
      '</div><button type="button" class="fav-button' + (saved ? " is-saved" : "") + '" data-favorite="' + escapeHtml(company.id) + '" aria-pressed="' + String(saved) + '">' + (saved ? "已收藏" : "收藏") + '</button></div>' +
      '<p class="meta">' + escapeHtml(OWNERSHIP[company.ownership] || company.ownershipDetail || "其他") + ' · ' + escapeHtml(industryName(company)) + '</p>' +
      '<div class="tags">' + tags.join("") + '</div>' +
      '<div class="card-foot">' +
      (url ? '<a class="careers-link" href="' + escapeHtml(url) + '" target="_blank" rel="noopener noreferrer" data-outbound="' + escapeHtml(company.id) + '">去招聘页 ↗</a>' : '<span class="no-link">暂无招聘链接</span>') +
      '</div></article>';
  }

  function renderFilters() {
    var industryCount = {};
    var ownershipCount = {};
    COMPANIES.forEach(function (company) {
      industryCount[company.industry] = (industryCount[company.industry] || 0) + 1;
      ownershipCount[company.ownership] = (ownershipCount[company.ownership] || 0) + 1;
    });
    els.industry.innerHTML = '<option value="all">全部行业（' + COMPANIES.length + '）</option>' +
      INDUSTRIES.map(function (industry) {
        return '<option value="' + escapeHtml(industry.id) + '">' + escapeHtml(industry.name) + '（' + (industryCount[industry.id] || 0) + '）</option>';
      }).join("");
    els.ownership.innerHTML = '<option value="all">全部所有制</option>' +
      Object.keys(OWNERSHIP).map(function (key) {
        return '<option value="' + key + '">' + OWNERSHIP[key] + '（' + (ownershipCount[key] || 0) + '）</option>';
      }).join("");
    els.industry.value = state.industry;
    els.ownership.value = state.ownership;
  }

  function renderSummary(count) {
    els.resultCount.textContent = String(count);
    var parts = [];
    if (state.industry !== "all") parts.push("行业：" + (INDUSTRY_MAP[state.industry] || state.industry));
    if (state.ownership !== "all") parts.push("所有制：" + OWNERSHIP[state.ownership]);
    if (state.savedOnly) parts.push("已收藏");
    if (state.query.trim()) parts.push("搜索：" + state.query.trim());
    els.resultSummary.textContent = parts.length ? " · " + parts.join(" · ") : "";
  }

  function renderList() {
    var all = filtered();
    var rows = all.slice(0, state.limit);
    els.list.innerHTML = rows.map(card).join("");
    els.empty.hidden = all.length > 0;
    els.list.hidden = all.length === 0;
    var remaining = all.length - rows.length;
    els.loadMoreWrap.hidden = remaining <= 0;
    els.loadMoreNote.textContent = remaining > 0 ? "还有 " + remaining + " 家" : "";
    renderSummary(all.length);
  }

  function updateCounts() {
    els.total.textContent = String(COMPANIES.length);
    els.trackerCount.textContent = String(Object.keys(state.tracker).length);
  }

  function render() {
    renderList();
    updateCounts();
  }

  function toggleFavorite(id) {
    var company = COMPANIES.find(function (item) { return item.id === id; });
    if (!company) return;
    if (state.tracker[id]) {
      delete state.tracker[id];
      saveTracker();
      track("favorite_remove", { company_id: id });
    } else {
      state.tracker[id] = { status: "wish", updatedAt: new Date().toISOString(), note: "" };
      saveTracker();
      track("favorite_add", { company_id: id, source: "card" });
    }
    render();
    if (els.panel && !els.panel.hidden) renderTracker();
  }

  function renderTracker() {
    var entries = Object.keys(state.tracker).map(function (id) {
      return { company: COMPANIES.find(function (item) { return item.id === id; }), entry: state.tracker[id] };
    }).filter(function (item) { return item.company; });

    if (!entries.length) {
      els.trackerList.innerHTML = '<p class="tracker-empty">还没有收藏公司。回到列表点「收藏」。</p>';
      return;
    }

    els.trackerList.innerHTML = entries.map(function (item) {
      var company = item.company;
      var url = safeUrl(company.url);
      var options = STATUS_ORDER.map(function (key) {
        return '<option value="' + key + '"' + (item.entry.status === key ? " selected" : "") + '>' + STATUS[key] + '</option>';
      }).join("");
      return '<div class="tracker-item" data-tracker-id="' + escapeHtml(company.id) + '">' +
        '<div class="tracker-item-head"><div>' +
        '<p class="tracker-item-name">' + escapeHtml(company.shortName || company.name) + '</p>' +
        (url ? '<a class="tracker-item-link" href="' + escapeHtml(url) + '" target="_blank" rel="noopener noreferrer" data-tracker-outbound="' + escapeHtml(company.id) + '">招聘入口 ↗</a>' : "") +
        '</div><button type="button" class="text-button" data-remove-favorite="' + escapeHtml(company.id) + '">移除</button></div>' +
        '<select class="tracker-status" data-tracker-status="' + escapeHtml(company.id) + '" aria-label="投递状态">' + options + '</select>' +
        '<textarea class="tracker-note" data-tracker-note="' + escapeHtml(company.id) + '" placeholder="备注，例如：9 月 20 日投递">' + escapeHtml(item.entry.note || "") + '</textarea>' +
        '</div>';
    }).join("");
  }

  function openTracker() {
    if (!els.panel.hidden) return;
    renderTracker();
    els.panel.hidden = false;
    els.backdrop.hidden = false;
    document.body.classList.add("drawer-open");
    track("tracker_open", { item_count: Object.keys(state.tracker).length });
  }

  function closeTracker() {
    if (els.panel.hidden) return;
    els.panel.hidden = true;
    els.backdrop.hidden = true;
    document.body.classList.remove("drawer-open");
  }

  function resetFilters() {
    state.query = "";
    state.industry = "all";
    state.ownership = "all";
    state.savedOnly = false;
    els.search.value = "";
    els.searchClear.hidden = true;
    els.industry.value = "all";
    els.ownership.value = "all";
    els.saved.checked = false;
    state.limit = 60;
    render();
  }

  var searchTimer = 0;
  els.search.addEventListener("input", function () {
    state.query = els.search.value;
    state.limit = 60;
    els.searchClear.hidden = !state.query;
    render();
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(function () {
      if (state.query.trim().length >= 2) {
        track("search", { query: state.query.trim().slice(0, 40), result_count: filtered().length });
      }
    }, 450);
  });

  els.searchClear.addEventListener("click", function () {
    els.search.value = "";
    state.query = "";
    state.limit = 60;
    els.searchClear.hidden = true;
    render();
    els.search.focus();
  });

  els.industry.addEventListener("change", function () {
    state.industry = els.industry.value;
    state.limit = 60;
    render();
    track("filter_change", { filter_name: "industry", filter_value: state.industry, result_count: filtered().length });
  });

  els.ownership.addEventListener("change", function () {
    state.ownership = els.ownership.value;
    state.limit = 60;
    render();
    track("filter_change", { filter_name: "ownership", filter_value: state.ownership, result_count: filtered().length });
  });

  els.saved.addEventListener("change", function () {
    state.savedOnly = els.saved.checked;
    state.limit = 60;
    render();
    track("filter_change", { filter_name: "saved", filter_value: String(state.savedOnly), result_count: filtered().length });
  });

  els.reset.addEventListener("click", resetFilters);
  els.emptyReset.addEventListener("click", resetFilters);
  els.loadMore.addEventListener("click", function () {
    state.limit += 60;
    renderList();
    track("load_more", { shown: Math.min(state.limit, filtered().length), total: filtered().length });
  });

  els.list.addEventListener("click", function (event) {
    var favorite = event.target.closest("[data-favorite]");
    if (favorite) {
      toggleFavorite(favorite.getAttribute("data-favorite"));
      return;
    }
    var outbound = event.target.closest("[data-outbound]");
    if (outbound) {
      var company = COMPANIES.find(function (item) { return item.id === outbound.getAttribute("data-outbound"); });
      if (company) {
        track("outbound_click", {
          company_id: company.id,
          industry_id: company.industry,
          ownership: company.ownership,
          link_type: company.linkType
        });
      }
    }
  });

  els.openTracker.addEventListener("click", openTracker);
  els.closeTracker.addEventListener("click", closeTracker);
  els.backdrop.addEventListener("click", closeTracker);

  els.trackerList.addEventListener("click", function (event) {
    var remove = event.target.closest("[data-remove-favorite]");
    if (remove) {
      var id = remove.getAttribute("data-remove-favorite");
      delete state.tracker[id];
      saveTracker();
      track("favorite_remove", { company_id: id });
      renderTracker();
      render();
      return;
    }
    var outbound = event.target.closest("[data-tracker-outbound]");
    if (outbound) {
      var company = COMPANIES.find(function (item) { return item.id === outbound.getAttribute("data-tracker-outbound"); });
      if (company) {
        track("outbound_click", {
          company_id: company.id,
          industry_id: company.industry,
          ownership: company.ownership,
          link_type: company.linkType
        });
      }
    }
  });

  els.trackerList.addEventListener("change", function (event) {
    var select = event.target.closest("[data-tracker-status]");
    if (!select) return;
    var id = select.getAttribute("data-tracker-status");
    if (!state.tracker[id]) return;
    state.tracker[id].status = select.value;
    state.tracker[id].updatedAt = new Date().toISOString();
    saveTracker();
    track("status_change", { company_id: id, to_status: select.value });
  });

  els.trackerList.addEventListener("input", function (event) {
    var note = event.target.closest("[data-tracker-note]");
    if (!note) return;
    var id = note.getAttribute("data-tracker-note");
    if (!state.tracker[id]) return;
    state.tracker[id].note = note.value;
    saveTracker();
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeTracker();
  });

  renderFilters();
  render();
  track("page_view", { total_companies: COMPANIES.length });
})();
