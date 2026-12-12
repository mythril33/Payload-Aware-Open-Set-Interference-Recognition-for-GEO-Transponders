# GEO-PUB eğitimini yeniden üretme kılavuzu

Bu kılavuz `scripts/reproduce_geo_pub.py` betiğini anlatır. Betik, makaledeki
GEO-PUB/1 (18 model) ya da GEO-PUB/2 (6 model) eğitimini depo dışında verdiğin
bir klasörde baştan çalıştırır ve sonucu depodaki kayıtla
(`docs/results/geo_pub_1/`, `docs/results/geo_pub_2/`) bit bit karşılaştırır.
Her şey simülasyondur; yeniden üretilen bir ağırlık dosyası hesaplamanın
tekrarlanabildiğini gösterir, tanıma kalitesi hakkında yeni bir kanıt değildir.

## Betik ne yapar

Makalenin belgelenmiş komutlarını (`research/geo_pub/PROTOCOL.md` ve
`PROTOCOL2.md`, "Stages" bölümleri) sırayla, ayrı süreçler olarak çalıştırır;
çıktılarını `[k/6] aşama` önekiyle ekrana aktarır:

| Aşama | Çalıştırılan komut | Ne üretir |
|---|---|---|
| `[1/6] generate` | `python -m research.geo_pub.run generate` | `data/` (gözlemler ve `manifest.json`) |
| `[2/6] fit` | `python -m research.geo_pub.run fit` | `fits/<kol>-s<tohum>/` (`model.pt`, `train_outputs.npz`, `freeze.json` ve epok geçmişi) |
| `[3/6] freeze` | `python -m research.geo_pub.run freeze` | `FREEZE.json` (tüm ağırlık, eşik, kod ve veri özetleri) |
| `[4/6] test` | `python -m research.geo_pub.run test` | `scores/*.npz` (test skor tabloları) |
| `[5/6] analyze` | `python -m research.geo_pub.analyze` (GEO-PUB/2 için `analyze2`) | `analysis/summary.json` |
| `[6/6] compare` | betiğin kendisi (salt okunur) | `reproduction_report.md` ve `.json` |

GEO-PUB/2 aşamaları `--config configs/geo_pub2.json` ile çalışır. Betik bunu
kendisi ekler. GEO-PUB/2, GEO-PUB/1 çıktılarına ihtiyaç duymaz: eğitim ve
doğrulama verisini kendi klasöründe yeniden üretir (manifest özetleri GEO-PUB/1
ile aynı olmalıdır) ve kendi yeni test kümesini oluşturur.

Karşılaştırma aşaması her model için en iyi epoku, seçim makro-F1 değerini,
ağırlık dosyasının SHA-256 özetini ve eğitim çıktılarının özetini depodaki
`FREEZE.json` ile yan yana koyar. Donmuş eşikleri, kalibrasyon kabul
oranlarını, bölüm (partition) sayılarını ve parametre sayısını da kayıtla
karşılaştırır; bu değerler rapora kopyalanmaz, yalnızca eşit olup olmadıkları
yazılır. Ardından veri manifestini, yapılandırmayı,
eğitimde kullanılan 73 kaynak dosyasını (`src/`), `research/geo_pub`
paketini, protokol metnini ve test skor tablolarını karşılaştırır.

## Önkoşullar

* Depo çalışma kopyası ve proje ortamı (Python, NumPy, PyTorch; kurulum
  `README.md` ve `CLAUDE.md` içinde anlatılıyor). Proje paketi kurulu olmalı:
  `python -m pip install -e ".[dev,ml]"`.
