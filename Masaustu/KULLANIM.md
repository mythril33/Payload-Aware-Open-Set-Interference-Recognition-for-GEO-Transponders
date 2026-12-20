# KULLANIM: masaüstü demosu nasıl çalıştırılır (adım adım)

Bu klasör, `final_project/` paketindeki tek komutluk demoyu programlama bilgisi
gerektirmeden çalıştırmak içindir. Aşağıdaki adımlar Windows için yazılmıştır;
Linux ve macOS için farklar en sonda verilmiştir. İngilizce teknik açıklama
`README.md` dosyasındadır.

Not: Klasör ve dosya adlarında Türkçe karakter yoktur, çünkü depo yalnızca ASCII
yollara izin verir. `Masaustu` = Masaüstü, `KUR` = kur, `DEMO_CALISTIR` = demoyu
çalıştır, `SEKILLER` = şekiller, `PANO` = pano (eğitim panosu), `SIMULATOR` = simülatör,
`BASLA` = başla.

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
2. **64-bit Python 3.13** indirin: sayfadaki sarı düğme en yeni sürümü verir, onu
   değil https://www.python.org/downloads/windows/ sayfasından "Python 3.13.x"
   altındaki **"Windows installer (64-bit)"** bağlantısını kullanın. Neden 3.13:
   demo için Python 3.12 veya daha yenisi yeter (numpy 2.5.5 ve scipy 1.18.1 bunu
   ister; 3.11 ve eskisi çalışmaz), ama pano için streamlit'in bağımlılığı olan
   pyarrow yalnızca 64-bit Python 3.12, 3.13 ve 3.14 için hazır Windows paketi
   yayımlıyor (PyPI, 20 Aralık 2026). Daha yeni bir Python'da (örneğin 3.15) ya da
   32-bit Python'da pip pyarrow'u kaynaktan derlemeye çalışır ve "Failed building
   wheel for pyarrow" / "CMAKE_C_COMPILER not set" hatasıyla durur. Kayıtlı deney
   ortamı Python 3.13.18 idi. Birden fazla Python kurulu olabilir; `KUR.bat` önce
   `py -3.13`, `py -3.12`, `py -3.14` dener, yoksa en yeni Python'u alır.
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
   indirme satırları (internet hızına göre 1-5 dakika), sonra ikinci bir kurulum:
   `installing: streamlit==1.65.0   (dashboard, PANO.bat; numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 restated so pip keeps them; prebuilt wheels only)`
   ve yine pip satırları (demo paketlerinin sürümleri aynı komutta yinelenir; bu adım onları değiştiremez)
   (streamlit'in bağımlılıkları pandas, pyarrow, altair, protobuf vb. ile birlikte gelir; yalnızca
   hazır paketler kurulur, kaynaktan derleme denenmez). `.venv_demo` içindeki Python 64-bit
   3.12–3.14 değilse bu adım atlanır: `skipping: streamlit==1.65.0 (this Python has no prebuilt pyarrow wheels; ...)`.
3. Başarılı bitişte `versions in .venv_demo:` altında sürümler (python, numpy, scipy,
   matplotlib, streamlit) ve
   `INSTALL DONE. Next: double-click DEMO_CALISTIR.bat (demo), SEKILLER.bat (figures) or PANO.bat (dashboard).`
   satırı görünür; en altta `(exit code 0) Press any key to close this window.`
   yazar. Bir tuşa basıp pencereyi kapatın.

Yalnızca ikinci kurulum (streamlit) başarısız olur ya da atlanırsa pencere
`WARNING: pip install of streamlit==1.65.0 failed. ...` ya da
`WARNING: the dashboard packages were NOT installed. ...` uyarısıyla ve `(exit code 6)`
ile biter. Bu durumda demo ve şekiller (`DEMO_CALISTIR.bat`, `SEKILLER.bat`) çalışır,
yalnızca pano (`PANO.bat`) çalışmaz. En sık neden, `.venv_demo` içindeki Python'un
64-bit 3.12–3.14 olmaması (örneğin 3.15 ya da 32-bit): Adım 1'deki gibi 64-bit Python 3.13
kurup `KUR.bat` dosyasını yeniden çalıştırın; `py -3.13` bulunur ve `.venv_demo`
bu Python ile yeniden oluşturulur (önce `the existing "...\.venv_demo" uses a Python
without prebuilt dashboard wheels; recreating it with py -3.13 ...` yazar). Python uygunsa
neden internettir: bağlantıyı denetleyip yeniden çalıştırın.

`KUR.bat` yalnızca `.bat` dosyalarının yanına `.venv_demo` adlı bir klasör oluşturur ve
içine önce üç demo paketini, sonra streamlit'i PyPI'dan indirir. Başka hiçbir şey indirmez
ve değiştirmez; torch kurmaz. Yeniden çalıştırmak zararsızdır: var olan ortamı kullanır,
yalnızca yukarıdaki durumda kendi oluşturduğu `.venv_demo` klasörünü silip yeniden kurar.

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

