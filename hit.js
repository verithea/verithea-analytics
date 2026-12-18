(function () {
  try {
    var k = 'verithea_id', id = localStorage.getItem(k);
    if (!id) { id = Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.setItem(k, id); }
    var ref = '';
    try { ref = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
    var d = JSON.stringify({ p: location.pathname, r: ref, id: id, l: navigator.language || '' });
    if (navigator.sendBeacon) navigator.sendBeacon('/api/hit', d);
    else { var x = new XMLHttpRequest(); x.open('POST', '/api/hit'); x.send(d); }
  } catch (e) {}
})();
