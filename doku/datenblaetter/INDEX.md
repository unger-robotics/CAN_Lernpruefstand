---
titel: CAN-Lernprüfstand – Datenblätter und Unterlagen
typ: quellenverzeichnis
tags: [can-lernpruefstand, aktorplatine, sensorknoten, akku, datenblatt, notizen]
verwandt: [BELEGE_AKTOR_SENSOR, liste]
status: entwurf
datum: 2026-11-21
---

# Datenblätter und Unterlagen

`doku/datenblaetter/` ist der zentrale Ort für Datenblätter, Fotos und Notizen: 51 Dateien, jede nur einmal. Teil A führt die Unterlagen zum CAN-Lernprüfstand, Teil B alle übrigen. Die Herstellerunterlagen der Knotenplatine liegen in `knoten/referenzen/` (Verzeichnis `QUELLEN.csv`, zitiert als „Nr. …“) und nicht noch einmal hier. Die Belege für Aktorplatine und Sensorknoten wertet `BELEGE_AKTOR_SENSOR.md` aus.

Alle Dateien liegen bytegenau im Ordner (`.gitattributes`: `* -text`), die SHA-256 muss nach jedem Checkout stimmen. Größe und SHA-256 jeder Datei stehen in den Tabellen von Teil A bzw. in der Prüfsummentabelle von Teil B.

**Dateinamen:** `Hersteller_Bauteil_Dokumentnummer` bzw. `…_Revision` oder `…_Inhalt`, bei Händlerunterlagen der Händler vorn (`Akkuteile_…`), eigene Fotos mit `Foto_`, Notizen mit `Notiz_`.

# Teil A: CAN-Lernprüfstand

Die Unterlagen kommen aus vier Quellen, je mit eigenem Abschnitt:

1. **Geladen am 15.11.2026** direkt von der Herstellerseite, mit URL und SHA-256.
2. **In `knoten/referenzen/`**, nicht in diesem Ordner. URL, Abruf und SHA-256 stehen in `QUELLEN.csv`.
3. **Vom Nutzer abgelegt**, Herkunft vom Nutzer beschrieben; nur teilweise per Prüfsumme bestätigt.
4. **Eigene Unterlagen** ohne festgehaltene Herkunft: Datenblätter, Fotos, Notizen.

## Übersicht nach Bauteil

| Bauteil, Gerät | Datei(en) | Quelle | Beleg in `BELEGE_AKTOR_SENSOR.md` |
|---|---|---|---|
| TC4426/TC4427/TC4428 | `Microchip_TC4426_TC4427_TC4428_DS20001422G.pdf` | 1 | a) |
| IRF4905 | `Infineon_IRF4905_Rev2.1.pdf` | 3 | b) |
| IRLZ44N | `IR_IRLZ44N_PD-94831.pdf`, `Infineon_IRLZ44N_PD-94831_mit_Important_Notice.pdf` | 3, 4 | c) |
| BC337 | `onsemi_BC337-FSC-D_Rev3.pdf` | 1 | d) |
| 1N4001 bis 1N4007 | `onsemi_1N4001-1N4007_1N4001-D_Rev18.pdf` | 1 | j) (Freilaufdiode D21) |
| LM393 | `TI_LM393_SLCS005AH.pdf` | 1 | e) |
| INA226 | `TI_INA226_SBOS547C.pdf` | 1 | f) |
| ADS1115 | `TI_ADS1115_SBAS444E.pdf` | 1 | g) |
| ESP32-S3 | Nr. 8 | 2 | h) |
| XIAO ESP32-S3, XIAO ESP32-S3 Plus | Nr. 31, 32 (Schaltpläne), Nr. 2 (Pin-Tabelle), `Seeed_XIAO_ESP32-S3_Pinbelegung.png` | 2, 4 | i) |
| Hella 4RA 933 791-06x | `Hella_Kurzinfo_Mini_Mikro_Hochleistungsrelais_J02263-01.26_DE.pdf` | 1 | j) |
| DEBO CAN MCP2518 (Soldered 333020), MCP2518FD | Nr. 3b bis 3f, 4, 5, 6 | 2 | k) |
| Klemme KF235-5.0 (Modul-K3) | `Kefa_KF235-5.0_Zeichnung_RevA.pdf` | 3 | k) |
| LED-Streifen LongLife LED Art. 1845 | `LongLife_LED_1845_Produktdatenblatt.pdf`, `LongLife_LED_1845_Streifen_Etikett.png`, `LongLife_LED_1845_Streifen_Aufbau_6_Segmente.png` | 3, 4 | l) |
| Faulhaber 2619 SR, Getriebemotor 12 V | `Faulhaber_2619SR_DC-Getriebemotor_12V_Datenblatt.pdf` | 4 | – |
| Samsung INR18650-35E, Akku 3S | `Samsung_INR18650-35E_Spec_V1.0.pdf`, `Akkuteile_Samsung_INR18650-35E_Produktseite.png`, `Akku_3S1P_18650_Verdrahtung_XT60_Balancer.png`, `Akku_3S1P_35E_laden_mit_IMAX_B6AC.md`, `Foto_IMAX_B6AC_3S1P_*.HEIC` (3) | 3, 4 | m) |
| Ladegerät SkyRC IMAX B6AC V2 | `SkyRC_IMAX_B6AC_V2_Bedienungsanleitung_DE.pdf` | 4 | – |
| Widerstände aus dem Sortiment | `Widerstandssortiment_0.25W_Inhaltsliste.png` | 4 | – |
| Oszilloskop Siglent SDS1104X-E | `Siglent_SDS1000X-E_Schnellstart_DE.pdf`, `Notiz_Siglent_SDS1104X-E_Oszilloskop.md` | 4 | – |

