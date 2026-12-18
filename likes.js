(function () {
  function getId() {
    try { var k = 'verithea_id', id = localStorage.getItem(k);
      if (!id) { id = Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.setItem(k, id); }
      return id; } catch (e) { return ''; }
  }
  function upd(img, n) {
    document.querySelectorAll('.like[data-img="' + img + '"] span').forEach(function (s) { s.textContent = n; });
  }
  fetch('/api/likes').then(function (r) { return r.json(); })
    .then(function (d) { Object.keys(d).forEach(function (k) { upd(k, d[k]); }); }).catch(function () {});
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('.like') : null; if (!b) return;
    var img = b.getAttribute('data-img'), id = getId(); if (!img || !id) return;
    fetch('/api/like', {method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({img: img, id: id})})
      .then(function (r) { return r.json(); })
      .then(function (d) { if (d && d.count !== undefined) { upd(img, d.count); b.classList.add('liked'); } })
      .catch(function () {});
  });
})();