## Adım 4: Pano (PANO.bat)

`PANO.bat`, `final_project\demo\pano_app.py` dosyasındaki **eğitim panosunu** (salt okunur
bir Streamlit sayfası) `.venv_demo` ile başlatır ve varsayılan tarayıcıda
http://127.0.0.1:8501 adresinde açar. Hiçbir şey eğitmez, başka bir süreç başlatmaz, dosya
yazmaz, internete bağlanmaz (sunucu yalnızca 127.0.0.1'i dinler, kullanım istatistiği
kapalıdır). `KUR.bat` dosyasının `(exit code 0)` ile bitmiş olması gerekir (streamlit kurulu).

1. `PANO.bat` dosyasına **çift tıklayın**. Komut penceresi `final_project: "..."`,
   `python: "..."`, `command: python -m streamlit run demo\pano_app.py ...` satırlarını ve
   `The dashboard opens in the browser at http://127.0.0.1:8501` satırını yazar; ardından
   streamlit'in kendi `You can now view your Streamlit app in your browser.` ve
   `URL: http://127.0.0.1:8501` satırları gelir ve tarayıcı sekmesi açılır.
   Windows Güvenlik Duvarı bir izin penceresi açarsa yalnızca yerel/özel ağlar için izin
   vermek yeterlidir (sunucu zaten yalnızca bu bilgisayardan erişilebilir).
2. Sayfanın başlığı **GEO-PUB training**'dir; altında
   `Reads saved records only. Nothing is trained, started or changed from this page. Simulated data.`
   yazar. Üstte üç kutu vardır: **Protocol** (`GEO-PUB/1 (18 fits)` veya `GEO-PUB/2 (6 fits)`),
   **Run directory** (paketle gelen kayıt klasörü `final_project\demo\pano_runs\geo-pub-1`
   ya da `geo-pub-2` önceden yazılıdır) ve **Arm** (GEO-PUB/1 için A40, A160, A320, A40x80,
   M320, N320; GEO-PUB/2 için A320, L320).