## A1. Geladen am 15.11.2026

Abruf mit `curl` ohne geänderte Kennung, alle Dateien direkt von der Herstellerseite, keine von einem Händler.

| Bauteil | Hersteller | Dokumentnummer, Revision | Datei | URL | Abruf | Größe (Byte) | SHA-256 |
|---|---|---|---|---|---|---|---|
| TC4426/TC4427/TC4428 | Microchip | DS20001422G, Revision G (© 2006–2014, PDF vom 08.07.2014), 28 Seiten | `Microchip_TC4426_TC4427_TC4428_DS20001422G.pdf` | https://ww1.microchip.com/downloads/en/DeviceDoc/20001422G.pdf | 2026-11-15 | 855835 | `4704cae2316fdff9549ee9efda6d52345e06a858909761720c4503c9fe7a0eff` |
| BC337 | onsemi (früher Fairchild) | BC337-FSC/D, Rev. 3 (April 2024), 5 Seiten | `onsemi_BC337-FSC-D_Rev3.pdf` | https://www.onsemi.com/download/data-sheet/pdf/bc337-fsc-d.pdf | 2026-11-15 | 224322 | `eb11afbcf33f3476f4eba28e9aa11267305e87bf38d5209f1201e6c0b18d2aee` |
| 1N4001 bis 1N4007 | onsemi | 1N4001/D, Rev. 18 (Juni 2024), 7 Seiten | `onsemi_1N4001-1N4007_1N4001-D_Rev18.pdf` | https://www.onsemi.com/download/data-sheet/pdf/1n4001-d.pdf | 2026-11-15 | 182638 | `a079bad63152b88e725b9669a669368f1942157b4453d28034f4e5a8dbca85f4` |
| LM393 (mit LM393B, LM193, LM293, LM2903) | Texas Instruments | SLCS005AH, Rev. AH (revised April 2025), 56 Seiten | `TI_LM393_SLCS005AH.pdf` | https://www.ti.com/lit/ds/symlink/lm393.pdf | 2026-11-15 | 3290405 | `a1f63934820e27c1f345a4d2c01c46fa2d58591df0f406a1bfca0fe97d8731bb` |
| INA226 | Texas Instruments | SBOS547C, Rev. C (revised August 2026), 41 Seiten | `TI_INA226_SBOS547C.pdf` | https://www.ti.com/lit/ds/symlink/ina226.pdf | 2026-11-15 | 1516957 | `c9b67f886d4a5241a5e070723f7b61867409eeb27eed768b9cdd9cb17e03ca2d` |
| ADS1113/ADS1114/ADS1115 | Texas Instruments | SBAS444E, Rev. E (revised December 2024), 57 Seiten | `TI_ADS1115_SBAS444E.pdf` | https://www.ti.com/lit/ds/symlink/ads1115.pdf | 2026-11-15 | 2654255 | `eefff4d412ce2dcd7e659f47238edc9b2fa02e5971f2625af730502033701834` |
| Hella 4RA 933 791-06x (Minirelais 12 V) | HELLA (FORVIA) | Kurz-Info Minirelais, Mikrorelais und Hochleistungsrelais, J02263/01.26 (PDF vom 14.01.2026), deutsch, 16 Seiten | `Hella_Kurzinfo_Mini_Mikro_Hochleistungsrelais_J02263-01.26_DE.pdf` | https://www.hella.com/resources-soe/assets/documents/260114-Kurz-Info-Minirelais-Mikrorelais-Hochleistungsrelais.pdf | 2026-11-15 | 6548913 | `5bbdfeb70312895b976a16c7568ae72042d7cf7a84dc2b8e87f6cbd3b31f282d` |

Am 15.11.2026 ebenso geladen und heute nur in `knoten/referenzen/`: die Seeed-Schaltpläne Nr. 31 und 32 (Abschnitt A2).

Hinweise:

