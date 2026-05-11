import os
import shutil

# Ekran görüntüsündeki gerçek dosya yolların (Ters slash'ların hata vermemesi için başa 'r' eklendi)
kaynak_dizin = r"C:\Users\Administrator\Downloads\Compressed\archive\fruits-360_100x100\fruits-360"
hedef_dizin = r"C:\Users\Administrator\Desktop\Vision\Meyve_Veriseti"

# İngilizce klasör isimleri versiyona göre değişebildiği için sadece anahtar kelimeleri aratıyoruz
aranan_meyveler = {
    "Elma": "apple",
    "Armut": "pear",
    "Muz": "banana",
    "Cilek": "strawberry",
    "Kiraz": "cherry",
    "Uzum": "grape",
    "Portakal": "orange",
    "Limon": "lemon",
    "Ananas": "pineapple",
    "Kivi": "kiwi",
    "Nar": "pomegranate"
}

# Ekran görüntünde Validation klasörü de var, onu da dahil ediyoruz
modlar = ["Training", "Test", "Validation"]

print("Veri ayıklama işlemi başlıyor, bu biraz sürebilir...\n")

for mod in modlar:
    kaynak_mod_yolu = os.path.join(kaynak_dizin, mod)
    
    # Eğer o mod (Training/Test vb.) yoksa atla
    if not os.path.exists(kaynak_mod_yolu):
        continue
        
    # Sadece klasörleri listele
    mevcut_klasorler = [d for d in os.listdir(kaynak_mod_yolu) if os.path.isdir(os.path.join(kaynak_mod_yolu, d))]
    
    for tr_isim, ing_anahtar in aranan_meyveler.items():
        # İçinde aradığımız kelime geçen ilk klasörü otomatik bul (Büyük/küçük harf duyarsız)
        eslesen_klasor = next((k for k in mevcut_klasorler if ing_anahtar in k.lower()), None)
        
        if eslesen_klasor:
            kaynak_yol = os.path.join(kaynak_mod_yolu, eslesen_klasor)
            hedef_yol = os.path.join(hedef_dizin, mod, tr_isim)
            
            # Hedef klasörü oluştur
            os.makedirs(hedef_yol, exist_ok=True)
            
            # Fotoğrafları kopyala
            dosyalar = os.listdir(kaynak_yol)
            kopyalanan_sayi = 0
            for dosya in dosyalar:
                if dosya.lower().endswith(('.png', '.jpg', '.jpeg')):
                    tam_kaynak = os.path.join(kaynak_yol, dosya)
                    tam_hedef = os.path.join(hedef_yol, dosya)
                    
                    # Dosya zaten kopyalanmışsa üzerine yazma (hata almamak için)
                    if not os.path.exists(tam_hedef):
                        shutil.copy2(tam_kaynak, tam_hedef)
                    kopyalanan_sayi += 1
                    
            print(f"[{mod}] {tr_isim} ({eslesen_klasor} klasöründen {kopyalanan_sayi} fotoğraf) kopyalandı.")
        else:
            print(f"UYARI: [{mod}] içinde '{ing_anahtar}' kelimesini içeren bir klasör bulunamadı!")

print("\nHarika! Veri seti başarıyla ayıklandı ve eğitime hazır!")