* Bit bit aynı sonuç için makale ortamı gerekir: Python 3.13.18, NumPy 2.5.5,
  PyTorch 2.15.0+cu132 (CPU üzerinde çalıştırıldı) ve süreç başına 2 iş
  parçacığı. Betik açılışta bu bilgiyi gösterir ve kayıtla karşılaştırır.
  `.[dev,ml]` kurulumu sürümleri sabitlemez (`torch>=2.2`, NumPy serbest); taze
  bir ortamda o günün en yeni sürümleri gelir. Bu yüzden Python 3.13.18
  üzerinde sürümleri ayrıca sabitle:

  ```bash
  python -m pip install numpy==2.5.5 torch==2.15.0
  ```

  Betik `torch.__version__` değerini derleme ekiyle birlikte (örneğin
  `+cu132`) kayıtla karşılaştırır. Paket yöneticisi aynı sürümün başka bir
  derlemesini kurarsa (örneğin `+cpu`) betik bunu fark olarak gösterir; o
  durumda makaledeki derlemeyi (`+cu132`) PyTorch'un kendi paket dizininden
  kur. Betik bir sürümü hiç belirleyemezse "eşleşiyor" demez, `WARNING`
  yazar.
* Disk: `/opt/runs` altındaki makale çalıştırmalarında veri GEO-PUB/1 için
  yaklaşık 620 MB, GEO-PUB/2 için yaklaşık 375 MB; ağırlıklar birkaç on MB.
* Dört CPU çekirdeği önerilir.
* Çalıştırma sürerken depoda commit atma, `git pull` yapma ya da dal
  değiştirme. `freeze` kaydı o anki git revizyonunu da bağlar ve `test`
  aşaması revizyon değiştiyse çalışmayı reddeder (bu, çalıştırıcının kendi
  kuralıdır). Bütün skor tabloları yazılmış, tamamlanmış bir çalıştırmayı
  sonradan yeniden vermek sorun değildir; betik o durumda `test` aşamasını
  atlar (bkz. "Yarıda kalan çalıştırma").

## Komutlar

Ortamı etkinleştir ve iş parçacığı sayısını sabitle:

```bash
source /opt/geovenv/bin/activate
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
```

GEO-PUB/1'i baştan çalıştır (18 model):

```bash
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out ~/geo_pub_rerun
```

GEO-PUB/2'yi baştan çalıştır (6 model):

```bash
python scripts/reproduce_geo_pub.py --protocol geo-pub-2 --out ~/geo_pub2_rerun
```

Eğitimi birden fazla paralel süreçle hızlandır (kollar süreçlere bölünür, her
süreç `--threads` kadar iş parçacığı kullanır):

```bash
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out ~/geo_pub_rerun --fit-jobs 2
```

Var olan bir çalıştırma klasörünü yalnızca karşılaştır (hiçbir aşama
çalışmaz, hiçbir dosya yazılmaz):

```bash
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out /opt/runs/geo-pub --compare-only
```

Karşılaştırma raporunu da kaydetmek istersen, depo dışında ayrı bir klasör ver:

```bash
python scripts/reproduce_geo_pub.py --protocol geo-pub-2 --out /opt/runs/geo-pub2 --compare-only --report-dir ~/geo_pub2_compare
```

Yalnızca bazı aşamaları çalıştır (karşılaştırma her zaman en sonda çalışır):

```bash
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out ~/geo_pub_rerun --stages generate,fit
```

Betiğin bıraktığı bir klasörün raporunu yeniden yaz (hiçbir aşama
çalışmaz; tamamlanmış bir çalıştırmayı sonradan, örneğin bir commit'ten sonra
yeniden raporlamanın en kısa yolu budur):

```bash
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out ~/geo_pub_rerun --report-only
```

Diğer seçenekler: `--workers N` (veri üretimindeki süreç sayısı, varsayılan 4),
`--threads N` (eğitim ve test süreci başına iş parçacığı, varsayılan 2; makale
2 ile çalıştı), `--strict` (çalıştırma kayıtla bit bit aynı değilse çıkış kodu
3), `--no-color`. `--config` yalnızca küçük duman (smoke) testleri içindir; o
durumda karşılaştırma anlamlı değildir ve betik bunu yazar.

## Yarıda kalan çalıştırma

Aynı komutu yeniden ver; betik kaldığı yerden devam eder. Neyin atlanacağına
çalıştırıcının kendi kuralları karar verir, betik bunları devre dışı bırakmaz:

* `generate`, manifestte aynı istekle kayıtlı veri dosyalarını atlar.
* `fit`, `freeze.json` dosyası olan modelleri atlar; yarıda kalmış bir modeli
  baştan eğitir. `FREEZE.json` oluştuktan sonra çalıştırıcı yeniden eğitimi
  reddeder; betik bu durumda aşamayı "skipped" diye gösterir.
