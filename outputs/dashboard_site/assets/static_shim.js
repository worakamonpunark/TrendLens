(function () {
  var store = window.TL_STATIC || {}, real = window.fetch;
  function key(u) {
    try {
      var x = new URL(u, "http://x"), e = [];
      x.searchParams.forEach(function (v, k) { e.push([k, v]); });
      e.sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0; });
      return x.pathname + "|" + JSON.stringify(e);
    } catch (err) { return u; }
  }
  window.fetch = function (u) {
    var k = key(String(u));
    if (k in store) return Promise.resolve(new Response(store[k], {status: 200, headers: {"Content-Type": "application/json"}}));
    return real ? real.apply(this, arguments) : Promise.reject(new Error("This chart is only available in the live dashboard."));
  };
  window.addEventListener("message", function (e) {          // the embedded Video performance page reports its height
    var f = document.getElementById("perf-frame");
    if (f && e.data && e.data.tlHeight) f.style.height = e.data.tlHeight + "px";
  });
})();
