from fastapi import FastAPI, UploadFile, File, HTTPException
import os
import sys
import shutil

## @anchor backend_main_doxygen
#  @file main.py
#  @brief Görüntü ve Video Sahtecilik Tespiti API Yönetim Merkezi.
#  @details Bu modül, FastAPI kullanarak Frontend (React) üzerinden gelen adli analiz 
#  isteklerini karşılar. Dosya türüne göre geleneksel bilgisayarlı görü algoritmalarını 
#  veya derin öğrenme (yapay zeka) modellerini tetikler.
#  @author Dönem Projesi Ekibi
#  @date 2026-05-29

# Windows multiprocessing (çoklu işlem) yol hatasını önlemek için 
# projenin ana klasörünü Python'ın arama dizinine zorunlu olarak ekliyoruz.
ana_dizin = os.path.dirname(os.path.abspath(__file__))
if ana_dizin not in sys.path:
    sys.path.insert(0, ana_dizin)

# Şimdi güvenle importlarımızı yapabiliriz
from analiz import ozellik_cikar
from yapay_zeka import ai_analiz_et
from video_analiz import videoyu_analiz_et

## @brief FastAPI uygulama nesnesi tanımı.
app = FastAPI(title="Görüntü ve Video Sahtecilik Tespiti API'si")

## @brief Sistem tarafından desteklenen adli resim formatları uzantı kümesi.
IMAGE_EXTENSIONS = {"jpeg", "jpg", "png", "gif"}

## @brief Sistem tarafından desteklenen adli video formatları uzantı kümesi.
VIDEO_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}

@app.get("/")
def ana_sayfa():
    """
    @brief Sunucu durum kontrolü (Health Check) rotası.
    @details API'nin ayakta ve istek almaya hazır olup olmadığını doğrulamak amacıyla kullanılır.
    @return dict Sunucu aktif durum mesajı.
    """
    return {"mesaj": "Sunucu Aktif. Resim ve Video Analiz Kapıları Hazır!"}

@app.post("/analiz-et/")
async def analiz_et(file: UploadFile = File(...)):
    """
    @brief Yüklenen medya dosyasını analiz eden ana API rotası (Endpoint).
    @details Bu fonksiyon, User Story-1, User Story-2 ve User Story-3 gereksinimlerini 
    arka plandaki modülleri çağırarak tek bir konsensüs raporunda birleştirir.
    
    Çalışma Adımları:
    - 1. Gelen dosyanın uzantısını kontrol eder.
    - 2. Dosya resim ise:
        - analiz.py -> ozellik_cikar() [SIFT, SURF, AKAZE, ORB] fonksiyonunu çağırır.
        - yapay_zeka.py -> ai_analiz_et() [CNN, LSTM] fonksiyonunu çağırır.
    - 3. Dosya video ise:
        - Geçici bir video dosyası oluşturur ve video_analiz.py -> videoyu_analiz_et() fonksiyonuna gönderir.
    
    @async
    @param[in] file Analiz edilmek üzere gönderilen çok parçalı (multipart/form-data) resim veya video dosyası.
    @return dict Dosya türünü, adını ve adli analiz algoritmalarının sonuçlarını içeren JSON nesnesi.
    @exception HTTPException 400 - Desteklenmeyen dosya formatı hatası.
    @see ozellik_cikar
    @see ai_analiz_et
    @see videoyu_analiz_et
    """
    uzanti = file.filename.split(".")[-1].lower()

    # 1. DOSYA TÜRÜ RESİM İSE (User Story-1 & User Story-2 & User Story-3)
    if uzanti in IMAGE_EXTENSIONS:
        icerik = await file.read()
        
        # Geleneksel Bilgisayarlı Görü Algoritmaları Analizi (SIFT, SURF, AKAZE, ORB)
        geleneksel_sonuc = ozellik_cikar(icerik)
        
        # Derin Öğrenme / Yapay Zeka Analizi (CNN, LSTM)
        ai_sonuc = ai_analiz_et(icerik)

        return {
            "dosya_turu": "Resim",
            "dosya_adi": file.filename,
            "analiz_sonuclari": {
                "geleneksel_goru_detaylari": geleneksel_sonuc,
                "derin_ogrenme_ai_detaylari": ai_sonuc
            }
        }

    # 2. DOSYA TÜRÜ VİDEO İSE (Video Zaman Serisi Analizi)
    elif uzanti in VIDEO_EXTENSIONS:
        gecici_video_yolu = f"gecici_{file.filename}"
        with open(gecici_video_yolu, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            # Video karelerini ayrıştırıp hibrit motoru çalıştıran fonksiyonu çağır
            video_raporu = videoyu_analiz_et(gecici_video_yolu)
        finally:
            # İşlem bittiğinde yerel sunucuda şişme olmaması için geçici dosyayı temizle
            if os.path.exists(gecici_video_yolu):
                os.remove(gecici_video_yolu)

        return {
            "dosya_turu": "Video",
            "dosya_adi": file.filename,
            "analiz_sonuclari": video_raporu
        }

    else:
        raise HTTPException(
            status_code=400, 
            detail="Desteklenmeyen dosya formatı!"
        )


from fastapi.middleware.cors import CORSMiddleware

# Kişi B'nin (Frontend) sorunsuz bağlanabilmesi için CORS ayarlarını açıyoruz
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Her yerden gelen tarayıcı bağlantılarına izin ver
    allow_credentials=True,
    allow_methods=["*"],  # Tüm HTTP istek türlerine (POST, GET vb.) izin ver
    allow_headers=["*"],
)


# Windows üzerinde multiprocessing sisteminin çökmesini önleyen ana güvenli kapı
if __name__ == "__main__":
    import uvicorn
    import multiprocessing
    
    # Windows için çoklu işlem desteğini garanti altına alıyoruz
    multiprocessing.freeze_support() 
    
    # Uvicorn sunucusunu yerel adreste (localhost) 8000 portunda başlat
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)