* `freeze`, test başladıktan sonra kaydı yeniden yazmayı reddeder; betik bu
  durumda aşamayı atlar.
* `test`, kayıt yapılandırma, kod, revizyon ve veriyle eşleşmezse durur;
  hazır skor tablolarını atlar. `FREEZE.json` içindeki her modelin skor
  tablosu zaten varsa betik bu aşamayı hiç çağırmaz ("skipped"), çünkü
  çalıştırıcının yapacağı iş kalmamıştır. Böylece bir commit ya da `git pull`
  sonrasında tamamlanmış bir çalıştırma için aynı komut yine `analyze` ve
  `compare` aşamalarına ulaşır. Skor tabloları eksikken revizyon değiştiyse
  `test` reddeder; bu durumda yeni bir klasörde baştan başla.
* Test çıktısı (`test_started` ya da `scores/`) olup `FREEZE.json` olmayan bir
  klasör devam ettirilemez; betik daha hiçbir aşamayı çalıştırmadan reddeder
  (çıkış kodu 2).

Bir aşama hata verirse betik sonraki aşamalara geçmez ve hangi aşamanın hangi
çıkış koduyla durduğunu yazar.

## Beklenen süre

Makalenin iddiası (§13, "Environment"): "On this machine, with parallel
processes, data generation and the 18 fits of GEO-PUB/1 each took well under
one hour of wall-clock time" ("Bu makinede, paralel süreçlerle, GEO-PUB/1'in
veri üretimi ve 18 modelin eğitimi ayrı ayrı bir saatin epey altında sürdü").
Bu, makalenin kendi ölçümüdür; bu kılavuz için tam çalıştırma yeniden
zamanlanmadı. Varsayılan `--fit-jobs 1` ile modeller tek tek eğitildiği için
süre daha uzun olabilir. GEO-PUB/2 için makalede ayrı bir süre verilmez; L320
kolunun 40 epokluk üç modeli en uzun kısımdır.

Küçük duman yapılandırmasıyla yapılan denemede, tek süreçli ve iki paralel
süreçli eğitim aynı ağırlık özetlerini, aynı veri manifestini ve aynı skor
tablolarını verdi; yarıda kesilip devam ettirilen bir model de bit bit aynı
çıktı. Bu yalnızca duman ölçeğinde bir gözlemdir.

## SAME, DIFFERENT, MISSING ne demek

* **SAME**: Model için `model.pt` ve `train_outputs.npz` dosyaları okunup
  özetlendi ve özetler, en iyi epok, seçim makro-F1 değeri ve donmuş değerler
  (eşikler, kalibrasyon kabul oranları, bölümler, parametre sayısı) depodaki
  kayıtla tamamen aynı.
* **DIFFERENT**: Bunlardan en az biri farklı. Ağırlık dosyası, çalıştırmanın
  kendi kaydından sonra değiştirilmişse de DIFFERENT yazılır.
* **MISSING**: Model bu klasörde tamamlanmamış (eğitim hiç başlamamış ya da
  yarıda kalmış), depoda karşılığı yok ya da kaydı olduğu hâlde `model.pt`
  veya `train_outputs.npz` dosyası silinmiş. Son durumda yalnızca
  çalıştırmanın kendi kaydındaki özet gösterilir; dosya okunmadığı için model
  SAME sayılmaz ve `--strict` 3 ile çıkar.

Sonuç satırı `RESULT: 18/18 fits reproduced bit for bit.` biçimindedir;
farklılık varsa kaç modelin DIFFERENT ve MISSING olduğunu açıkça yazar.
Modeller farklı olsa bile işlem hatasızsa çıkış kodu 0'dır (`--strict`
verilmedikçe).

Bileşen satırlarında `research/geo_pub package ... DIFFERENT (analysis only ...)`
görmen bugünkü depoda beklenen bir durumdur. Eğitimi etkileyen dosyalar
(`run.py`, `data.py`, `scores.py`, `__init__.py`) donma kaydıyla aynıdır.
Farklı olan dosyalar protokole göre değişir:

