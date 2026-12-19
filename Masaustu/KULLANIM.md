# KULLANIM: masaüstü demosu nasıl çalıştırılır (adım adım)

Bu klasör, `final_project/` paketindeki tek komutluk demoyu programlama bilgisi
gerektirmeden çalıştırmak içindir. Aşağıdaki adımlar Windows için yazılmıştır;
Linux ve macOS için farklar en sonda verilmiştir. İngilizce teknik açıklama
`README.md` dosyasındadır.

Not: Klasör ve dosya adlarında Türkçe karakter yoktur, çünkü depo yalnızca ASCII
yollara izin verir. `Masaustu` = Masaüstü, `KUR` = kur, `DEMO_CALISTIR` = demoyu
çalıştır, `SEKILLER` = şekiller, `BASLA` = başla.

## Başlamadan önce

Elinizde iki düzenden biri vardır:

* **Zip paketi:** `GEO_Final_Project_Masaustu.zip` dosyasını açın (sağ tık, "Tümünü
  ayıkla"). İçinden `GEO_Final_Project_Masaustu` adlı tek bir klasör çıkar; `.bat`
  dosyaları ve `final_project` klasörü bu klasörün içinde yan yanadır.
* **Depo kopyası:** `.bat` dosyaları `Masaustu` klasöründedir, `final_project` ise bir
  üst klasördedir.

Başlatıcılar `final_project` klasörünü iki düzende de kendileri bulur; klasörleri
birbirinden ayırmayın, dosyaları tek tek başka yere taşımayın. Klasör yolunda boşluk
veya parantez olması sorun değildir (örneğin `GEO_Final_Project_Masaustu (1)`).

## Adım 1: Python kurun (bir kez)

1. Tarayıcıda https://www.python.org/downloads/ adresine gidin.
2. **Python 3.12 veya daha yeni** bir sürüm indirin (sarı "Download Python 3.x.y"
   düğmesi). 3.11 ve daha eski sürümler çalışmaz: demonun kullandığı sabitlenmiş
   numpy 2.5.5 ve scipy 1.18.1 paketleri Python 3.12 veya daha yenisini ister.
   Kayıtlı deney ortamı Python 3.13.18 idi.
3. Kurulum penceresinin en altındaki **"Add python.exe to PATH"** kutusunu mutlaka
   işaretleyin, sonra "Install Now" düğmesine basın.
4. Kurulum bitince pencereyi kapatın. Bilgisayarı yeniden başlatmak gerekmez.

Python zaten kuruluysa bu adımı atlayın; `KUR.bat` sürümü kendisi denetler ve
uygun değilse söyler.

## Adım 2: KUR.bat (bir kez, internet gerekir)

1. `KUR.bat` dosyasına **çift tıklayın**. Siyah bir komut penceresi açılır.
2. Pencerede sırayla şu satırlar görünür: `final_project: "..."` (paketin bulunduğu
   yer), `python: ...` (bulunan Python), `creating "...\.venv_demo" ...`,
   `installing: numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2`, ardından pip'in
   indirme satırları (internet hızına göre 1-5 dakika).
3. Başarılı bitişte `versions in .venv_demo:` altında sürümler ve
   `INSTALL DONE. Next: double-click DEMO_CALISTIR.bat (demo) or SEKILLER.bat (figures).`
   satırı görünür; en altta `(exit code 0) Press any key to close this window.`
   yazar. Bir tuşa basıp pencereyi kapatın.

`KUR.bat` yalnızca `.bat` dosyalarının yanına `.venv_demo` adlı bir klasör oluşturur ve
içine üç paketi PyPI'dan indirir. Başka hiçbir şey indirmez ve değiştirmez; torch
kurmaz. Yeniden çalıştırmak zararsızdır (var olan ortamı kullanır).

## Adım 3: DEMO_CALISTIR.bat

Not: Demonun grafik arayüzü yoktur. Siyah komut penceresinde yazan metin demonun
kendisidir; başarılı bitiş `DEMO PASS sha256=...` satırıdır.

1. `DEMO_CALISTIR.bat` dosyasına **çift tıklayın**.
2. Demo birkaç saniye sürer (işlemcide). Beklenen ekran:

```text
final_project: "...\final_project"
python:        "...\.venv_demo\Scripts\python.exe"
command:       python demo\run_demo.py   (OMP_NUM_THREADS=2 PYTHONHASHSEED=0)
----------------------------------------------------------------------
final_project demo root: ...\final_project
inputs: 125 entries verified (24 score tables, 948 arrays)
PASS: freeze identities (configuration, protocol, 6 execution files, 73 src files, data manifest); 18 fits; 90 fit-by-condition group-range checks; 2250 ranking/count populations recomputed with geoml.openset_metrics; 690 seed means; 5 bootstrap intervals reproduced.
PASS: 231 generated table rows found verbatim in paper/source/geo_cnn_paper.md.
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/audit.py
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/figures.py
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/tables.py
Boundary: score tables are taken as given; regenerating them needs the data and checkpoints outside Git.
DEMO PASS sha256=b4a12a071c0e31b22868c2c325813c5225785b5b4df5b4bdd6e3a3444c1a8f9c
----------------------------------------------------------------------
RESULT: demo passed (exit code 0).

(exit code 0) Press any key to close this window.
```

3. Aranacak satır **`DEMO PASS sha256=...`** satırıdır. Bu satır, paketteki girdi
   dosyalarının kayıtlı özetlerle (sha256) birebir aynı olduğunu, denetimin (audit)
   çalıştığını ve çıktısının kayıtlı beklenen çıktıyla bayt bayt aynı olduğunu gösterir.
   Demo eğitim yapmaz, veri üretmez, internete bağlanmaz; yöntemin iyi çalıştığını da
   kanıtlamaz, yalnızca kayıtların birbiriyle tutarlı olduğunu gösterir.

## Adım 4 (isteğe bağlı): SEKILLER.bat

`SEKILLER.bat` aynı demoyu `--figures` seçeneğiyle çalıştırır: 12 PNG şekli
`final_project\demo\out_figures\` klasörüne yeniden üretir ve kayıtlı özetlerle
karşılaştırır. Beklenen son satırlar:

* `FIGURES PASS 12/12 identical to the recorded sha256` (aynı matplotlib sürümünde), veya
* `FIGURES PASS WITH TOOLCHAIN DIFFERENCES: ...` ve şekil başına
  `regenerated, hash differs (toolchain)`: PNG baytları farklı ama görüntü boyutu aynı.
  Bu durum gizlenmez, açıkça yazılır; `final_project\figures\` içindeki kayıtlı PNG'ler
  referans olarak kalır.

## Başarısız olursa

Pencerenin sonundaki `(exit code N)` satırına bakın:

| Görünen | Anlamı | Yapılacak |
|---|---|---|
| `ERROR: final_project was not found.` (exit code 2) | `.bat` dosyaları `final_project` klasörünü yanında veya bir üst klasörde bulamadı. | Zip'i yeniden açın; `.bat` dosyalarını klasörden dışarı taşımayın. |
| `ERROR: no Python 3.12 or newer was found` (KUR, exit code 3) | Python kurulu değil, PATH'e eklenmemiş veya 3.11 ya da daha eski. | Adım 1'i yineleyin; kurulumda "Add python.exe to PATH" işaretli olsun. Gerekirse bilgisayarı yeniden başlatın. |
| `ERROR: could not create the virtual environment` (KUR, exit code 4) | Python kurulumu eksik. | Python'u python.org kurucusuyla yeniden kurun. |
| `ERROR: pip install failed` (KUR, exit code 5) | İnternet yok veya PyPI erişimi engelli. | Bağlantıyı denetleyip `KUR.bat` dosyasını yeniden çalıştırın. |
| `ERROR: the demo environment ... does not exist` (exit code 3) | `KUR.bat` henüz çalıştırılmamış. | Önce `KUR.bat`, sonra `DEMO_CALISTIR.bat`. |
| `missing dependency: ...` (exit code 4) | `.venv_demo` içinde paketler eksik. | `KUR.bat` dosyasını yeniden çalıştırın. |
| `INPUT MISMATCH` ve dosya yolları (exit code 2) | Paketteki bir dosya kayıtlı özetle uyuşmuyor (örneğin bir düzenleyiciyle yeniden kaydedilmiş, satır sonları değişmiş). | Zip'i temiz bir klasöre yeniden açın. Dosyaları düzenlemeyin. |
| `OUTPUT MISMATCH: line N` veya `DEMO FAIL: action exited N` (exit code 3) | Denetim çalıştı ama çıktısı kayıtlı çıktıdan farklı. | Pencerede yazılan farkı (`---`/`+++` ile başlayan satırlar) ve `final_project\demo\last_run_stdout.txt`, `last_run_stderr.txt` dosyalarını saklayın; yedek anlatım `final_project\demo\fallback\README.md` dosyasındadır. 19 Aralık 2026'dan önce indirilen zip'te bu hata Windows'ta her zaman çıkıyordu (yol ayırıcı `\` farkı); güncel zip'i kullanın. |

Hiçbir durumda `final_project` içindeki dosyaları elle düzeltmeyin; demo, dosyaların
değişmediğini kanıtlamak için vardır. Canlı demo çalışmazsa gösterilecekler
`final_project\demo\fallback\README.md` dosyasında yazılıdır: kayıtlı beklenen çıktı
(`final_project\demo\expected_output.txt`) ve kayıtlı şekiller
(`final_project\figures\`). Pakette video yoktur.

## Makale ve sonuçlar nerede

| Ne | Nerede |
|---|---|
| IEEE iki sütunlu makale | `final_project\paper\paper.pdf` (Word: `paper.docx`) |
| Tam el yazması | `final_project\paper\full_manuscript.pdf` (`full_manuscript.docx`) |
| Makale kaynakları, tablolar, şekiller | `final_project\paper\source\` (açıklama: `README_SOURCE.md`) |
| Tohum bazlı sonuçlar, skor tabloları, dondurma kayıtları | `final_project\results\raw_seed_outputs\geo_pub_1\`, `geo_pub_2\`, `cpu_delivery_2026-11-04\` |
| Makaledeki tablolar | `final_project\results\raw_seed_outputs\geo_pub_1\tables.md`, `geo_pub_2\tables.md` |
| Şekiller | `final_project\figures\` |
| Paket açıklaması, ortam, sınırlar | `final_project\README.md`, `environment.yml`, `FAILURES_AND_LIMITATIONS.md` (İngilizce) |

Pakette model ağırlıkları, FIOT verisi ve benzetim verisi yoktur; nedenleri
`final_project\README.md` Bölüm 9'da yazılıdır.

## Linux ve macOS

Aynı adımlar, `.sh` dosyalarıyla. Bir terminal açın, bu klasöre gelin ve:

```bash
bash kur.sh             # bir kez; Python 3.12+ ister (python3), .venv_demo oluşturur, üç paketi kurar
bash demo_calistir.sh   # demo; sonda "DEMO PASS sha256=..." ve "RESULT: demo passed (exit code 0)."
bash sekiller.sh        # şekiller
```

Debian/Ubuntu'da `kur.sh` sanal ortam oluşturamazsa `sudo apt install python3-venv`
gerekir. macOS'ta python.org kurucusu veya Homebrew'daki `python@3.12` ve üstü uygundur.
