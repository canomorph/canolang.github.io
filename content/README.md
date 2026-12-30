# CanoLang sitesi: içerik yönetimi

Bu klasör sitenin **tek içerik kaynağıdır**. Sitede değişiklik yapmak için `tr/` ve `en/` klasörlerindeki HTML dosyalarına **dokunmanız gerekmez**. Yalnızca bu klasördeki Türkçe YAML dosyalarını düzenleyin. İngilizce sayfalar otomatik üretilir.

> Bu dosya, eski "canolang-site-rehberi.md" rehberinin yerini alır. Eski rehber artık geçerli değildir.

---

## 1. Nasıl çalışır?

```
content/                      (SİZ DÜZENLERSİNİZ)
  site.yaml                   Menü, alt bilgi, sayfa adları, site adresi
  pages/*.yaml                Her sayfanın Türkçe içeriği
  i18n/overrides.yaml         Elle yazdığınız İngilizce çeviriler (öncelikli)
  i18n/cache.yaml             Otomatik çeviri önbelleği (betik yönetir, elle düzenlemeyin)
          │
          ▼  scripts/build.py (GitHub Actions her kayıtta çalıştırır)
tr/*.html  ve  en/*.html      (ÜRETİLİR, elle düzenlemeyin)
```

1. Türkçe YAML dosyasını değiştirip GitHub'a kaydedersiniz (commit).
2. GitHub Actions otomatik çalışır (**Actions** sekmesinde görebilirsiniz).
3. Yeni, çevrilmemiş metinler DeepL ile İngilizceye çevrilir ve `cache.yaml` dosyasına eklenir.
4. `tr/` ve `en/` sayfaları yeniden üretilir ve depoya geri yazılır.
5. Birkaç dakika içinde site güncellenir.

**Önemli:** `tr/` ve `en/` klasörlerinin içindeki dosyalar bu betik tarafından **her derlemede üzerine yazılır**. Oraya yapılan elle değişiklikler kaybolur.

---

## 2. YAML nedir, nasıl düzenlenir?

YAML bir ayar dosyası biçimidir. Kurallar:

- **Girinti (boşluk) önemlidir.** Alt öğeler, üst öğenin altında **2 boşluk** içeride olmalıdır. Sekme (Tab) tuşu kullanmayın.
- Anahtar ve değer **`: `** (iki nokta ve bir boşluk) ile ayrılır: `text: Merhaba`
- Liste öğeleri **`- `** (tire ve boşluk) ile başlar.
- Tırnak işareti genelde gerekmez. Ama değerde `: ` ya da `#` gibi karakterler varsa tırnak içine alın: `text: "Fiyat: 10 TL"`
- Dosya **UTF-8** olarak kaydedilmelidir (Türkçe karakterler için).

### Sayfa dosyasındaki temel yapı

```yaml
key: features                 # sayfa kimliği (değiştirmeyin)
title: Özellikler - CanoLang  # tarayıcı sekmesindeki başlık
description: CanoLang özellikleri  # Google sonuçlarındaki kısa açıklama
body:                         # sayfanın içeriği, üstten alta sıralanır
- tag: h1                     # HTML etiketi (h1, h2, p, div, section ...)
  text: Özellikler            # etiketin içindeki metin
- tag: p
  attrs:                      # etiketin özellikleri (sınıf, bağlantı, görsel yolu ...)
    class: lead
  text: Kısa açıklama metni.
```

- **`tag`**: HTML etiketi. Değiştirmek, sayfanın yapısını değiştirir; yalnızca emin olduğunuzda değiştirin.
- **`attrs`**: etiket özellikleri. `class` sınıfı, `href` bağlantı, `src` görsel yolu, `alt` görsel açıklaması.
- **`text`**: etiketin içindeki yazı. Kalın yazı ya da bağlantı içerebilir: `text: "<strong>Önemli:</strong> metin"`
- **`children`**: içinde başka etiketler olan kutular. Her çocuk aynı yapıdadır (tag, attrs, text, children).

---

## 3. Sık yapılan işler

### 3.1 Bir metni değiştirmek

Dosyayı açın (örneğin `content/pages/home.yaml`), `Ctrl+F` ile metni bulun ve değiştirin:

```yaml
- tag: h2
  text: Neler var?          # ← bunu değiştirin: text: Neler sunuyoruz?
```

Sonra kaydedin. İngilizce karşılığı otomatik üretilir.

**Kendi İngilizce çevirinizi yazmak istiyorsanız** → Bölüm 5'e bakın.