* GEO-PUB/1: `audit.py`, `figures.py` ve `tables.py` dondurmadan sonra
  düzenlenmiş; `analyze2.py`, `devcheck.py` ve `posthoc.py` sonradan
  eklenmiştir.
* GEO-PUB/2: yalnızca `figures.py` ve `tables.py` düzenlenmiştir (GEO-PUB/2
  daha sonra dondurulduğu için öteki dosyalar kaydında zaten vardır).

Bu dosyalar yalnızca kayıtlı skor tablolarını okur. Betik bu durumu "analysis only" diye
ayrıca gösterir. Eğitimi etkileyen bir dosya farklıysa satırda
"TRAINING-RELEVANT" yazar. Yeni bir çalıştırmanın kaydettiği git revizyonu her
zaman farklıdır; bu tek başına kod farkı sayılmaz.

### Skor tablolarında yuvarlama farkı

Bir skor tablosunun baytları farklıysa betik tabloyu açıp değerleri
karşılaştırır. Değerlerin kendisini rapora yazmaz; yalnızca kaç girdinin
farklı olduğunu, en büyük mutlak ve göreli farkı ve hangi skor sütunlarında
olduğunu yazar. Bütün farklar göreli olarak 10⁻¹²'nin altındaysa satırda
"differ only by floating-point rounding" görünür. Bu durumda tablolar bit bit
aynı sayılmaz ve `--strict` yine 3 ile çıkar.

2026-12-12'de, kayıtlı ortamda yapılan tam bir GEO-PUB/1 yeniden eğitiminde
bu durum gerçekten görüldü:

* 18 modelin ağırlıkları, eğitim çıktıları, seçilen epokları ve donmuş
  değerleri kayıtla bit bit aynı çıktı.
* 18 skor tablosunun 15'i bayt bayt aynıydı.
* A160 kolunun üç tablosunda 14 girdi, en fazla 3,6 × 10⁻¹⁵ farkla
  ayrıldı. Hepsi k-NN skor sütunlarındaydı (bu skor bir matris çarpımından
  hesaplanıyor).
* Analiz özeti (`summary.json`), kod revizyonu dışında kayıtla tamamen aynı
  çıktı.

Bu yüzden "bit bit aynı" iddiası bu çalıştırmada modeller için doğrulandı,
skor tablolarının hepsi için doğrulanmadı.

## Ortam uyarısı (makale §9.7)

Python, NumPy, PyTorch sürümü ya da iş parçacığı sayısı makaledekinden
farklıysa betik en başta `WARNING` yazar. Eğitim yine çalışır, ama ağırlıklar
bit bit aynı çıkmaz. Makalenin §9.7 bölümü, aynı kod ve tohumlarla farklı bir
ortamda yapılan bir yeniden çalıştırmada modellerin sayısal olarak farklı
çıktığını belgeler (orada tohum ortalaması doğruluk 0,703'ten 0,658'e
değişmiştir). Bu durumda DIFFERENT satırları beklenir. Rapordaki tohum
ortalaması test sonuçları (doğruluk, MSP AUROC, reddetme oranı) bu
çalıştırmayla kayıt arasında niteliksel bir karşılaştırma yapmanı sağlar.

## Çıktılar nereye gider

Her şey `--out` ile verdiğin klasöre yazılır: `data/`, `fits/`, `FREEZE.json`,
`test_started`, `scores/`, `analysis/summary.json`, `reproduction_report.md`,
`reproduction_report.json` ve klasörü bu betiğin başlattığını gösteren
`reproduction_run.json`.

**`--out` asla depo içini göstermemeli.** Betik depo içindeki (sembolik bağlar
çözüldükten sonra) ve özellikle `docs/results` altındaki her yolu reddeder.
Bu kural `--report-dir` için de geçerlidir. Kendisinin başlatmadığı, dolu bir
klasörde (örneğin `/opt/runs/geo-pub` gibi özgün bir makale çalıştırmasında)
aşama çalıştırmayı da reddeder. Böyle klasörler için `--compare-only`
kullanılır; bu kip `--report-dir` verilmezse hiçbir şey yazmaz. `--report-dir`
de böyle bir klasörün kendisini ya da içindeki bir yolu (örneğin
`/opt/runs/geo-pub/scores`) gösteremez: betik, `reproduction_run.json`
işareti olmayan bir çalıştırma klasörünün içine rapor yazmayı her kipte
reddeder.