3. Seçili kol için iki grafik çizilir: **Training loss per epoch** (eğitim kaybı, epoch başına)
   ve **Validation-select macro-F1 per epoch** (doğrulama-seçim macro-F1'i); her tohum (seed)
   ayrı renkte bir çizgidir, içi dolu nokta seçilen epoch'tur. Altında **All fits** tablosu
   (fit başına epoch sayısı, seçilen epoch, val macro-F1, son eğitim kaybı, kayıtlı checkpoint özeti, karar);
   mavi `environment:` rozeti kayıtlı çalışma ortamını (python, numpy, torch sürümü, iş parçacığı sayısı) verir. Sayfada ayrıca
   `Data, configuration, code and score-table hashes (...)` başlıklı katlanır bölüm vardır.
   Bir tablo satırına tıklamak o kolu seçer.
4. Rozetleri ve uyarıyı böyle okuyun. Pakette **yalnızca eğitim kayıtları** vardır
   (`FREEZE.json` ve her fit için `freeze.json`); `model.pt` (ağırlıklar), `train_outputs.npz`
   ve skor tabloları bilerek paketlenmemiştir (ağırlıklar dağıtılmaz; skor tabloları
   `final_project\results\raw_seed_outputs\` içindedir). Bu yüzden sayfa:
   * turuncu rozette `0/18 checkpoints match the committed FREEZE.json` (GEO-PUB/2'de `0/6`),
   * gri rozette `18 fits: model.pt or train_outputs.npz absent, not hashed (recorded hash only)`,
   * sarı uyarı kutusunda `RESULT: 0/18 fits reproduced bit for bit; 0 DIFFERENT, 18 MISSING. The
     run does not reproduce the committed record bit for bit.`,
   * tabloda her fit için `missing (model.pt and train_outputs.npz absent; checkpoint hash equal)`

   gösterir. Anlamı: **hiçbir dosya yeniden özetlenmedi** (dosyalar yok), kayıtlı özetler ise
   depodaki `FREEZE.json` ile eşittir (`checkpoint hash equal`). Bu bir hata ya da fark değildir;
   sayfa yalnızca elinde olmayan dosyaları doğrulayamadığını dürüstçe yazar. `DIFFERENT` sayısı
   0'dır. Katlanır bölümün ikinci tablosu (`This checkout compared with the committed code identity`)
   ise paketteki `research\geo_pub` kopyasını dondurulmuş kod kimliğiyle karşılaştırır ve
   `research/geo_pub package` satırında `DIFFERENT` yazar (`analysis only; edited after the freeze:
   audit.py, figures.py, tables.py; added later: analyze2.py, devcheck.py, posthoc.py`; GEO-PUB/2'de
   `analysis only; edited after the freeze: figures.py, tables.py`): yalnızca çözümleme dosyaları
   dondurmadan sonra düzenlenmiştir, eğitimle ilgili dosyaların (`run.py`, `data.py`, `scores.py`,
   `__init__.py`) hiçbiri farklı değildir. Bu satır çalışma klasörünün değil, paketteki kod
   kopyasının özelliğidir. Katlanır bölümde skor tablosu satırı yoktur: paketteki
   `docs\results\geo_pub_<n>\` kopyasında `scores\` klasörü bulunmaz. Tam bir çalışma klasörüyle
   ve bütün fitler `same` iken sayfa yeşil `18/18 checkpoints match the committed FREEZE.json`
   rozetini (GEO-PUB/2'de `6/6`) gösterir ve hiçbir `RESULT:` satırı yazmaz (bu satır yalnızca
   en az bir fit `same` değilken görünür); katlanır bölümde ise `score tables without a committed
   counterpart: ...` notu listelenir, çünkü çalışmanın skor tablolarının paket içinde
   karşılaştırılacağı bir eş yoktur (`final_project\README.md`, Bölüm 12). GEO-PUB/2 seçiliyken ek olarak `A320 refits: not comparable (3/3 checkpoints absent on
   at least one side)` rozeti görünür; nedeni aynıdır. Tam bir çalışma klasörü (ağırlıklarıyla)
   elinizde varsa yolunu **Run directory** kutusuna yazın ya da `PANO.bat` dosyasını
   başlatmadan önce `GEO_PUB_RUN_DIR` / `GEO_PUB2_RUN_DIR` ortam değişkenlerini ayarlayın;
   o zaman dosyalar gerçekten özetlenir ve `same` / `DIFFERENT` kararları çıkar.
5. **Durdurmak için** komut penceresinde `Ctrl+C` tuşlarına basın (`Terminate batch job (Y/N)?`
   sorusuna `Y` yazın) ya da pencereyi kapatın. Tarayıcı sekmesini kapatmak sunucuyu
   durdurmaz. Pencere açık kaldıkça sayfa http://127.0.0.1:8501 adresinde çalışır.

Sayfa paper'daki hiçbir sayıyı üretmez; eğitim sırasında kaydedilmiş kayıp/F1 eğrilerini,
seçilen epoch'u, kayıtlı özetleri ve kayıtlı çalışma ortamını (python/numpy/torch sürümü, iş
parçacığı sayısı) gösterir. Test gözlemleri, skor değerleri ve
eşikler hiçbir zaman gösterilmez.

## Adım 5: Simülatör (SIMULATOR.bat)

`SIMULATOR.bat`, `final_project\demo\simulator\geo_openset_simulator.html` dosyasını
varsayılan tarayıcıda açar. Tek bir HTML dosyasıdır; Python, `.venv_demo` ve internet
gerektirmez (dosya diskten açılır, başka hiçbir şey yüklemez). Altı sekmeli bir **kavram
simülatörüdür**: oyuncak veri ve sadeleştirilmiş fizik kullanır (64 MHz örnekleme hızı,
IMUX/OMUX yok, basitleştirilmiş taşıyıcı yerleşimi). Makaledeki hiçbir sayıyı üretmez ve
kanıt değildir; yöntemi anlatmak için bir öğretim aracıdır. Dosya teslim edilmeden önce
JavaScript işlevleri bu projenin Python işlevleriyle (geosim/geoml) bir öz-test
karşılaştırmasından geçirilmiştir; bu karşılaştırmanın kaydı (test sayısı, betik, günlük) bu
pakette BELİRTİLMEMİŞTİR ve paket onu yinelemez. Ayrıntı: `final_project\demo\simulator\README.md` (İngilizce).

1. `SIMULATOR.bat` dosyasına **çift tıklayın**; pencere `opening: "..."` satırını yazar ve
   tarayıcı sekmesi açılır. Pencereyi bir tuşa basarak kapatabilirsiniz; simülatör tarayıcıda
   çalışmaya devam eder.
2. Tarayıcı açılmazsa dosyayı Gezgin'de bulup çift tıklayın ya da tarayıcı penceresine
   sürükleyin. Herhangi bir güncel tarayıcı (Edge, Chrome, Firefox) yeterlidir.

## Adım 6 (isteğe bağlı): SEKILLER.bat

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
| `WARNING: pip install of streamlit==1.65.0 failed` (KUR, exit code 6) | Demo paketleri kuruldu, streamlit kurulamadı. Demo ve şekiller çalışır, pano çalışmaz. | pip çıktısında `No matching distribution` ya da `Failed building wheel for pyarrow` varsa Python uygun değil: bir alttaki satır. Yoksa bağlantıyı denetleyip `KUR.bat` dosyasını yeniden çalıştırın. |
| `WARNING: the dashboard packages were NOT installed` ya da `Failed building wheel for pyarrow` / `CMAKE_C_COMPILER not set` (KUR, exit code 6) | `.venv_demo` içindeki Python 64-bit 3.12, 3.13 veya 3.14 değil (örneğin 3.15 ya da 32-bit); pyarrow için hazır paket yok. Demo ve şekiller çalışır, pano çalışmaz. | python.org'dan 64-bit Python 3.13 kurun ("Windows installer (64-bit)"), `KUR.bat` dosyasını yeniden çalıştırın; `.venv_demo` bu Python ile yeniden oluşturulur. |
| `ERROR: streamlit is not installed` (PANO, exit code 4) | `.venv_demo` var ama streamlit yok (`KUR.bat` 6 ile bitmiş ya da eski bir kurulum). | `KUR.bat` dosyasını yeniden çalıştırın; `(exit code 0)` ile bitmeli. |
| `Port 8501 is not available` (PANO) | Başka bir pano penceresi zaten çalışıyor ya da başka bir program 8501'i kullanıyor. | Önceki pano penceresini kapatın; ya da `PANO.bat` içinde `8501` geçen iki yeri (`--server.port` ve `URL`) başka bir sayıyla (örn. 8502) değiştirin. |
| Pano penceresi açık ama tarayıcı açılmadı | Varsayılan tarayıcı başlatılamadı. | Tarayıcıya elle http://127.0.0.1:8501 yazın. |
| Windows Güvenlik Duvarı izin penceresi (PANO) | Python yerel bir port açıyor. | Yalnızca özel/yerel ağlar için "İzin ver"; sunucu zaten yalnızca 127.0.0.1'i dinler. İptal ederseniz de yerel erişim genellikle çalışır. |
| `ERROR: the simulator file was not found` (SIMULATOR, exit code 2) | `final_project\demo\simulator\geo_openset_simulator.html` yerinde değil. | Zip'i yeniden açın; dosyaları taşımayın. |
| `ERROR: the demo environment ... does not exist` (exit code 3) | `KUR.bat` henüz çalıştırılmamış. | Önce `KUR.bat`, sonra `DEMO_CALISTIR.bat`. |
| `missing dependency: ...` (DEMO_CALISTIR/SEKILLER, exit code 4) | `.venv_demo` içinde paketler eksik. | `KUR.bat` dosyasını yeniden çalıştırın. |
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
| Pano uygulaması ve paketle gelen eğitim kayıtları | `final_project\demo\pano_app.py`, `final_project\demo\pano_runs\` (açıklama: `pano_runs\README.md`) |
| Kavram simülatörü | `final_project\demo\simulator\geo_openset_simulator.html` (açıklama: `simulator\README.md`) |
| Paket açıklaması, ortam, sınırlar | `final_project\README.md`, `environment.yml`, `FAILURES_AND_LIMITATIONS.md` (İngilizce) |

Pakette model ağırlıkları, FIOT verisi ve benzetim verisi yoktur; nedenleri
`final_project\README.md` Bölüm 9'da yazılıdır.

## Linux ve macOS

Aynı adımlar, `.sh` dosyalarıyla. Bir terminal açın, bu klasöre gelin ve:

```bash
bash kur.sh             # bir kez; önce python3.13/3.12/3.14, yoksa python3 (3.12+); .venv_demo oluşturur, üç paketi ve streamlit'i kurar
bash demo_calistir.sh   # demo; sonda "DEMO PASS sha256=..." ve "RESULT: demo passed (exit code 0)."
bash pano.sh            # pano; tarayıcıda http://127.0.0.1:8501 (xdg-open / open); durdurmak için Ctrl+C
bash simulator.sh       # simülatör; HTML dosyasını xdg-open (Linux) / open (macOS) ile açar, yoksa yolunu yazar
bash sekiller.sh        # şekiller
```

`pano.sh` için de çıkış kodları aynıdır (2 final_project yok, 3 `.venv_demo` yok, 4 streamlit
yok; `kur.sh` 6 ile bittiyse yeniden çalıştırın). Tarayıcı açılmazsa adresi elle yazın.

Debian/Ubuntu'da `kur.sh` sanal ortam oluşturamazsa `sudo apt install python3-venv`
gerekir. macOS'ta python.org kurucusu veya Homebrew'daki `python@3.13` uygundur. Pano için
Python 3.12–3.14 gerekir (pyarrow hazır paketleri); yalnızca daha yeni bir Python varsa
`kur.sh` streamlit adımını atlar ve 6 ile biter, demo ve şekiller yine çalışır.