### 3.2 Bir bağlantıyı değiştirmek

```yaml
- tag: a
  attrs:
    href: https://play.google.com/store/apps/details?id=com.canomorph.canolang
  text: Google Play'den indir
```

- Dış adresler (`https://...`) aynen kalır.
- Sayfa içi bağlantılar (`ozellikler.html`, `#sss` gibi) İngilizce sürüme otomatik eşlenir.

### 3.3 Yeni bir kart (özellik kutusu) eklemek

Mevcut bir kartı kopyalayıp yapıştırın. Kart `tag: div` ve `class: card` ile işaretlenir:

```yaml
- tag: div
  attrs:
    class: card
  children:
  - tag: h3
    text: Yeni özellik
  - tag: p
    text: Açıklama metni.
```

Kartları bir `class: features` kutusu içinde sıralayın. Kopyaladığınız bloğun girintisini koruyun.

### 3.4 Yeni bir görsel satırı (ekran görüntüsü + metin) eklemek

1. Görseli `assets/img/screenshots/` klasörüne koyun. Dosya adı **küçük harf, boşluksuz, Türkçe karaktersiz** olmalı: `yeni-ekran.png`
2. Mevcut bir satırı kopyalayın ve şu alanları değiştirin:

```yaml
- tag: section
  children:
  - tag: div
    attrs:
      class: feature-row
    children:
    - tag: figure
      children:
      - tag: img
        attrs:
          src: ../assets/img/screenshots/yeni-ekran.png
          alt: Yeni ekranın kısa açıklaması
    - tag: div
      attrs:
        class: feature-text
      children:
      - tag: h3
        text: Satır başlığı
      - tag: p
        text: Açıklama metni.
```

- **`alt`**: görselin kısa açıklaması. Her görselde doldurun; İngilizce sürüme de otomatik çevrilir.
- `src` yolu **`../assets/...`** ile başlar. Bu yolu değiştirmeyin.

### 3.5 Sık sorulan sorular (SSS) eklemek

```yaml
- tag: details
  children:
  - tag: summary
    text: Soru metni?
  - tag: p
    text: Cevap metni.
```

Yeni soru için bu bloğu kopyalayıp `summary` ve `p` içindeki metni değiştirin.

### 3.6 Sürüm notu eklemek

`content/pages/releases.yaml` dosyasında her sürüm bir `h2` ve bir `ul` listesidir. En yeni sürümü **en üste** ekleyin:

```yaml
- tag: h2
  text: v1.1.0 · Güncelleme
- tag: p
  text: Bu sürümde neler değişti?
- tag: ul
  children:
  - tag: li
    text: "<strong>Yeni özellik:</strong> açıklama."
```

### 3.7 Menüye yeni bir sayfa eklemek

Bu iki adımda yapılır:

**Adım 1 — Sayfa içeriğini oluşturun.** `content/pages/` içine yeni bir dosya ekleyin (örneğin `blog.yaml`):

```yaml
key: blog
title: Blog - CanoLang
description: CanoLang blog yazıları
body:
- tag: section
  attrs:
    class: page
  children:
  - tag: div
    children:
    - tag: h1
      text: Blog
    - tag: p
      text: Buraya içeriğinizi yazın.
```

**Adım 2 — `site.yaml` dosyasını düzenleyin.**

`pages:` listesine ekleyin (Türkçe ve İngilizce dosya adları, **küçük harf, boşluksuz**):

```yaml
  - key: blog
    tr: blog.html
    en: blog-en.html
    source: pages/blog.yaml
```

`nav:` listesine ekleyin (menüde görünmesi ve sırası için):

```yaml
  - page: blog
    label: Blog
```

Kaydettiğinizde menü, alt bilgi, dil kutusu ve bağlantılar tüm sayfalarda otomatik güncellenir.

**Not:** İngilizce dosya adını (`blog-en.html`) gerçek bir ad olarak belirleyin; site bu adla yayınlanır.

### 3.8 Bir sayfayı kaldırmak

`site.yaml` içinden o sayfanın `nav:` ve `pages:` satırlarını silin, sonra `content/pages/` içindeki dosyayı silin. Eski `tr/` ve `en/` HTML dosyasını da silin (betik artık üretmez, kalırsa eski sayfa yayında kalır).

---

## 4. Otomatik çeviri nasıl çalışır?

