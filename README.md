# E-Ticaret ve Lojistik Yönetim Sistemi

Hitit Üniversitesi – Bilgisayar Mühendisliği Bölümü

Nesne Yönelimli Programlama Dersi Projesi

## Ekip Bilgileri

- **Ekip Adı:** Toplam GNO 1.1
- **Ekip No:** 28
- **Proje Konusu:** E-Ticaret ve Lojistik Yönetim Sistemi

## Ekip Üyeleri

| Öğrenci | Sorumlu Modül |
|---|---|
| Naufal Daffa | Modül 1 – Depo ve Stok Yönetimi |
| [Babajan Yalkapov | Modül 2 - Siparis Yonetimi|
| [Öğrenci 3] | Modül 3 |
| [Öğrenci 4] | Modül 4 |

## Kurulum ve Bağımlılıklar

Kullanılan harici Python kütüphaneleri:

- `graphviz` – Depo ve stok görselleştirme
- `pytest` – Birim testleri

Gerekli kütüphanelerin kurulması:

```bash
python -m venv .venv
```

Sanal ortamın etkinleştirilmesi:

**Windows:**

```powershell
.venv\Scripts\activate
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

**Fish Shell:**

```fish
source .venv/bin/activate.fish
```

Bağımlılıkların yüklenmesi:

```bash
pip install -r requirements.txt
```

Graphviz ile grafik oluşturmak için Graphviz sistem uygulamasının da kurulu olması gerekmektedir.

## Projenin Çalıştırılması

Tüm komutlar projenin ana dizininde çalıştırılmalıdır.

### Ana Uygulama (Entegrasyon)

```bash
python main.py
```

### Modül Demoları

Modül 1:

```bash
python -m app.modules.depo_yonetim_modulu.demo
```

### Birim Testleri

Tüm testlerin çalıştırılması:

```bash
python -m pytest tests/ -v
```

Modül 1 testlerinin çalıştırılması:

```bash
python -m pytest tests/test_module_1.py -v
```

## Modüller ve Öğrenci Katkıları

### Modül 1 – Depo ve Stok Yönetimi

**Geliştirici:** Naufal Daffa

Modülün temel özellikleri:

- Ürün ve stok yönetimi
- Stok ekleme ve çıkarma
- Depolama konumu yönetimi
- Depo kapasitesi ve doluluk oranı hesaplama
- SKU ile ürün arama
- Stok raporu oluşturma
- Graphviz ile depo görselleştirme

**Yazılan dosyalar ve sınıflar:**

| Dosya | Sınıflar / İçerik |
|---|---|
| `base.py` | StockItemBase, ItemStatus |
| `implementations.py` | StandardItem, FragileItem, ColdChainItem, StorageLocation ve ilgili Enum sınıfları |
| `repository.py` | WarehouseRepository, WarehouseService |
| `demo.py` | Modülün örnek kullanım senaryoları |
| `__init__.py` | Paket yapılandırması |
| `test_module_1.py` | Birim testleri |
| `main.py` | Modül 1 entegrasyonu |

### Modül 2

**Geliştirici:** [Babajan Yalkapov]

### Modül 3

**Geliştirici:** [Ad Soyad]

### Modül 4

**Geliştirici:** [Ad Soyad]
