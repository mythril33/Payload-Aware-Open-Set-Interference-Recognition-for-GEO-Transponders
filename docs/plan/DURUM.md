# Proje durumu ve eksik kaydı

## Yayın iyileştirme çalışması: GEO-PUB/1, GEO-PUB/2, FIOT-CNN/2 ve yeni makale — 2026-12-08

- Kapsam yalnız CNN makalesidir (`paper/geo_cnn_paper.*`). B2 kapıları
  değişmedi: tam üretim, GPU, LOKO ve korumalı test **NO-GO**,
  `benchmark_complete=false`. `src/` altında hiçbir dosya değişmedi. 4 ve
  24 Kasım sonuç dosyaları değiştirilmedi. Çalışma dalı
  `claude/charming-mendel-eauiz2`; PR açılmadı.
- **GEO-PUB/1** ([protokol](../../research/geo_pub/PROTOCOL.md),
  [kayıt](../results/GEO_PUB_1_2026-12-08.md)): protokol veri üretiminden önce
  donduruldu. Altı kol × üç tohum = 18 eğitim, beş skor (MSP, Energy,
  Mahalanobis ve iki ek skor: k-NN, ViM). Test: 240 yeni senaryo grubu, 474
  bilinen + 480 bilinmeyen gözlem; ayrıca dört yük kayması testi (her biri 120
  grup). Birincil kol A320: doğruluk 0,793 (0,774–0,813). Havuzlanmış AUROC
  (bilinmeyen pozitif): MSP 0,730, Energy 0,720, ViM 0,626, k-NN 0,612,
  Mahalanobis 0,321. Yaklaşık %92–94 bilinen kabulünde bilinmeyen reddi
  %2–16. İki ek skor MSP'yi geçmedi. Plan maskesi yetkisiz taşıyıcıyı tanımak
  için gerekli (duyarlılık 1,000 → 0,652), 0,25 MHz kaydırılınca temiz
  gözlemlerin çoğu girişim olarak etiketleniyor. ViM ve Mahalanobis eşikleri
  72 MHz transpondere taşınmıyor.
- **Tanı (yalnız doğrulama verisi):** el yazımı bir tepe istatistiği güçlü
  CW'yi kusursuz ayırıyor (AUROC 1,00; 5–15 dB), yani 10 epoch'luk tarif
  yetersiz eğitilmiş. 40 epoch seçim makro-F1'ini 0,797'den 0,876'ya çıkardı.
- **GEO-PUB/2** ([protokol](../../research/geo_pub/PROTOCOL2.md),
  [kayıt](../results/GEO_PUB_2_2026-12-08.md)): test verisi üretilmeden önce
  ilan edilen takip deneyi; karar kuralı sağlandı. Yeni test kümesinde (240
  grup, 474 + 480 gözlem) 40 epoch doğruluğu 0,795'ten 0,890'a çıkardı
  (+0,095; +0,076 … +0,114). AUROC dört skorda arttı (k-NN +0,134, MSP +0,031),
  ancak en yüksek red oranı %16,9 (k-NN). Daha iyi sınıflandırıcı zayıf
  bilinmeyen olayları güvenle "temiz" sayıyor. Sonuç: zayıf red yalnız
  yetersiz eğitimle açıklanmıyor. A320 yeniden eğitimleri GEO-PUB/1 ağırlıklarıyla
  bit düzeyinde aynı.
- **FIOT-CNN/2** ([protokol](../../research/public_data/FIOT_CNN2_PROTOCOL.md),
  [kayıt](../results/FIOT_CNN2_2026-12-08.md)): ölçülmüş GNSS laboratuvar
  verisinde sekiz sınıf sırayla dışarıda bırakıldı (31 eğitim, Chirp için on
  tohum). En iyi skor dışarıda bırakılan sınıfa göre değişiyor. Chirp'te MSP
  on tohumda 16 kayıttan 0–9'unu reddetti. FIOT görüntüleri, kayıt bazlı
  skorlar ve ağırlıklar lisans belirsizliği nedeniyle depoya konmadı.
- **Arşiv tekrarları:** 4 Kasım ve 24 Kasım deneyleri aynı kod, ayar ve
  tohumlarla farklı yazılım ortamında yeniden çalıştırıldı. Bölmeler ve
  sayımlar aynı, ağırlıklar bit düzeyinde aynı değil (GEO doğruluk 0,703 →
  0,658). Makale bit düzeyinde tekrarlanabilirliği yalnız sabitlenmiş ortam
  için iddia ediyor.
- **Makale:** yeni başlık, 14 bölüm, 18 + 26 tablo, 6 şekil, 27 sayfa.
  Tablolar üretilmiş dosyalardan satır satır kopyalanıyor
  (`paper/assemble_geo_cnn.py`); `sh paper/build_geo_cnn.sh` arşiv denetimini,
  iki GEO-PUB denetimini ve Word/PDF derlemesini çalıştırıyor.
- **Açık engeller:** yazar bilgileri yok
  ([liste](../../paper/AUTHOR_METADATA_REQUIRED.md)); Fraunhofer lisansı
  çözülmedi, yeniden dağıtım **BLOCKED**
  ([inceleme](../../paper/DATASET_LICENSE_REVIEW.md)); ölçülmüş GEO verisi yok.
  Sınıflandırma: **koşullu olarak yayına hazır**
  ([değerlendirme](../../paper/PUBLICATION_READINESS.md)). Kimseyle iletişime
  geçilmedi, izin alındığı iddia edilmedi.
- **Bilinen test durumu:** altı yeni üst düzey sonuç dosyası panonun kanıt
  haritasında (`dashboard/data/evidence_map.json`) henüz sınıflandırılmadı.
  Pano bu çalışmanın kapsamı dışında tutulduğu için dosya değiştirilmedi;
  `tests/test_dashboard_evidence.py` ve `tests/test_dashboard_diagnostics.py`
  içindeki iki envanter testi bu dalda başarısız. Önerilen satırlar
  değerlendirme belgesinin 8. bölümünde. Tam test koşusu (çalışma kabı,
  8 Aralık): 4.986 geçti, 19 atlandı, 2 başarısız (ikisi de bu envanter),
  407 hata (tamamı kapta `ssh-keygen` bulunmamasından); `streamlit` ve
  `xgboost` kurulu olmadığı için üç test modülü toplanmadı.

## Fraunhofer FIOT ile CNN deneyi — 2026-11-24

- Gerçek GNSS laboratuvar verisindeki 1.121 RGB spektrogram, yayımlanan
  ayrımdan ana kayıt başına bir kırpım seçilerek çıkarıldı. Arşiv ve ayrım
  dosyalarının SHA-256 değerleri doğrulandı. Kod ve deney planı sonuçlardan
  önce `161835c` commit'inde kaydedildi. [FIOT protokolü](../../research/public_data/FIOT_CNN_PROTOCOL.md)
- Küçük ResNet CPU'da üç kez eğitildi. Sekiz bilinen etikette 227 test kaydının
  208'i her eğitimde doğru (%91,63). Makro F1 ortalama 0,784. Energy'nin
  bilinmeyen-pozitif AUROC'u 0,8911. Sabit kalibrasyon eşiklerinde 16 Chirp
  kaydından 6/5/8'i reddedildi. Mahalanobis 0/16, 0/16, 0/16. Sonuçlar
  [rapor ve grafikte](../results/FIOT_CNN_2026-11-24.md) paydalarıyla verildi.
- FIOT ölçüm bölümü ve grafiği [Word](../../paper/geo_cnn_paper.docx) ve
  [PDF](../../paper/geo_cnn_paper.pdf) makalesine eklendi. Bu deney GNSS
  laboratuvar gözlemlerinde baştan eğitilen CNN'i değerlendirir. Akış ham IQ,
  taşıyıcı planı veya ölçülmüş GEO gözlemi kullanmaz.
- Kamusal veri, kanıt envanteri ve CI politikası testlerinde 230 test geçti.
  Kaynak hash'leri, 30 epoch kaydı, dokuz ROC eğrisinin AUROC hesabı ve
  ortalamalar yeniden doğrulandı. Word'de üç tablo ve üç gömülü grafik,
  PDF'de beş sayfa ve FIOT sonuç sayfasının yerleşimi kontrol edildi.

## CNN projesi ve kısa makale teslimi — 2026-11-24

- Kullanıcının istediği sade teslim tek bir CPU deneyini anlatıyor. PyTorch
  SmallResNet, tek kutuplu spektrogram ve taşıyıcı planıyla dört bilinen sınıfı
  öğreniyor. [Word](../../paper/geo_cnn_paper.docx) ve [PDF](../../paper/geo_cnn_paper.pdf)
  aynı makale kaynağından üretildi. Makale %70,25 bilinen doğruluğunu ve düşük
  bilinmeyen reddini iki tablo ve iki grafikle açıklıyor.
- [Ana sayfa](../../README.md) deney komutunu, sonuçları ve kod bağlantılarını
  tek yerde gösteriyor. Önceki ayrıntılı ana sayfa
  [araştırma kılavuzunda](../../RESEARCH_GUIDE.md) bulunuyor. CPU çalıştırıcısı
  Windows komutlarıyla belgeli. Uçtan uca doğrulama Linux üzerinde yapıldı.
- 24 Kasım Linux CPU tekrarı, `a95bdc15a3b2610dfbf0a0c968154a6cdceaa7c5`
  kaynak revizyonunda 596 A1 ve 120 U1 gözlemi üretti, üç ağı 10 epoch eğitti
  ve dört grafik dosyası oluşturdu. Beş alt süreç 523,16 saniyede tamamlandı.
  Rol sayıları, 9 birleşik ve 36 aile bazlı skor satırı, arşivle tam eşleşti.
  Veri kimlikleri yeni üretimde farklıdır. Bu tekrar aynı senaryo tohumlarını
  kullanır. Ham veriler ve ağırlıklar depo dışında tutuldu.
- CPU arşiv denetimi, önceki iki makalenin kanıt denetimi ve 157 süreç/CI
  testi geçti. Yeni PDF dört sayfa. Word dosyasında iki düzenlenebilir tablo
  ve iki gömülü grafik doğrulandı. Bu teslim tamamlanan tek kutuplu CPU
  deneyini kapsıyor. Daha geniş B2 deneyi proje kılavuzunda ayrı yer alıyor.

## Tam B2 değerlendirme ve raporlama uygulaması — 2026-11-19

- Kullanıcının 17 Kasım açık yanıtıyla birincil skor **Mahalanobis** olarak
  [kaydedildi](b2_primary_scorer_2026-11-17.json). MSP ve Energy karşılaştırma
  skorlarıdır. Eski kayıtlardaki NOT DESIGNATED ifadeleri o tarihlere aittir.
- Yeni `geoml.b2_production_evaluation` iki donmuş envanterin 9 + 6 modelini
  kanonik → eşleşmiş sırasıyla değerlendirir. Yalnız bilinen kalibrasyonla
  dondurulmuş eşikler kullanılır; yeniden eğitim veya eşik seçimi yapılmaz.
  Gerçek K17d metadata kontrolü gözlemlerden önce yapılır; D-1 498/148 ve
  K17d 35/465 alt grupları ayrıca raporlanır. Harici günlük tamamlanmadan
  çıktı tamamlandı sayılmaz. Gerçek portlar bu ortamda kurulmuş değildir.
- Yeni `geoml.b2_production_reporting`, iki profilin çıktı hash'lerini,
  tam tohum/görünüm listesini, örnek kimliklerini ve ortak kökenini doğrular;
  yakın-aile FPR@95TPR değerlerini kaydedilen skorlardan yeniden hesaplar.
  H1/H2/H3 eşleşmiş senaryo-grubu bootstrap tabloları ve PNG/PDF grafikleri
  üretir. Birincil skoru kampanyadan alır; sonuç sonrası seçim seçeneği yoktur.
- İncelemede üretim envanterinin kaynak hash haritasıyla tam kaynak nesnesi
  arasındaki uyumsuzluk ve eşleşmiş kümede alarm çıkarma-toplama yuvarlama
  farkı düzeltildi. Yeni yolda alarm kalibrasyonu, metrikler ve kayıtlı
  kararlar aynı D-6 `sum(P(non-clean))` hesabını kullanır. Eski hash'li
  bilimsel modüller ve arşivlenmiş sonuçlar değiştirilmedi.
- Windows düzeltmesi PR #68 başında hem Windows paket CI'ından
  (44040289028) hem tam B2 readiness CI'ından (44040289052) geçti.
  Bu CI sonuçları yeni değerlendirme modüllerine ait değildir.
- Yerel Linux/Python 3.12, PyTorch 2.15 CPU: değerlendirme, raporlama, üretim
  eğitimi, kampanya, C2 kontrast ve E14 metadata testlerinde **197 geçti**.
  Gerçek bootstrap/PNG/PDF üretimi sentetik skorlarla doğrulandı; RF sonucu
  olarak arşivlenmedi. CPU arşivi ve iki makalenin kanıt denetimleri geçti:
  10/21/66 dosya hash'i, 45 ROC/AP/OSCR popülasyonu, 206 kesin değer;
  GEO taslağındaki sekiz NOT RUN sonuç satırı korundu.
- Tam B2 veri üretimi, 15 fit, gerçek held-out değerlendirmesi ve fiziksel
  Windows/WSL2 kurulumu hâlâ yapılmadı. Dahili GPU'lu 16 GB RAM Windows 11
  bilgisayarı için CPU/WSL yolu belgeli; tam süre ölçülmedi. Yeni yazılımın
  sentetik doğrulaması tanıma başarısı değildir; `benchmark_complete=false`.
  [API ve çalıştırma kılavuzu](../engineering/B2_PRODUCTION_EVALUATION.md).

## Windows kaynak kimliği düzeltmesi — 2026-11-16

- PR #67'nin `0f02988` commit'inde makale denetimi ve iki PDF derlemesi geçti
  (Actions 43869451119). Windows tek-tık kurulum/başlatma/kapatma işi geçti;
  ayrı test işi 485 geçti / 2 hata / 11 atlama ile durdu (43869451074).
- İki hata `install-git` sonrası kaynak baytlarının LF yerine CRLF olmasıydı.
  Kullanıcının `core.autocrlf` / `core.eol` ayarı klona taşınıyordu. Hata gerçek
  geçici Git bundle ile Linux'ta da yeniden üretildi.
- Kurulum yeni klonda, checkout öncesi yerel `core.autocrlf=false` ve
  `core.eol=lf` ayarlıyor. Kullanıcının genel ayarları değişmiyor; depoda açıkça
  belirtilen `.gitattributes` CRLF kuralları korunuyor. Byte-eşitlik testleri
  gevşetilmedi; üç farklı devralınan ayar için regresyon testleri eklendi.
- Yerel gerçek Git entegrasyonu üç ayarda geçti: kaynak LF baytları, açık CRLF
  launcher kuralı, temiz/tam geçmişli checkout ve genel ayarların korunması.
  Windows ve tam depo pytest sonuçları yeni commit'in CI'ında doğrulanacak.
  Bilimsel kaynak, deney reçetesi ve geçmiş sonuçlar değişmedi.

## CPU tesliminin entegrasyonu ve kesinti yönetimi — 2026-11-15