- Microchip führt dieselbe Revision G auch unter `ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/20001422G.pdf`. Die Websuche auf microchip.com zeigte nur Revision G.
- Diodes bietet für 1N4007 das Datenblatt DS28002 an (`https://www.diodes.com/assets/Datasheets/ds28002.pdf`, Abruf erfolgreich). Abgelegt ist nur das onsemi-Datenblatt, weil der Auftrag eines von beiden verlangt.
- Hella hat die englische Fassung derselben Kurz-Info (J02263, PDF vom 28.01.2026) unter `…/2263-Kurz-Info-Minirelais-Mikrorelais-Hochleistungsrelais-FORVIA-HELLA-EN.pdf`. Sie ist nicht abgelegt. Ein Einzeldatenblatt zu 4RA 933 791-06x bietet Hella nicht an.
- Seeed: Die Schaltpläne (Nr. 31, 32) sind die Belege für Pinbelegung, Nutzer-LED und BOOT-Taster. Die Pin-Tabelle steht im Seeed-Wiki (Nr. 2).

## A2. In `knoten/referenzen/`

Diese Unterlagen liegen nur in `knoten/referenzen/`. URL, Abruf, Größe und SHA-256 stehen in `knoten/referenzen/QUELLEN.csv`.

| Nr. | Bauteil | Hersteller | Dokumentnummer, Revision | Datei in `knoten/referenzen/` |
|---|---|---|---|---|
| 2 | XIAO ESP32-S3, Pin-Tabelle | Seeed Studio | Seeed Wiki „Getting Started with Seeed Studio XIAO ESP32-S3 Series“, Stand 14.05.2026 | `Seeed_Wiki_xiao_esp32s3_getting_started.html` |
| 3b | DEBO CAN MCP2518, Schaltplan | Soldered | V1.2.0, Schriftfeld 2024-12-10 | `Soldered_CAN_MCP2518_V1.2.0_Schematic.pdf` |
| 3c | DEBO CAN MCP2518, Stückliste | Soldered | BOM V1.2.0 | `Soldered_CAN_MCP2518_V1.2.0_BOM.csv` |
| 3d | DEBO CAN MCP2518, Stückliste | Soldered | BOM V1.1.1 | `Soldered_CAN_MCP2518_V1.1.1_BOM.csv` |
| 3e | DEBO CAN MCP2518, KiCad-Schaltplan | Soldered | V1.1.1, KiCad 6 | `Soldered_CAN_MCP2518FDT_V1.1.1.kicad_sch` |
| 3f | DEBO CAN MCP2518, KiCad-Platine | Soldered | V1.1.1, KiCad 6 | `Soldered_CAN_MCP2518FDT_V1.1.1.kicad_pcb` |
| 4 | DEBO CAN MCP2518, Hardware-Seite | Soldered | docs.soldered.com, ohne Datum | `Soldered_Docs_mcp2518_hardware.html` |
| 5 | DEBO CAN MCP2518, Pinout-Grafik | Soldered, über Reichelt-CDN (Händler) | solde.red/333020, PDF vom 24.04.2024 | `Reichelt_DEBO_CAN_MCP2518_01.pdf` |
| 6 | MCP2518FD | Microchip | DS20006027B, Revision B, Dezember 2020 | `Microchip_MCP2518FD_DS20006027B.pdf` |
| 8 | ESP32-S3 | Espressif | ESP32-S3 Series Datasheet Version 2.2 | `Espressif_ESP32-S3_Datasheet_en.pdf` |
| 31 | XIAO ESP32-S3 (Standard und Sense), Schaltplan | Seeed Studio | Dateiname v1.4, 260226; Schriftfeld „XIAO ESP32-S3-Sense“, Rev. V1.3, 2026-02-10; 4 Seiten | `Seeed_XIAO_ESP32S3_v1.4_SCH_260226.pdf` |
| 32 | XIAO ESP32-S3 Plus, Schaltplan | Seeed Studio | Dateiname V1.1, 260115; Schriftfeld „XIAO ESP32-S3-PLUS“, 2026-01-15; 4 Seiten | `Seeed_XIAO_ESP32S3_Plus_V1.1_SCH_260115.pdf` |

Die KiCad-Dateien (Nr. 3e, 3f) für Analysen in den Scratchpad kopieren: kicad-cli legt sonst eine `.kicad_prl` daneben an.

Zum ESP32-S3: Die Espressif-URL leitet am 15.11.2026 auf `https://documentation.espressif.com/esp32-s3_datasheet_en.pdf` weiter. Die dort geladene Datei ist bytegleich mit Nr. 8 (Version 2.2), Nr. 8 ist also aktuell.

## A3. Vom Nutzer abgelegt (15.11.2026)

Vom Nutzer selbst beschafft und abgelegt. Die Herkunft hat der Nutzer am 15.11.2026 beschrieben. Die URLs stammen aus einer Websuche am 15.11.2026; „bytegleich“ steht nur dort, wo die Datei geladen und die SHA-256 verglichen wurde. Datum hier = Dateidatum.

