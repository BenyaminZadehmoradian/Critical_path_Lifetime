# فصل ۳۵: منابع

این فصل همه‌ی منبع‌هایی را فهرست می‌کند که کتاب و پروژه از آن‌ها عدد، روش یا داده گرفته‌اند. منبع‌ها گروه‌بندی شده‌اند و زیر هر کدام یک سطر می‌گوید **چه چیزی به پروژه داد**. شناسه‌ی DOI (یک نشانی دائمی برای مقاله‌های علمی) هر جا موجود بوده آمده است؛ با گذاشتن `https://doi.org/` پیش از آن، مقاله پیدا می‌شود. فهرست کامل با قالب استاندارد در فایل `paper/references.bib` مخزن است.

## ۳۵-۱ مدل‌های اصلی پیری ۲۸ و ۱۶ نانومتری

- **J. Coutet**, *Étude de la fiabilité et des mécanismes de dégradation dans les composants numériques de dernière génération*, پایان‌نامه‌ی دکتری، ۲۰۲۰.
  مدل اصلی کتاب: معادله‌ی رانش BTI با جمله‌های ولتاژ و دما (معادله‌ی ۱۰۳، جدول‌های ۲۶ و ۲۷)، مدل HCI (معادله‌ی ۱۱۵)، مدل آماری (جدول‌های ۲۹ و ۳۰)، و شکل ۱۰۵ که ضریب لبه κ از آن خوانده شد (فصل‌های ۹، ۱۱، ۱۲، ۱۵).
- **J. Coutet, F. Marc, J.-C. Clément**, "Investigation of CMOS Reliability in 28 nm through BTI and HCI Extraction", *Microelectronics Reliability*, 2023. DOI: 10.1016/j.microrel.2023.115007
  نسخه‌ی مجله‌ای پایان‌نامه؛ شماره‌ی قطعه (XC7A15T) و دقت اندازه‌گیری را داد (فصل ۹).
- **J. Sobas**, *Mesure et prévision de la fiabilité des circuits intégrés numériques de dernière génération sous l'effet du vieillissement*, پایان‌نامه‌ی دکتری، دانشگاه بوردو، ۲۰۲۳.
  مدل ۱۶ نانومتری ZU3EG (جدول ۴٫۴)، نسبت پیری سیم به LUT (r = ۰٫۴۷ و ۰٫۵۰)، تأخیر پایه‌های LUT روی سیلیکون (جدول ۳٫۳) و بحث لبه‌ها (فصل‌های ۱۳، ۱۵، ۱۷).
- **J. Sobas, F. Marc**, "Degradation Measurement and Modelling under Ageing in a 16 nm FinFET FPGA", *Micromachines*, 2024. DOI: 10.3390/mi15010019
- **J. Sobas, F. Marc**, "Aging measurement and empirical modeling of BTI on FPGA using 16 nm FinFETs for static and dynamic stresses", *Microelectronics Reliability*, 2023. DOI: 10.1016/j.microrel.2023.115065
- **J. Sobas, F. Marc**, "Extrapolation of the degradation on FinFET FPGA: Comparison between 20,000 h of measurement and model", *Microelectronics Reliability*, 2026. DOI: 10.1016/j.microrel.2026.116048
  نشان داد برازش‌های کوتاه‌مدت پیری را در برون‌یابی بیش‌برآورد می‌کنند (فصل‌های ۱۳ و ۱۹).

## ۳۵-۲ مدل‌های سطح LUT و اندازه‌گیری‌های دیگر روی FPGA

