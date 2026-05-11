import os
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D
from tensorflow.keras.models import Model
import json

# 1. Dosya Yolları
base_dir = r"C:\Users\Administrator\Desktop\Vision\Meyve_Veriseti"
train_dir = os.path.join(base_dir, "Training")
test_dir = os.path.join(base_dir, "Test")

# 2. Görüntü Ön İşleme ve Çoğaltma (Data Augmentation)
# Modeli ezberden kurtarmak için resimleri biraz çevirip, yakınlaştırıp eğitiyoruz
train_datagen = ImageDataGenerator(
    rescale=1./255,          # Pikselleri 0-1 arasına sıkıştırır (Model daha hızlı öğrenir)
    rotation_range=20,       # 20 derece sağa sola döndür
    width_shift_range=0.2,   # Kaydır
    height_shift_range=0.2,
    horizontal_flip=True     # Yatayda ters çevir
)

test_datagen = ImageDataGenerator(rescale=1./255) # Test verisini sadece sıkıştır, oynama yapma

# Verileri klasörlerden okuma
print("\nEğitim verileri yükleniyor...")
train_generator = train_datagen.flow_from_directory(
    train_dir,
    target_size=(224, 224), # MobileNetV2'nin sevdiği boyut
    batch_size=32,          # Her seferinde 32 fotoğraf göster
    class_mode='categorical'
)

print("\nTest verileri yükleniyor...")
validation_generator = test_datagen.flow_from_directory(
    test_dir,
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical'
)

# 3. Model Mimarisini Kurma (Transfer Learning)
print("\nGoogle MobileNetV2 modeli indiriliyor (Sadece ilk seferde olur)...")
base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
base_model.trainable = False # Önceden öğrenilmiş bilgileri kilitle, bozulmasın

# Kendi meyvelerimiz için modelin sonunu değiştiriyoruz
x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dense(128, activation='relu')(x)
predictions = Dense(11, activation='softmax')(x) # 11 adet meyve sınıfımız var!

model = Model(inputs=base_model.input, outputs=predictions)

# Modeli derleme
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# 4. Modeli Eğitme
print("\n🚀 EĞİTİM BAŞLIYOR! (Her Epoch sonunda doğruluk oranını göreceksin)\n")
history = model.fit(
    train_generator,
    epochs=100, # Kısıtlı süremiz var, Transfer Learning sayesinde 5 tur fazlasıyla yetecektir
    validation_data=validation_generator
)

# 5. Modeli ve Sınıf İsimlerini Kaydetme
model.save("meyve_tanima_modeli.h5")
print("\n✅ Harika! Model eğitildi ve 'meyve_tanima_modeli.h5' olarak kaydedildi.")

# Hangi tahminin hangi meyveye denk geldiğini unutmamak için bir sözlük kaydediyoruz
class_indices = train_generator.class_indices
labels = {v: k for k, v in class_indices.items()} # Tersine çeviriyoruz (Örn: 0: Elma, 1: Armut)

with open("siniflar.json", "w", encoding="utf-8") as f:
    json.dump(labels, f, ensure_ascii=False)
    
print("✅ Sınıf isimleri 'siniflar.json' dosyasına kaydedildi. Artık canlı teste geçebiliriz!")