| Bauteil | Hersteller | Dokumentnummer, Revision | Datei | Herkunft | Datum | Größe (Byte) | SHA-256 |
|---|---|---|---|---|---|---|---|
| IRF4905 | Infineon | Datasheet IRF4905PbF, Rev. 2.1, 2026-04-08, 9 Seiten | `Infineon_IRF4905_Rev2.1.pdf` | https://www.infineon.com/assets/row/public/documents/24/49/infineon-irf4905pbf-datasheet-en.pdf (laut Nutzer offizieller Infineon-Server; URL aus der Websuche). Nicht per SHA-256 bestätigt: Infineon blockt den Abruf (HTTP 202, WAF). Laut Suchergebnis steht dort inzwischen Rev. 2.2 vom 2026-07-23, die Datei hier ist Rev. 2.1 | 2026-11-15 | 998501 | `f6866a3f0ba1487bb51c85087d31ad27674212d9ebb1f3a6616a83ae17b0bad2` |
| IRLZ44N | Infineon | PD-94831, IRLZ44NPbF, 11/11/03, 10 Seiten (S. 10 „Important Notice“ von Infineon) | `Infineon_IRLZ44N_PD-94831_mit_Important_Notice.pdf` | https://www.infineon.com/assets/row/public/documents/24/49/infineon-irlz44npbf-datasheet-en.pdf (laut Nutzer offizieller Infineon-Server; URL aus der Websuche). Nicht per SHA-256 bestätigt (WAF). Laut Suchergebnis liegt dort Rev. 2.1 vom 2026-08-12 im Infineon-Format, die Datei hier ist die ältere IR-Fassung PD-94831 | 2026-11-15 | 235219 | `b4f1361a4486b8ec84206012a3e4a985111203d140fa6da8d4190b867c9ba077` |
| INR18650-35E | Samsung SDI | Specification of Product, Spec. No. INR18650-35E, Version 1.0 (2016-04-11), „SAMSUNG SDI Confidential Proprietary“, 25 Seiten | `Samsung_INR18650-35E_Spec_V1.0.pdf` | **Dritte**: https://mikrocontroller.net/attachment/476470/Samsung__35E.pdf, am 15.11.2026 geladen und **bytegleich** (gleiche SHA-256). Laut Nutzer auch bei Akkuzentrum. Von Samsung SDI nicht öffentlich veröffentlicht | 2026-11-15 | 1012288 | `d2a7c686941c1f4237240ee140127e6828f6d590170cf5a7f30d945d1aab50a1` |
| INR18650-35E | Händler akkuteile.de | Bildschirmfoto der Produktseite (Händlerangaben) | `Akkuteile_Samsung_INR18650-35E_Produktseite.png` | **Händler**: https://www.akkuteile.de/samsung-inr18650-35e-3-6v-3-7v-3500mah-pluspol-flach/a-100631 (Art.-Nr. 100631, Seite antwortet mit HTTP 200). Bildschirmfoto, Inhalt nicht per Prüfsumme vergleichbar | 2026-11-15 | 375701 | `3e6477fdf7259262305b727268c587e41ad4554d7834121e7ef20ee1b20894f8` |
| LED-Streifen Art. 1845 | LongLife LED GmbH by HK | Produktdatenblatt (Shop-Ausdruck, dompdf, erzeugt 15.11.2026), 6 Seiten | `LongLife_LED_1845_Produktdatenblatt.pdf` | https://www.longlife-led.de/Strip-12V-LED-Streifen-5M-7-2W-m-30LED-m-10mm-Lichtfarbe-Warmweiss-3000K-Schutzart-IP20/1845 (Produktseite des Herstellers, URL aus der Websuche). Das PDF erzeugt der Shop bei jedem Abruf neu, die SHA-256 lässt sich nicht nachprüfen | 2026-11-15 | 808518 | `56bc8fb2d96abaa5b57a170d2b03169b01a3c3b284a8680b6de398b6dd9f9918` |
| Klemme KF235-5.0 (Modul-K3) | Cixi Kefa Electronic | Zeichnung KF235-5.0, Rev. A, 21.10.13, 1 Seite (nur Grafik, keine Textebene) | `Kefa_KF235-5.0_Zeichnung_RevA.pdf` | Laut Nutzer: Produktseite KF235-5.0 von Cixi Kefa. Eine Kefa-Adresse war nicht zu finden. Händlerseite der 2-poligen Klemme: https://lcsc.com/product-detail/Spring-Clamp-System-Terminal-Block_Cixi-Kefa-Elec-KF235-5-0-2P_C475172.html (LCSC C475172). Datei nicht bestätigt: Die geprüfte LCSC-Zeichnung (4-polig, `atta.szlcsc.com/…/C475174_…pdf`) ist eine andere Datei. URL offen | 2026-11-15 | 410832 | `769fac2ce078443bf2bb8df4336b8c01d429732aa80b3196406dce926bdfcad2` |

Zum IRLZ44N: Die Infineon-Fassung enthält auf S. 1 bis 9 denselben Text wie das IR-Original `IR_IRLZ44N_PD-94831.pdf` und zusätzlich S. 10 „Important Notice“. Die Werte im Bericht gelten für beide.