- **M. Naouss, F. Marc**, "Modelling Delay Degradation due to NBTI in FPGA Look-Up Tables", *FPL*, 2016. DOI: 10.1109/FPL.2016.7577328 — مدل LUT به LUT با لبه‌های جدا و چرخه‌ی کار (فصل ۱۳).
- **M. Naouss**, پایان‌نامه‌ی دکتری، ۲۰۱۶ — شرایط آزمایش و ضرایب مدل بالا در آن بازبینی شد.
- **M. Naouss, F. Marc**, *Microelectronics Reliability*, 2015, DOI: 10.1016/j.microrel.2015.06.087؛ و 2016 (HCI)، DOI: 10.1016/j.microrel.2016.07.048 — بهبود یک لبه هنگام پیری لبه‌ی دیگر (فصل ۱۵).
- **M. Naouss, I. Alghoul, R. Saadi, F. Marc**, "Duty-cycle-aware empirical modeling of BTI-induced delay degradation in FPGA LUTs", *Microelectronics Reliability*, 2026. DOI: 10.1016/j.microrel.2026.116314 — برازش دوباره‌ی همان داده‌ها (فصل ۱۳).
- **E. Stott و همکاران**, *FPT* 2009 (DOI: 10.1109/FPT.2009.5377640)، *FPGA* 2010 (DOI: 10.1145/1723112.1723152)، *FPL* 2010 (DOI: 10.1109/FPL.2010.88) — نسبت ۰٫۶۷ نوسان‌ساز مسیر بلند به نوسان‌ساز معمولی (فصل ۱۵).
- **M. Slimani, K. Benkalaia, L. Naviner**, "Analysis of ageing effects on ARTIX7 XILINX FPGA", *Microelectronics Reliability*, 2017. DOI: 10.1016/j.microrel.2017.07.006 — یکی از سه داده‌ی بین‌آزمایشگاهی ۲۸ نانومتری (فصل ۱۹).
- **Z. Li و همکاران**, "Implementation of Aging Mechanism Analysis and Prediction for XILINX 7-Series FPGAs with a 28-nm Process", *Sensors*, 2022. DOI: 10.3390/s22124439 — دامنه‌ی دو برابر (فصل ۱۹).
- **S. Gehrer, S. Leger, G. Sigl**, *ReConFig*, 2015. DOI: 10.1109/ReConFig.2015.7393289 — دامنه‌ی ۰٫۵۵ برابر روی XC7Z020 (فصل ۱۹).
- **H. Cook و همکاران**, *ACM TRETS*, 2022. DOI: 10.1145/3517042؛ **T. Gaskin و همکاران**, *FPL*, 2020. DOI: 10.1109/FPL50879.2020.00037 — پیری با خودگرمایی، نبود بازیابی در ۷-series (فصل‌های ۱۹ و ۲۱).
- **H. Cook, J. Goeders**, *FPL*, 2024. DOI: 10.1109/FPL64840.2024.00033؛ و پایان‌نامه‌ی **H. C. Cook**، ۲۰۲۴ — پیری متفاوت مسیرهای درون LUT و سیم‌های بلند (فصل ۱۵).
- **B. Babaei, J. Powell, D. Koch**, "Hotspot-induced Malicious in-System Aging on FPGAs", *IACR TCHES*, 2026. DOI: 10.46586/tches.v2026.i3.1256-1283 — نسبت پیری لبه‌ها روی ۱۶ نانومتر (فصل ۱۵).
- **E. Bender, J. B. Bernstein, A. Bensoussan**, *Microelectronics Reliability*, 2020. DOI: 10.1016/j.microrel.2020.113809 — آزمون عمر چنددمایی روی FinFET (فصل ۱۳).
- **A. Amouri و همکاران**, *FPL*, 2014. DOI: 10.1109/FPL.2014.6927390؛ **S. Kiamehr و همکاران**, *FPT*, 2011. DOI: 10.1109/FPT.2011.6132704؛ **H. Dogan و همکاران**, *DFT*, 2014. DOI: 10.1109/DFT.2014.6962099 — داده‌های بازیابی در فناوری‌های دیگر (فصل ۱۹).

## ۳۵-۳ پیری بلندمدت بیرون از FPGA

- **S. Mahapatra و همکاران**, "Universality of NBTI – From devices to circuits and products", *IRPS*, 2014. DOI: 10.1109/IRPS.2014.6860615 — مسیرهای تمام‌دوره تقریباً یک‌به‌یک با RO، مسیرهای نیم‌دوره و ساعت تا سه برابر (فصل ۱۵).
- **X. Wang و همکاران**, *IEEE TVLSI*, 2015. DOI: 10.1109/TVLSI.2014.2307589 — پایه‌ی اندازه‌گیری‌شده‌ی r < ۱ در BTI و r > ۱ در HCI (فصل ۱۵).
- **K. Kobayashi و همکاران**, *IRPS*, 2023. DOI: 10.1109/IRPS48203.2023.10117873؛ **T. Kishita و همکاران**, *IRPS*, 2025. DOI: 10.1109/IRPS48204.2025.10982758؛ **P.-F. Lu, K. A. Jenkins**, *IRPS*, 2013. DOI: 10.1109/IRPS.2013.6532003 — بازه‌ی نمای زمانی در اندازه‌گیری‌های بلندمدت (فصل ۱۹).
- **A. Kerber و همکاران**, *IEEE TDMR*, 2020. DOI: 10.1109/TDMR.2020.2981010 — انرژی فعال‌سازی ۰٫۱۷ الکترون‌ولت برای BTI متناوب (فصل ۱۹).

