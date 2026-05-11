import cv2
import numpy as np
import tensorflow as tf
import json
import base64 # Fotoğrafı ekranda göstermek için eklendi
from flask import Flask, request, render_template

app = Flask(__name__)

print("Web sunucusu hazırlanıyor, yapay zeka belleğe alınıyor...")
model = tf.keras.models.load_model("meyve_tanima_modeli.h5")

with open("siniflar.json", "r", encoding="utf-8") as f:
    siniflar = json.load(f)

# TAHMİN SAYACI: Hangi meyveden kaç tane bulunduğunu tutan sözlük
# Başlangıçta hepsini 0 olarak ayarlıyoruz
meyve_sayaclari = {isim: 0 for isim in siniflar.values()}

@app.route('/', methods=['GET'])
def index():
    toplam_tespit = sum(meyve_sayaclari.values())
    return render_template('index.html', tahmin_sonucu=None, yuklenen_resim=None, sayaclar=meyve_sayaclari, toplam=toplam_tespit)

@app.route('/', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return render_template('index.html', hata="Dosya yüklenmedi!", sayaclar=meyve_sayaclari, toplam=sum(meyve_sayaclari.values()))
    
    file = request.files['file']
    if file.filename == '':
        return render_template('index.html', hata="Dosya seçilmedi!", sayaclar=meyve_sayaclari, toplam=sum(meyve_sayaclari.values()))
        
    if file:
        try:
            filestr = file.read()
            encoded_img = base64.b64encode(filestr).decode('utf-8')
            resim_data_url = f"data:{file.mimetype};base64,{encoded_img}"

            npimg = np.frombuffer(filestr, np.uint8)
            img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, (224, 224))
            img_array = np.expand_dims(img, axis=0) / 255.0
            
            tahminler = model.predict(img_array, verbose=0)
            en_yuksek_index = np.argmax(tahminler)
            guven_skoru = tahminler[0][en_yuksek_index]
            
            meyve_adi = siniflar[str(en_yuksek_index)]
            sonuc_metni = f"{meyve_adi} (%{int(guven_skoru * 100)})"
            
            if guven_skoru > 0.60:
                meyve_sayaclari[meyve_adi] += 1
            
            # Güncel toplamı hesapla
            toplam_tespit = sum(meyve_sayaclari.values())
            
            return render_template('index.html', 
                                   tahmin_sonucu=sonuc_metni, 
                                   yuklenen_resim=resim_data_url, 
                                   sayaclar=meyve_sayaclari,
                                   toplam=toplam_tespit)
        
        except Exception as e:
            return render_template('index.html', hata=f"Hata: {str(e)}", sayaclar=meyve_sayaclari, toplam=sum(meyve_sayaclari.values()))

if __name__ == '__main__':
    app.run(debug=True, port=5000)