## A4. Eigene Unterlagen

Herkunft und Abrufdatum sind nicht festgehalten. Angaben zu Version und Seitenzahl stammen aus der Datei selbst.

| Bauteil, Gerät | Inhalt | Datei | Art, Umfang | Größe (Byte) | SHA-256 |
|---|---|---|---|---|---|
| IRLZ44N | IRLZ44NPbF, Logic-Level-MOSFET (International Rectifier), PD-94831, 11/11/03 | `IR_IRLZ44N_PD-94831.pdf` | PDF, 9 Seiten, englisch | 228695 | `afb78f103fa5fa321c09fd48735c38c6fc609896893dca01ec6aabb810873cfe` |
| XIAO ESP32-S3 | Bedienelemente, Rückseite (MTDO, MTDI, MTCK, MTMS, BAT+/BAT−, D+/D−), Pinbelegung D0–D10 mit GPIO, Touch, SDA/SCL, SPI, UART | `Seeed_XIAO_ESP32-S3_Pinbelegung.png` | Bild (Wiki-Ausschnitt), 1448 × 2404 px | 876549 | `a09139dd30eb8f305be46770f33f550fac324691c56ea7ab13880dd12fb1614d` |
| Faulhaber 2619 SR | DC-Getriebemotor 12 V, 100 mNm, Edelmetallkommutierung | `Faulhaber_2619SR_DC-Getriebemotor_12V_Datenblatt.pdf` | PDF, 1 Seite, deutsch | 83982 | `ed801ca2157ab0427b381800599a116b096c216a324525ee0ee45d1ec03b9b1d` |
| LED-Streifen Art. 1845 | Etikett: warmweiß 3000 K, 12 V DC, 7,2 W/m, 30 LED/m, 10 mm, IP20, 675 lm/m | `LongLife_LED_1845_Streifen_Etikett.png` | Foto, 3418 × 2128 px | 10243874 | `17a3c6dcac0b59413b7a713d08e6443cb88822a664ec66fe4eb61bb01195b709` |
| LED-Streifen Art. 1845 | Aufbau: 6 Segmente auf Lochrasterplatine, je 3 LEDs (5050) und 3 Widerstände „181“ | `LongLife_LED_1845_Streifen_Aufbau_6_Segmente.png` | Foto, 4846 × 2636 px | 18542982 | `e01c1c0634f2c4c4b50532a8ab84aee7bb0ed7fe848bf6305b115198361a7168` |
| Akku 3S1P (INR18650-35E) | Verdrahtung 3S1P aus 18650-Zellen, XT60 und Balancer-Anschluss (0 / 4,2 / 8,4 / 12,6 V) | `Akku_3S1P_18650_Verdrahtung_XT60_Balancer.png` | Bild, 1900 × 1520 px | 918059 | `e4f63d32322c589a19c57ec79586af46e400a3e7a0f8f69888a0bd9cc5f8f53e` |
| Akku 3S1P (INR18650-35E) | Notiz: Einstellwerte am IMAX B6AC V2 (LiIon, 1,7 A, 4,10 V/Zelle) | `Akku_3S1P_35E_laden_mit_IMAX_B6AC.md` | Markdown | 2969 | `aec75fc4d8f55d891a800f9ffc50d6919197c8b291cc431f26f81b6bfa40867b` |
| Akku 3S1P (INR18650-35E) | Foto: Innenwiderstände 058 / 061 / 064 mΩ am IMAX B6AC V2 | `Foto_IMAX_B6AC_3S1P_Innenwiderstand.HEIC` | Foto, 4032 × 3024 px | 1989087 | `5689deeb4b80e9e73a62cc4a33c3336d0d0045a7098c38e307f280b3b8c67d8a` |
| Akku 3S1P (INR18650-35E) | Foto: Zellspannungen 3,48 / 3,48 / 3,48 V am IMAX B6AC V2 | `Foto_IMAX_B6AC_3S1P_Zellspannungen.HEIC` | Foto, 4032 × 3024 px | 2281612 | `343b34bf628eadc9b06d2b921e416ec899c1ad4684ad10a1121d018605510ba8` |
| Akku 3S1P (INR18650-35E) | Foto: Balance-Laden LI3s mit 1,7 A, 10,85 V | `Foto_IMAX_B6AC_3S1P_Balance-Laden.HEIC` | Foto, 5712 × 4284 px | 2677615 | `2daaec39b4c2ee647f794f06beaecfb222db89a162853af4ef11ce20def7c7d2` |
| Ladegerät SkyRC IMAX B6AC V2 | Bedienungsanleitung Balance-Lader | `SkyRC_IMAX_B6AC_V2_Bedienungsanleitung_DE.pdf` | PDF, SK100008, 2016, 28 Seiten, deutsch | 2423647 | `86d4ca8251a48ef4d70214800f688eb85288d718dd1a2b9f955f7881a7268215` |
| Widerstandssortiment | Inhaltsliste 1/4 W, 1 Ω bis 10 MΩ, je 20 Stück (Quelle „Sortiment“ in `doku/liste.md`) | `Widerstandssortiment_0.25W_Inhaltsliste.png` | Foto, 2618 × 2658 px | 10995673 | `fe14cdc82500abec7e79e858c925f5e8e319201818405486dd57fe560ecdb1a9` |
| Oszilloskop Siglent SDS1000X-E | Schnellstart | `Siglent_SDS1000X-E_Schnellstart_DE.pdf` | PDF, 29 Seiten, deutsch | 1925048 | `37ffbc6ae79417d8cc54267cbe74e8f1bbbefdb8f42ceb2d0e5552793fc5d2f6` |
| Oszilloskop Siglent SDS1104X-E | Notiz: technische Daten (4 Kanäle, 100 MHz, Busdekodierung I²C, SPI, UART, CAN, LIN) und Bedienung | `Notiz_Siglent_SDS1104X-E_Oszilloskop.md` | Markdown | 15375 | `9b37f32be64a60659475281d2d10772f82f1c251339361b20e92cd19d13bbe9a` |