## ۳۵-۴ تخمین پیری در سطح طراحی (کارهای پیشین نزدیک)

- **M. Ebrahimi, Z. Navabi**, *IEEE TCAD*, 2020. DOI: 10.1109/TCAD.2019.2953174؛ و **M. Ebrahimi و همکاران**, *DATE*, 2016. DOI: 10.3850/9783981537079_0801 — نزدیک‌ترین کار پیشین: مدل اندازه‌گیری‌شده روی مسیرهای Artix-7 (فصل‌های ۱ و ۲۴).
- **M. Ebrahimi, R. Sadeghi, Z. Navabi**, *IEEE Trans. Computers*, 2020. DOI: 10.1109/TC.2020.2974955 — نسبت لبه‌ها در سیم‌کشی شبیه‌سازی‌شده (فصل ۱۵).
- **J. D. Aguirre-Morales و همکاران**, *Microelectronics Reliability*, 2018 (DOI: 10.1016/j.microrel.2018.07.151) و 2021 (DOI: 10.1016/j.microrel.2020.113964) — کاربرد مدل ناؤس روی مدارهای Cyclone IV.
- **A. Amouri, M. Tahoori**, *FPL*, 2012. DOI: 10.1109/FPL.2012.6339194؛ و پایان‌نامه‌ی **A. Amouri**، ۲۰۱۵ — جریان تخمین سطح طراحی با دامنه‌ی فرضی ۱۵٪ (فصل ۱۴).
- **D. Sengupta, S. S. Sapatnekar**, *ASP-DAC*, 2014 (DOI: 10.1109/ASPDAC.2014.6742929) و *IEEE TCAD*, 2017 (DOI: 10.1109/TCAD.2017.2648840) — معادل ASIC ضریب K (فصل ۱۵).
- **S. Srinivasan و همکاران** (FLAW), *DAC*, 2006, DOI: 10.1109/DAC.2006.229305؛ **D. Lorenz و همکاران**, *IOLTS*, 2009, DOI: 10.1109/IOLTS.2009.5195975؛ **S. Karapetyan, U. Schlichtmann**, *VLSI-DAT*, 2015, DOI: 10.1109/VLSI-DAT.2015.7114528؛ **B. Khaleghi و همکاران**, *IEEE TVLSI*, 2019, DOI: 10.1109/TVLSI.2018.2886326؛ **B. Ghavami و همکاران** (MAPLE), *FPL*, 2021, DOI: 10.1109/FPL53798.2021.00070؛ **F. Firouzi و همکاران**, *ACM TODAES*, 2015, DOI: 10.1145/2746237 — جریان‌های تحلیل زمان‌بندی پیرشده در ادبیات.
- **Z. Ghaderi و همکاران** (SENSIBle), *IEEE Trans. Computers*, 2017. DOI: 10.1109/TC.2016.2622688؛ **Nogueira و همکاران**, *SBCCI*, 2025. DOI: 10.1109/SBCCI66862.2025.11218640 — حسگرهای مهلت برای آزمایش تک‌برد (فصل ۲۱).
- **H. Yu, Q. Xu, P. H. W. Leong**, *FPT*, 2010. DOI: 10.1109/FPT.2010.5681770 — تغییرات فرایند در FPGA.

## ۳۵-۵ داده‌های میدانی و داده‌های منتشرشده

