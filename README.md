# PDF Document Summarizer

Bu proje, Flask tabanlı bir web uygulaması ile Ollama üzerinden çalışan yerel **LLaMA 3** yapay zekâ modelini kullanarak
PDF ve Word belgelerinin metinlerini işleyen bir uygulamadır.

Uygulama iki ana bileşenden oluşur:
- Flask tabanlı web uygulaması
- Ollama üzerinde çalışan yerel yapay zekâ servisi

📌 Yapay zekâ servisi arka planda çalışırken, web uygulaması bu servisi kullanarak metin işleme görevlerini gerçekleştirir.

---

## 🚀 Özellikler

- PDF (.pdf) ve Word (.docx) dosyası yükleme
- Web arayüzü üzerinden kullanım
- Flask tabanlı backend mimarisi

---

## 🛠 Mimari

Tarayıcı  
↓  
Flask Web Uygulaması (`python3 app.py`)  
↓  
Ollama Server (LLaMA 3 modeli)

---

## ⚙️ Kurulum ve Çalıştırma

### 1️⃣ Depoyu klonla
```bash
git clone https://github.com/nihalokumus/pdf-doc-summarizer.git
cd pdf-doc-summarizer