## Offen

Ohne Datenblattbeleg bleiben: Sperrspannung und Schaltung je Segment des LED-Streifens (nicht im Produktdatenblatt) und zwei Adern je Klemmstelle an Modul-K3 (nicht im KF235-Datenblatt). Früherer Stand „manuell“ (Infineon-WAF-Block, Samsung ohne öffentliches Datenblatt, NKON HTTP 403) ist durch die Ablage des Nutzers erledigt.

Nicht per SHA-256 gegen die Quelle bestätigt: IRF4905, IRLZ44N (Infineon-Fassung), LED-Streifen, Klemme KF235 (Abschnitt A3) und alle Dateien aus Abschnitt A4.

# Teil B: Weitere Unterlagen (ohne Bezug zum CAN-Projekt)

Herkunft und Abrufdatum sind nicht festgehalten; Angaben zu Dokumentnummer, Version und Seitenzahl stammen aus der Datei selbst (Titelseite bzw. `pdfinfo`).

## Raspberry Pi und Pinbelegung

| Datei | Inhalt | Art, Umfang |
|---|---|---|
| `RaspberryPi5_GPIO_Pinbelegung.png` | Raspberry Pi 5: 40-polige GPIO-Leiste mit Funktionen (I²C, SPI, UART, PWM, PCM) | Bild, 1920 × 961 px |
| `RaspberryPi5_XIAO_ESP32-S3_Pinbelegung.pdf` | Raspberry Pi 5 und XIAO ESP32-S3: beide Pinbelegungen auf einer Seite | PDF, 1 Seite |

## Schnittstellen und Messgeräte

| Datei | Inhalt | Art, Umfang |
|---|---|---|
| `FTDI_FT232R_Datenblatt_v2.16.pdf` | FT232R USB UART IC Datasheet (FTDI) | PDF, Version 2.16, FT_000053, 40 Seiten, englisch |
| `AZ-Delivery_FT232RL_USB-C_Adapter_Anleitung_DE.pdf` | Anleitung AZ-Delivery FT232RL USB-TTL-Adapter | PDF, 7 Seiten, deutsch |
| `AZ-Delivery_FT232RL_USB-C_Adapter_Oberseite.png` | Foto Oberseite des Adapters (USB-C, Steckbrücke 5 V/3,3 V, Randanschlüsse) | Bild, 1920 × 905 px |
| `AZ-Delivery_FT232RL_USB-C_Adapter_Rueckseite.png` | Rückseite des Adapters mit Stiftleiste GND, CTS, 5V, TXD, RXD, DTR | Bild, 1280 × 558 px |
| `Notiz_FT232RL_Adapter_am_Mac_mit_XIAO.md` | Notiz: FT232RL am Mac mit XIAO ESP32-S3, USB-CDC für Plot/Logs und UART (Serial1) für Kommandos, Verdrahtung | Markdown |
| `Logic_Analyzer_8_Kanal_Datenblatt.pdf` | Logic Analyzer Datasheet, 8 Kanäle, für die Saleae-Logic-Software | PDF, 8 Seiten, englisch, Hersteller nicht genannt |
| `Notiz_FT232RL_UART_und_Logic_Analyzer.md` | Notiz: FT232RL als UART-Brücke und Logic Analyzer am XIAO ESP32-S3 | Markdown |

## Leistungshalbleiter und Treiber