- **L. Lanzieri و همکاران**, "Studying the Degradation of Propagation Delay on FPGAs at the European XFEL", arXiv:2407.06643, 2024؛ و "Switching Frequency as FPGA Monitor…", arXiv:2412.15720, 2024 — داده‌ی میدانی ۲۹۸ تراشه‌ی Virtex-6 (فصل ۲۰).
- **L. Lanzieri و همکاران**, داده‌ی خام XFEL، figshare، DOI: 10.6084/m9.figshare.29950100.v1 و 10.6084/m9.figshare.29949176.v1 — بازتولید −۰٫۰۴۹۶٪ تا رقم چهارم (فصل ۲۰).
- **L. Lanzieri و همکاران**, "A Review of Techniques for Ageing Detection and Monitoring on Embedded Systems", *ACM Computing Surveys*, 2024. DOI: 10.1145/3695247.
- **R. Hesselbarth, F. Wilde, C. Gu, N. Hanley**, "Large Scale RO PUF Analysis over Slice Type, Evaluation Time and Temperature on 28nm Xilinx FPGAs", *HOST*, 2018. DOI: 10.1109/HST.2018.8383900؛ داده: github.com/Fraunhofer-AISEC/fpga-ro-data (commit f7ce26a) و بایگانی کامل S3 — پراکندگی ۲۱۷ تراشه‌ی XC7A35T و کف تکرارپذیری بین دو کارزار (فصل‌های ۲۰ و ۲۱).
- **Herkle, Mandry, Becker, Ortmanns**, "In-depth Analysis and Enhancements of RO-PUFs with a Partial Reconfiguration Framework on Xilinx Zynq-7000 SoC FPGAs", *HOST*, 2019؛ داده: OPARU، DOI: 10.18725/OPARU-14107 (CC BY 4.0)؛ کد: github.com/IFM-Ulm/ro-pr-fw (commit b091f03) — ۱۹ برد Zybo × ۳۸۰۰ نوسان‌ساز و الگوی ثابت ستون‌ها (فصل‌های ۲۰ و ۲۲).
- **A. Maiti و همکاران**, HOST 2010؛ داده: github.com/patrickschaumont/ropuf_host2010 — پراکندگی ۹۰ نانومتری برای مقایسه (فصل ۲۰).

## ۳۵-۶ اسناد فروشنده‌ها

- **AMD/Xilinx, UG116**, *Device Reliability Report*، ویرایش ۱۰٫۲۰، ۲۰۲۵ — نتایج HTOL: ۴۳۲ تراشه‌ی XC7Z020، ۷۷۸٬۰۰۰ ساعت، ۱۲ FIT؛ ۱۸۰ تراشه‌ی XCZU3EG (فصل ۱۴).
- **AMD/Xilinx, DS181**, *Artix-7 FPGAs Data Sheet: DC and AC Switching Characteristics*، نسخه‌ی ۱٫۲۷ — حدود دما و ولتاژ (فصل ۱۴).
- **AMD/Xilinx, UG906**, *Vivado Design Analysis and Closure Techniques* — ثبت بخش وابسته به پایه‌ی تأخیر LUT به‌عنوان تأخیر سیم در ۷-series (فصل‌های ۱۶ و ۱۷).
- **AMD/Xilinx, UG903**, *Vivado Using Constraints*، بخش «فرمان‌های SDC پشتیبانی‌نشده» — پشتیبانی نشدن `set_timing_derate` (فصل‌های ۱۸ و ۲۲).
- **AMD/Xilinx, UG835**, *Vivado Tcl Command Reference* — فرمان‌هایی مثل `get_net_delays` (فصل ۲۲).
- **Xilinx, WP224** v1.1, *NBTI Effects in 90 nm PMOS*, 2005 — تنها عدد عمومی Xilinx: حدود ۳٪ کند شدن در بدترین تنش ایستا؛ و این‌که تنش ایستا حدود ده برابر تنش پویا پیر می‌کند (فصل‌های ۱۴ و ۱۸).
- **Xilinx, WP256** v1.2, *Xilinx FPGAs Overcome the Side Effects of Sub-40 nm Technology*, 2011 — طراحی برای جابه‌جایی آستانه در ۲۰ سال کار (فصل ۱۴).
- **Intel, WP-01139** v1.1, *Guaranteeing Silicon Performance with FPGA Timing Models* — پیری در پایگاه داده‌ی تأخیر لحاظ شده است (فصل ۱۴).
- **Altera**, *2025 Reliability Monitoring Report*, 2026 — هدف عمر مفید ۱۰۰٬۰۰۰ ساعت؛ تعریف خرابی HTOL (فصل ۱۴).
- اختراع‌ها: **Altera** US 8,977,998 B1 (2015) و US 12,216,150 B2 (2025)؛ **Xilinx** US 7,979,834 B1 (2011) — روش‌های فروشنده برای حاشیه‌ی پایان عمر (فصل ۱۴).

## ۳۵-۷ کدها، پایگاه‌های داده و ابزارها