- Yeni ya da değişen her Türkçe metin, DeepL çeviri servisine gönderilir.
- Sonuç `content/i18n/cache.yaml` içine yazılır. Aynı metin bir daha çevrilmez.
- Çeviri hiçbir zaman HTML etiketlerini bozmaz (kalın, bağlantı yapıları korunur).
- Bağlantı adresleri (`href`) çeviriye gönderilmez; sayfa eşlemeleri `site.yaml` üzerinden yapılır.

### DeepL anahtarını tanımlamak (bir kez)

Otomatik çeviri için DeepL API anahtarı gerekir:

1. `deepl.com` üzerinden ücretsiz API hesabı açın, anahtarı kopyalayın.
2. GitHub'da depoya gidin: **Settings > Secrets and variables > Actions > New repository secret**.
3. Adı **`DEEPL_API_KEY`**, değeri anahtarınız olsun. Kaydedin.

Anahtar tanımlı değilse site yine derlenir, ama yeni metinler için İngilizce yerine Türkçe kullanılır ve **Actions** günlüğünde uyarı görünür.

---

## 5. İngilizceyi elle düzeltmek

Otomatik çeviri bazen yanlış olabilir. Düzeltmek için `content/i18n/overrides.yaml` dosyasını kullanın:

```yaml
text:
  "Ücretsiz indir": "Download free"
  "Sık Sorulan Sorular": "Frequently Asked Questions"
links:
  "ozellikler.html": "features.html"
```

- Anahtar **Türkçe metnin birebir aynısı** olmalı (büyük/küçük harf, nokta, boşluk dahil).
- Elle yazılan çeviri her zaman otomatik çeviriye **üstün** gelir.
- Türkçe metni değiştirirseniz, eski anahtar artık eşleşmez ve o metin yeniden otomatik çevrilir. Bu durumda overrides dosyasındaki eski satırı silin, yenisini ekleyin.

---

## 6. Renk, boşluk ve tasarım

Tasarım dosyası `assets/css/style.css` içindedir. Bu dosyada bir değişiklik yaptığınızda, sayfaların önbellek sürümü **otomatik** güncellenir. Ayrıca bir şey yapmanız gerekmez.

---

## 7. Yayın ve hata ayıklama

- **Değişiklik canlıda görünmüyorsa:** GitHub'da **Actions** sekmesine girin. "Build site" iş akışının yeşil (başarılı) olduğunu kontrol edin. Kırmızıysa tıklayıp hata mesajını okuyun.
- **Yaml hatası:** Actions günlüğünde satır numarasıyla belirtilir. En sık neden girinti hatasıdır.
- **Yerelde denemek** (isteğe bağlı, Python gerekir):
  ```bash
  pip install pyyaml requests
  python scripts/build.py
  ```
  Bu komut `tr/` ve `en/` klasörlerini yeniden üretir. DeepL anahtarı yoksa yeni metinler Türkçe kalır.
- Tarayıcıda değişikliği görmek için **Ctrl+F5** yapın.

---

## 8. Dosya haritası

| Dosya | Ne işe yarar | Sık yapılan iş |
|---|---|---|
| `site.yaml` | Site adresi, menü, alt bilgi, sayfa eşlemeleri | Menü linki ekle/sırala, sayfa adı değiştir |
| `pages/home.yaml` | Ana sayfa | Hero metni, kartlar, SSS, indirme |
| `pages/features.yaml` | Özellikler | Kart ve bölüm metinleri |
| `pages/releases.yaml` | Sürüm notları | Yeni sürüm ekle |
| `pages/privacy.yaml` | Gizlilik politikası | Metin güncelle |
| `pages/terms.yaml` | Kullanım koşulları | Metin güncelle |
| `pages/about.yaml` | Hakkında | Metin güncelle |
| `pages/contact.yaml` | İletişim | E-posta, web sitesi |
| `i18n/overrides.yaml` | Elle İngilizce çeviriler | Çeviriyi düzelt |
| `i18n/cache.yaml` | Otomatik çeviri önbelleği | Elle düzenlemeyin |

---

## 9. Dikkat edilecekler

- **`tr/` ve `en/` klasörlerini düzenlemeyin.** Bu klasörler üretilir ve her derlemede yeniden yazılır.
- **`cache.yaml` dosyasını elle düzenlemeyin.** Çeviriyi düzeltmek için `overrides.yaml` kullanın.
- Yasal metinler (gizlilik, kullanım koşulları) hukuki açıdan bir uzmanın gözden geçirmesi gereken metinlerdir.
- Yeni bir dil eklemek bu yapıda ayrı bir iştir; gerekirse söyleyin.