| Datei | Inhalt | Art, Umfang |
|---|---|---|
| `IR_IRLZ24N_MOSFET_Datenblatt_PD-91357C.pdf` | IRLZ24N, Logic-Level-MOSFET (International Rectifier) | PDF, PD-91357C, 8 Seiten, über alldatasheet.com |
| `UTC_2N7000_MOSFET_Datenblatt.pdf` | 2N7000, N-Kanal-MOSFET (Unisonic Technologies) | PDF, 5 Seiten |
| `Cytron_MDD3A_Motortreiber_Datenblatt_Rev1.0.pdf` | Cytron MDD3A, Zweikanal-Motortreiber 3 A, 4–16 V | PDF, Rev 1.0 (März 2019), 6 Seiten |
| `Adafruit_PCA9685_16-Kanal_PWM-Servotreiber.pdf` | Adafruit PCA9685, 16-Kanal-PWM/Servotreiber (Learn Guide) | PDF, Stand 03.06.2024, 29 Seiten |

## Sensoren

| Datei | Inhalt | Art, Umfang |
|---|---|---|
| `Adafruit_INA260_Strom-Spannungs-Leistungssensor.pdf` | Adafruit INA260, Strom-, Spannungs- und Leistungssensor (Learn Guide) | PDF, Stand 11.04.2025, 28 Seiten |
| `Krafthand_Fahrzeugelektrik_S87_Temperatursensor_Spannungsteiler.png` | Buchseite 87, „Grundlagen der Fahrzeugelektrik“ Kap. 8 (© Krafthand Medien): Temperatursensor im Steuergerät, Innenwiderstand R_i und Sensorwiderstand über den Spannungsteiler bestimmen | Bild (Scan), 1820 × 2488 px |

## Aktoren

| Datei | Inhalt | Art, Umfang |
|---|---|---|
| `MG996R_Servo_Datenblatt_RBS10997.pdf` | MG996R, Digital-Servo mit Metallgetriebe (Händlerdatenblatt RBS10997) | PDF, 4 Seiten, deutsch |

## Stromversorgung und Akku

| Datei | Inhalt | Art, Umfang |
|---|---|---|
| `Pololu_D36V50F6_Abwaertsregler_6V_5.5A.png` | Pololu D36V50F6, Abwärtsregler 6 V, 5,5 A, Unterseite mit Anschlüssen PG, EN, VRP, VIN, GND, VOUT | Bild (Herstellerfoto), 1680 × 1750 px |
| `EEMB_LP103454_LiPo-Akku_3.7V_2000mAh.png` | EEMB LP103454, LiPo 3,7 V, 2000 mAh, JST-PHR-02, Schutzschaltung, Maße 34,5 × 56 × 10,6 mm | Bild (Händlerseite), 1946 × 1708 px |

## Tabellenbuch und Arbeitsblatt

Die Seiten 271, 273, 280 und 281 (`HT_Tabellenbuch_*`) stammen aus einem Tabellenbuch von Handwerk und Technik (HT-digital, Fußzeile „handwerk-technik.de“), nicht aus dem Tabellenbuch Fahrzeugtechnik von Europa-Lehrmittel.

| Datei | Inhalt | Art, Umfang |
|---|---|---|
| `HT_Tabellenbuch_S271_Schaltzeichen.pdf` | Schaltzeichen (Auswahl), Tabellenbuch S. 271 (HT-digital, Verlag Handwerk und Technik) | PDF, 1 Seite |
| `HT_Tabellenbuch_S273_Klemmenbezeichnungen.pdf` | Klemmenbezeichnungen im Kfz, S. 273 (HT-digital) | PDF, 1 Seite |
| `HT_Tabellenbuch_S280_Elektrische_Leitungen.pdf` | Elektrische Leitungen: Querschnitt, zulässiger Spannungsfall, Kennzeichnung, Leistungsaufnahme, S. 280 (HT-digital) | PDF, 1 Seite |
| `HT_Tabellenbuch_S281_Relais_Anhaengersteckdose_Sicherungen.pdf` | Relais, Anhängersteckdose, Sicherungen, S. 281 (HT-digital) | PDF, 1 Seite |
| `Europa_Tabellenbuch_Fahrzeugtechnik_30_Auflage_Titelseite.png` | Titelseite Tabellenbuch Fahrzeugtechnik, 30. Auflage, Bell, Elbl, Schüler, Stietz, Verlag Europa-Lehrmittel | Bild, 1848 × 2530 px |
| `Arbeitsblatt-Relais.pdf` | Arbeitsblatt Lernfeld 3, Aufgaben 3.10 und 3.11: Relaisarten (Öffner, Wechsler, Schließer), Schaltsymbole, Klemmen nach DIN 72552; Randvermerk „Copyright 2022 by Europa-Lehrmittel“, Randverweise auf S. 680 und 433 | PDF, 1 Seite |

## Prüfsummen Teil B

