(() => {
  if (window.__morphMailCounterReady) return;
  window.__morphMailCounterReady = true;
  const _tmr = window._tmr || (window._tmr = []);
  _tmr.push({id: "3830177", type: "pageView", start: Date.now()});
  if (!document.getElementById("tmr-code")) {
    const script = document.createElement("script");
    script.id = "tmr-code";
    script.async = true;
    script.src = "https://top-fwz1.mail.ru/js/code.js";
    document.head.appendChild(script);
  }
})();
