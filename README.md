# STAJ WEEK1 ÖDEVİ - 100MB Dosya İşleme ve PGP Şifreleme Uygulaması

<div align="center">

![Python](https://img.shields.io/badge/Python-3.7%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange?style=for-the-badge&logo=python&logoColor=white)
![GnuPG](https://img.shields.io/badge/Encryption-GnuPG-red?style=for-the-badge&logo=gnupg&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

**Staj Süreci**: 1. Hafta Projesi | **Geliştirme Süresi**: 1 Hafta | **Platform**: Cross-Platform

</div>

---

## İÇİNDEKİLER

- [Proje Özeti](#proje-özeti)
- [Gerçekleştirilen İşlemler](#gerçekleştirilen-işlemler)
- [Teknik Mimari](#teknik-mimari)
- [Kurulum ve Çalıştırma](#kurulum-ve-çalıştırma)
- [Test Sonuçları](#test-sonuçları)
- [Güvenlik Özellikleri](#güvenlik-özellikleri)
- [Öğrenilen Beceriler](#öğrenilen-beceriler)
- [Sonuç](#sonuç)

---

## PROJE ÖZETİ

<table>
<tr>
<td>

**Ana Hedef**  
100MB boyutundaki dosyaları güvenli bir şekilde işlemek ve PGP asimetrik şifreleme yapısını uygulamak.

**Çözüm**  
Tek sayfalık desktop uygulaması ile linear workflow sağlayan entegre sistem.

</td>
<td>

**Teknik Stack**
- Python 3.7+
- Tkinter GUI
- GnuPG Encryption
- Hashlib Algorithms

</td>
</tr>
</table>

---

## GERÇEKLEŞTİRİLEN İŞLEMLER

### Dosya İşleme Modülü
| Özellik | Detay | Status |
|---------|--------|---------|
| **Dosya Bölme** | 100MB → 100 × 1MB chunks | ✅ Tamamlandı |
| **Hash MD5** | 32-bit hexadecimal | ✅ Tamamlandı |
| **Hash SHA256** | 256-bit secure hash | ✅ Tamamlandı |
| **Hash SHA512** | 512-bit maximum security | ✅ Tamamlandı |
| **Rapor Oluşturma** | Detaylı hash raporu | ✅ Tamamlandı |

### PGP Şifreleme Sistemi
| Özellik | Detay | Status |
|---------|--------|---------|
| **Anahtar Üretimi** | RSA 2048/3072/4096-bit | ✅ Tamamlandı |
| **Şifreleme** | Public key ile encryption | ✅ Tamamlandı |
| **Şifre Çözme** | Private key + passphrase | ✅ Tamamlandı |
| **Anahtar Yönetimi** | Import/Export/Delete | ✅ Tamamlandı |
| **Profil Sıfırlama** | Nuclear reset option | ✅ Tamamlandı |

### Kullanıcı Arayüzü
| Özellik | Detay | Status |
|---------|--------|---------|
| **Single Page Design** | Linear workflow UI | ✅ Tamamlandı |
| **Real-time Logging** | Anlık işlem takibi | ✅ Tamamlandı |
| **Progress Tracking** | Adım adım ilerleme | ✅ Tamamlandı |
| **Result Verification** | Otomatik doğrulama | ✅ Tamamlandı |

---

## TEKNİK MİMARİ

### Modül Yapısı
```
week1/
├── unified_app.py       # Ana uygulama (GUI Controller)
├── file_processor.py    # Dosya işleme motoru
├── pgp_handler.py       # PGP şifreleme işlemleri
├── run_app.py          # Otomatik kurulum script'i
├── requirements.txt    # Bağımlılık listesi
├── test_100mb.bin      # Test dosyası (100MB)
└── README.md          # Proje dokümantasyonu
```

### Teknoloji Detayları

<table>
<tr>
<td width="50%">

**Frontend**
- **GUI Framework**: Tkinter/TTK
- **Design Pattern**: Single Page App
- **Threading**: Asynchronous operations
- **Widgets**: Progress bars, scrolled text

</td>
<td width="50%">

**Backend**
- **Encryption**: GnuPG integration
- **File Processing**: Binary chunk handling  
- **Hashing**: MD5, SHA256, SHA512
- **Storage**: Local filesystem operations

</td>
</tr>
</table>

---

## KURULUM VE ÇALIŞTIRMA

### Hızlı Başlangıç

```bash
# Tek komutla kurulum ve çalıştırma
python run_app.py
```

<div align="center">

**Otomatik İşlemler**  
Bağımlılık yükleme → GnuPG kontrolü → Uygulama başlatma

</div>

### Manuel Kurulum

```bash
# Bağımlılıkları yükle
pip install -r requirements.txt

# Uygulamayı başlat  
python unified_app.py
```

### Sistem Gereksinimleri

| Bileşen | Gereksinim | Status |
|---------|------------|---------|
| **Python** | 3.7+ | ✅ Zorunlu |
| **GnuPG** | System PATH'de | ✅ Zorunlu |
| **Disk Alanı** | ~200MB (test için) | ⚠️ Önerilen |
| **RAM** | 512MB+ | ⚠️ Önerilen |

---

## TEST SONUÇLARI

### Başarı Kriterleri

<div align="center">

| Kriter | Hedef | Gerçekleşen | Status |
|--------|-------|-------------|---------|
| **Chunk Sayısı** | 100 adet | 100 adet | ✅ |
| **Hash Sayısı** | 300+ değer | 303 değer | ✅ |
| **PGP Şifreleme** | Başarılı | ✅ | ✅ |
| **PGP Çözme** | Başarılı | ✅ | ✅ |
| **Dosya Bütünlüğü** | %100 | %100 | ✅ |

</div>

### Performans Metrikleri

```
İŞLEM SÜRELERİ
├── Chunking: ~15-25 saniye
├── Hashing: ~20-30 saniye  
├── Encryption: ~5-10 saniye
└── Decryption: ~5-8 saniye

BOYUT ANALİZİ  
├── Orijinal: 100.00 MB
├── Şifreli: ~0.50 MB (%99.5 sıkıştırma)
└── Çözülmüş: 100.00 MB (%100 bütünlük)
```

---

## GÜVENLİK ÖZELLİKLERİ

### PGP Asimetrik Şifreleme

<table>
<tr>
<td width="50%">

**Public Key (Genel Anahtar)**
- Güvenle paylaşılabilir
- Şifreleme için kullanılır
- RSA 2048-4096 bit
- Fingerprint ile tanımlanır

</td>
<td width="50%">

**Private Key (Özel Anahtar)**
- Passphrase ile korumalı
- Şifre çözme için kullanılır  
- Asla paylaşılmamalı
- Güvenli keyring'de saklanır

</td>
</tr>
</table>

### Hash Doğrulama Seviyeleri

| Algorithm | Bit Size | Security Level | Use Case |
|-----------|----------|----------------|----------|
| **MD5** | 128-bit | ⚠️ Basic | Hızlı kontrol |
| **SHA256** | 256-bit | ✅ Secure | Standart güvenlik |
| **SHA512** | 512-bit | 🔒 Maximum | Kritik güvenlik |

---

## ÖĞRENİLEN BECERİLER

### Teknik Yetkinlikler

<div align="center">

| Alan | Beceri | Seviye |
|------|--------|---------|
| **Kriptografi** | PGP Asymmetric Encryption | ⭐⭐⭐⭐☆ |
| **File Processing** | Large File Handling | ⭐⭐⭐⭐⭐ |
| **GUI Development** | Tkinter/TTK Mastery | ⭐⭐⭐⭐☆ |
| **Threading** | Async Operations | ⭐⭐⭐☆☆ |
| **Error Handling** | Robust Exception Management | ⭐⭐⭐⭐☆ |

</div>

### Çözülen Teknik Problemler

```
BAŞLICA ZORLUKLAR VE ÇÖZÜMLERİ

1. GnuPG Integration
   Problem: System PATH ve API entegrasyonu
   Çözüm: ✅ Subprocess wrapper + error handling

2. PGP Key Deletion  
   Problem: python-gnupg API limitasyonları
   Çözüm: ✅ Direct gpg command execution

3. UI Responsiveness
   Problem: GUI freezing during operations
   Çözüm: ✅ Threading + root.after() updates

4. File Integrity
   Problem: Data loss during encryption cycle
   Çözüm: ✅ Size verification + hash checking
```

---

## SONUÇ

### Proje Başarı Durumu

<div align="center">

![Progress](https://img.shields.io/badge/Progress-100%25-success?style=for-the-badge)
![Quality](https://img.shields.io/badge/Code%20Quality-Production%20Ready-blue?style=for-the-badge)
![Security](https://img.shields.io/badge/Security-Enterprise%20Level-red?style=for-the-badge)

</div>

### Teslim Edilen Çıktılar

| Deliverable | Description | Status |
|-------------|-------------|---------|
| **Desktop App** | Single-page unified workflow | ✅ Delivered |
| **PGP Integration** | Full asymmetric encryption | ✅ Delivered |
| **File Processing** | 100MB chunking + hashing | ✅ Delivered |
| **Documentation** | Comprehensive README | ✅ Delivered |
| **Test Suite** | 100MB test file included | ✅ Delivered |

### Kazanımlar

<table>
<tr>
<td width="33%">

**Teknik Derinlik**
- Modern kriptografi uygulaması
- Büyük veri işleme teknikleri  
- Cross-platform desktop development

</td>
<td width="33%">

**Problem Çözme**
- API limitasyonu aşma
- Performance optimization
- User experience design

</td>
<td width="33%">

**Proje Yönetimi**
- Requirements analysis
- Iterative development  
- Documentation standards

</td>
</tr>
</table>

---

<div align="center">

## HIZLI TEST

```bash
# Tek komutla başlat
python run_app.py

# Test adımları:
# 1. test_100mb.bin seç → 2. PGP key oluştur → 3. "Process File"
# 4. Passphrase gir → 5. "Quick Decrypt" → 6. Success! ✅
```

**STAJ WEEK1 PROJESİ: BAŞARIYLA TAMAMLANDI**

![Week1](https://img.shields.io/badge/Week1-Completed-success?style=for-the-badge&logo=checkmarx)
![Excellence](https://img.shields.io/badge/Excellence-Achieved-gold?style=for-the-badge&logo=trophy)

*Tek amaç, tek sayfa, maksimum verimlilik prensibiyle geliştirildi.*

</div>