| Datei | Größe (Byte) | SHA-256 |
|---|---|---|
| `Adafruit_INA260_Strom-Spannungs-Leistungssensor.pdf` | 4162926 | `a4a544cad85c7eaba5752ba725df9a7011e93c70abefbda01c5d27b8637967bb` |
| `Adafruit_PCA9685_16-Kanal_PWM-Servotreiber.pdf` | 2179050 | `d08fdb1409cfa9d872847ff9e124167846e06474928c778bea26a7f940ff713e` |
| `Arbeitsblatt-Relais.pdf` | 997529 | `fc64dcbecf4e1105b56b674c5f4c28aaea9603023e7b2e1d3308cd0584c56fee` |
| `AZ-Delivery_FT232RL_USB-C_Adapter_Anleitung_DE.pdf` | 1901483 | `e844d9b85a90beeaf0ea03fe7a753c73a46e2e3eceb2656c3b6210ea37be29b0` |
| `AZ-Delivery_FT232RL_USB-C_Adapter_Oberseite.png` | 2282156 | `4091b214b028654dd3d209209f50fc8e4f47be90b3b45ace07d2bd11692f66a4` |
| `AZ-Delivery_FT232RL_USB-C_Adapter_Rueckseite.png` | 449912 | `9aa31c5c64d2df36f23b2d091d852055787723d93f919b87614cc4383a9ffd75` |
| `Cytron_MDD3A_Motortreiber_Datenblatt_Rev1.0.pdf` | 2057683 | `4e4a7bc379cc2be4ee52aa3ea04d06217d9fbfbc21f6420100ddb13e001bb155` |
| `EEMB_LP103454_LiPo-Akku_3.7V_2000mAh.png` | 880167 | `0bbafafe3a2d461752c9eaa91c26ebc036c55a505544c3629c254df4fdd25a20` |
| `Europa_Tabellenbuch_Fahrzeugtechnik_30_Auflage_Titelseite.png` | 4474505 | `aae979b07330195dc4a7c77b4919893bb06bc4845abfb15c41353547d4532c44` |
| `FTDI_FT232R_Datenblatt_v2.16.pdf` | 1224474 | `ab81490c3ddaf5edc26e1e271490a2891683d3ef5fc199c62236aa5b0ec6b087` |
| `HT_Tabellenbuch_S271_Schaltzeichen.pdf` | 451457 | `5f5ab757aacb63f322ad9c6060aa057c5e3a27baa216148c47462561fc8c88db` |
| `HT_Tabellenbuch_S273_Klemmenbezeichnungen.pdf` | 544073 | `ac7243da3a49dc1496b6e4dc20d40324b6fcf428d6cc5e8ab05f3dea1263587f` |
| `HT_Tabellenbuch_S280_Elektrische_Leitungen.pdf` | 596465 | `679c0943349382df7178332806d6585e2e0bea383ff17484f1d9bb82762182ce` |
| `HT_Tabellenbuch_S281_Relais_Anhaengersteckdose_Sicherungen.pdf` | 630602 | `5b5d179812ae4d87f3d45b7305165fe7ec163cf1a94d208bf506efe42145db6d` |
| `IR_IRLZ24N_MOSFET_Datenblatt_PD-91357C.pdf` | 186742 | `153939ce1dcb6a17a8544a7a4b6075dab852557d70c44031afb2c54c98c3b7ca` |
| `Krafthand_Fahrzeugelektrik_S87_Temperatursensor_Spannungsteiler.png` | 687827 | `16fdcb95f8a8d4310e24de7cc9be12a3286b1cbbbc5ee7326fa5dc545d0c8e3d` |
| `Logic_Analyzer_8_Kanal_Datenblatt.pdf` | 573161 | `be4af78cfdd6025b8f0a361d7a98ce629227217e7b2dfde756bca63547fd9a24` |
| `MG996R_Servo_Datenblatt_RBS10997.pdf` | 130680 | `f455169a8101d84e275d99ad1c8f079899bc389d798ed7c583b4601a9231eb45` |
| `Notiz_FT232RL_Adapter_am_Mac_mit_XIAO.md` | 4761 | `fb3301a042d70ac89dbe83762fcdb00540c6dfaaeebf9a9552f3196477b76438` |
| `Notiz_FT232RL_UART_und_Logic_Analyzer.md` | 4716 | `a73a8d1fc4e8e3dc19830806a2e4ac07138c74384fea24e41effdd9670427641` |
| `Pololu_D36V50F6_Abwaertsregler_6V_5.5A.png` | 3060446 | `6c0def18395fa82ce0058f7acb8ebe33dc84f7a80f612bd165ba4611a4b179f0` |
| `RaspberryPi5_GPIO_Pinbelegung.png` | 1214312 | `b2f2b31fbaeb67768bdbe78f740f50058eab3a7000228340b3c5a4cbd4fb7a6b` |
| `RaspberryPi5_XIAO_ESP32-S3_Pinbelegung.pdf` | 10369177 | `3a5a8a422c17d2e59234eca10d5294ca3945f5f9f3ccd275b23fcf278e2b01bb` |
| `UTC_2N7000_MOSFET_Datenblatt.pdf` | 257976 | `062b212478662f122ff4a837e5039921960973893d52a3eb8f386739aeb31255` |
