// Dil seçici: seçilen dilin karşılık gelen sayfasına git ve tercihi hatırla
var langSelect = document.querySelector('select.lang');
if (langSelect) {
  langSelect.addEventListener('change', function () {
    try { localStorage.setItem('canolang-lang', langSelect.value); } catch (e) {}
    location.href = langSelect.value === 'tr' ? langSelect.getAttribute('data-tr') : langSelect.getAttribute('data-en');
  });
}

// Mobil: menü bağlantılarının alt satıra akması yeterli; ek JS gerekmez.

// İndirme kartları (data-optional): içindeki bağlantı boş ya da "#" ise kartı gizle.
// Gerçek bir adres girildiğinde kart otomatik görünür. Android kartında data-optional yok, her zaman görünür.
document.querySelectorAll('[data-optional]').forEach(function (card) {
  var a = card.querySelector('a[href]');
  var href = a ? (a.getAttribute('href') || '').trim() : '';
  if (href === '' || href === '#') card.hidden = true;
});

// Yıl
document.querySelectorAll('.year').forEach(function (el) { el.textContent = new Date().getFullYear(); });