- Ana dal `ea68e991` (PR #66) ile 4 Kasım CPU teslimi uzlaştırıldı; Windows
  çalışma aracı ve ayrı Track B değişiklikleri korundu. Tarihsel deney sonuçları,
  grafikler, PDF/Word çıktıları ve gerçekten kullanılan çalıştırıcı değiştirilmedi.
- CPU çalıştırıcısı aynı çıktı yoluna ikinci yazarı reddediyor. Başarısız başlatma,
  hata, zaman aşımı ve kesinti günlüğe yazılıyor; Ctrl+C/TERM/HUP çocuk süreçleri
  temizliyor. Yeni yardımcı kaynak kimliğine dahil; eski kampanya çıktısına bu
  sürümle devam etmek yerine yeni klasör gerekiyor. Bilimsel tarif aynı.
- Linux/Python 3.12.14: 12 süreç testi geçti; gerçek çocuk/torun süreçlerle
  zaman aşımı ve üç sinyal, eşzamanlı yazar reddi, kilit bırakma ve hata sonrası
  özet üretmeme doğrulandı. Windows yolu uygulanmış, burada çalıştırılmadı.
- CPU arşiv denetimi: 10 dosya/şekil hash'i, üç sabit fit, 45 ROC/AP/OSCR
  popülasyonu geçti. İki makale denetimi: 21/66 kaynak hash'i, 206 kesin değer,
  30/18 iddia grubu; GEO taslağında sekiz NOT RUN satırı korundu.
- Bu ortamda GitHub'dan hash doğrulanmış kaynak anlık görüntüsü kullanıldı;
  Git geçmişi üretilmedi. PyTorch/pytest kurulu değil; tam test paketi ve yeni
  RF eğitimi bu tarihte çalıştırılmadı. Sonuçlar 4 Kasım deneyine aittir.
  Üretim B2, GPU ve nihai held-out değerlendirmesi tamamlanmış değildir.

## Windows one-click workbench (spec: WINDOWS_ONE_CLICK_COMPLETION.md) — 2026-11-05

- Base main `2d9f5a0bf3d5c9885651dc674ddf55a26acc00a5`; branch `claude/windows-one-click-workbench`, PR #64. Implemented: desktop shortcuts GEO Workbench / GEO Pilot Başlat / GEO İşlem Durdur / GEO Workbench Kapat / GEO WSL Kurulumu; a WSL-side supervisor (`dashboard/geo_pilot.py`, `geodash/pilot.py`) that runs the existing allowlisted `real-exercise` through the existing JobManager with ownership tokens, a versioned `pilot.json`, safe cancel and fixed exit codes; consent-gated WSL2 setup that clones the package's full-history Git bundle into WSL ext4; Turkish pilot panel and status badges in the dashboard; Windows CI for installer, launchers and WSL-absent fail-closed. Caps, roles, `requires_posix`, the argv guard, timeouts and gates are unchanged.
- Genuine evidence (Linux = the WSL2 userland, CPU, groups=1, dev roles only): pilot `20261105T090036-6d7822` from a clone of the package bundle succeeded in 154 s (24 observations; observed `heldout_reads=0`, `gpu_exercised=false`, `benchmark_complete=false`); a duplicate start exited 10 with the running job id; a cancel at ~45 s ended `cancelled` with all outputs kept. A pilot from a manifest-only snapshot failed in training because `src/geoml/experiment.py:103` records Git provenance; hence the Git bundle (no credentials, no synthesised history; the bundle is as private as the repository).
- Windows CI on `91f3589`: both jobs green (run 41992475401: installer, two venvs, Turkish shortcut names, PS 5.1/7, WSL-absent fail-closed, Track B). On `dc1774a` GitHub Actions assigned no runner to any job (`runner_id 0`, re-run identical): round-2 PowerShell changes are NOT yet run on Windows; Actions capacity must be restored. Local: 627 passed / 14 skipped.
- Not done: real WSL2 end-to-end on a physical Windows PC (GitHub runners cannot run WSL2) — checklist in [the test report](../engineering/WINDOWS_ONECLICK_TEST_REPORT.md). No generation beyond the bounded pilot, no GPU, LOKO or held-out read. `benchmark_complete=false`; DR-04/DR-05/held-out gates closed.

## Pazar teslim hazırlığı — 2026-11-04

- Son kullanıcı yönlendirmesi: deneyleri bu ortama uyarlayıp burada çalıştırmak.
  [CPU-delivery-B1/1 ön kaydı](../../research/cpu_delivery/PREREGISTRATION.md)
  ve çalıştırıcısı `4f4b74a` commit'inde sonuçlardan önce kaydedildi.
  Dört bilinen/dört bilinmeyen, üç eğitim tohumu, en fazla 720 gözlem;
  A1 fizik ve B1-dev/2 ayrımı korunuyor, B2 kapıları/held-out verisi açılmıyor.
  Gerçek kampanya tamamlandı: 716 gözlem, 355,07 s alt-süreç toplamı; bilinen
  doğruluk ortalama %70,25, bilinmeyen AUROC MSP/energy/Mahalanobis
  0,6191/0,5647/0,3314. [Rapor ve grafikler](../results/CPU_DELIVERY_2026-11-04.md)
  düşük bilinmeyen reddini ve olumsuz sonuçları koruyor. On arşiv/şekil
  hash'i ve 45 ROC/AP/OSCR popülasyonu denetlendi; yeni B2 sonucu iddia edilmedi.
- Kullanıcının son hedefi **8 Kasım Pazar: kod + deney sonuçları + rapor**.
  [Somut teslim planı](DELIVERY_2026-11-08.md) ve
  [bu oturumun doğrulama kaydı](../results/DELIVERY_VALIDATION_2026-11-04.md)
  hazırlandı. Taban `3f26393`; tam GEO benchmark hâlâ tamamlanmadı.
- İki makalenin ETSI kaynak/izin açıklamaları ve kanıt manifestleri güncellendi;
  iki kanıt denetimi ve PDF derlemesi geçti. Düzenlenebilir Word çıktıları ve
  uyarıda durdurulan aktarım komutu eklendi; GEO denklem sözdizimi anlamı
  değişmeden Word ile uyumlu hale getirildi. Sekiz NOT RUN sonuç satırı korundu.
- E9 yayın kontrol listesi E10/E12 kararlarıyla uzlaştırıldı; kaynak tablosu
  zorunlu 15 fit'i dokuz-fit tahminlerinden ayırıyor. Yol haritasında mevcut
  üretim/eğitim adaptörleri ve hâlâ eksik üretim held-out yolu doğru ayrıldı.
- Gerçek-fizik CPU zinciri 24 train/validation gözlemiyle çalıştı; iki epoch,
  üç skor için kalibrasyon, freeze ve yerel yedek hash doğrulaması geçti.
  Test okuması sıfır; validation macro-F1 0,02778/0, tanıma başarısı kanıtı değil.
  İlgili 58 test geçti. Tam test sonucu doğrulama kaydında ayrı tutulur.
- Tam test: 5.073 geçti / 2 envanter hatası / 10 ortam-platform atlaması.
  İki hata ve yeni CPU çalıştırıcı sınırları 28 odaklı testle doğrulandı;
  eksik kanıt envanteri kayıtları doğru belge/pilot sınıfıyla eklendi.
- Donmuş bilimsel kaynaklar, kararlar, veri rolleri ve compute izinleri
  değiştirilmedi; üretim, GPU ve nihai değerlendirme çalıştırılmadı.
  `benchmark_complete=false`.

## P1 readiness reconciliation, M-14 drift and M-11 erratum — 2026-11-03

- Starting main: `8aa6645718def6c49ca6ae6653bbb2cf2cb91b16`. Exact-main B2 readiness CI [41414105903](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/41414105903) and Windows package CI [41414109964](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/41414109964) both completed successfully on 2026-11-02.
- The old E7b/E8 gate/pending-decision summaries in CLAUDE.md and README.md are now explicitly historical. E9 scientific choices and E12 D-1–D-8 are ratified, while the generated checklist remains PASS 39, FAIL 0, BLOCKED 16, NOT_RUN 1 (**BLOCKED**). No research decision is treated as compute permission.
- [M-14 35-group K17d drift disclosure](../../docs/results/B2_K17D_M14_DRIFT_TABLE.md) reports the predeclared 500/35/465 populations, all 35 group identities, and independently validated 78-row arithmetic, using only existing committed audit JSON. D-8's future production identity cross-check is **NOT RUN**.
- [M-11 dated arithmetic erratum](../../docs/results/B2_P1_RESOURCE_ERRATA.md) corrects the 7.0/6 versus 11.5/6 ratio interpretation without modifying the immutable E9 scientific approval record. The scientific atlas already explicitly rejects unjustified uncertainty claims.
- Reporting/documentation-only changes. No simulator, model, dataset, checkpoint, scientific decision, gate, production runtime, held-out artifact or credential was read or modified. No generation, GPU fit, LOKO or final test evaluation was performed. `benchmark_complete=false`.


## E18 CI-policy extension for the Windows package workflow — 2026-11-02

- Base main `c6f6cb418b556ba12cd95bb51b64b2e8fac91cf9` (PR #58 merged). The merged `.github/workflows/windows-package.yml` uses `runs-on: windows-latest` and `actions/upload-artifact@v4`, which the E18 workflow lint (`scripts/b2_e18_ci_policy.py`) forbade; seven tests in `tests/test_b2_e18_ci_policy.py` therefore failed on main.
- Policy decision request (researcher review required): `ALLOWED_ACTIONS` now includes `actions/upload-artifact@v4`, and the runner rule is `ALLOWED_RUNNERS = ("ubuntu-latest", "windows-latest")` so the merged Windows package CI lints clean. Only these two allowances changed; `MAX_TIMEOUT_MINUTES=60`, the permissions/trigger/secrets/container/forbidden-command rules, the guard-step requirements and the gate-decision matrix are untouched, and self-hosted runners, job/service containers, other actions and other majors of upload-artifact stay refused (new regression tests cover each).
- Nothing scientific changes: no workflow file was edited, frozen protocols, gates and `benchmark_complete=false` are unchanged, and the change touches only the E18 allow-listed paths (`check-diff --base origin/main --profile e18` passes).

- Committed derived files: `src/geosim/data/mux_fir.npz` (IMUX/OMUX FIR taps; 36 MHz from the TR 102 376-2 Annex E tables, 72 MHz by the TR scaling rule) and `src/geosim/data/dvbs2_twta.json` (EN 302 307-1 Annex H.7 Figures H.2/H.3, digitized). Raw ETSI documents are not in Git.
- Checked at HEAD `3a6bd910`: the committed generator reproduces the committed arrays exactly from the Annex E text tables. The 36 MHz FIR matches the table to within 0.07 dB (IMUX) and below 0.005 dB (OMUX) wherever the table gain is at least −20 dB; deviations above 0.5 dB occur only below −53 dB (deep stopband). The 72 MHz taps are not checked numerically.
- Permission: the researcher reports ETSI permission for this use; no written record is in the repository. Reference, date and scope remain to be recorded before publication. Details and fingerprints: [docs/research/ETSI_DERIVED_DATA_PROVENANCE.md](../research/ETSI_DERIVED_DATA_PROVENANCE.md).
- No source, data, checkpoint or history was changed; nothing is committed.

## Ayrı GEO deneysel makale taslağı — 2026-10-27

- Taban main `6e9ff7f1c29a33e813015753cc311080da2a77ff` (PR52 birleşmiş). [Düzenlenebilir GEO makalesi](../../paper/geo_b2_manuscript.md), ayrı PDF,15 birincil atıf, kaynak–iddia eşlemesi ve yayın tablo/şekil tanımları hazır; mevcut GNSS/karşılaştırmalı makale ve bağımsız literatür incelemesi korunuyor.
- H1/H2/H3 eşleşmiş kontrolleri, zorunlu15fit, bilinen-sınıf kalibrasyonu, geçmiş test maruziyeti ve fiziksel belirsizlikler açık. Tanıma sonuçları **NOT RUN**, birincil scorer **NOT DESIGNATED**; mevcut simülasyon tanıları üstünlük kanıtı sayılmıyor. Yeni deney, üretim/GPU eğitimi veya korunan gözlem okuması yok; bilimsel kod/protokoller ve DR-04/DR-05/held-out kapıları değişmedi. Belge denetimi/derleme ve tam PR-head CI sonuçları odaklı taslak PR'da.

## Dashboard CI dependency repair — 2026-10-26

- Base `3ba1d25` (PR50 merged): readiness run 40377329063 passed 107 E4 checks, then failed collection because Streamlit was absent. Readiness now installs `dashboard/requirements.txt` and triggers on `dashboard/**`; existing scientific/gate checks are unchanged.
- Full CI run 40389841693 cleared dashboard collection: 107 E4 passed; remainder 4,867 passed / 1 failed / 7 environment skips / 52 warnings. The sole failure was an obsolete global R6-API absence assertion in the historical footprint test. Its audit now recognizes only PR49’s exact adapter and checks effective autocast/TF32/determinism flags; all other prohibitions, scientific source and gates remain unchanged.
- Python 3.12.14: all 162 dashboard tests passed (6 Streamlit/pandas deprecation warnings); 263 existing execution/calibration/scientific-freeze/held-out-access/CI-policy checks passed. Existing local launch command returned HTTP 200 for the app and health endpoint. No production experiment, GPU probe or protected observation access. Exact-head remote CI evidence belongs in the focused follow-up PR; no automatic merge.

## Gerçek yürütme adaptörü — 2026-10-26

- Taban main `2870501` (PR48 birleşmiş). Mevcut üreticiler ve streaming eğitim çekirdekleri yeni adaptörlerle bağlandı; eski fixture CAPS/CPU retleri, bilimsel kayıtlar, geosim kimliği ve kapalı compute kapıları değişmedi. Üretim API’si ayrı E17/E16 yetki ve gerçek host/kanıt/custody portları ister; bu portlar bu workspace’te kurulmuş veya kalifiye değildir.
- Gerçek RF doğrulaması: yalnız train/val-select/val-calib için 2 grup/rol, toplam48 gözlem; width2, iki CPU epoch; validation seçimi → üç scorer için16 bilinen val-calib gözlemiyle kalibrasyon → freeze → veri/model checksum kopyası ve çapalı E16 günlüğü geçti. Test dizini/gözlemi yok; GPU/üretim çalışmadı. Bu bir performans sonucu değildir; bağımsız yedek/DR yeterliliği iddia edilmez.
- Gelecek15fit (kanonik9+eşleşmiş dual6), birincil scorer kararı ve kanonik→eşleşmiş değerlendirme sırası `geoml.b2_campaign` ile testten önce bağlanır. Mahalanobis öneridir; araştırmacı seçimi kaydedilmedi. Üretim held-out çıkarımı bu değişiklikte çalıştırılmadı ve ayrı yetki gerektirir.
- [Mevcut kontrol listesinde somut komut ve Linux operatör teslimi](../operations/B2_E18_STAGE_BOUNDARY_CHECKLIST.md#real-execution-adapter-handoff--2026-10-26). Kalıcı CPU/bağımsız backup/journal, imzalayan ve taze revocation/CI kaynağı; sonra ayrı DR04, GPU qualification/DR05 ve final held-out onayı eksik. Satın alma veya otomatik merge yok; `benchmark_complete=false`.

## Gerçek yürütme engelleri — 2026-10-26

- PR47 birleşmiş, taban `b9728526008044bc23fab0d7458c030af65c34d0`; exact-head readiness40316846687 başarısız:107 E4 geçti;7 başarısız/4629 geçti/7 ortam atlaması. Neden C2 aritmetiği değil, belge workflow'larıyla E18 linter uyumsuzluğu. Dar parser/izinli belge-bağımlılığı düzeltmesi136 testle ve bağımsız salt-okunur incelemeyle doğrulandı; son CI sonucu PR'da.
- [Gerçek kod/host/maliyet/onay listesi](../operations/B2_E18_STAGE_BOUNDARY_CHECKLIST.md#actual-execution-blockers-and-release-decisions--2026-10-26). Zorunlu kapsam15fit, opsiyonel co6 ertelendi. Mahalanobis yalnız öneri; karar bekleniyor. Üretim yürütücüsü hâlâ uygulanmamış; yalnız izin kaydı mevcut komutları çalışır yapmaz. Bu çalışma tam üretim entegrasyonu teslimi olarak sunulmaz.
- Bağlı workspace2CPU/8GiB/16,24GiBboş, bağımsız yedek ve kalıcılık doğrulanamadı; ayrı Claude host'u incelenmedi. Satın alma/üretim/eğitim/GPU/held-out yok. `PRODUCTION_LAUNCH_ENABLED=False`, compute kapıları kapalı ve `benchmark_complete=false`.

## C2 karşılaştırmalı deney hazırlığı — 2026-10-26

- Taban `main` `47795c4` (PR #46). Yeni E-numarası yok; tek odaklı belge: [B2_C2_COMPARATIVE_EXPERIMENTS.md](B2_C2_COMPARATIVE_EXPERIMENTS.md). H1 (çapraz kutup), H2 (gözlenen iptal artığı; operatör planına bağlı olduğu için plan rejiminde kalır) ve H3 (operatör planına erişim) **ayrı sorular** olarak ayrıldı; plan bozma (A5) testi H3 kanıtı sayılmaz.
- `B2-C2-ablation/1`: plan bilgisi taşımayan eşleşmiş kontrol (`*_noplan` / `*_planmask`; yalnız plan maskesi kanalı farklı), tam altı-hücre envanter profilleri, çevrimdışı eşleşmiş senaryo-grup karşıtlıkları, önceden ilan edilmiş 21-fit matrisi. Kanonik görünümler ve dokuz-hücre kabulü değişmedi; kaynak karması değiştiği için eski checkpoint'ler reddedilir.
- Sınırlı doğrulama: sızıntı/izolasyon testleri (32 savunma mutasyonunun 32’si öldürüldü), 2 gruplu gerçek-fizik pilotta eşleşmiş kollar için train-only → calibrate → freeze (test rolü açılmadı; yalnız işlevsel/aritmetik doğruluk, eğitim 2 epoch, doğrulama makro-F1 şans düzeyi), evaluate + karşıtlıklar yalnız deterministik stand-in'de. **Hiçbir C2/C3 performans sonucu yoktur;** karşılaştırma tablosu şablonu tamamen NOT RUN.
- **Karar: C2 BLOCKED** — karşılaştırma tasarımı tamam, ancak üretim ölçeği için ortak (C2'ye özgü olmayan) engeller sürüyor: üretim kapsamlı eğitim yürütücüsü yok (CAPS + E9 guard), GPU yolu hiç koşmadı, tam üretim/DR-04 yetkisi yok, tahsis edilmiş host yok, birincil skorer atanmadı (öneri Mahalanobis, araştırmacı onayı gerekir), nihai held-out okuma onaylı değil. Üretim/GPU/LOKO/held-out çalıştırılmadı; `benchmark_complete=false`.

## Tam makale taslağı V1 — 2026-10-26

- Doğrulanan uzak main `7f58150bbcb674cb9985bcfa4ed56391f3b91c8a`: PR44 ve PR45 birleşmiş. [Makale paketi](../../paper/README.md), tam İngilizce Markdown, türetilmiş LaTeX/PDF, T1–T4/S1 tabloları, dört mevcut şekil,14 doğrulanmış birincil atıf ve iddia–kanıt manifesti içeriyor. Yeni E-numarası/mimari yok.
- Kapsam: ölçülmüş GNSS, ölçülmüş katı-hal PA ve simüle GEO ayrı; üç sabit skor birlikte, olumsuz/kararsız sonuçlar ve LC kapsama kaybı korunuyor. Katkı bir yeniden üretilebilirlik/karşılaştırmalı yöntem çalışmasıdır; C2 üstünlüğü, doğrulanmış C3 payload gap, GEO saha veya kaynaktan-kaynağa aktarım iddiası yok.
- Bağımsız model-ajan incelemesindeki yöntem/arşiv/donanım kaynak-bağı bulgusu giderildi; birincil yayın ile metadata/full-text erişim ayrımları [kaynak denetiminde](../../paper/literature_audit.md). Son denetim/derleme ve PR-head CI kanıtı teslim PR'ında; insan yazarlık/yayın onayı değildir.
- Yayın öncesi: Fraunhofer lisans çelişkisi, yazar/kurum ve uygun yayın türü kararı; SmartSpace erişimi opsiyonel/engelli. Sonuç/protokol/onay nesneleri ve bilimsel kod değişmedi; yeni RF/veri/eğitim/GPU/LOKO/held-out çalışması yapılmadı, `benchmark_complete=false`.

## İnceleme ve makale kapsamı — 2026-10-26

- [PR #44](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/44) araştırmacı tarafından `c6b53ba7396e14e654ccf369efa80eb0eaf9fb80` olarak birleşmiş; E18 fixture-sırası düzeltmesi artık main'de, yeniden uygulanmadı. Ham günlük: readiness107 +4539 geçti /7 makine-torch atlaması /46 mevcut uyarı; E18 seçimi2742 geçti. Aşağıdaki eski “main kırmızı” ifadesi `4ea511b` anına aittir.
- [PR #45](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/45) bu main ile birleştirildi; yalnız DURUM çakışması iki girdiyi de koruyarak çözüldü. Yeni deney yok. İki ilgili sentetik fixture-sırası testi +93 sayısal test **95 geçti /75,03s**, hata/atlama yok. Son head CI kanıtı PR'da kaydedilir; otomatik merge yapılmaz.
- [Sonlu C1–C3 matrisi ve makale tablo envanteri](../results/public_data_baselines.md#finite-research-completion-decision--2026-10-26): ölçülmüş GNSS, ölçülmüş PA ve simüle GEO ayrı. En küçük öneri, mevcut verilerle gözlenebilirlik/temsil ve kalibrasyon sınırları makalesi; C2 üstünlüğü ve doğrulanmış C3 payload-gap iddiası henüz yok. Üç skor birlikte raporlanır; held-out'tan ana skor seçilmez. Tam B2 makalesi ayrı ve yetkisiz genişletmedir.
- SmartSpace tekrar giriş HTML'i döndü; [gönderilmemiş erişim talebi ve kesin izin belirsizlikleri](P8_dis_veri.md#smartspace-erişim-kararı-ve-hazır-talep--2026-10-26) hazır. İletişim/ham veri erişimi engelli kalırsa makale yazımı bekletilmez. Compute kapıları ve `benchmark_complete=false` değişmedi.

## Güncel araştırma önceliği — 2026-10-25: önce kamusal/ölçülmüş veri

- Kullanıcı yönlendirmesiyle **mevcut araştırma verisini edinme ve değerlendirme, tam sentetik B2 üretiminin önüne geçti**. Yeni E-numaralı kilometre taşı veya güvenlik çerçevesi eklenmedi. Gerçek uzak taban `5efa287d0fcfd00438497931cce5cdc54f3c3e8d` (PR #42 dışarıdan birleşmiş); eski yerel tamamlanmamış E18 alternatifi `d772857…` stash'inde korundu, yeni veri çalışmasına karıştırılmadı.
- [P8 güncel denetim](P8_dis_veri.md): iki SmartSpace sayfası erişilebilir, ham SharePoint klasörleri giriş/401/403 nedeniyle **engelli**; sıfır ham dosya ve sıfır gerçek SmartSpace performans sonucu. On-board'un beş-bit temiz/alt-bant etiketleri ve NGSO'nun clean-train/validation ayrımı doğrulandı; MAT anahtarı/NGSO test etiket yönü tahmin edilmedi.
- Gerçek Fraunhofer LC ve FIOT dosyaları indirildi; ana kayıt/crop ayrımı ve hash'ler denetlendi. LC'deki184 boş kayıt sayıldı, etiketsiz sekiz dosyaya etiket atanmadı. FIOT yalnız crop0,1.121 ana kayıt; RGB görüntüsü güç veya IQ sayılmadı. Testte0 kayıt/hash sızıntısı; oturum bağımsızlığı bilinmiyor. [Kod/protokol](../../research/public_data/README.md) B2/1 dışında, CPU ve sabit üç skor; eşik yalnız train'den ayrılmış temiz kalibrasyon kayıtlarında.
- [Gerçek sonuçlar ve şekiller](../results/public_data_baselines.md): kullanılabilir LC testinde sinyal-seviyesi AUROC0,984, tespit55/76 ve yanlış alarm0/44; boş pozitif kayıtlar dahil alt sınır55/100. FIOT temiz-uzaklık AUROC0,858, tespit105/162, yanlış alarm3/81. RGB-seviye AUROC0,259 olumsuz sonucu korundu; testten yön/özellik/eşik ayarı yapılmadı. Bunlar **ölçülmüş GNSS içinde verilen kayıt ayrımı**, GEO veya kaynaktan-kaynağa transfer başarısı değil.
- OpenDPD'nin mevcut val-seçilmiş modelleri/kaynakları doğrulandı; fit/PA deneyi tekrarlanmadı. Ham veriler Git dışında; lisans kartı/README çelişkileri saklanıyor. `src/`, `configs/`, B2 bilimsel kayıtları ve compute kapıları değişmedi; B2 held-out açılmadı, üretim/GPU/LOKO yok; `benchmark_complete=false`.

## Güncel uygulama eki — 2026-10-25 (E18: sentetik yürütücü yaşam döngüsü; birleşme sonrası CI kök nedeni ve ikinci inceleme)

- Doğrulanan taban: `ad3e241d63875c4603b5843d8ba7a9fe15532253` (PR #41). E18 [PR #42](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/42) araştırmacı tarafından birleştirildi (`5efa287`, son head `1cbbcc5`). Birleşme sırasında doğrulama raporu, bu DURUM girdisi ve ikinci incelemenin düzeltmeleri henüz yoktu; takip [PR #43](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/43) de araştırmacı tarafından birleştirildi (`4ea511b`, head `8c26490`) — rapor sonuçları, bu girdi ve yeni bir testin fixture-sırası düzeltmesi birleşmeden 27 sn sonra itildi. **`main`'deki readiness CI bu yüzden kırmızıdır** (tek başarısız test, disk hatası yok: 1 başarısız, 4538 geçti) ve raporun sonuç bölümleri "pending" görünür; bu değişiklik ikisini de onarır (aynı dal adı birleşmiş main'den yeniden başlatıldı; birleşmiş PR'lar yeniden kullanılmadı, otomatik birleştirme yapılmadı).
- `scripts/b2_e18_lifecycle.py`: yalnızca uydurma baytları taşıyabilen bağımlılık-enjekte **sentetik** yürütücü yaşam döngüsü (known → test-only → matched). E13 plan doğrulaması, E14 mühürlü şartname, E16 dayanıklı kabul bariyeri/harici günlük/durdurma değerlendiricisi/sınır raporu ve E17 imza + Git soy zinciri + iptal + CI kanıtı birlikte çalışır. Üretim-çalışıyor durumu yoktur; `production_gate` her zaman BLOCKED döner; `PRODUCTION_LAUNCH_ENABLED=False`, iki-grup fixture tavanı, `PINNED_TRUST_ROOT=None` ve E9/E14/E16/E17 kapalı-güvenli sözleşmeleri değişmedi.
- **Birleşme sonrası readiness CI kırmızıydı** ([run 40213947636](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40213947636): 4 başarısız + 9 hata, 4487 geçti, 7 atlandı): 13 testin hepsi `OSError: [Errno 122] Disk quota exceeded`; hiçbiri doğrulama (assert) hatası değil. Kök neden: E18 testleri her testte ~20 MB / ~5 000 dosyalık sentetik dünya kopyasını oturum sonuna kadar tuttu (≈1,2 GB). Düzeltme: her geçen testin geçici ağacı test bitince silinir (başarısız testin ağacı korunur); bilimsel denetimler ve sabitlenmiş dünyalar değişmedi. Yerel ölçüm: tepe geçici boyut ≈106 MB (421 test).
- İkinci bağımsız (model-ajan; **insan onayı değildir**) inceleme: BLOCKER/HIGH yok; üretim/GPU/eğitim/gerçek kimlik bilgisine giden yol bulunmadı. Orta düzey bulgular (CI yargıcının kendi PR'ı tarafından yeniden yazılabilmesi, kurtarmada sınırsız kaynaksız shard kabulü, imzalı yanıtların kendi son kullanma süresinin yok sayılması) ve düşük bulgular giderildi; kalan kalıntılar `docs/plan/B2_E18_EXECUTOR_LIFECYCLE.md` "Known residuals" bölümünde. İş akışı dosyasını koruyabilecek tek şey depo ayarlarıdır (zorunlu inceleme/ruleset/CODEOWNERS); bu depodan yapılandırılamaz ve doğrulanamaz.
- Kesin test sayıları, mutasyon sonuçları, CI bağlantıları ve ölçümler [E18 doğrulamasında](../results/B2_E18_VERIFICATION.md); tasarım ve önce/sonra matrisi [yaşam döngüsü tasarımında](B2_E18_EXECUTOR_LIFECYCLE.md); işletme belgeleri [sınır kontrol listesi](../operations/B2_E18_STAGE_BOUNDARY_CHECKLIST.md) ve [arıza/kurtarma runbook'u](../operations/B2_E18_FAILURE_RECOVERY_RUNBOOK.md).
- Hâlâ sentetik/harici: gerçek güven kökü ve imzalayan/iptal otoritesi, atanmış host ve gerçek CPU/RSS/disk gözlemcisi, bağımsız kalıcı yedek/geri yükleme tatbikatı, harici yalnız-ekleme günlük sink'i ve tekrar-kullanım saklayıcısı, **üretim** K17d meta veri çapraz doğrulaması, DR-04 kaydı ve ayrı yayın kararı, iş akışı dosyaları için dal koruması. E19 başlatılmadı.
- **DR-04 NO-GO — NO COMPUTE AUTHORIZED.** Bilimsel onaylar, D-1'in non-pristine 498/148 bildirimi, D-8 500/35/43/78/465 kimlikleri, 21.350 gözlem/2.450 grup/739 shard, `src/`, `configs/`, geçmiş sonuç ve checkpoint kimlikleri değişmedi. Üretim/GPU/LOKO/held-out kapıları kapalı; `benchmark_complete=false`.

## Güncel uygulama eki — 2026-10-25 (E17: güvenilir salt-okunur yayın kanıtları)

- Doğrulanmış uzak main `d82873967d6eb3a3f8f75a3f0ec9f89637e5873e`; PR #40 birleşmiş. Son PR head'i `3d0b24625c582b472d27fc77524c60f7b1265f27` için iki CI da ham günlüklerle doğrulandı: [E16 run40184290052/job121141684832](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40184290052) **2040 geçti**; [readiness run40184289910/job121141684338](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40184289910) **107 + 3844 geçti, 0 atlama, 46 mevcut uyarı**. Aşağıdaki E16 taslak/devam ifadeleri tarihsel kayıttır.
- `feature/b2-e17-trusted-release-evidence`: üç salt-okunur adaptör; gerçek Ed25519 SSHSIG doğrulaması, kesin Git nesneleri/soy zinciri ve değişiklik allowlist'i, imzalı taze iptal/CI snapshot'ları. Gerçek güven kökü **yapılandırılmadı**: `PINNED_TRUST_ROOT=None`; açık adayda `BLOCKED_TRUST_ROOT_MISSING`. Sentetik anahtarlarla belge-geçerlilik durumu test edilir, gerçek araştırmacı onayı üretilmez. Bütün sonuçlarda `execution_permitted=false`.
- E15/E16 CI'ın yaşayan kodu eski snapshot'a eşitleyen kontrolü düzeltildi; tarihsel bilimsel/operasyonel kayıtlar ve gerçek kapalı kapılar korunuyor. Readiness workflow'u değişmedi; yeni E17 workflow'u sabit 17 dosyalık CPU/sentetik/metadata regresyonunu çalıştırır. Kesin test sayıları, hash'ler ve bağımsız inceleme [E17 doğrulamasında](../results/B2_E17_VERIFICATION.md); son commit CI sonucu ve taslak PR bağlantısı teslim PR'ında kaydedilir.
- [E17 sözleşmesi](B2_E17_TRUSTED_RELEASE_EVIDENCE.md), [imzalayan/iptal politikası](../operations/B2_E17_SIGNER_REVOCATION_POLICY.md), [CI yetki matrisi](../operations/B2_E17_CI_AUTHORITY_MATRIX.md), [E18 devri](B2_E18_EXECUTOR_INTEGRATION_HANDOFF.md). E18 başlatılmadı; gerçek anahtar/kimlik eşlemesi, bağımsız iptal/CI otoritesi, güvenilir saat/tekrar-kullanım kaydı, atanmış host/yedek/restore/günlük, tavanlar, DR-04 kaydı ve ayrı yayın kararı açık.
- **DR-04 NO-GO — NO COMPUTE AUTHORIZED.** Bilimsel onaylar, D-1'in non-pristine 498/148 bildirimi, D-8 500/35/43/78/465 kimlikleri, 21.350 gözlem/2.450 grup/739 shard, `src/`, `configs/`, iptal fiziği, geçmiş sonuç ve checkpoint kimlikleri değişmedi. Üretim/GPU/LOKO/held-out kapıları kapalı, `PRODUCTION_LAUNCH_ENABLED=False`, iki-grup fixture tavanı korunuyor; `benchmark_complete=false`.

## Güncel uygulama eki — 2026-10-25 (E16: üretim entegrasyonu ve DR-04 yayın politikası)

- Doğrulanmış uzak main `09dd104acdde119f5b38098775dc8ee7c9d2e42a` (PR #39 birleşmiş). Taslak PR [#40](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/40), birleştirilmedi; E17 başlatılmadı. **DR-04 NO-GO — hiçbir compute yetkisi verilmedi.**
- Dört yeni, başlatmayan ve veri üretmeyen modül: [`b2_e16_durability.py`](../../scripts/b2_e16_durability.py) (harici dayanıklı kabul bariyeri: doğrula → fsync → yeniden doğrula; sınıflandırma; kanıt koruyan karantina notu; sağlama toplamlı yedek manifesti; restore yeniden doğrulaması; `src/geosim` kimlik etkisi), [`b2_e16_ledger.py`](../../scripts/b2_e16_ledger.py) (hash zincirli harici günlük, olay şartnamesi, saf durdurma-koşulu değerlendiricisi), [`b2_e16_policy.py`](../../scripts/b2_e16_policy.py) (kapsamlı DR-04 operasyonel yetkilendirme politikası, `ci-gate`, yayın sırası denetimi), [`b2_e16_integration.py`](../../scripts/b2_e16_integration.py) (E13/E14 + yukarıdakileri enjekte edilmiş salt-okunur kanıtlar üzerinde birleştiren, daima NO-GO sınır raporu). Beş sentetik test paketi, kapsamlı [workflow](../../.github/workflows/b2-e16-integration-ci.yml); hazır readiness CI ve E15 workflow'u **değiştirilmedi**.
- Belgeler: [mimari ve boşluk/önce-sonra matrisi](B2_E16_PRODUCTION_INTEGRATION.md), [yayın politikası](../operations/B2_E16_RELEASE_POLICY.md), [çalışma zamanı güvenlik listesi](../operations/B2_E16_RUNTIME_SAFETY_CHECKLIST.md), [doğrulama](../results/B2_E16_VERIFICATION.md). Politika: yalnız kanonik **kapalı** kapı durumu (`CLOSED_CANONICAL`) kabul edilir; onaylı-biçimli kayıt yalnız tam provenance, imzalayan, gözden geçirilmiş-commit soy zinciri, iptal ve tazelik denetimleriyle belge-düzeyinde geçerli sayılır ve yine NO-GO kalır. Hash-sırası çevrimi hiçbir hash atlanmadan, yedi adımlı sırayla çözüldü.
- Bağımsız (model-ajan, insan onayı değildir) iki salt-okunur inceleme turu: ilkinde iki MATERIAL bulgu (fazla plan aşaması ile geçerli duruma ulaşma; günlükte kendi bildirdiği olay eylemine güvenme) bulundu, yeniden üretilip düzeltildi; ikinci tur **NO OPEN MATERIAL FINDING**. 100 hedefli mutantın 96'sı öldürüldü, 4'ü eşdeğer/erişilemez.
- **Üretim yürütücüsü yok; hiçbir E16 kontrolü üretim yoluna bağlı değil.** Gerçek host, bağımsız kalıcı yedek ve restore tatbikatı, harici günlük konumu, imza/soy/iptal kaynakları, onaylı tavanlar, DR-04 kaydı, son lock ve ayrı başlatma kararı açık. Bilimsel kayıtlar, kapılar, `src/`, `configs/` ve eski workflow'lar bayt-bayt aynı; `benchmark_complete=false`.

## Güncel uygulama eki — 2026-10-25 (E15: operasyonel karar dosyası)

- Doğrulanmış uzak main `9e176ad20aa1f355adac06e5a22c77b38a616099`; PR #38 birleşmiş. PR #38 son HEAD `03b0197…`, [CI40161909630/job121075064242](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40161909630/job/121075064242): 3232 geçti, 0 başarısız, 7 runner/torch golden-capture atlaması, 46 mevcut pytest uyarısı. E14 raporundaki yayın öncesi taslak ifadeleri tarihsel snapshot'tır.
- [Host yeterlilik şablonu](../operations/B2_E15_HOST_QUALIFICATION.md): atanmış üretim host'u/yedek yok; tüm gerçek ölçümler null / NOT MEASURED / BLOCKED. Sandbox ve CI üretim host'u sayılmadı. [Kaynak/yedek değerlendirmesi](../operations/B2_E15_RESOURCE_AND_BACKUP_ASSESSMENT.md): 33,880 GiB başlangıç boşluğu, CID-düzeltilmiş 23,119–30,069 saat tahmini; 36 saat/42 core-saat ve diğer tavanlar yalnız öneri. 12 GB tek kopya önerisidir; eski kopya + yeni staging en az 17,3362 GB ve ek alan ister.
- [DR-04 karar dosyası](B2_E15_DR04_DECISION_DOSSIER.md): 12 kontrol, VERIFIED4/PARTIAL5/MISSING1/BLOCKED1/NOT AUTHORIZED1; araştırmacı karar/onay/host/tavan alanları boş. [Release sırası](B2_E15_RELEASE_SEQUENCE.md) onaydan sonra lock, CI'ın mevcut kapalı-kapı şartı, onay sonrası kaynak/flag değişiminin kimlik bozması ve geosim değişirse D-8 yeniden türetme/inceleme/kabul bağımlılıklarını kaydeder.
- [Doğrulama](../results/B2_E15_VERIFICATION.md): mevcut sentetik/metadata seçimi bu oturumda 1328 geçti, 0 başarısız/atlama/uyarı (51,36 s pytest; 52,872 s duvar; 279764 KiB çocuk RSS). Ürün kodu/testleri/eski CI değişmedi; yalnız E15 kapsamı için yeni dar sentetik/metadata CI eklendi. Eski tam RF workflow'u E15'in waveform yasağı nedeniyle çalıştırılmadı. Son HEAD CI ve son bağımsız inceleme kanıtı taslak PR'da ayrıca doğrulanır.
- Paket tamamlanması host yeterliliği veya compute yetkisi değildir. Üretim yürütücüsü, gerçek durability/yedek/journal entegrasyonu, host/yedek seçimi, tavanlar, son lock ve ayrı DR-04/release kararları açık. Bilimsel kayıtlar ve D-1/D-8 korunur; gerçek waveform/veri/GPU/LOKO/D-5/final inference çalıştırılmadı. `PRODUCTION_LAUNCH_ENABLED=False`, `benchmark_complete=false`, tüm compute kapıları kapalı.

## Güncel uygulama eki — 2026-10-25 (E14: kapalı üretim mimarisi)

- Güncel uzak taban `5ba972da6d3dee097cfee9cb79a5c1b27a1c139b`; PR #37 birleşmiş. PR #37 son-head CI [40144143316](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40144143316), job `121021801383`: 2938 geçti, 0 başarısız, 7 ortam/torch golden-capture atlaması (geçti sayılmadı), 46 mevcut Matplotlib uyarısı. Önceki E13 belge snapshot'ındaki taslak ifadesi tarihsel kayıttır.
- [E14 mimari kararı](B2_E14_PRODUCTION_LAUNCHER_ARCHITECTURE.md): değişmez hash'li, çalıştırılamayan 739-shard planı ve E13'e bağlı kabul kontrolü; sentetik iki-grup/64-KiB dayanıklılık-karantina/restore referansı; gelecekteki K17d metadata karşılaştırıcısı. Kaynak fizik, konfigürasyonlar, onaylar, E9 guard ve eski fixture sınırları aynı. Yeni script kimlikleri gelecek plan/release kilitlerine bağlanmalıdır; geçmiş sonuç/checkpoint yeniden etiketlenmez.
- [Release kontrol listesi](../operations/B2_E14_RELEASE_GATE_CHECKLIST.md), [yedek/kurtarma prosedürü](../operations/B2_E14_BACKUP_RECOVERY_PROCEDURE.md), [gerçek doğrulama kayıtları](../results/B2_E14_VERIFICATION.md). Bağımsız model-agent incelemesindeki üç önemli sözleşme/TOCTOU bulgusu düzeltildi; dondurulmuş altı dosyada 294 sentetik test geçti, 0 başarısız/atlama/uyarı (12,29 s). Son commit testleri ve CI kanıtı doğrulama raporu/PR'da ayrı verilir; bu inceleme insan onayı değildir.
- Üretim yürütücüsü, fiziksel üreteçlere fsync entegrasyonu, gerçek yedek/restore ve gerçek production K17d karşılaştırması **yok/çalıştırılmadı**. DR-04, host, kalıcı bağımsız yedek, kaynak tavanları, temiz son lock ve ayrı release incelemesi açık. Üretim, GPU probe/eğitim, LOKO, D-5 veya final held-out çalışması yapılmadı. `PRODUCTION_LAUNCH_ENABLED=False`, `benchmark_complete=false`; hiçbir compute kapısı açılmadı.

## Güncel uygulama eki — 2026-10-24 (E13: DR-04 üretim hazırlığı mühendisliği)

- Doğrulanmış taban `943f8c29c00309a7e40f544ea0e57d8bebcc110c` (PR #36 birleşmiş; tam-head CI [run 40127961148](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40127961148): 2213 geçti, 0 başarısız/atlama). **Karar: E13 GENERATION ENGINEERING PREPARED — DR-04 NO-GO — NO COMPUTE AUTHORIZED.**
- Yeni, başlatmayan ve veri üretmeyen [`scripts/b2_e13_generation_plan.py`](../../scripts/b2_e13_generation_plan.py): önerilen bir tam-üretim *planını* (21.350 gözlem, rol/grup/varyant/shard sınırları, kaynak/config/ortam kimlikleri, host, bağımsız yedek aygıtı, açık tavanlar, ilk-shard zamanlama ve durdurma kuralları, D-1 maruziyet ve D-8 K17d yükümlülükleri, DR-04 yetki kaydı) kontrol eder. Rapor her zaman `NO-GO`, `execution_permitted=false`; `src/`, config, kapı ve `PRODUCTION_LAUNCH_ENABLED=False` değişmedi, subprocess/komut üreticisi/callback yok. Testler: `tests/test_b2_e13_generation_plan.py` (sentetik, metadata-only).
- [Hazırlık analizi](B2_E13_GENERATION_READINESS.md) (12 DR-04 kontrolünün gerçek durumu), [DR-04 onay kontrol listesi](../operations/B2_E13_DR04_APPROVAL_CHECKLIST.md), [doğrulama raporu](../results/B2_E13_VERIFICATION.md). Çözülmemiş: DR-04 yazılı yetkisi, host/yedek/tavan tasarımı, kilit (kapı JSON'u kilitte hash'lendiği için onaydan *sonra*), gözden geçirilmiş başlatıcı, üretim ölçeğinde süre/RSS ölçümü, üretim K17d çapraz kontrolü.

## Güncel uygulama eki — 2026-10-24 (E12: D1–D8 bilimsel karar kaydı ve tarihsel test erişimi)

- Doğrulanmış taban `a335eed5fd3ac22eb341aa7ecf148f4efe7bd023`; PR #33/#34/#35 birleşmiş. [Tarihli D1–D8 eki](B2_E12_D1_D8_SCIENTIFIC_APPROVAL_2026-10-24.md) ve [JSON kayıt](b2_e12_d1_d8_decisions_2026-10-24.json) araştırmacının sekiz seçimini kaydeder; önceki onay geçmişi, R1–R10 parametreleri ve compute kapıları değiştirilmez. Aşağıdaki eski bekleyen-karar anlık görüntüleri güncel bilimsel onay sayılmaz.
- Uygulama commit'i `da3770d1fe9c1f1728d6ba686f1dd5e257390601`: legacy CLI/API varsayılan olarak test gözlemi okumayı reddeder. Açık `--allow-test-read`/`allow_test_read=True` yalnız önceden açılmış iki test + iki matched kimliği ve CPU için geçerlidir; isolated modlara, GPU'ya veya üretime yetki vermez. Mevcut 12 grup sınırı korunur; tarihsel erişim ayrıca 3 epoch/width8/batch32 ile daraltılır. Kayıp, eğitim tarifi, iptal algoritması ve P31 kuralları değişmez.
- Yerel E12 sentetik/metadata seçimi **187 geçti, 0 başarısız/atlama/uyarı**, 18,43 s; gerçek model eğitimi/inference kullanılmadı. Metadata doğrulayıcı 500/35/465, cross43/toplam78 ve bütün hash bağlarını sıfır gözlem/dalga biçimi çağrısıyla doğruladı. Bağımsız salt-okunur incelemenin JSON taşması ve sınır anlatımı bulguları giderildi. [Doğrulama ve risk kaydı](../results/B2_E12_D1_D8_VERIFICATION.md); tam regresyon yerelde çalıştırılmadı, yeni head için yetkili sınırlı CI sonucu taslak PR'da doğrulanır.
- D1 test kümesinin pristine olmadığını ve 498/148 duyarlılık satırlarını zorunlu kılar; D4 tek birincil scorer seçimi sonuçlara bakmadan ayrıca ön kayda alınmalıdır. D5 deney tasarımı/kaynak sınırları, DR-04/05/06, üretim yürütücüsü, production-metadata çapraz kontrolü, dokuz checkpoint freeze ve ayrı nihai test okuma izni açık kalır. **SCIENTIFIC DECISIONS RATIFIED — EXECUTION NO-GO**; GPU probu/üretim/eğitim/LOKO yetkisiz, tüm compute onayları null, başlatıcı kapalı, `benchmark_complete=false`.

## Güncel uygulama eki — 2026-10-24 (E9-Preflight: eşzamanlı birleşim doğrulaması)

- PR #28 başı `1539831995b637a187330fd9ac937ee46bf364dc`: ham logla doğrulanan [CI 40095376387/job120876380654](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40095376387/job/120876380654) **1825 geçti, 0 başarısız, 0 atlama, 46 uyarı**. Yerel kalan-depo tekrarı **1710 geçti, 8 atlama**, 1323,91 s; RSS ve yedi makine/Torch altın-kayıt atlaması CI'ın sıfır atlamalı sonucu ile karıştırılmaz. PR dışarıdan birleştirildi; ajan merge/ready işlemi yapmadı.
- Sonraki dış PR #29 birleşimi uzak main'i `a1d0afc522d2207739dc31f352cd9511f8c0a4bc` yaptı ve testte `gate_report` tanımından sonra kalan `blocked` başvurusuyla yeni `NameError` üretti. Yeni tabanda hedef test önce başarısız, yalnız test düzeltmesi sonrası başarılı çalıştı. [Ayrı birleşim kurtarma kanıtı](../results/B2_E9_PREFLIGHT_INTEGRATION_RECOVERY.md); önceki yeşil head sonraki main'in doğrulaması sayılmaz.
- Bilimsel onay/provenance aynen korunur. Üretim/GPU/LOKO/prob yetkisiz; başlatıcı kapalı, `benchmark_complete=false`. Kaynak/config/iş akışı/protokol değişmedi. Son head tam test/CI kanıtı yeni taslak PR'da gerçekten tamamlanınca kaydedilir; E9 yürütücüsü geliştirilmedi.

## Güncel uygulama eki — 2026-10-24 (E9-Preflight: onay sonrası CI kurtarma)

- Gerçek uzak main `d14f31de35ca9de3b88c0c0f8e55d99bbfd98bb7`; PR #26 birleşmiş. K18/K17d/OBS-CANCEL-2 ve R1–R10 bilimsel olarak onaylıdır. Aşağıdaki E7/E8 bekleyen-karar kayıtları tarihsel aday durumlarıdır; güncel onay kaydı [E9 bilimsel kayıt](B2_E9_SCIENTIFIC_DECISION_APPROVAL_2026-10-24.md) dosyasıdır.
- Run40089480035/job120859075834: E4 adımı106 geçti/1 başarısız; kalan depo testleri atlandı. Neden: onaylanan kapıları hâlâ PENDING bekleyen test; ek güncel-durum varsayımları ve yenilenmemiş türetilmiş checklist de yeniden üretildi. [Kök neden ve doğrulama kaydı](../results/B2_E9_PREFLIGHT_CI_RECOVERY.md).
- Bu kurtarma yalnız testleri ve türetilmiş/durum belgelerini düzeltir; kaynak, config, onay, fizik, kayıp ve P31 kuralları değişmez. Bilimsel onay compute izni değildir: tam üretim/GPU/LOKO ve GPU probu yetkisiz, üretim başlatıcısı kapalı, `benchmark_complete=false`.
- Temiz tam doğrulama ve yeni taslak PR head CI sonucu yalnız gerçekten çalıştıktan sonra raporlanır. E9 üretim yürütücüsü bu görevde başlatılmadı; aşağıdaki eski anlık görüntüler bu kayıtla birlikte okunmalıdır.
- **Birleşme sonrası düzeltme (izleme PR'ı):** PR #27 (`a5e3b7b`), kendi tam-head CI'ı kırmızıyken birleşmişti ([run 40092535088](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40092535088/job/120867990644): 2 başarısız, 1709 geçti, 7 atlandı). İki bayat 'şu anki durum' testi (`gates` çıktısı 6 BLOCKED bekliyordu; E7a önerisi anlık görüntüsü canlı kapı dosyasına eşitleniyordu) onarıldı: yalnız üç hesaplama kapısı BLOCKED, bilimsel onaylar eksiksiz kayıtla APPROVED, öneri tarihsel anlık görüntü olarak sabit. Hiçbir kapı, kaynak, yapılandırma veya negatif test değişmedi; iki mutant (hesaplama kapısı onayı, bilimsel kapının PENDING'e dönmesi) iki testi de kırıyor. Yerel tam paket **1825 geçti, 0 başarısız**. Ayrıntı: `docs/results/B2_E9_PREFLIGHT_CI_RECOVERY.md`.

## Güncel uygulama eki — 2026-10-24 (E8: bilimsel protokol dondurma hazırlığı ve üretim kaynak hazırlığı)

- Doğrulanmış `main`: **`4a1cc95913b430fee5c5e7d2e54cf48c9feeb8d8`** (PR #24 birleşmiş). Ham günlükten doğrulanan Actions [run 40064513568](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40064513568) / job 120784837702, baş `d1e0898`: E4 adımı 107 + depo adımı 1664 = **1771 geçti, 7 atlandı, 0 başarısız**. Atlananlar `tests/test_b2_train_diagnostics.py:392` (K18 altın karşılaştırması bu runner'da yeniden üretilemiyor; ayrı bit-özdeşlik testi çalışıyor). Kapı JSON'u ve kontrol listesi bu kanıtla uzlaştırıldı; **hiçbir kapı değişmedi** (K18/K17d/OBS-CANCEL-2 `PENDING_RESEARCHER`, üretim/GPU/LOKO `NOT_AUTHORIZED`, tüm `approval` alanları null, `benchmark_complete=false`).
- Teslimatlar ([P32](P32_b2_e8_freeze_preparation.md)): [karar-onay belgesi](B2_E8_DECISION_APPROVAL.md) (K18, K17d, OBS-CANCEL/2, R1–R10, DR-04/05/06; **öneri ≠ karar**), [aday üretim yapılandırması](b2_e8_candidate_production_config.json) (3 görünüm × tohum 0/1/2, width 16, 30 epoch, batch 32; her araştırmacı değeri `UNAPPROVED`, hiçbir çalıştırıcı okuyamaz, `configs/` dışında), [ana makine/kaynak değerlendirmesi](B2_E8_HOST_RESOURCE_ASSESSMENT.md) + `scripts/b2_e8_budget.py`, salt-okunur `scripts/b2_host_inventory.py`, [GPU sonda belirtimi](b2_e8_gpu_probe_spec.json) (yürütücü yok, çalıştırılmadı), yenilenen [kontrol listesi](B2_E6_PRODUCTION_READINESS_CHECKLIST.md) ve [go/no-go raporu](B2_E8_GO_NO_GO.md): **NO-GO**.
- Ana bulgular: (1) **Onaylanan tarifi çalıştıracak yürütücü yok**: yalıtılmış kipler yalnız CPU ve en çok 2 grup/rol, 2 epoch, width 8, batch 32 (`src/geoml/b2_execution.py:39,92`; `src/geoml/b2_experiment.py:54,819`); R1–R10 onaylansa da fit başlayamaz, `src/geoml` değişikliği kilitten önce ayrı incelenmiş bir kilometre taşı olmalı. (2) Width-8 için yazılan 6 GPU-sa rezervasyonu width 16'ya taşınmadı: dokuz fit için ekran bandı ≈ 10,0–21,9 sa (GPU hesabı + eşzamanlı yükleyici), yalnız analitik; sonda ölçümü şart. (3) `TrainConfig` kod varsayılanları `center_loss_weight=0` ve `plan_shift_fraction=0`; P20'nin 0,005 ve %15 değerleri yalnız `configs/b2_feat.json`'da — "varsayılanlarla" kurulan bir üretim yapılandırması ikisini sessizce düşürür. (4) Kilit ortamı CUDA/cuDNN/sürücü/TF32 bayraklarını kaydetmiyor ve kaynakta TF32 sabitlenmiyor. (5) "Bağımsız incelenmiş sürüm kapısı" makine-denetimli kayıt değil, süreç adımı. (6) Bu sanal makine her iki rol için FAIL (19,7 GiB boş, tek aygıt, GPU yok, 15,1 GiB RAM).
- Sınırlı doğrulama: üretim reddi gerçek komutlarla doğrulandı (`supervisor plan --production` çıkış 3; `run --production --execute` ve sınırsız `run --execute` çıkış 2 REFUSED); hiçbir GPU işlemi, veri üretimi, eğitim veya LOKO çalıştırılmadı. Kontrol listesi PASS 36 / FAIL 0 / BLOCKED 19 / NOT_RUN 1.

## Uygulama eki — 2026-10-24 (E7b: eğitim/test ayrımı ve sınırlı LOKO)

- Doğrulanmış başlangıç `main`: **`ed65eb54632fc4373accebc88452ddf0ff9fadfe`**; PR #22 ve #23 birleşmiş. E7a tekrarlanmadı. Taban head `7a46f5774ddcf9f99af425265a6b0cc2b0ebdb57` için [run40047344666/job120731984575](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40047344666/job/120731984575): **107 geçti /106,48sn +1525 geçti/7 atlandı /716,07sn =1632 geçti**. Ham `-q` günlüğü atlama nedenlerini yazmıyor; belirli test adı/nedeni çıkarılmadı. Bu, E7b'nin yeni head CI kanıtı değildir.
- [P31](P31_b2_e7b_isolated_execution.md): kanonik koşucuya ayrı `train-only`, `calibrate`, `freeze`, `evaluate` aşamaları eklenir. Fitting/özellik türevi Mahalanobis istatistikleri yalnız train; checkpoint seçimi yalnız val-select; eşikler ayrı bilinen val-calib aşamasında sabitlenir. Önerilen tam protokolde üç görünüm × üç açık tohumun dokuz hücresi de doğrulanmadan test gözlemi/çıkarımı açılamaz. Fixture profili bu tam protokol kapısını karşılamış sayılmaz.
- Yeni yürütme CPU smoke ile sınırlı: rol başına en çok iki grup, iki epoch, width≤8, batch≤32. Eski birleşik pilot davranışı rol başına en çok12grup ile korunur. LOKO planı yedi temiz-dışı holdout × üç tohum × açık görünüm seçimini kaydeder; değişmez seçim başına en çok iki CPU hücresi yürütülebilir,21/63-fit sınırsız tarama yoktur. Eksik/uyumsuz durum ve sonuçlar tamamlanmış sayılmaz; seed özetleri ile senaryo-grubu belirsizliği ayrıdır.
- Yeni kaynak hash'leri yeni provenance kimliğidir; tarihsel checkpoint'ler yeniden etiketlenmez/kullanılmaz. Donmuş P20 kayıp, artırımlar, optimizer ve iptal semantiği değişmez. K18 gözlem diagnostiklerinin eğitim/RNG/gradient/seçim davranışını etkilememesi ayrıca doğrulanır. Gerçek held-out popülasyon mühendislik seçimi için kullanılmaz; gerçek test kanıtı, sınırlı stand-in doğrulamaları ve bağımsız inceleme [E7b teslim kaydında](../results/b2_e7b_execution.md) ayrı raporlanır.
- [29 parametre ve R1–R10 önerileri](B2_E7B_DECISION_RECOMMENDATIONS.md) karar değildir. Width16 varsayılan/adayı width8 bütçesini devralmaz; P6 dışı seçim/sizing için ilk fit öncesinde P18 §10 ve sürüm gerekir. K18/K17d/OBS-CANCEL/2 bekliyor; tam üretim/GPU/LOKO yetkisiz; **benchmark_complete=false**. Güncel test/hazırlık sayıları teslim kaydı ve [checklist](B2_E6_PRODUCTION_READINESS_CHECKLIST.md) içindedir; aşağıdaki sayılar tarihsel anlık görüntülerdir.

## Uygulama eki — 2026-10-24 (E7a-HOTFIX: birleşme sonrası güvenilirlik kapanışı)

- Görev öncülü eskimişti: istenen `dd5d965` zaten `main`'deydi (PR #22, `0e8c467`; ağaç, hotfix öncesi dal ucuyla birebir aynı). Cherry-pick boş commit olurdu, yapılmadı. Bunun yerine birleşmiş durum `0e8c467` üzerinde iki bağımsız salt-okunur incelemeyle (denetçi; K18 + kapılar + belgeler) yeniden denetlendi.
- **Hiçbir kapı değişmedi:** `755b474` ile `0e8c467` arasında `configs/`, `src/geosim/`, P18–P22 ve P28 farksız; `decisions` nesnesi aynı (K18/K17d/OBS-CANCEL-2 PENDING_RESEARCHER, full_generation/full_gpu_training/full_loko_sweep NOT_AUTHORIZED, onay alanları null); `benchmark_complete=false` her yerde. `src/geoml` farkı yalnız dört K18 gözlem dosyasıdır.
- **K18:** 755b474 ve 0e8c467 kaynakları ayrı süreçlerde 14 yapılandırmada (fit ve fit_streaming, çok pencereli dahil) karşılaştırıldı: geçmiş, en iyi epok, son durum özeti, doğrulama logit'leri, RNG durumu ve shard sırası 14/14 bit-özdeş; altın değerler değiştirilmemiş 755b474 kodundan yeniden üretildi; NaN/inf ve kapalı terimler eğitimi değiştirmiyor; eski checkpoint'ler yeniden kullanımda ve A5'te reddedilir (`ReplayError`), yeniden etiketlenmez — yani yeniden eğitim gerekir. Bulgu yok (yalnız belge/test cilası: ayrıntılı not P30 §9).
- **Denetçi bulguları (hepsi yeniden üretilerek düzeltildi, her biri için regresyon testi):** (MAJOR) kayıp denemenin CPU ücreti `PYTHONHASHSEED`'i iş parçacığı sayısı sanıyordu (tohum 100000 → çalışma dizini kalıcı olarak CPU tavanını aşıyordu); (MINOR) son denemede günlüğün ortasındaki hasar `STAGES_COMPLETE`/çıkış 0 ile sonuçlanabiliyordu; başarısız `Popen` çalışma dizinini kilitliyordu (log çakışması); SIGTERM'i yok sayan çocuk öldürülen denetçiden sağ çıkıyordu (`PDEATHSIG` artık SIGKILL); kesilmiş/kayıp son denemeden sonra yabancı kök "denetimli" sayılıyordu (artık yalnız çıkış 0 olan deneme kökü kabul eder); çocuklar ortamdaki herhangi bir `geosim`'i içe aktarabiliyordu (`PYTHONPATH=<repo>/src` önde); üretim planı gevşek zamanlama/disk payıyla alt kontrolleri geçirebiliyordu; denetçi/preflight betikleri hiçbir kimliğe girmiyordu (SHA-256 `run.json` ve işarette); tek kayıtlı günlüğün çapasız kalması geçmişi silebiliyordu; `completion.json` doğrulanmıyordu; bozuk durum dosyaları iz bırakarak çöküyordu; gerçek-zamanlı sinyal adlandırma çöküyordu; `--child-wrapper` `tests/` altındaki herhangi bir dosyayı kabul ediyordu (yalnız stand-in).
- **İkinci bağımsız okuma (7 bulgu, BLOCKER/MAJOR yok, hepsi düzeltildi):** biten bir kökün doğrulama denemesi artık kesinti tavanına takılmıyor (kök sonsuza dek reddediliyordu); `journal.head.tmp` ve eksik üst dizin güvenli; `run` sırasındaki iç hata `run_failed` kaydıyla çıkış 3; deneme numaraları günlükteki numaraları yeniden kullanmıyor; kanıt metnindeki RSS aralığı artık JSON'dan hesaplanıyor; `--child-wrapper` ve disk tabanı ifadeleri düzeltildi. Dördü için regresyon testi (eski kodda 4/4 başarısız). Sınırlı gerçek-fizik kanıtı temiz ağaçta (`92f78be`) yeniden üretildi. Bulgu 7 (run.json şema sürümü) bilinçli olarak yapılmadı: PR #22 çalışma dizinleri hiçbir yerde yeniden başlatılmıyor, kilit zaten HEAD kaymasını yakalıyor.
- **Test kalitesi:** denetçi testleri **127 → 166**; incelemedeki sınır/`fsync`/kesinti-bütçesi/çocuk-CPU/disk payı/kuyruk özeti/genesis-parmak izi mutantlarının tamamı ve 20 yeni düzeltme mutantı öldürüldü; sınır sabitleri hazır bilgiyle sabitlendi. K18 `best_epoch` ilişkisi (ilk maksimum, sıfır tabanlı) uçtan uca testlerde kesinleştirildi; CI "kapı kapalı" adımı artık tüm `approval` alanlarının null olduğunu da doğrular.
- **Belgeler:** CLAUDE.md/README/DURUM/P23/kapı JSON'ları "taslak/devam dalı" dilinden birleşmiş duruma çevrildi (PR #21: inceleme öncesi durum, PR #22: düzeltmeler); kontrol listesi **PASS 31 / FAIL 1 / BLOCKED 15 / NOT_RUN 1**; eğitim önerisindeki test sayısı 73 → 89; kanıt satır bağlantıları düzeltildi.
- **Sınırlı gerçek-fizik doğrulama yenilendi** (commit `92f78be`, temiz ağaç, 80 gözlem, 375 sn deneme süresi, sürücü toplamı 391 sn): kuru koşu (4), ilk known shard'ından sonra SIGINT (6), `verify` 5, `complete` reddi (3), denetçiye SIGKILL (çocuk öldü), `supervisor_lost` (tahmini ücret), üçüncü başlatmada tamamlanma, `verify` 0, işaret (kapsam fixture); denetçi/preflight SHA-256'ları kayıtlı; ham günlük 112 kayıt, `Journal.load` ile doğrulanır. Çocuk tepe RSS 566–582 MiB (ölçülen; kayıp denemenin son nabzı 507 MiB); tüm-deneme süresi/gözlem known 4,58, test-only 5,27, matched 4,83 sn (**bant doğrulaması değil**). Önceki (dd5d965) koşunun kanıtı yerini bununla aldı.
- **Testler:** tam paket **1639 test** (1600 + 39).

## Uygulama eki — 2026-10-23 (E7a: üretim mühendisliği engellerinin giderilmesi)

- Taban `main` `755b474` (PR #20 birleşmiş; E6 Actions [run 40004028017](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40004028017), baş `8703a52`: 107 E4 + 1226 diğer = **1333 geçti**). **PR #21 (`5d3f1a3`, ilk E7a durumu `5903637`) araştırmacı tarafından açıldıktan yaklaşık bir dakika sonra, bağımsız inceleme sürerken birleştirildi** (Actions [run 40017354368](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40017354368), job 120633134928: depo adımı **1412 geçti / 7 atlama**, E4 adımı başarılı; atlananlar bu CPU'da kendini atlayan K18 altın testleridir). `main` bu yüzden hâlâ incelemede bulunan kusurları (sıfırdan farklı çıkışta yanlış tamamlanma, çapasız günlük, ücretlendirilmeyen kayıp deneme, şişirilmiş RSS) ve geri alınan "matched daha ucuz" yorumunu içeriyor; bu kusurların düzeltmesi **PR #22** ile (`0e8c467`, baş `8d5bf9b`; Actions [run 40035525938](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/40035525938), job 120693910895: depo adımı **1486 geçti / 7 atlama**, E4 adımı başarılı) birleşti. **Tam üretim, GPU eğitimi ve tam LOKO çalıştırılmadı; hiçbir araştırmacı kapısı değişmedi: K18/K17d/OBS-CANCEL/2 PENDING_RESEARCHER, full_generation/full_gpu_training/full_loko_sweep NOT_AUTHORIZED, benchmark_complete=false.**
- **Hata-kapalı üretim denetçisi** ([P30](P30_b2_e7a_production_supervisor.md), `scripts/b2_production_supervisor.py`, E4 matris çalıştırıcısından ayrı): varsayılan kuru koşu; known → test-only → matched sırası; değişmez kaynak/yapılandırma/ortam kilidi (her aşama ve denemeden önce yeniden doğrulanır); taşınabilir koşu kimliği (plan, tavanlar, zamanlama, kalp atışı ve **başlatıcı**); hash zincirli ve `journal.head` ile ucu sabitlenmiş günlük (her eklemede kuyruk denetimi); `wait4` çıkış kodu/CPU, monoton süre, çocuğun ölçülen RSS'i; wall/CPU/RSS/başarısız-deneme/kesinti/disk tavanları; ilk-shard hız kapısı; SIGINT/SIGTERM; süreç grubu her denemeden sonra boşaltılır; yetim dosyalar silinmeden karantinaya alınır; tamamlanma işareti yalnız planlanan envanter plan altında temiz denetimli bir denemeyle üretildiyse yazılır. Her çocuk komutu `--limit-groups` 1..2 taşımak zorundadır; **üretim başlatması uygulanmadı** (`PRODUCTION_LAUNCH_ENABLED=False`, onaylı kapılarla bile reddedilir).
- **Bağımsız inceleme** (5 mercek: hata-kapalı denetçi, K18 denklik, test kalitesi/mutasyon, eğitim önerisi, belge dürüstlüğü; her bulgu için şüpheci doğrulama; 33 ajanın 31'i bitti, son iki doğrulayıcı disk dolmaya başlayınca durduruldu, bulguları zaten kapatılmıştı). Yeniden üretilen gerçek kusurlar ve düzeltmeleri: (i) çocuk işi bitirip sıfırdan farklı çıkarsa, `SIGCHLD=SIG_IGN` miras alınırsa veya başka shard boyutlu yabancı kökler kopyalanırsa koşu `STAGES_COMPLETE` sayılıyordu → temiz denetimli son deneme, plan–kök isteği eşitliği, `wait_failed`; (ii) kayıp/boşaltılmış/kuyruğu kesilmiş günlük ve elle düzenlenmiş `run.json` kabul ediliyordu → `journal.head`, genesis ve parmak izi çapraz denetimi; (iii) kaybolan deneme 0 s/0 CPU yazılıyor, süreler duvar saatine bağlıydı → kalp atışlarından tahmini üst sınır ücreti, monoton saat; (iv) iki Ctrl-C sağlıklı bir koşuyu çıkmaza sokuyordu → başarısız/kesinti/kayıp ayrı bütçeler; (v) `ru_maxrss` denetçinin kendi bellek tepesini taşıyordu → sorgulanan `VmHWM` ölçülen, `ru_maxrss` üst sınır; (vi) okunamayan ana makine yoklaması koşuyu durdurmuyordu, ceilings dosyası fixture sınırını esnetebiliyordu, SIGTERM'i yok sayan torun süreç lider çıkınca sağ kalıyordu → hepsi hata-kapalı. Şüpheciler iki MAJOR denetçi bulgusunu (tamamlanma kabulü, günlük sürekliliği) MINOR saydı, bütçe bulgusu için "MAJOR savunulabilir, alt uçta" dedi; hepsi yeniden üretildi. Eğitim önerisindeki "Mahalanobis/kabul sabitleri donmuş, P18" atfı yanlıştı (sayılar P20 §6'da ve pilot yapılandırmada; P18'de yok) ve R10'a çevrildi.
- **Test kalitesi:** ilk 69 testte 76 mutantın 27'si hayatta kaldı (sinyal yükseltme, kapı aritmetiği, kümülatif bütçe, canlı/sonradan RSS, envanter, tamamlanma derinliği, ortam temizliği, işaret, günlük dışlayıcılığı …). Eklenen testlerle hedeflenen hayatta kalanların tamamı öldürüldü; iki eşdeğer mutant kaldı (yalnız-lider öldürme artık grup süpürmesiyle kurtarılıyor; preflight'taki rol-kesişim kontrolü `role_groups` arkasında erişilemez). Denetçi testleri **69 → 127**.
- **K18 gözlem tanıları** (`train_diagnostics`; `src/geoml/train.py`, `b2_stream.py`; sonuçlara `best_epoch`/`best_val_macro_f1` eklendi): gradyan, checkpoint seçimi, model çıktısı ve dondurulmuş kayıp değişmez; **CPU fp32** (torch 2.14.1, 1/2/4 iş parçacığı) üzerinde bağımsız karşılaştırmada 268 yapılandırma, 0 uyuşmazlık; **GPU eşliği denenmedi** ve DR-05 sınırlı yoklamasına CUDA parite kontrolü olarak eklenmelidir. `src/geoml` düzenlemeleri checkpoint kaynak parmak izini değiştirir (P28 §6); önceki checkpoint'ler yeniden etiketlenmedi. Tanı koşulsuz açıktır (yeni `TrainConfig` alanı eski checkpoint yüklemesini bozardı); R3 artık yalnız "tut / kilitten önce kaldır" sorar.
- **Aday üretim eğitim önerisi** ([öneri](B2_E7_TRAINING_SPEC_PROPOSAL.md) + JSON): 29 parametre kaydı, **R1–R10** karar cümleleri; donmuş değil, onaylı değil, `configs/` dokunulmadı. İncelemeyle eklenenler: P18 §5 "P6 ayarları, arama yok" gereği P6/`TrainConfig` varsayılanı dışındaki her değer ve her veri-güdümlü epok boyutlandırma P18 §10 girdisi ve sürüm adı ister; cuDNN TF32 torch 2.14.1'de varsayılan açıktır (R6'ya alındı); OneCycleLR etkin beta1'i 0,95→0,85→0,95 döndürür; pencere kurulum tepe belleği iki float32 kopya sayılarak 208,3 MiB (8 grup × 4 shard: 416,5 MiB); eşzamanlı yükleyici tahmini ≈ 93 s/epok, dokuz fit için ≈ 7,0 sa (rezervasyonun ≈ 1,9 katı); kabul 0,95 / Pfa 0,05 / Mahalanobis 0,1 sabitleri P20 ve pilot yapılandırmada yazılıdır, P18'de sayı olarak yoktur (R10 onaylatır).
- **Sınırlı gerçek-fizik doğrulama** ([rapor](../results/b2_e7a_supervisor_verification.md), commit `dd5d965` temiz ağaç, 80 gözlem = 64 known + 10 test-only + 6 matched, 399 s): kuru koşu (çıkış 4, çalışma dizini yok); ilk known shard'ından sonra SIGINT (6); `verify` 5, `complete` reddedildi (3); denetçi ortada SIGKILL edildi, çocuğu onunla öldü; yeniden başlatmada `supervisor_lost` (tahmini ücret) ve üçüncü başlatma tüm aşamaları bitirdi; `verify` 0, tamamlanma işareti (kapsam fixture, production_complete=false). Çocuk tepe RSS 506–572 MiB (ölçülen); tüm-deneme süresi/gözlem known 4,67, test-only 5,29, matched 4,94 sn (başlangıç dahil; **bant doğrulaması değil**). Ham günlük (113 kayıt) olduğu gibi işlenmiştir ve `Journal.load` ile doğrulanır (test var). Önceki sürümdeki "matched daha ucuz" yorumu sabit 6 sn başlangıç payının yapaylığıydı; geri alındı.
- **Testler:** tam paket **1600 test** (taban 1333 → +267); iki parçada ve belge/JSON değişikliklerinden sonra etkilenen 183 testle koşuldu, hepsi geçti; yerel süreler makine yüküne bağlıdır. Hazırlık [denetim listesi](B2_E6_PRODUCTION_READINESS_CHECKLIST.md): **PASS 30, FAIL 1 (LOKO yürütme/birleştirme, kapsam dışı), BLOCKED 15, NOT_RUN 1** (PR #22 başı CI sonucu yukarıda; sonraki sıcak düzeltme için PR açıklamasında).
- **Kalan mühendislik engelleri:** LOKO üretim dağıtıcısı ve çok-tohum birleştirme (FAIL); üretim başlatması uygulanmadı; eğitim yapılandırma değerleri R1–R10, kesinti/yeniden başlatma politikası, genişlik 8 ↔ 16 bütçe uyumsuzluğu, çalıştırıcının eğitim+testi birleştirmesi, eşzamanlı yükleyici, ölçek dışı bellek/süre/disk ölçümü ve makine atanmaması (BLOCKED). **Araştırmacı onayı gerekenler:** K18, K17d, OBS-CANCEL/2; R1–R10 (ve P6 dışı değerler için P18 §10); DR-04 üretim üretimi (makine + wall/çekirdek-saat/disk/yedek tavanları), DR-05 sınırlı GPU yoklaması ve eğitim, DR-06 LOKO.

## Uygulama eki — 2026-10-23 (E5: bilimsel atlas ve üretim hazırlığı)

- Gerçek `origin/main` **79a17ccb0ba9967cc8a31156faab49510e360b3e**, PR #18 birleşmiş. Run39967494290/job120461084118 ham günlükleri: **107 +1121 =1228 geçti**, sıfır hata/atlama; E4 onarımı tekrarlanmadı.
- [Bilimsel atlas](../results/B2_SCIENTIFIC_RESULTS_ATLAS.md): **22 figür/66 PNG300dpi+SVG+PDF**, kaynak SHA256, rol/aşama/grup/gözlem/birim, sürümler ve komut içeren [manifest](../results/b2_figure_manifest.json). Mevcut doğrulanmış fizik pilotundan küçük gösterim özeti çıkarıldı; yeni RF üretimi/eğitim yok. Tekrar üretim testi var.
- Birleşik **25/25,90 replay,154 iptal,64 yeniden hesaplama,870 skor değerlendirmesi** ile korunmuş **9/25** kaydı farklı kimliklerdir, birleştirilmedi. Her kayıt yalnız8 benzersiz fiziksel sahne kullanır. BOUNDED_PILOT/ENGINEERING_VALIDATION; tanıma/sağlamlık veya popülasyon Pfa iddiası yok.
- [Yeni bağımsız salt okunur inceleme](../research/b2_e5_unified_scientific_review.md): temel birleşik E4 üzerinde141test geçti. İlgisiz durum geçici/NPZ dosyalarının silinmesi ve tamamlanmış sonuçta gevşek JSON okuması bulundu; yalnız sahipli dosya adları ve sıkı/sonlu JSON düzeltildi. Donmuş fizik, roller, kayıp, iptal sürümü ve metrik aritmetiği değişmedi. Tarihsel kanıt yeni kaynakla koşulmuş gibi yeniden etiketlenmedi.
- [Üretim planı](B2_E5_PRODUCTION_EXECUTION_PLAN.md) tam **21350** gözlem; yaklaşık23–30saat/8.7GB veri,25GiB çalışma alanı ve yedek önerisi. GPU bütçesi varsayım; ölçülmüş değil. [Altı ayrı araştırmacı kararı](B2_E5_RESEARCHER_DECISIONS.md) öneri durumunda.
- Tam yerel test ve son etkilenen dosya kontrolleri [teslim doğrulama kaydında](../results/b2_e5_validation.json). Yeni PR taslak; otomatik birleştirme yok. **K18/K17d/OBS-CANCEL/2 bekliyor; tam üretim/GPU/LOKO yetkisiz; benchmark_complete=false.** Aşağıdaki ekler tarihsel kayıtlardır; güncel E4 durumu25/25'tir.

## Uygulama eki — 2026-10-23 (E4: çift-pol A5 operatör-planı bozma)

- E4, kullanıcının onayladığı **mühendislik hazırlığı ve sınırlı doğrulama** kapsamında uygulandı; [taslak PR #15](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/15) araştırmacı tarafından `4b736a6` birleştirme commit'iyle `main`'e alındı (kod commit'i `a595bcf`, ağaç aynı). Sözleşme [P28](P28_b2_e4_dual_pol_a5.md) (`B2-A5-eval/1`, `B2-A5-plan/1`) kod, replay ve herhangi bir A5 çıktısı görülmeden önce `b58c658` ile kaydedildi; uygulama sonrası netleştirmeler P28 §13'te ve P18 §10'da günlüklendi. Donmuş fiziksel örnekleme, rol, sınıf, artefakt sürümü, `obs-cancel/1` ve araştırmacı kapıları değişmedi.
- **Nedensel tasarım:** fiziksel gerçek (iletilen taşıyıcılar, olay, yük, çift-pol bağlaşım, kalibre IQ) hiç değişmez; yalnız izleme sistemine söylenen **operatör planı** (`OperatorPlans`, fiziksel plan değil, yeniden normalize edilmez) bozulur. Bozmalar: `shift_±0,5 MHz`, `drop_one`, `phantom`, `authorize_intruder` (yalnız `unauthorized`), `stale_plan`; kapsam `co_only` / `cross_only` / `both` (iki beslemenin RNG akışı `[sahne,1850,idx,pol]` bağımsız; `both` = iki tek-besleme sonucunun birleşimi).
- **İki koşul, ayrı etiketli:** `MASK_ONLY` (depolanmış PSD ve artık, yeniden kurulan maskeler — zayıf kontrol) ve `RECEIVER_CONSISTENT` (sahne artefaktın kendi isteği, doğrulanmış kalibrasyonu ve `obs-cancel/1` ayarlarıyla yeniden oynatılır; `none` oynatması depolanan shard ile **bit düzeyinde** eşleşmeden hiçbir sonuç üretilmez; artık, donmuş `cancel_planned_carriers` ile yalnız co-pol IQ ve bozulmuş co planından yeniden hesaplanır; yalnız co planı değişmişse). Yeni kaynak dosyası yalnız `src/geoml/b2_a5_plan.py`, `b2_a5_replay.py`, `b2_a5.py`; **mevcut hiçbir kaynak dosyası değiştirilmedi** (checkpoint provenance `src/**/*.py` karmalarını içerir; yalnız bu üç ekleme izinli).
- **Sınırlar (kodda ve testte zorunlu):** CPU, ≤2 grup, ≤2 sınıf, çağrı başına tek bozma yapılandırması, ≤16 fiziksel replay, ≤24 iptal; eğitim/üretim/kalibrasyon yok; donmuş checkpoint, Mahalanobis, reddetme eşiği ve clean-val-calib alarm eşiği `geoml.b2_experiment` çıktısından provenance doğrulamasıyla yüklenir. Karşı-olgusal çıktılar **doğruluk değil**, özgün etikete uyum olarak raporlanır; alarm sütunları özgün-temiz/özgün-olay sahneleri içindeki oranlardır.
- **Devam edebilirlik (araştırmacı isteği):** yarım kalan bir çağrı `out/state/` altındaki doğrulanmış sahne durumundan sürer (JSON en son yazılır, SHA-256 + tam deney parmak izine bağlı; yazılmamış `*.tmp`/dizisiz kayıtlar atılır, değiştirilmiş durum reddedilir, sağlama toplamsız sonuç yeniden replay olmadan kurulur). `scripts/run_b2_a5_pilot_matrix.sh` (`scripts/b2_a5_matrix.py` sarmalayıcısı) bitmiş çağrıları atlamaz, her çağrıyı kimlik denetimli CLI'ya devreder. Pilot sırasında bir çağrı SIGKILL ile 4 sahnenin 2'sinde öldürülüp sürdürüldü; sertleştirilmiş kodda ayrıca 3/4 sahnede öldürülüp `3/4 sahne doğrulanmış durumdan sürdürüldü, 1 sahne hesaplandı` ve sonuç kesintisiz koşunun `cost`/`resume`/`reproduction_command` dışındaki her alanına eşit çıktı. 2. tur inceleme sonrası (PR #17): sahne JSON'unun tüm üst verisi için sağlama toplamı (`B2-A5-scene-state/2`), dizilerin yalnız uygulanan sahnelerde bulunması, kütüphane/platform ortam bağı, çıktı dizini kilidi ve girdilerle çakışma yasağı, yalnız modülün kendi geçici dosyalarının silinmesi; matris sürücüsü başarısız veya sonuçsuz çağrıyı gizleyemez (sıfırdan farklı çıkış, çağrı başına günlük, açık kısmi kapsam).
- **Pilot (sınırlı):** 25 ayrı çağrı (known 19, matched 6), **90 replay / 90 parite denetimi bit-eşit** (PSD, maske, artık ve 31 anahtarlı metadata; aynı makine), 154 iptal değerlendirmesi, 64 alıcı yeniden hesabı, 870 puanlanan örnek. Matris birleşik son kodda (`5e824fe`) `scripts/run_b2_a5_pilot_matrix.sh` → `scripts/b2_a5_matrix.py` ile yeniden koşuldu: **`MATRIX_COMPLETE completed=25/25 pending=0 failed=0 missing=0`**, 680 s; bilimsel içerik `a595bcf`/`7ec5eee` koşularıyla aynı (yalnız özetleyicinin eklediği yeni alanlar farklı). Co planı yanlışken çekirdek iptal derinliği ±0,5 MHz kaymada ≈ −8 dB, `stale_plan`'da ≈ −13 dB, `drop_one`'da −6…−8 dB; `cross_only` hiçbir co-pol istatistiğini değiştirmez; yetkilendirilen davetsiz taşıyıcı artıktan silinir (`MASK_ONLY` bunu gösteremez); mask yeniden kurulumu bile tüm göreli seviyeleri normalizasyon referansı üzerinden kaydırır. **Checkpoint'ler şans düzeyinde stand-in'dir** (3 epoch, 16 örnek); model düzeyi sayılar yürütme kanıtıdır, dayanıklılık veya tanıma sonucu değildir. Ayrıntı ve sınırlar: [pilot notu](../results/b2_a5_dual_pol_pilot.md), [özet JSON](../results/b2_a5_dual_pol_pilot.json). Paralel oturumun ayrı, farklı fixture üzerindeki **9/25 kısmi** kurtarma kaydı olduğu gibi korunur: [kısmi pilot notu](../results/b2_a5_postmerge_partial_pilot.md).
- **Testler:** E4 için 141 test (plan 25, gerçek fizikli replay 18, değerlendirme 23, negatif/sızıntı/artefakt 19, devam 15, özet 7, matris orkestrasyonu 23, sahne-durumu bütünlüğü 11). Birleşik son kodda (`5e824fe`) yerel tam paket **1228 geçti / 522,12 s**, 0 başarısız (süreler makine yüküne bağlı); birleştirme sonrası `origin/main@ed5c603` 6 testte başarısızdı (iki sertleştirmenin çakışan hunk'larında bir taraf tutulmuştu) — düzeltildi. GitHub Actions PR #15 başı `a595bcf`: run 39947778403 **başarılı** (E4 adımı 95 geçti / 116,27 s; kalan paket 1087 geçti / 234,45 s; Python 3.12.15). Bağımsız salt-okunur incelemeler: uygulama oturumunun iki turu ([kayıt](../research/b2_e4_red_team_review.md)) ve paralel oturumun birleştirme sonrası incelemesi ([kayıt](../research/b2_e4_postmerge_review.md)); ikisi de blocker bulmadı, birleşik `scene-state/2` + ortam bağı + kilit kodu tek bütün olarak yeniden incelenmedi.
- **Açık:** donmuş eğitimli checkpoint yok → tanıma düzeyi A5 soruları (ASI-yetkisiz karışıklığı, plan-tutarlılık başı, kapalı küme uyumu) beklemede; baseline'lar yalnız girdi yeniden hesabı (donmuş baseline modeli/eşiği yok); iki grupla aralık anlamsız; makineler arası bit-parite denenmedi; karşı-olgusal operasyonel etiket anlamı belirsiz (P28 §7). K18, K17d, OBS-CANCEL/2 bekliyor; **tam üretim, GPU eğitimi, tam LOKO başlatılmadı**; benchmark_complete=false.

## Uygulama eki — 2026-10-23 (E3b: uzman özellik + XGBoost)

- E3b uygulama commit'i `d88c689100f1482670f0a8bfb08e8093df12905a`, [PR #14](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/14) birleşti (`ff81cae…`). Son head `25f984d16653a59cd28c3ca7463763faee4a94f7`, run39928576202/job120330933282: **1087 geçti, 0 atlama/hata /234,26 sn**. İlk CI run39927676691/job120327984394 yalnız kurulumda başarısızdı: Python3.11, XGBoost3.4.1'in Python>=3.12 gereksinimini karşılamadı; o işte testler çalışmadı. Hiçbir bilimsel kontrol kaldırılmadan Python3.12 düzeltmesi yapıldı. Tarihsel yerel düzeltme sonrası odaklı **63 geçti /23,87 sn** ve tam paket **1086 geçti +1 RSS atlaması** uzak sonuçtan ayrı korunur.
- [P27](P27_b2_e3b_xgboost_baseline.md) koddan/fitting/test değerlendirmesinden önce `c58572c47ee02c050916eb3abcce84a22e858f0f` ile kaydedildi. `B2-expert/1` tam 26 sabit özellik; yalnız kalibre co/cross PSD, operatör maskeleri ve mevcut P20 obs-cancel/1 artığı. Simülatör gerçeği özellik girdisi değil; P21b'ye geçilmedi.
- `xgboost-cpu==3.4.1`, seed 0, CPU hist/thread 1, tek 16-round fit; yalnız val-select macro-F1 ile ön kayıtlı 8/16 prefix seçimi. Ortalama/SD ve ağaçlar yalnız train; alarm eşiği yalnız clean val-calib (%95 higher, katı `>`). Binary `1-P(clean)` ile sekiz sınıflı argmax ve MSP `1-max(P)`/OSCR ayrı raporlanır; EDSC OSCR null kalır.
- Son odaklı **63 geçti / 10,74 s**; bağımsız inceleme **63 geçti / 12,67 s**, önemli açık bulgu yok. Native UBJ/JSON model durumu sürüm/sıra/veri/kaynak/fitted popülasyon/istatistik/eşik kimliklerine bağlandı; bozuk/uyumsuz reuse reddedilir. Tam paket **1086 geçti, 1 ortam kaynaklı atlama, 0 hata / 316,76 s**; alt süreç **318,507409 s**, tepe süreç RSS **1285020 KiB**. Tek atlama mevcut E1 `/proc/self/clear_refs` RSS testidir; geçmiş veya uzak koşularla karıştırılmadı.
- Tek gerçek küçük CPU pilotu: 16 train, 16 val-select, 16 val-calib, 16 known-test, +10 unknown, +6 matched; yeni RF veri üretimi yok. Süre 5,535426 s, tepe RSS 258400 KiB. Val-select sabit adaylardan 16 round seçti; test kapalı doğruluğu 6/16, clean kalibrasyon alarmı 0/2, test clean alarmı 1/2. İki temiz örnek Pfa=%5'i doğrulamaz; tüm sayılar yürütme/pilot kanıtıdır.
- Bağımsız özellik aritmetiği: 3 train gözlemi × 26 özellik, en büyük fark 1,13e-14; kodda/testte önemli açık bulgu kalmadı. [Sonuç notu](../results/b2_xgb_baseline.md) ve [inceleme](../research/b2_e3b_review.md). K18/K17d/OBS-CANCEL/2 bekliyor; tam üretim/GPU/LOKO/A5 başlatılmadı; benchmark_complete=false.


Doğrulanmış E3a teslim kapanışı (2026-10-23): **PR #11 birleşti** (`af5910c6e1598a90bf2afe864ca23acd0f381c02`), **PR #12 birleşti** (`9300620c13ae81cf16b1ef6ec9e59f2a6026f53c`, güncel uzak main). Uygulama CI run39921568709/job120307794277/head`ec47a90…`: **1024 geçti / 0 atlama / 249,90s**. Belge CI run39922726893/job120311592843/head`bb589b4…`: **1024 geçti / 0 atlama / 223,50s**. Yerel **1023 geçti +1 `/proc/self/clear_refs` atlaması** ayrı ortam kanıtı olarak korunur. Önceki “taslak PR #11” ve “yalnız E2 CI” ifadeleri tarihsel anlık görüntülerdir; güncel durum bu kayıt ve gateJSON içindedir. Araştırmacı onayları değişmedi; E3b için yalnız mühendislik önkoşulu karşılandı.

Son teslim kontrolü (2026-10-23): güncel `main` değişmedi; tam 17 E3a dosyası, yalnız ek P18 günlüğü ve değişmeyen onaylar doğrulandı. Son hedefli koşu **46 geçti / 8,78 s**; ham-NPZ denetimi tekrar geçti. Yeni PR-head CI sonucu yayınlandıktan sonra taslak PR açıklamasında commit/run bağlantılarıyla kaydedilir. Önceki tam paket kaydı korunur; bu teslim oturumunda tam paket ayrıca **1023 geçti / 1 ortam kaynaklı atlama / 0 hata, 343,50 s** olarak tekrarlandı (alt süreç 346,210088 s, tepe süreç RSS 1272224 KiB). Tek atlama yine `/proc/self/clear_refs` kısıtlı E1 RSS testidir. Uygulama commit’i `ec47a90b9e8f9ed756bee822d1c2b548830951ee` normal push ile yayımlandı; [taslak PR #11](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/11) açık ve birleşmedi. Nihai head CI kanıtı PR açıklamasından izlenir; E3b başlatılmadı.
Son güncelleme: 2026-10-22 (E3a sınırlı EDSC uygulaması, E2 birleşme/CI kanıtı; temel deney durumu 2026-10-10) · Bu dosya "şu an neredeyiz, ne eksik" sorusunun tek yanıtıdır; her oturum sonunda güncellenir.

## Uygulama eki — 2026-10-22 (E3a: sınırlı EDSC baseline)

- [P26](P26_b2_e3a_edsc_baseline.md), **EDSC/1**: `geoml.edsc` gözlemli `obs-cancel/1` artığının 36 MHz banttaki doğrusal ortalama PSD'sini, gözlenen co-pol planlı taşıyıcı çekirdeklerinin ortak güç referansına oranlar; yüksek skor daha fazla anomali kanıtıdır. `geoml.b2_edsc` E1 doğrulama/akış yolunu kullanır. P21b alıcısına geçilmedi, dondurulmuş fizik/veri sürümleri değişmedi.
- Eşik yalnız bilinen `val-calib` içindeki `clean` gözlemlerinden, sabit üst ampirik %95 quantile ve katı `score > threshold` kuralıyla alınır. Nominal Pfa %5; gerçekleşen alarm sayısı/payda ayrıca verilir. En az iki temiz senaryo grubu mühendislik korumasıdır; iki temiz pilot örneği popülasyon Pfa'sını doğrulamaz. Test/test-matched hiçbir uyum veya kalibrasyona girmez.
- `geoml.b2_edsc_metrics`: bilinmeyen-pozitif AUROC/AUPR/FPR@95TPR, açık paydalı ikili algılama/yanlış-alarm, aile ve sabit işletim-koşulu alt grupları, senaryo bootstrap CI ve K17c eşleşmiş ASI/unauthorized **algılama** farkı. Çok sınıflı doğruluk, OSCR ve sınıf tahminleri desteklenmediği için gerekçe/sayımla `null`. CA-CFAR ve dondurulmuş sinir ağı skorları için ortak örnek/provenans/temiz-Pfa karşılaştırma arayüzü var; mevcut %95 bilinen-kabul eşikleri aynı işletim noktası sayılmaz.
- Odaklı doğrulama **46 geçti, 15,49 s**. Bağımsız salt-okunur inceleme tekrarında **46 geçti, 15,89 s**; tam değerlendirme grupları, bilinen-artefakt bağlama/alıcı kalibrasyonu ve skorlayıcı kimliği/eşik/protokol/payda doğrulamalarıyla ilgili maddi bulgular kapatıldı; açık maddi engel kalmadı. Tam depo paketi: **1023 geçti, 1 ortam kaynaklı atlama, 0 başarısız; pytest 376,44 s**, alt süreç **378,396741 s**, tepe RSS **1281420 KiB**, çıkış kodu 0. Atlanan mevcut test `tests/test_b2_stream.py::test_streaming_peak_memory_stays_below_the_whole_dataset_footprint`: bu ortam `/proc/self/clear_refs` ile tepe-RSS sıfırlamayı desteklemiyor (`peak_reset=false`); E1 bellek karşılaştırması bu koşuda yeniden doğrulanmış sayılmadı.
- Mevcut gerçek küçük artefaktlarla tek sıkı sınırlı uçtan uca smoke: **4,431314 s**, tepe RSS **251600 KiB**, **64 bilinen + 10 yalnız-test + 6 eşleşmiş** gözlem, **iki temiz val-calib** örneği. Veri üretilmedi, model/GPU eğitimi yapılmadı. Bu yürütme/provenans kanıtıdır; tanıma başarısı veya %5 Pfa hassasiyet kanıtı değildir. Komutlar ve sınırlar [sonuç raporunda](../results/b2_edsc_baseline.md).
- Bağımsız ham-NPZ aritmetik denetimi (`scripts/check_b2_edsc_smoke.py`): **32 skor**, saklı skorlarla en büyük fark **2,13 × 10⁻¹⁴ dB**, eşik farkı **7,11 × 10⁻¹⁵ dB**; alarm sayıları doğrulandı. Ölçülen alt süreç **0,316785 s**, tepe RSS **27736 KiB**. Bu yeniden hesaplama istatistik/provenans doğrulamasıdır; yeni bilimsel performans kanıtı değildir.
- **Kalan:** E3b XGBoost, üretim LOKO yürütme/çok-tohum birleştirme, tam çift-pol A5 ve onaylı tam benchmark. K18/K17d/OBS-CANCEL/2 bekliyor; tam üretim/GPU/LOKO yetkisi yok; `benchmark_complete=false`.

## Doğrulanmış uzak durum — 2026-10-22 (E3a başlangıcı)

- `git fetch origin main` sonrasında yerel HEAD ve `origin/main`: **`2cc473fad07fc08984c17e212a06ddb26409a9cd`**. [PR #10](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/pull/10), 2026-10-22 08:24:23 UTC'de bu commit ile birleşmiş; E2 artık taslak PR durumunda değildir. E3a dalı güncel tabandan açıldı: `feature/b2-e3a-edsc-baseline`.
- GitHub API'de PR #10 başı **`a138608faed6beae16c24170ccec06aa6dba3f9b`** için [Actions `39741030340`](https://github.com/mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders/actions/runs/39741030340) `completed/success`; iş `119698005413` ve depo test adımı başarılı. Bu E2 kanıtıdır; E3a CI sonucu değildir. Önceki yerel **978 test** tarihi kanıttır; E3a doğrulaması ayrı kaydedilir.
- [E3a bağlam kaydı](../research/b2_e3a_context_ledger.md): kurallar/protokoller, mevcut uygulama, açık bileşenler, küçük artefaktların kimlik/sayıları ve bilimsel/hesaplama sınırları. Hazır gerçek küçük artefaktlarda yalnız **iki temiz val-calib gözlemi** var; %5 Pfa için hassasiyet iddiasına yetmez.
- Bu durum düzeltmesi hiçbir araştırmacı kararını veya onayı değiştirmez: **K18, K17d ve OBS-CANCEL/2 bekliyor**; tam B2 üretimi, GPU eğitimi ve tam LOKO yetkilendirilmiş değildir; `benchmark_complete=false`.

## Uygulama eki — 2026-10-22 (E2 ilk dilim: sınırlı LOKO harness)

- Güncel `main` `5a65062`: E1, PR #9 ile birleşmiş; dal başı `3f484a6` için Actions `39602354253` başarılı olarak doğrulandı. Önceki E1/CI plan durumları güncellendi; araştırmacı kararları değişmedi.
- [P25](P25_b2_e2_loko_harness.md): `geoml.b2_loko`, yedi temiz-dışı sınıf için üç tohumlu deterministik plan oluşturur. Varsayılan yalnız plan; yürütme tek fold/görünüm, CPU, rol başına en çok iki grup ve iki epok ile sınırlı.
- Dışarıda tutulan sınıf ön işlemeden önce train/val-select/val-calib rollerinden çıkarılır; kalan yedi etiket açıkça yeniden numaralanır, `clean` sıfır kalır. Mahalanobis ve eşikler test çıkarımından önce sabitlenir. Kaynak shard doğrulamaları korunur; yeniden kullanım checkpoint ve türetilmiş dosya kimliklerini doğrular.
- Testte aynı gruptaki yedi bilinen + bir dışarıda tutulan varyant birlikte raporlanır; ranking CI senaryo gruplarını eşleşmiş bootstrap ile örnekler. Paydalar ve örnek/grup sayıları açıktır; boş metrikler ve tek-grup CI null. Tohum belirsizliği dahil değildir.
- Doğrulama: yeni 9 test **47,10 s**; tam paket **978 geçti, 1014,36 s (16 dk 54 s)**; syntax/strict gate kontrolü ve bağımsız inceleme tamamlandı. Ölçülen sınırlar: [sonuç notu](../results/b2_loko_harness.md). Sentetik fikstürler yürütme kanıtıdır; RF/model başarısı değildir.
- **Kalan:** üretim LOKO dispatcher/çok-tohum birleştirme, EDSC/XGBoost, tam çift-pol A5. K18/K17d/OBS-CANCEL/2 ve tam üretim/GPU/LOKO onayları bekliyor; hiçbiri başlatılmadı, `benchmark_complete=false`. E2 PR #10 ile birleşti (yukarıdaki doğrulanmış uzak durum); otomatik birleşme yetkisi verilmedi.

## Uygulama eki — 2026-10-21 (E1: kanonik `geoml.b2_experiment` için bellek sınırlı akış veri yolu)

- **Başlangıç:** `main` `0f75dea` (PR #7 ve #8 birleşmiş); dal `feature/b2-e1-streaming-loader`. Temel paket bu tabanda yeniden koşuldu: **955 test geçti** (4 dk 16 s, 4 CPU). P23 iş paketi **E1** uygulandı; LOKO/EDSC/XGBoost/A5 (E2–E4) bu dilimde yok.
- **Sorun (kodda doğrulandı):** koşucu dört rolü `load_b2_split` ile birleştiriyor, `geoml.train.fit/infer` bütün rolü float32'ye açıyordu (tam ölçekte yalnız train için ≈ 7,9 GB girdi + ≈ 4,7 GB float16 kaynak). P21b'nin `B2-features/1` akış yükleyicisi **referans** alındı, format/alıcı/merkez-kaybı sözleşmesi farklı olduğu için **devralınmadı**.
- **Kodlanan ([P24](P24_b2_e1_streaming_loader.md), `src/geoml/b2_stream.py`):** `open_b2_known/open_b2_test/open_b2_matched` artefaktı **bir kez** shard shard doğrular (descriptor, sha256, diziler, metadata, kalibrasyon) ve yalnız küçük örnek-başı dizileri (`label`, `seed`, `plan_consistency`, aile/kutu, küçük metadata projeksiyonu) bellekte tutar; kimlik `b2_fingerprint` ile birebir aynı. `B2Source.shards(order)` her okumada yeniden doğrular ve açılış indeksiyle tutarlılığı denetler; `fetch` yalnız istenen satırların shard'larını okur (eşleşmiş spektrogram figürleri). `fit_streaming` = `geoml.train.fit` ile **aynı algoritma** (model, AdamW, OneCycle, CE + dondurulmuş merkez kaybı + plan BCE, K17b plan kaydırma tam ön işlemeyle, ayna/kaydırma artırımı, val-select makro-F1 seçimi, yalnız train'den mutlak referans); yalnız örnek sırası değişir: `n_shards > window_shards` ise shard'lar epok başına permütasyon, pencere içinde örnek permütasyonu, pencereler arası **taşıma** ile epok başına tam `ceil(N/batch)` adım. Tek pencerede eski eğiticiyle **bit-özdeş** (testle). `infer_streaming` bir ham shard + bir ön işlenmiş yığın tutar. geosim okuyucularına geriye dönük uyumlu `indices` sırası ve `on_shard` geri çağrısı eklendi; `load_b2_split` ve `geoml.train` değişmedi. Deney yapılandırmasına `window_shards` (varsayılan 4) eklendi; `TrainConfig`'e girmez, eski checkpoint'ler doğrulanır. `results.json` → `runtime.loader`.
- **Parite kanıtı (gerçek pilot, 64 bilinen + 10 + 6 gözlem):** akış koşusu önceki eski-yol koşusuyla (`runs/b2-full-pilot`) **üç görünümde de aynı eğitim geçmişi, 48/48 aynı test tahmini, bilinmeyen skor farkı 0,0**; `--reuse` doğrulandı. Birim düzeyinde: tek pencerede ağırlıklar ve geçmiş birebir; çıkarım 1e-5 toleransında (yığın sınırı etkisi, beyan edilmiş).
- **Bellek/verim ölçümü ([sonuç notu](../results/b2_streaming_memory.md), `scripts/profile_b2_experiment_memory.py`, ayrı alt süreçler, içe aktarma sonrası sıfırlanan tepe-RSS):** 384 gözlem/rol sentetik-düzen fikstüründe (gerçek yazıcı/doğrulayıcı, sahte fizik; 6 shard × 24 MiB) eski yol **+2456 MiB**, akış pencere 1 **+491 MiB**, pencere 4 **+681 MiB**; artışın ≈ 320 MiB'i veriden bağımsız torch çekirdek/optimizer payıdır (16 gözlemlik gerçek pilotta aynı değer). Doğrulamalı okuma ≈ 430 gözlem/s (1 536 gözlem 3,6 s), ön işleme ≈ 270 gözlem/s (yük altında), eski yol çıkarımı 46 → akış 78 gözlem/s; eğitim hızı aynı düzeyde (19 → 22–24 gözlem/s, CPU). Tam ölçek **ölçülmedi**; sınır tahsis deseninden akıl yürütülür (pencere × shard + sabit pay).
- **Doğrulama:** `tests/test_b2_stream.py` (14 test: örnek/ön işleme paritesi, bit-özdeş eğitim, deterministik sıra ve taşıma, replay, sızıntı/rol/yalnız-test reddi, bozulmuş istek/manifest, aşama uyumsuzluğu, bozuk/eksik/tamamlanmamış shard, yineleme ve indeks kayması, uçtan uca disk artefaktı koşusu — eşikler yalnız val-calib, Mahalanobis yalnız train, çıktı uyumluluğu, `--reuse` —, alt süreçte ölçülen bellek farkı) + `tests/test_b2_experiment.py` fikstürleri yeni kaynaklara uyarlandı. Tam paket sonucu bu ekin altındaki PR açıklamasında ve Türkçe raporda.
- **Sınırlar:** tek pencere dışında parite "aynı algoritma, farklı deterministik sıra"dır; NPZ `numpy.load` ile shard başına okunur (bellek eşleme değil); her epok train shard'ları yeniden okunur ve doğrulanır (tam ölçekte ≈ 4,7 GB/epok I/O + sha256 — ölçülmedi, tahmin); ön işlenmiş önbellek bilinçli olarak eklenmedi (yeni türetilmiş artefakt olurdu). K18/K17d/OBS-CANCEL/2 **değişmedi, onay bekliyor**; tam üretim ve GPU eğitimi **başlatılmadı**; `benchmark_complete=false`.

## Planlama eki — 2026-10-21 (B2 Production Readiness planı; uygulanmış sonuç değil)

- Güncel `main` tabanı `ff1418f` (PR #7 birleşti). [P23](P23_b2_production_readiness.md), [Claude Code master prompt](../agent_prompts/B2_PRODUCTION_READINESS_MASTER_PROMPT.md) ve [karar kapıları JSON](b2_readiness_gates_2026-10-21.json) yeni aşamanın **planlama çıktılarıdır**; streaming/LOKO/EDSC/XGBoost/A5 işlerinin tamamlandığını göstermez.
- Hafif GitHub Actions test iş akışı `.github/workflows/b2-readiness-ci.yml` taslağı eklendi; bu dalda CI sonucu ayrıca doğrulanmalıdır. Önceden raporlanan **955 test** bu düzenlemede yeniden çalıştırılmadı.
- K18, K17d ve OBS-CANCEL/2 kararları **onay bekliyor**; tam veri üretimi (~23–30 saat, ~8,7 GB tahmin), tam GPU eğitimi, LOKO taraması ve `main` birleşmesi yetkilendirilmiş değildir. `benchmark_complete=false`.



## Uygulama eki — 2026-10-21 (dördüncü dilim: K17c eşleşmiş küme, maliyet profili, üretim hazırlığı)

- **Başlangıç:** yerel dal `6b003b8`; uzak dal 3 commit ileriydi (PR #5 birleşmesi, `24feaa6` paralel gözlemli-alıcı geliştirme aşaması `B2-features/1`/`B2-observed-dev/1`, main birleşmesi). Fast-forward alındı (`82d6e7a`), temel paket **938 test geçti**. Belge çakışması: iki P21 dosyası var; bu belgede **P21a** = yalnız-test aileleri, **P21b** = gözlemli alıcı. İki iptal/merkez-kaybı sözleşmesi (P20: 0,005 × toplam; P21b: 0,01 × ortalama) K18 denetiminde karşılaştırıldı.
- **K17c kodlandı — `B2-match/1`** ([P22](P22_b2_matched_asi.md), `geosim.b2_matched_dataset`, `b2_scenarios.prepare_matched_scene`, `asi.adjacent_satellite_uplink_at_level`): `test-matched` rolü (3 300 000–3 300 149), grup başına `clean`/`adjacent_satellite`/`unauthorized`; ortak C/I_psd ~ U(4, 13), ortak (Rs, α, mod), aynı plan/link/akış/aktiflik/kalibrasyon/iptal; yalnız yerleşim farklı. RNG `[grup, 1840]`; bağlı bilinen artefaktın kalibrasyonu kopyalanır; farklı fizik/iptal reddedilir. Kutular dondurulmuş; 150 grupta 50/54/46; 4 grupta plan yenilendi. Doğal dağılım değil kontrollü müdahale; kayıtlarda `within_natural_range` bayrakları ve sınır notu.
- **Eşleşme gerçek:** istenen güç birebir (1e-12), referans aynı, oracle enjekte güç iki olay için aynı (+0,04 / +0,17 dB istekten sapma, sonlu sembol istatistiği); gözlenebilir bant içi yükselme yerleşime bağlı farklı (ASI planlı taşıyıcıyla bandı paylaşır), iptal artığında ikisi eşit (13,9 / 15,1 ve 10,1 / 10,0 dB) → kalan ipucu plan maskesi. [Pilot](../results/b2_matched_pilot.md).
- **Eşleşmiş değerlendirme:** `geoml.b2_experiment --matched-data`: 3×8 ve ret sütunlu 3×9 karışıklık, çift içi 2×2 (temiz/diğer/ret sayılarıyla, payda tam), sınıf başına recall/precision + grup bootstrap, dondurulmuş kutular, doğal test rolüyle kutu karşılaştırması, sabit tohumlu temsilî spektrogram çiftleri (`figures/`). Pilot checkpoint'leri şans düzeyinde; yalnız yürütme kanıtı.
- **Maliyet profili:** `scripts/profile_b2_generation.py`; 20 grup × 3 = 60 gözlem iptal ile/iptal olmaksızın, yeniden doğrulama süresi; [bütçe](../results/b2_production_budget.md). Ölçülen ve tahmin ayrılmış; tam üretim ve GPU eğitimi başlatılmadı.
- **Karar denetimleri (P22 §6):** K18 — iki sözleşme D/2 kat farklı (genişlik 8'de 64×); pilot gömüleri çökmüş (rms 0,03–0,06), merkez terimi her iki sözleşmede ihmal edilebilir; öneri: toplam (kare Öklid) sözleşmesi, λ = 0,005 ön kayıt, tam koşuda yalnız train'de merkez/CE günlüğü; **onay bekler**. K17d — 500 test grubunun 78'inde eksik taşıyıcı, 35'i co feed; co-feed düşmelerinde downlink ASI sapması ortanca 0,71 dB, p90 2,93 dB, en çok 5,91 dB (`runs/k17d_drift_audit.json`); eşleşme grupların %93'ünde tam; öneri: K17d sabit kalsın, 35 grup etiketli alt satır (+ duyarlılık satırı), `B2-test/2` yalnız gerekirse. OBS-CANCEL/2 — tavan geçerliliği değil duyarlılığı sınırlar; ölçülebilir kabul ölçütleriyle ayrı sürüm önerisi, uygulanmadı.
- **Doğrulama:** tam paket **955 test geçti** (`tests/test_b2_matched.py` 12 test: dondurulmuş aralık, üç varyant, paylaşılan parametreler, tam C/I_psd eşitliği, ASI örtüşmesi, boş aralık yerleşimi, eşdeğer (Rs, α, mod), kalibrasyon yeniden kullanımı, eksik taşıyıcı, sızıntı reddi, kanal sırası, iptal kaynağı, deterministik yeniden üretim, resume/bozulma, eski aşamalarla uyumluluk, gerçek zincir; deney koşucusunda 2 yeni test). Bağımsız hakem ([REVIEWER_RED_TEAM](../research/REVIEWER_RED_TEAM.md) §B2-match/1): kodda engelleyici yok, eşleşme gerçek; yedi düzeltme uygulandı — ASI'nin düşmüş taşıyıcıyla örtüştüğü 5/150 grup artık metadata'da işaretli ve ayrı raporlanıyor, "IM taban kayması" ölçümü olay bantlarından ayrık boşluğa alındı, çift doğruluğu sütunu eşiksiz/eşikli olarak ayrıldı, K18 kanıtı tohum başına kaydedildi, dar taşıyıcı yanlılığı (Rs ≤ 6 Mbaud) belgelendi, doğal kutu karşılaştırması ve `_pair_metrics` için birim testler eklendi.
- **Sıradaki / kapı:** tam B2/1 üretimi ve çok tohumlu GPU eğitimi için **araştırmacı onayı gerekir**: K18, K17d seçeneği, OBS-CANCEL/2 kararı, bütçe. Kod tarafında kalan: LOKO (A8), EDSC/XGBoost baseline'ları, A5 çift-pol test bozması, K17a alt kutusu.

## Uygulama eki — 2026-10-21 (üçüncü dilim: yalnız-test aileleri, K17b, açık-küme değerlendirmesi)

- **Kritik yol bağımlılığı kapatıldı — `B2-test/1` aşaması kodlandı:** [P21](P21_b2_test_families.md), `geosim.b2_test_dataset`. Beş yalnız-test aile (`pulsed`, `intermittent_bursts`, `adjacent_satellite_downlink`, `wideband_noise`, `cid_overlay`) yalnız dondurulmuş test gruplarında, bilinen varyantlarla aynı plan/link/akış/faz/eksik-taşıyıcı durumuyla ve bağlandığı bilinen artefaktın (B2-base/1 veya B2-feat/1) **aynı alıcı kalibrasyonuyla** üretilir; ayrı RNG ad alanı `[grup, 1830, aile]`. Eğitim/val rolleri için üretici reddeder; okuyucu yabancı rol dizinlerini reddeder. Beşinci kanal (artık) aynı iptal ayarıyla saklanır.
- **Yeni üreteçler:** `geosim.asi.adjacent_satellite_downlink` (K17d: aynı grubun bilinen uplink ASI RNG akışıyla grup başına **eşleştirilmiş** — geometri, C/I_psd, taşıyıcı, yerleşim aynı; yalnız giriş noktası farklı; alıcı feed gücüne ölçekli, yükü atlar; eksik taşıyıcılı gruplardaki etkin seviye sapması `effective_c_over_i_psd_db` olarak yazılır); `geosim.cid.cid_overlay(active=...)` susturulmuş taşıyıcının altında CID yok, kimlik çekilişleri korunur.
- **K17b eğitim-zamanı plan kaydırma artırımı kodlandı:** `TrainConfig.plan_shift_fraction=0,15`, `plan_shift_max_hz=0,5 MHz` (`configs/b2_feat.json`); yalnız eğitim yığınlarında, seçilen örneklerin maskeleri her iki feed birlikte sürekli Δf ile yeniden kurulur ve **ön işleme tamamen yinelenir** (A5 bozmasıyla aynı dönüşüm; taşıyıcı referansı da kayar). Doğrulama/test maskeleri asla kaydırılmaz (testle). Sıfır kayma saklı float16 maskeyi 0,02 dB içinde yeniden üretir.
- **Açık-küme değerlendirmesi:** `geoml.b2_experiment --unknown-data`: dondurulmuş checkpoint/skorlayıcı/eşiklerle aile ve ön kayıtlı grup başına AUROC/AP/OSCR/FPR@95TPR (bilinmeyen pozitif), eşikte ret, `cid_overlay` için temiz kabul / CuC deme / ret oranları; birleşik sayı yalnız "yakın" ailelerden; `wideband_noise` ayrı. Farklı bilinen veriye bağlı test artefaktı, farklı fizik/iptal ayarı veya bilinen test grubu dışındaki gruplar reddedilir.
- **Pilot ([rapor](../results/b2_test_pilot.md)):** 2 test grubu × 5 aile = 10 gözlem, ≈ 40 s; bağ ve tekrar kullanım doğrulandı. Fizik: dört bilinmeyen aile ham spektrumda ≤ 0,2 dB iken iptal artığında 0,9–3,5 dB görünür oluyor (CuC ile aynı mekanizma). Öğrenme koşusu 16 eğitim gözlemiyle şans düzeyinde; bütün açık-küme sayıları yalnız yürütme kanıtıdır.
- **Bağımsız hakem incelemesi** ([REVIEWER_RED_TEAM](../research/REVIEWER_RED_TEAM.md) §B2-test/1): sızıntı/rol ihlali yok; `prepare_scene` 144 durumda eski sürümle bit-özdeş. Altı düzeltme uygulandı: K17d grup eşleşmesi, rapor metni ve bilinmeyen-ret sütunu, `n_unknown` paydaları (yakın=6, tümü=8 ayrı), K17b tam ön işleme, tekrar üretilebilir `results_summary.json` kuralı, downlink seviye sapması belgesi.
- **Doğrulama:** tam paket **758 test geçti** (gerçek zincirli downlink ASI bütünleşme testi dahil).
- **Sıradaki:** seviye eşleşmiş ASI ↔ `unauthorized` kümesi (K17c, `test-matched` üreticisi); LOKO (A8) ve EDSC baseline; A5 çift-pol plan bozma; 20 gruplu maliyet ölçümü ve ardından bulutta tam üretim (bilinen ≈ 20–25 + yalnız-test ≈ 3 çekirdek-saat **[TAHMİN]**); eğitim kullanıcının GPU'sunda. K18 onayı bekliyor.

## Uygulama eki — 2026-10-21 (ikinci dilim: iptal artığı, beşinci kanal, iki çıktılı model)

- **Gözlemden iptal artığı kodlandı:** `geosim.cancellation` ([P20](P20_b2_cancellation_residual.md)). Girdi yalnız kalibre co-pol monitör IQ'su ve co-pol operatör planı; aktiflik maskesi, gerçek IBO/XPD, etiket, olay parametresi ve sembol **girmez** (imza testle sabitlenir). Karar yönlü yeniden modülasyon: ×3 yeniden örnekleme (tam örnek/sembol), SRRC eşleşmiş süzgeç, Oerder–Meyr zamanlama, simetri sektöründe faz ızgarası + LS karmaşık kazanç, yeniden modülasyon ve çıkarma; kenar koruması 512 örnek. Ayarlar `obs-cancel/1` olarak dondurulur ve isteğe bağlanır. **[VARSAYIM]** operatör planı MODCOD içerir.
- **Yeni artefakt aşaması `B2-feat/1`:** `b2_dataset --cancellation configs/cancellation.json`. `residual[N,128,512]` float16 eklenir; ham IQ saklanmaz. B2-base/1 istek düzeni ve parmak izleri değişmedi; eski kayıtlar okunur (testle). Çapraz aşama okuma ve bozulma reddedilir.
- **Beş kanallı model ve bağımsız `plan_consistency` çıktısı:** `preprocess_dual(view="dual_residual")` beşinci kanalı aynı co-pol taşıyıcı referansıyla ekler; `SmallResNet(aux_outputs=1)`; `TrainConfig` `plan_consistency`, `plan_loss_weight`, `center_loss_weight`. Eski checkpoint'ler okunur. Checkpoint seçimi yalnız bilinen sınıf makro-F1 ile.
- **Dondurulmuş roller üzerinde deney koşucusu:** `geoml.b2_experiment` + `configs/b2_feat.json`: train (ağırlık + Mahalanobis), val-select (checkpoint), val-calib (MSP/energy/Mahalanobis %95 kabul eşiği ve Pfa %5 temiz alarm, yalnız bilinen), test (bir kez). Eşleşmiş `co`/`dual`/`dual_residual`. Bilinmeyen metrikleri `null` + `n_unknown=0`.
- **K18 adayı (araştırmacı onayı bekler):** merkez kaybı ağırlığı **0,005** ve plan BCE ağırlığı 1,0 eğitimden önce donduruldu (P18 §10'a yazıldı); arama yok. Onaylanmazsa değer P18 günlüğüyle değiştirilir; test sonuçlarına bakılarak seçilmez.
- **Fizik kanıtı ([pilot](../results/b2_feat_pilot.md), 64 gözlem):** bant içi iptal derinliği ortalama 12,8–16,5 dB. Sınır iki yönlü: düşük C/N'de alıcı gürültü tabanı; yüksek C/N'de pencere içi izlenmeyen LO faz yürüyüşü (150 Hz etkin linewidth'te ≈ 21–25 dB tavan, C/N'den bağımsız; hakem bulgusu, yeniden üretildi). Faz gürültüsüz sentetikte 35–48 dB; plan dışı boşluk tabanı değişmedi (−0,02…−0,09 dB); `overdrive`/`cross_pol`'da derinlik fiziksel olarak düşük. **Eşleşmiş clean/CuC:** kurban bandında ΔPSD ortancası iptal öncesi 0,99 dB → sonrası 6,46 dB; 8/8 grupta artış. K9 ön kaydını fizik düzeyinde destekler.
- **Öğrenme dilimi pilotu:** 16 eğitim gözlemi, 3 epok; üç görünüm de şans düzeyinde (%12,5), plan-tutarlılık pozitif örneği yok. Yalnız yürütme ve veri akışı kanıtıdır. Checkpoint/skorlayıcı/kalibratör tekrar kullanımı doğrulandı.
- **Maliyet:** pilot üretim 243,8 s duvar / 285,1 s CPU, tepe RSS 585 MiB, 24,75 MiB kayıt (iptal ≈ 1,3–1,8 s/gözlem). Tam üretim tahmini ≈ 20–25 çekirdek-saat **[TAHMİN]**.
- **Doğrulama:** HEAD'de 707 test; bu dilimle **743 test geçti** (iptal 16, artefakt 5, ML 10, deney 5; mevcut CLI testi güncellendi; hakem düzeltmeleri dahil). Bağımsız hakem incelemesi: [REVIEWER_RED_TEAM](../research/REVIEWER_RED_TEAM.md).
- **Harness:** `CLAUDE.md`, `.claude/rules/` (bilimsel değişmezler, artefakt/yeniden kullanım), `.claude/skills/` (physics-check, reproducibility-audit, scientific-review), [depo denetimi](../research/PROJECT_AUDIT.md). `scripts/setup_cloud.sh` PyTorch indeksi engelliyse PyPI'a düşer.
- **Eksik (hakem):** K17b eğitim-zamanı plan kaydırma artırımı (%15, ±0,5 MHz sürekli) henüz yok; şu anki `b2_experiment` modelleri P18 ana modeli değildir. Faz izlemeli `obs-cancel/2` ayrı sürüm olarak önerildi.
- **Sıradaki:** K17b plan kaydırma artırımı; yalnız-test aileleri (`pulsed`, `intermittent_bursts`, `adjacent_satellite_downlink`, `cid_overlay`, `wideband_noise`) ve seviye eşleşmiş ASI kümesi için çift-pol B2 adaptörleri; EDSC baseline (aynı iptal kodu); A5 plan bozma çift-pol maskelerle; sonra bulutta tam üretim ve kullanıcı GPU'sunda eğitim.

## Uygulama eki — 2026-10-21 (birinci dilim: fiziksel gözlemler)

- **B2'nin bilinen fiziksel gözlem aşaması kodlandı:** [P19](P19_b2_base_observations.md), `B2-base/1`. Sekiz bilinen sınıf tek çift-pol zincirde ve ayrı train / val-select / val-calib / test rollerinde üretilir. Dondurulmuş B2/1, üst protokoldür; kayıtlar `benchmark_complete: false` taşır.
- Operatör planı ve gerçek yayınlar ayrıldı. Taşıyıcı düşerken plan maskesi, nominal kazanç ve kalan taşıyıcıların RNG akışı korunur. `plan_consistency` ayrı hedeftir. Kaynaklı ASI uplink'tedir; tarihsel E1 kayıtları değiştirilmedi.
- Bağımsız pilot kalibrasyonu, atomik shard/metadata kayıtları, checksum, doğrulanmış tekrar kullanım ve sınırlı bellekli shard okuma bağlandı. Gerçek iptal artığı, beşinci kanal, iki çıktılı/merkez kayıplı model, nihai unknown/CID ve seviye eşleşmiş test üretimi sıradaki paketlerdir.
- **Doğrulama: 707 test geçti.** 64 fiziksel gözlem (dört rol × iki grup × sekiz sınıf), doğrulanmış üretim tekrarı ve ana veriye katılmayan sekiz kontrollü taşıyıcı-düşmesi ikizi tamamlandı. Önceki motorla varsayılan IQ/PSD/maske ve metadata birebir eşleşti. [Pilot sonucu](../results/b2_base_pilot.md) ve [makinece okunur kayıt](../results/b2_base_pilot.json).
- Pilot üretim 109,55 saniye sürdü; üreticinin tepe belleği 545,52 MiB, kayıtlar 16,49 MiB. Model eğitilmedi; bu paket fiziksel/veri bağlantısını doğrular. Tam B2 benchmark ve bilimsel tanıma sonucu değildir.

## Literatür taraması eki — 2026-10-20 (P16)

- **Numara notu:** bu ek önce P15 olarak yayımlandı; aynı gün main'e ayrı bir P15 (faz gürültüsü ve olaylar, E1-dev/1) girdi. Literatür programı artık [P16](P16_literatur_duzeltme_programi.md); R1-eval/1 [P17](P17_r1_robustness_eval.md); B2/1 protokolü P18.
- **Çelişki (L16) çözüldü — K16:** E1-dev/1'in alıcı tarafındaki (TWTA'yı atlayan) olayı `adjacent_satellite_downlink` adıyla ayrı tutulacak; B2/1'deki `adjacent_satellite` sınıfı K5 gereği uplink-ASI olarak yeni kodlanacak. Kodda yeniden adlandırma henüz yapılmadı (P16 İP-3, tam test paketiyle).

- Kullanıcının verdiği literatür taraması okundu ve depo belgeleriyle karşılaştırıldı: [P16 düzeltme ve tamamlama programı](P16_literatur_duzeltme_programi.md). Yeni deney veya kod **yok**; yalnız belge, kaynakça ve plan.
- **Hüküm:** boşluk iddiası ayakta, ama yenilik "birlikte modelleyen ilk" biçiminde daraltılır (K10). Carrier-under-carrier ve ASI↔unauthorized ayırt edilemezlik bulgusu olarak tasarıma girer; gerçekçilik çapası yükselteç ailesi uyumsuzluğu + NPR + ölçülmüş PA olarak üç ayağa çıkar.
- Bu oturumda kapanan: P1'e tarama v2 eki ve planlanan/uygulanan boşluk matrisi; `open_set_protocol.md` CuC satırı; P9 yayın yeri adayları; `references.bib`'e 19 girdi (doğrulanmamışlar `note = {verify}`); aşağıdaki faz tablosu.
- Açık kalan çelişkiler (P16 §2): L1 Highway 2 lisansı (CC BY-SA mı BY-NC-SA mı), L2 OpenDPD kayıt adı (APA/DPA), L7 Daoud başlığı ve TR 102 376-2 başlığı, L10 XPD değerlerinin kaynağı, L12 yakın/uzak OOD gruplaması.
- **Kararlar alındı (2026-10-20):** K5 uplink-ASI (downlink veto), K9 iptal artığı + cyclic, K10 aşamalı cümle, K11 OpenDPD ölçüm aralığında, K12 sabit tarih yok, K13 şimdilik lisans yok, K14 vekil unknown yok. L2 kapandı: OpenDPD'de APA (GaN Doherty, 3,5 GHz) ve DPA (CMOS Doherty, 2,4 GHz) ikisi de var; [ön sonda](../results/opendpd_probe.md) sıkışmanın zayıf (p99'da ≤ 0,8 dB), belleğin belirgin olduğunu gösterdi. SmartSpace sitesi bu bulut ortamında ağ politikasınca engelli (S6).
- Yeni iş paketleri İP-0…İP-7 ve iş sırası P16 §3–§4'te; yeni sürüm adları **R1-eval/1** (yalnız test: IBO süpürmesi, yükselteç uyumsuzluğu) ve **B2/1** (nihai sekiz sınıflı benchmark). A1 değişmedi.

## Uygulama eki — 2026-10-20

- **P18 (B2/1) donduruldu (K17, 2026-10-20).** Son kararlar:
  - eğitim zamanı açık-küme yöntemi prototip/merkez kaybı;
  - iptal artığı ana modelin beşinci kanalı; SCF yalnız ablasyon A4b;
  - CuC'nin CID referansı birincil kaynakla doğrulandı (ETSI TS 103 129 V1.1.2 Tablo 6: −27,5…−17,5 dB, ana taşıyıcının sembol hızına bağlı);
  - gerçek DVB-CID üreteci ve yalnız-test `cid_overlay` ailesi (meşru sinyal, beklenen karar `clean`);
  - ASI dağılımları olduğu gibi; duyarlılık kümeleri ayrı yalnız-test sürümü R2-eval/1;
  - üretim bulutta, eğitim kullanıcının GPU makinesinde.
- **DVB-CID üreteci kodlandı:** `geosim.cid`.
  - Standarda göre: çerçeve (UW, CRC-8, BCH(111,69)), karıştırma, 4× tekrar, diferansiyel kodlama, 4096 çip/bit LFSR, BPSK, RRC α = 0,35, 224/112 kHz, +220 Hz, Tablo 6 seviyesi.
  - Standart test vektörleri tutuyor: CRC-8 kontrol hanesi 0x75; ilk 32 çip 0x5091E364; BCH üreteci x¹²⁷+1'i bölüyor.
  - Dalga biçimi analitik RRC toplamından %0,5 rms sapıyor. Ölçülen PSD Tablo 6'nın +0,23 dB içinde (standart ±0,5 dB).
  - Karıştırıcının test vektörü yok [DOĞRULANACAK]. Faz gürültüsü maskesi modellenmedi.
  - 7 test geçti; tam paket **601 test geçti**.

- **R1 ve A5 pilotu koşuldu.** A1'den 120/60/30, R1'den 4 × 60 senaryo tohumu; 30 epok; tek eğitim tohumu; CPU'da ≈ 52 dk. Pilottur, iddia taşımaz: [R1 pilotu](../results/r1_pilot.md), [A5 pilotu](../results/plan_shortcut_pilot.md).
  - Dağılım içi M-nl5 %85,2.
  - Rapp %66,1: aşırı sürme → `clean`. IBO'yla tanımlı etiket yükselteçten bağımsız değil; NPR bunu açıklıyor.
  - OpenDPD %77–80.
  - Dağılım içi %5 eşiği kaymada %18–27 yanlış alarm veriyor.
  - Yük farkı IBO süpürmesinde yanlış alarmda görünüyor (M-lin %23,3, M-nl4 %1,7). Bu, B0'daki "iddia yanlış alarm üzerinden kurulur" yönünü destekliyor.
  - **A5:** model planı istenen anlamda kullanıyor (eksik taşıyıcı → `unauthorized`, yetkili sayılan intruder → `clean`). Ama 0,5 MHz bayat plan temizde yanlış alarmı %3 → %93'e çıkarıyor.
  - P18'e iki açık konu eklendi: aşırı sürme etiketi ve plan sapması artırımı. Kullanıcı yanıtladı; K17a–d olarak P18 §7a'ya yazıldı.
  - A5 çıktısına karışıklık matrisleri eklendi.

- **Uplink ASI üreteci (K5, P18 `adjacent_satellite`) kaynaklı geometriyle kodlandı:** `geosim.asi`.
  - Komşu ağ yer istasyonunun eksen dışı ışıması bizim uydunun alıcısına girer ve IMUX/TWTA/OMUX'tan geçer.
  - C/I_psd = Gmax − G(φ) − ΔEIRP (ITU BR uplink C/I yöntemi).
  - Desenler: ITU-R S.1428-1 tam desen (S.580 yan lobu) ya da S.465-6 zarfı.
  - Uydu aralığı 2,06–2,36°, FCC iki derece aralığından topo-merkezli açıya çevrildi.
  - θ₃dB = 69,3 λ/D (ITU-R F.699-6).
  - Çap, işaretleme hatası ve ΔEIRP dağılımları **[VARSAYIM]**; plan örtüşmesi %20–80 sınıf tanımıdır.
  - E1 `events.py` değişmedi; doğrulama yardımcıları yeniden kullanıldı.
  - 18 yeni test geçti; tam paket **594 test geçti**.
- **[ASI ölçümü](../results/asi_visibility.md)** (120 senaryo, A1 zinciri):
  - C/I_psd ortancası 20,3 dB (%10–%90: 14,4–26,6 dB), çapla monoton.
  - Plan içi kısım kâhin ikizle bile neredeyse görünmez (ΔPSD ortancası ≤ 0,18 dB).
  - Plan dışı kısım C/I_psd < 20 dB'de her olayda 1 dB'nin üstünde.
  - Sonuç: ASI ile `unauthorized` ayrımı plan örtüşmesinden çok seviyeden gelir (yan lob ve ana lob farkı). P18 §6'ya seviye eşleşmiş alt kutu önerisi eklendi.
- **K17 alt kararları P18'e işlendi:** CuC C/I 5–30 dB; roller 1500/150/150/500; `adjacent_satellite_downlink` yakın-OOD bilinmeyen; LOKO 3 eğitim tohumu (21 ek eğitim). P18, 2026-10-20'de donduruldu (S9 kapandı).

- **Plan maskesi kısa yolu testi (A5, P16 İP-4.4) kodlandı:** `geoml.plan_shortcut`.
  - Kademe A checkpoint'lerini kimlik denetimiyle yükler ve yalnız plan maskesini bozulmuş bir operatör planından yeniden kurar.
  - Bozmalar: plan 0,5 MHz kaymış; bir taşıyıcı plandan düşmüş; yayınlanmayan hayalet taşıyıcı; yetkisiz taşıyıcı plana "yetkili" eklenmiş.
  - Spektrumlar değişmez; yeniden eğitim ve kalibrasyon yok.
  - Gerçek veride kaydedilmiş maskeler metadata planından en çok 0,0135 dB farkla yeniden kuruluyor (float16).
  - 3 test geçti.

- **R1-eval/1 kodlandı ([P17](P17_r1_robustness_eval.md)):** A1'i değiştirmeyen, ayrı protokol adlı ve ayrı tohumlu (400000–430299) **yalnız-test** bölünmeler:
  - `r1_ibo_sweep`: nominal IBO 5–14 dB, aşırı sürme 0–5 dB;
  - `r1_amp_rapp`: Rapp SSPA, p = 2 [VARSAYIM];
  - `r1_amp_opendpd_apa` ve `r1_amp_opendpd_dpa`: OpenDPD ölçümlerinden türetilmiş bellek polinomları; yalnız ölçüm aralığında, aşırı sürme yok (K11).
- Değerlendirici `geoml.robustness` Kademe A checkpoint'lerini yeniden eğitmeden yükler. Raporladıkları:
  - IBO kutularına göre yük farkı (M-nl4 − M-lin, eşleşmiş);
  - ECE ve FPR@95TPR;
  - eşikli algılama;
  - ölçüm aralığı dışındaki giriş oranı.
- `ranking_metrics` artık `unknown_fpr_at_95_tpr` da veriyor.
- **Doğrulama:** baseline HEAD'de 544, bu dilimden sonra **569 test geçti**. A1 regresyonu: 17 A1 örneğinin spektrum, maske ve metadata anahtarları önceki kodla birebir aynı.
- **Küçük fiziksel koşu:**
  - A1 6 tohum, R1 4 × 6 tohum;
  - 3 epok eğitim ve uçtan uca değerlendirme; veri tekrar kullanımı doğrulandı.
  - Modeller 30 örnekle dejenere; yalnız çalışma kanıtıdır: [sonuçlar](../results/r1_smoke.md).
- **NPR kontrolü** ([sonuç](../results/npr_check.md)):
  - `dvbs2_nl` NPR eğimi IBO 10–14 dB'de 1,25 dB/dB; P2 §10'daki çok taşıyıcılı C/IM eğimiyle aynı.
  - Rapp p = 2'nin eğimi beşinci derece asimptotuna (4 dB/dB) doğru artıyor.
  - `dvbs2_lin` bir bozulma tabanı gösteriyor.
  - OpenDPD modelleri IBO ≤ 6 dB'de ölçüm aralığı dışına taşıyor; bu, K11'i doğruluyor.
- OpenDPD katsayıları yalnız val bölümünde seçildi:
  - APA: K = 5, M = 3; test NMSE −30,6 dB.
  - DPA: K = 5, M = 16; test NMSE −33,9 dB. Seçim ızgara kenarında, daha uzun bellek denenmedi.
- **Uyarı:** bu dilim `geosim/` kaynaklarını değiştirdi. Eski kodla başlamış yarım bir üretim yeni kodla sürdürülemez; tamamlanmış veri okunur.

- **M3 faz gürültüsü ve olay blokları kodlandı:** [P15](P15_phase_noise_and_events.md); ortak uydu/alıcı Wiener faz gürültüsü, uplink taşıyıcı-altı girişim ve alıcı tarafında komşu uydu girişimi eklendi. Uydu girişimi hedef yükün TWTA'sından geçmez. Sıfır linewidth eski sayısal çıktıları korur; A1 değiştirilmedi.
- Son birleşik doğrulama: **542 test geçti**. `E1-dev/1`, aynı planları, link ayarlarını ve faz süreçlerini paylaşan `clean` / `carrier_under_carrier` / `adjacent_satellite` geliştirme deneyidir. Veri, bağımsız pilot kalibrasyonu, kayıt kimlikleri ve ayrı model-seçimi/eşik-kalibrasyonu grupları denetlenir.
- E1 fiziksel pilotu: **54 gözlem**, iki giriş görünümü için üçer epok; doğrulanmış veri/model/eşik tekrar kullanımı tamamlandı. İki model de %33,3 doğruluk ve 0,167 macro-F1 verdi. Üç temiz örnekle eşik kurulması ve yüksek test yanlış alarmları nedeniyle sonuçlar çalışma doğrulamasıdır; tanıma avantajı göstermez. [Sonuçlar](../results/events_development.md) ve [18 eşleşmiş senaryonun fiziksel kontrolleri](../results/events_physics_check.json) kaydedildi.
- Fiziksel olay üreteçleri artık vardır; sekiz bilinen sınıfı tek çift-pol protokolünde birleştirme, çift-pol unknown reddi, tam veri/çok eğitim tohumu ve fiziksel kaynakların gözlemlerle ayırt edilebilirliği üzerindeki çalışma sürmektedir. PSD, komşu uydu kaynağını veya yetkilendirmeyi tek başına benzersiz belirlemez.
- **M3 çift-pol geliştirme dilimi kodlandı:** [P14](P14_dual_polarization.md); uplink kuplajı → iki ayrı IMUX/TWTA/OMUX yolu → downlink kuplajı → alıcı enstrüman yanıtı ve gürültüsü → bağımsız pilotlarla kalibrasyon. Fiziksel sızıntı kalibrasyonla kaldırılmaz. Ayrı planlar için dört model kanalı ve eşleşmiş co-only karşılaştırması vardır.
- M3 doğrulaması: **355 test geçti**. 36 çift-pol gözlem üretildi; iki giriş görünümü üçer epok eğitildi ve kayıt/üretim tekrar kullanımı doğrulandı. Her görünümde sınıflandırma doğruluğu %50; küçük koşu yalnız çalışma kanıtıdır. [Sonuçlar ve kalibrasyon kontrolü](../results/dual_development.md) kaydedildi.
- `D1-dev/1`, `clean`/`cross_pol` için kontrollü iki sınıflı geliştirme protokolüdür; sekiz sınıflı nihai open-set benchmark değildir. Birlikte yüklenmiş iki yolun toplam güç oranı XPD değildir; XPD doğrulaması izole kaynak testleriyle yapılır.
- **M2 geliştirme dilimi kodlandı:** [P12 unknown üreteçleri](P12_unknown_events.md), [P13 genişletilmiş deney](P13_extended_openset.md); periyodik darbeli CW, geniş bant gürültü ve aralıklı uzun burst aileleri test için üretilebilir. Mahalanobis yalnız eğitim embedding'leriyle uydurulur. AUROC/AP ve OSCR aile bazında ve birleşik raporlanır; eşikler yine ayrı bilinen kalibrasyon verisinden alınır.
- M2 doğrulaması: **226 test geçti**. Toplam 108 fiziksel simülasyon gözlemi üretildi; üç epok eğitim, yalnız 24 eğitim örneğinden Mahalanobis ve ayrı 12 bilinen örnekten eşik kalibrasyonu tamamlandı. Kayıtlı sonuç, eğitilmiş model ve üretim tekrar kullanımı doğrulandı. [Küçük koşu sonuçları](../results/openset_extended.md) zayıftır; bilimsel veya operasyonel başarı kanıtı değildir.
- Ajan görev tanımları `.agents/` ve depo geliştirme kuralları `AGENTS.md` altında sürümlendi. M0/M1 kaynak, test, kurulum ve ajan belgeleri GitHub'a `dcdc023` ile gönderildi.
- [P10 uygulama yapısı](P10_implementation_structure.md) ve [P11 geliştirme protokolü](P11_openset_development.md) eklendi.
- **M0 + ilk M1 dilimi kodlandı:** veri/çekirdek kayıtlarının kimlik ve bütünlük kontrolü, senaryo bazlı ayrım, bilinen doğrulama verisiyle MSP/energy eşikleri ve `known/unknown` tahmin/rapor hattı.
- `B1-dev/1`, mevcut beş sınıftan bir girişim ailesini dışarıda tutar; `clean` bilinen olarak kalır. Eğitim için doğrulama ve ret eşiği kalibrasyonu ayrı senaryo gruplarıdır. A1 protokolünün fiziksel örnekleme/sınıf/split tanımları değiştirilmedi.
- Altı tohum × üç kaynak split ile fiziksel üretim ve üç epok eğitim denemesi yapıldı. Küçük koşu yalnız çalışma kanıtıdır; model kalitesi zayıftır ve bilimsel sonuç değildir.
- Doğrulama: tam test paketi **141 test geçti**; son kaynak-rolü kontrolü sonrası yedi deney testi tekrar geçti. Veri ve checkpoint tekrar kullanımı da gerçek koşuda doğrulandı.
- Sekiz sınıflı nihai B benchmark'ı henüz uygulanmadı. Unknown üreteçleri, Mahalanobis, AUROC/OSCR, çift-pol geliştirme hattı, faz gürültüsü ve modüle girişim blokları vardır; tam bilimsel değerlendirme yapılmadı. Aşağıdaki eski faz/eksik tabloları temel Kademe A durumunu tarif eder; güncel uygulama durumu bu ektedir.

## Araştırma eki — 2026-10-20

- **P1 literatür / yakın çalışmalar:** ilk kaynak-tabanlı denetim eklendi: [P1_literatur.md](P1_literatur.md). “GEO'da ilk DL” ve “önceki çalışmaların hepsi idealize” iddiaları **geçersiz**; doğrulanmış yenilik yerine test edilebilir aday katkı önerildi. Kapsamlı sistematik tarama veya bütün yakın makalelerin tam metin analizi henüz yapılmadı.
- **P8 dış kaynak:** veri temsilleri, SmartSpace araştırma amaçlı kullanım koşulu, GaN PA vs TWTA ve GNSS kayıtlarının görev farkı belgelendi: [P8_dis_veri.md](P8_dis_veri.md). Ham veri indirilip deney yapılmadı.
- **P9 ve B açık-küme protokolü:** [P9_yol_haritasi.md](P9_yol_haritasi.md) ve [open_set_protocol.md](../research/open_set_protocol.md) yayımlandı. Tam B benchmark'ı tasarım aşamasındadır; kodlanan/test edilen geliştirme dilimleri yukarıda ayrı sürümleriyle listelenir.
- **Kaynakça ve birincil kaynak yolları:** [references.bib](../../references/references.bib) ve [ORIGINALS.md](../../sources/ORIGINALS.md); özgün DOCX'in [Markdown transkripsiyonu](../../sources/original_proposal.md).
- **S1–S4, B0/B1b/B2/B3/B4/B7 ve tam benchmark** bu araştırma commit'leriyle kapanmadı. Eski pilot rakamları değişmedi.

## 1. Tek cümleyle

Kademe A'nın (ders projesi) bütün zinciri kodlandı ve uçtan uca çalışıyor: simülatör → etiketli veri → üç model + baseline → sonuç tabloları. Eksik olan, **tam boyutlu veriyle alınmış sonuç**; bu koşu sizin makinenizde yapılacak.

## 2. Fazlar

| Faz | Konu | Durum | Dosya |
|---|---|---|---|
| P0 | Kapsam | Kapandı | `P0_kapsam.md` |
| P2-A | Sistem modeli | Kapandı | `P2_sistem_modeli.md` |
| P4-A | Simülatör | Kapandı, 55+ test | `P4_simulator_tasarim.md` |
| P3-A | Sınıflar ve girişimciler | Kapandı | `P3_taksonomi.md` |
| P5-A | Veri protokolü | Donduruldu (A1) | `P5_veri_protokol.md` |
| P6-A | Model ve baseline | Kapandı | `P6_modeller.md` |
| P7-A | Değerlendirme | Kapandı; yalnızca pilot sonuç var | `P7_degerlendirme.md`, `../results/pilot_A.md` |
| P1 | Literatür ve yenilik | Tarama v2 eklendi; **tam metin okuması yok, kapanmadı** | `P1_literatur.md` §7 |
| P8 | Dış veri denetimi | Kaynak sayfaları denetlendi; veri indirilmedi; L1/L2 açık | `P8_dis_veri.md` |
| P9 | Yol haritası, hedef yayın | Öneri; takvim P16 §4'te, onaysız (K12) | `P9_yol_haritasi.md` |
| P15 | Faz gürültüsü ve olaylar (E1-dev/1) | Geliştirme dilimi | `P15_phase_noise_and_events.md` |
| P16 | Literatür sonrası düzeltme programı | Plan; İP-0…İP-7 | `P16_literatur_duzeltme_programi.md` |
| P17 | R1-eval/1 sağlamlık değerlendirmesi | Kodlandı, küçük koşu; tam sonuç yok | `P17_r1_robustness_eval.md` |
| P18 | B2/1 sekiz sınıflı çift-pol açık-küme protokolü | **Donduruldu 2026-10-20 (K17)**; bilinen fiziksel aşama P19'da; nihai model ve yalnız-test aileleri bekliyor | `P18_b2_protocol.md` |
| P19 | B2 bilinen fiziksel gözlemleri | `B2-base/1` üretici, aktif yayın ayrımı, bağımsız kalibrasyon ve veri bütünlüğü | `P19_b2_base_observations.md` |
| P20 | B2 iptal artığı ve beş kanallı model | `B2-feat/1` üretici, `geosim.cancellation`, iki çıktılı model, `geoml.b2_experiment`; pilot fizik kanıtı var, tanıma sonucu yok | `P20_b2_cancellation_residual.md` |
| P21a | B2 yalnız-test aileleri, K17b, açık-küme değerlendirmesi | `B2-test/1` üretici, downlink ASI ve aktif-farkında CID, plan kaydırma artırımı, aile başına açık-küme metrikleri; pilot yürütme kanıtı | `P21_b2_test_families.md` |
| P21b | Gözlemli alıcı geliştirme aşaması (paralel oturum) | `B2-features/1` / `B2-observed-dev/1`: `observed_receiver`, `b2_features`, iki başlı akışlı eğitim; ayrı sözleşmeler, P20 ile tek değişkenli karşılaştırma değil | `P21_b2_observed_receiver.md` |
| P22 | K17c eşleşmiş ASI ↔ unauthorized, maliyet profili, karar denetimleri | `B2-match/1` üretici, eşleşmiş değerlendirme, 20 gruplu maliyet, K18/K17d/OBS-CANCEL-2 önerileri; pilot yürütme kanıtı | `P22_b2_matched_asi.md` |
| Kademe B | Çift pol, 8 sınıf, open-set | Geliştirme dilimleri var (B1-dev/1–2, D1-dev/1, E1-dev/1); nihai B2/1 benchmark yok | `P11`–`P14` |

## 3. Elde ne var

- **Simülatör (`src/geosim/`):** DVB-S2 referans transponderi. IMUX/OMUX resmi ETSI tablolarından, TWTA standardın şekillerinden sayısallaştırıldı. 36 ve 72 MHz, üç yükselteç modeli, doğrusal karşılaştırma zinciri.
- **Beş sınıf:** clean, cw, swept_cw, unauthorized, overdrive; aynı tohumda eşleştirilmiş örnekler.
- **Veri üreticisi:** 10 bölünme, parçalı ve kaldığı yerden süren üretim; senaryo başına yaklaşık 1 s.
- **Öğrenme hattı (`src/geoml/`):** küçük ResNet (≈ 310 000 parametre), CA-CFAR baseline (planlı ve plansız), tek komutla eğitim + değerlendirme + rapor.
- **Belgeler:** her faz için karar, gerekçe, reddedilen alternatif ve hakem itirazları.

## 4. Şimdiye kadarki bulgular

| Bulgu | Kaynak |
|---|---|
| TWTA, hiçbir dış girişim yokken taşıyıcı aralarını dolduruyor: IBO 3 dB'de −39,9 dB'den −16,9 dB'ye | P4 §4 |
| Saleh'in klasik katsayıları DVB-S2 referans tüpünden belirgin farklı (doyumda faz 22° ve 42°) | Kaynak notu |
| "Geri çekilme başına 2 dB" kuralı çalışma aralığında geçerli değil (ölçülen 1,25 dB/dB) | P2 §10 |
| Aşırı sürme ile gürültülü temiz transponder aynı aralık seviyesini verebiliyor | P3 §4 |
| Mutlak güç aşırı sürmeyi tek başına ele veriyor; iki zincirin seviyesi de farklı → seviye denetimi zorunlu | P5 §5 |
| C/I 25 dB üstündeki taşıyıcı üstü CW spektrumda neredeyse görünmez (0,2 dB tepe) | P6 §6 |

Bunların hiçbiri henüz tam veriyle alınmış bir model sonucu değil.

**Pilot koşu** (verinin %6'sı, `docs/results/pilot_A.md`): boru hattı uçtan uca çalışıyor. Beş sınıflı model dağılım içinde %83,4. Yük farkı nominal geri çekilmede küçük çıktı (doğruluk %78,7 → %76,8, aralıklar içinde); en belirgin etki, doğrusal eğitilen modelin aşırı sürme örneklerinin %84'üne dış girişim demesi. Model CW'de planlı CFAR'ı geçemiyor.

## 5. Eksik kaydı

### 5.1 Bu oturumda kapananlar

| Eksik | Nasıl kapandı |
|---|---|
| Model, baseline ve değerlendirme kodu yoktu | `src/geoml/` yazıldı; P6-A ve P7-A belgelendi |
| Seviye kısa yolu denetlenmiyordu | Taşıyıcıya göre normalizasyon; 7,5 dB kaymaya duyarsızlık testle doğrulandı |
| Şekil H.3'ün çizilen aralığın üstündeki uzatması varsayımdı | Ölçüldü: IBO 0 dB'de örneklerin %1,6'sı aralığın üstünde; iki farklı uzatma kuralı arasında aralık seviyesi farkı en çok 0,08 dB, IBO ≥ 2,5 dB'de sıfır. Varsayım sonuçları etkilemiyor. |
| Saleh katsayıları kaynaktan teyitsizdi | MathWorks belgesi aynı dört değeri Saleh 1981'e atıfla varsayılan olarak veriyor (ikincil kaynak; makalenin kendisine bakılmadı) |
| İlk model taşıyıcı üstündeki CW'leri kaçırıyordu | Gövde tam frekans çözünürlüğüne alındı, zaman havuzlama güç ortalamasına çevrildi, artırma eklendi |

### 5.2 Açık — sizde

| # | Eksik | Ne gerekiyor |
|---|---|---|
| S1 | Tam veri kümesi üretilmedi | `python -m geosim.dataset --out data/stageA --workers 4` (≈ 9 çekirdek-saat, 4,1 GB) |
| S2 | Tam sonuç yok | `python -m geoml.pipeline --data data/stageA --out runs/stageA --epochs 30 --seeds 0 1 2`, sonra `runs/stageA/results.md` dosyasını bana gönderin |
| S3 | Dizüstünde süre ölçülmedi | S1'i önce `--limit-seeds 10` ile deneyip süreyi yazın |
| S4 | Üç varsayılan karar onaysız | Aşırı sürme sınırı (P3 §0-A), tek etiket kuralı (P3 §0-B), doğrusal zincirde aşırı sürme (P5 §0) |
| S5 | ~~P16 kararları~~ — **2026-10-20 yanıtlandı** (P16 §5): uplink-ASI, iptal artığı + cyclic, aşamalı yenilik cümlesi, OpenDPD ölçüm aralığında, sabit tarih yok, lisans şimdilik yok, vekil unknown yok | — |
| S9 | ~~K17: P18 dondurma~~ — **2026-10-20 donduruldu** | — |
| S8 | R1-eval/1 tam koşu (S2'den sonra) | `python -m geosim.dataset --protocol R1-eval/1 --out data/r1 --workers 4` (≈ 2,6 çekirdek-saat, ayrı dizin) ve `python -m geoml.robustness --data data/stageA --runs runs/stageA --r1 data/r1 --out runs/r1`; `runs/r1/results.md` dosyasını gönderin |
| S6 | SmartSpace verisi bulutta işlenecek | Ortam ayarlarında **Network access → Allowed domains**'e `fnr-smartspace-project.uni.lu` ekleyin (paket yöneticileri kutusu işaretli kalsın) ve araştırma-amaçlı, ticari olmayan kullanım koşulunu kabul ettiğinizi yazın |

### 5.3 Açık — bende, sıradaki işler

| # | Eksik | Önem | Not |
|---|---|---|---|
| B0 | **Ana iddianın biçimi.** Pilotta yük farkı doğrulukta görünmedi | Yüksek | Tam veriyle teyit; gerekirse iddia yanlış alarm ve yanlış etiketleme üzerinden kurulur veya daha düşük geri çekilme eklenir (protokol değişikliği, günlüğe yazılır). R1 pilotu bu yönü destekliyor: IBO süpürmesinde temizde yanlış alarm M-lin %23,3, M-nl4 %1,7 ([r1_pilot](../results/r1_pilot.md)) |
| B1 | **Literatür ve yenilik denetimi (P1)** başlandı, bitmedi | Yüksek | Aday çalışmalar listelendi (SnT ICASSP 2023, Henarejos ve ark. 2019, GNSS ve radar open-set çalışmaları); hiçbiri okunup karşılaştırılmadı |
| B1b | Model dar bantlı girişimde (CW) zayıf | Orta | Tam veriyle yeniden bakılacak; gerekirse zaman ortalamalı spektrum ek kanal olarak verilir |
| B2 | Sonuç şekilleri (ROC, C/I eğrileri, karışıklık matrisi) | Orta | Tam sonuç gelince |
| B3 | Mutlak seviye ablasyonu | Orta | `--level absolute`; tam veriyle |
| B4 | Parametre aralıklarının hiçbiri kaynaklı değil (C/N, C/I, taşıyıcı sayısı) | Orta | B1 ile birlikte literatürden dayanak aranacak |
| B5 | Dış veri denetiminin kalanı: RF WebLab, DARCY dosya biçimi, Jammertest 2025 lisansı | Düşük (Kademe B) | OpenDPD teknolojisi kapandı (APA GaN Doherty, DPA CMOS Doherty); Highway 2 = CC BY-NC-SA 4.0, LC-lab = CC BY-SA 4.0 (Zenodo) |
| B6 | Proje talimat belgesi hâlâ ilk hâlinde (zincir tarifi, veri kaynağı rolleri hatalı; "Roadmap, risks and venues" boş) | Orta | P9 ile birlikte düzeltilmiş metin önerilecek |
| B7 | Gerçek sinyalle akıl sağlığı denetimi (Zenodo'daki Intelsat 37e kaydı) | Düşük | |
| B8 | Proje skill'leri eski (faz sırası, Saleh'in birincil model olduğu varsayımı) | Düşük | Güncelleme önerisi sunuldu |
| B9 | P16 İP-0: L1 Jammertest lisansı; L10 uydu anteni XPD'si; isteğe bağlı sistematik tarama (CNKI/IEEE) | Düşük | En yakın 7 GEO/uydu çalışması ve bir açık-küme karşılaştırması tam metin okundu ([P1 §8](P1_literatur.md)): hiçbir uydu çalışması transponder zinciri, plan, çift-pol veya bilinmeyen sınıf reddi içermiyor; L2, L7 (a–c) kapandı |
| B10 | P16 İP-1: C3'ün IBO eğrisi, ECE, FPR@95TPR | Yüksek | **Kodlandı (P17)**; tam üretim ve değerlendirme sizde (S8) |
| B11 | P16 İP-2: sentetik bellek polinomu, OpenDPD eşleme duyarlılığı (R1-eval/2), NPR'nin literatürle sayısal karşılaştırması | Yüksek | Rapp ve OpenDPD bellek polinomları (P17) ve [NPR kontrolü](../results/npr_check.md) yapıldı |
| B12 | P16 İP-3/4: B2 gözlemleri, iptal artığı, PL çerçeve/SCF ve plan bozma | Yüksek | Sekiz bilinen sınıf P19'da, gözlemden iptal artığı P20'de bağlandı; kalan: PL çerçeve/SCF ve B2 plan-bozma değerlendirmesi |
| B13 | P16 İP-5/6: B2/1 nihai test üretimi, eğitim-zamanı OSR, EDSC ve XGBoost | Orta | Beş kanallı/iki çıktılı model ve merkez kaybı P20'de; unknown/CID aileleri ve açık-küme değerlendirmesi P21'de var; seviye eşleşmiş test kümesi (K17c), EDSC ve XGBoost henüz yok |
| B14 | K18: merkez kaybı 0,005 ve plan BCE 1,0 ön kaydının onayı | Orta | Araştırmacı kararı; onaylanmazsa P18 §10 ile değiştirilir; sözleşme karşılaştırması P22 §6 |
| B15 | K17d eksik taşıyıcı seviye sapması (35/500 test grubu, en çok 5,9 dB) | Orta | Araştırmacı kararı: etiketli alt satır (öneri) / `B2-test/2` / duyarlılık satırı; P22 §6 |
| B16 | Tam B2/1 üretimi ve GPU eğitimi bütçe onayı | Yüksek | [Bütçe](../results/b2_production_budget.md); kapı P22 ve DURUM eki |

### 5.4 Bilinçli olarak ertelenenler (Kademe B)

- DVB-S2 PL çerçevesi anahtarı (P0'da "ikinci adım" olarak sözü verilmişti; Kademe A iddialarının hiçbiri gerektirmiyor, cyclic dalıyla birlikte yapılacak)
- Çift polarizasyon, cross-pol, komşu uydu, carrier-under-carrier sınıfları
- Open-set reddi ve bilinmeyen sınıflar
- Faz gürültüsü, ALC, komşu transponderler
- Uzman özellikli baseline, transformer, hiperparametre araması
- Görülmemiş süzgeç kümesi (26/33 MHz tabloları), IBO 5–8 dB bölgesi

### 5.5 Çözülemeyecek sınırlar

- **Gerçek veri yok.** Çalışma bir simülasyon çalışmasıdır; yük farkı iki simülatör arasındaki farktır. Ölçüm imkânı olmadığı için bu, makalede açıkça yazılacak bir sınırdır.
- **Doğrusallaştırılmış TWTA eğrisi seyrek** (dB başına bir nokta, basamaklı faz); bu modeldeki ayrıntılara güvenilmemeli. NPR kontrolü bunu nicelleştirdi: `dvbs2_lin`'in NPR'si IBO 12 dB'de ≈ 23,8 dB ile tepe yapıp geri çekilme arttıkça düşüyor, yani yapay bir bozulma tabanı var ([NPR kontrolü](../results/npr_check.md)); `test_amp_lin` yorumlanırken dikkate alınmalı.
- **ETSI ham dosyaları depoda değil**; yeniden üretmek isteyen kendisi indirmeli.

## 6. Önerilen sıra

1. Siz: S3 → S1 → S2 (veri ve tam koşu); S5 kararları.
2. Ben, aynı anda: B9 (tam metin + açık L-maddeleri), B10 (metrikler, R1-eval/1 kodu), B4.
3. Sonuç gelince: B0, B2, B3, B11 ve ders raporu taslağı.
4. Ardından B12–B13 (Kademe B); haftalık sıra P16 §4.
