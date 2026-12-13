/* 好投匿名埋点：先用 dataLayer 缓存，接入 Umami 后自动转发。
 * 不采集姓名、手机号、简历、备注；搜索词最多 40 字符。
 */
(function () {
  "use strict";

  var config = window.HAOTOU_ANALYTICS || {};
  var debug = config.debug || /(?:\?|&)debug=1(?:&|$)/.test(window.location.search);
  var pending = [];

  if (config.websiteId && !window.umami) {
    var script = document.createElement("script");
    script.defer = true;
    script.src = "https://cloud.umami.is/script.js";
    script.dataset.websiteId = config.websiteId;
    document.head.appendChild(script);
  }

  function flush() {
    if (!window.umami || !config.websiteId) return false;
    while (pending.length) {
      var item = pending.shift();
      try {
        window.umami.track(item[0], item[1]);
      } catch (error) {
        if (debug) console.warn("[haotou] umami flush failed", error);
        return false;
      }
    }
    return true;
  }

  window.haotouFlush = flush;
  window.addEventListener("load", flush);
  var flushTries = 0;
  var flushTimer = window.setInterval(function () {
    flushTries += 1;
    if (flush() || flushTries > 20) window.clearInterval(flushTimer);
  }, 500);

  window.haotouTrack = function (eventName, props) {
    var payload = Object.assign({
      event: eventName,
      page_path: window.location.pathname,
      ts: new Date().toISOString()
    }, props || {});

    if (debug) {
      console.info("[haotou]", payload);
    }

    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(payload);

    pending.push([eventName, props || {}]);
    if (pending.length > 50) pending.shift();
    if (window.umami) flush();
  };
})();