- **f4pga/prjxray-db** (commit 0a0added، مجوز CC0) — مدل زمان‌بندی خود Vivado برای ۷-series؛ نشان داد تأخیر پایه روی پایه‌ی اسلایس ذخیره می‌شود (فصل ۱۷).
- **f4pga/prjuray-db** و **Xilinx/RapidWright** — مدل‌های مشتق از Vivado برای UltraScale+ (فصل ۲۰).
- **vaughnbetz/COFFE** (commit 0987102) — ترتیب تأخیر ورودی‌های LUT در شبیه‌سازی ترانزیستوری؛ پشتیبان ساختاری یافته‌ی پایه‌ها (فصل ۱۷).
- **FPGA-Research-Manchester/ManAge** (commit 7858997) و **GoAhead** — روش جداسازی تأخیر روی UltraScale+؛ مدل‌هایشان هیچ داده‌ی تأخیری ندارد (فصل ۲۰).
- **byuccl/short_circuit_aging** (commit 977da82) — روش پیری با اتصال کوتاه پیکربندی؛ بدون داده‌ی اندازه‌گیری (فصل ۲۰).
- **lilasrahis/GNN4REL** — مدل شبکه‌ی عصبی برای ASIC؛ برای این پروژه استفاده نشد.
- **C. X. Wolf**, *PicoRV32*، github.com/YosysHQ/picorv32؛ **J. Strömbergson**، هسته‌های AES و SHA-256 (secworks) — طراحی‌های آزمون (فصل‌های ۱۶ تا ۱۸)، به‌همراه هسته‌های متن‌باز دیگر در `vivado/local_run/designs/`.
- **NIST, CODATA** — مقدار ثابت بولتزمن بر حسب الکترون‌ولت بر کلوین (فصل ۱۰).

### منابع فصل‌های ۲۳ تا ۳۱

- **D. Lorenz و همکاران**, "Aging analysis at gate and macro cell level", *ICCAD*, 2010. DOI: 10.1109/ICCAD.2010.5654309 — کران پیری مسیرها (فصل ۲۶).
- **M. Ebrahimi, Z. Navabi**, "Selecting Representative Critical Paths for Sensor Placement Provides Early FPGA Aging Information", *IEEE TCAD*, 2020. DOI: 10.1109/TCAD.2019.2953174 — پیری اندازه‌گیری‌شده‌ی مسیر واقعی (فصل ۳۰).
- **A. Saltelli و همکاران**, *Computer Physics Communications*, 2010. DOI: 10.1016/j.cpc.2009.09.018؛ **M. J. W. Jansen**, همان مجله، 1999. DOI: 10.1016/S0010-4655(98)00154-4 — محاسبه‌ی شاخص سوبول (فصل ۳۰).
- **F. Ramadan و همکاران**, "The impact of asymmetric transistor aging on clock tree design considerations", *IEEE Access*, 2024. DOI: 10.1109/ACCESS.2024.3506059 — چرا ساعت خاموش‌شونده بدترین حالت است (فصل ۲۷).
- **AMD, WP517** v1.0، 2019 (مبنای ۱۰ سال)؛ **Altera, AN 950**، 2026 (۱۱٫۴ سال)؛ **AEC-Q100** Rev J، 2023 (مأموریت خودرو) — فصل ۳۰.
- **AMD, DS925** v1.30 — ولتاژ ZU3EG (فصل ۲۳)؛ **UG907** — توان، دما و فعالیت حدسی (فصل‌های ۲۵ و ۲۹)؛ **UG906** — بدبینی ساعت (فصل ۲۷).

## ۳۵-۸ اسناد خود پروژه

- `paper/main.tex` — مقاله‌ی انگلیسی پروژه که این کتاب نسخه‌ی آموزشی و کامل‌تر آن است.
- `docs/CODE_AND_DATA.md` — برای هر مقاله: آیا کد یا داده منتشر شده، کجا، با چه مجوز.
- `docs/RELATED_CODE_REVIEW_2026-10.md` — بازبینی خط‌به‌خط کدها و داده‌های کارهای مرتبط.
- `vivado/local_run/RUNS.md` — فهرست همه‌ی اجراهای Vivado، موفق و ناموفق.
- `docs/STATUS.md` — وضعیت امروز هر ادعا و هر عدد.
- `studies/INDEX.csv` — فهرست مطالعه‌ها (شرح ساده در فصل ۳۶).
