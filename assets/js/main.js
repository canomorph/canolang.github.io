// Dil tercihini hatırla
document.querySelectorAll('[data-lang]').forEach(function (a) {
  a.addEventListener('click', function () {
    try { localStorage.setItem('canolang-lang', a.getAttribute('data-lang')); } catch (e) {}
  });
});

// Mobil menü
var btn = document.querySelector('.menu-btn');
var menu = document.getElementById('menu');
if (btn && menu) {
  btn.addEventListener('click', function () {
    var open = menu.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
}

// Android dışındaki indirme linkleri: href boş ya da "#" ise gizle.
// Link eklenince otomatik görünür. Android (data-optional yok) her zaman görünür.
document.querySelectorAll('a[data-optional]').forEach(function (a) {
  var href = (a.getAttribute('href') || '').trim();
  if (href === '' || href === '#') a.hidden = true;
});

// Yıl
document.querySelectorAll('.year').forEach(function (el) { el.textContent = new Date().getFullYear(); });