## Panoda "GEO-PUB training" sayfası

Panoyu açmak için önce panonun gereksinimlerini kur, sonra Streamlit'i başlat.
Streamlit, Pillow'un 13'ten eski bir sürümünü ister; eğitim ortamında daha yeni
bir Pillow varsa kurulum onu düşürür. Eğitim ortamını değiştirmemek için
panoyu ayrı bir sanal ortama kurman önerilir:

```bash
python -m pip install -r dashboard/requirements.txt
```

```bash
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Tarayıcıda `http://127.0.0.1:8501` adresini aç ve kenar çubuğundan
**GEO-PUB training** sayfasını seç. Önce protokolü (GEO-PUB/1 ya da GEO-PUB/2),
sonra bir çalıştırma klasörünü seç. Bu klasör betiğin `--out` klasörü ya da
makale çalıştırması olabilir; içinde `fits/` ya da `FREEZE.json` bulunmalıdır,
yoksa sayfa klasörü nedenini yazarak reddeder. Klasör kutusu ortam değişkeni
tanımlıysa onunla açılır: GEO-PUB/1 için `GEO_PUB_RUN_DIR`, GEO-PUB/2 için
`GEO_PUB2_RUN_DIR`. Tanımlı değilse ve makale çalıştırması bu makinede
duruyorsa (`/opt/runs/geo-pub`, `/opt/runs/geo-pub2`) o klasörle açılır.

Sayfa seçilen kolun üç tohumu için iki grafik çizer: epok başına eğitim kaybı
ve seçim makro-F1 eğrisi. Seçilen (en iyi) epok iki grafikte de noktayla
işaretlenir. Her modelin ağırlık özeti (SHA-256) depodaki `FREEZE.json` ile
karşılaştırılır. Üstteki etiket, ağırlık dosyası okunup kayıtla eşleşen model
sayısını ve kaydedilen Python/NumPy/PyTorch ortamını gösterir. Ağırlık dosyası
silinmiş bir model tabloda örneğin `missing (model.pt and train_outputs.npz
absent; checkpoint hash equal)` diye görünür ve eşleşenlere sayılmaz. "All fits" tablosunda bir satıra
tıklayınca o kol seçilir. GEO-PUB/2'de sayfa A320 yeniden eğitimlerinin
GEO-PUB/1 A320 ağırlıklarıyla bit bit aynı olup olmadığını da yazar. Her iki
tarafın kaynağını (çalıştırma klasörü ya da depodaki `FREEZE.json`) belirtir.
Bir taraftaki ağırlık dosyası yoksa (örneğin GEO-PUB/1 çalıştırması henüz
yarımsa) o tohum "not comparable" sayılır, farklı sayılmaz.

Sayfa yalnızca okur. Düğmesi yoktur, süreç başlatmaz, eğitim yapmaz ve dosya
yazmaz. Test gözlemlerini, skor değerlerini, eşikleri ve analiz sonuçlarını
göstermez. Skor tablolarını yalnızca bayt bayt özetler; eşikleri yalnızca
eşitlik için karşılaştırır; çalıştırmanın `analysis/summary.json` dosyasını hiç
okumaz. Depoda epok
geçmişi saklanmadığı için çalıştırma klasörü verilmezse yalnızca kayıtlı
özetler gösterilir: seçilen epok, seçim makro-F1'i, ağırlık özeti ve ortam.
Epok numaraları kayıttaki gibi 0 tabanlıdır.

## Kapsam dışı: FIOT-CNN/2

Makalenin ölçülmüş GNSS laboratuvar verisi kısmı (FIOT-CNN/2) bu betikle
yeniden üretilmez. O veri Fraunhofer'in üçüncü taraf yayınıdır, depoda yer
almaz ve lisans koşulları ayrıca incelenmelidir (`paper/DATASET_LICENSE_REVIEW.md`).
Betik yalnızca simülasyona dayanan GEO-PUB/1 ve GEO-PUB/2 eğitimlerini kapsar.
