# Veröffentlichte Fassung

Diese Fassung ist am 18.12.2026 aus dem privaten Arbeitsrepository erzeugt, Stand Commit `37e5223` („doku: BMS-Platine als Europlatine mit S11 und U14, F21 im Kabel am Akku“), mit neuem Git-Verlauf. Gegenüber diesem Stand fehlen Unterlagen Dritter, ein Foto hat keine Standortdaten mehr, und die Lizenzdateien sind neu.

## Geändert

- `firmware/images/CAN_FDCAN_esp32.HEIC`: GPS- und XMP-Daten entfernt (`exiftool -gps:all= -xmp:all=`), Bild unverändert.
- Neu: `LICENSE`, `LICENSES/CERN-OHL-S-2.0.txt` (Wortlaut aus der SPDX-Lizenzliste), `LICENSES/MIT.txt`, diese Datei, `.gitignore` in `knoten/referenzen/` und `doku/datenblaetter/`, Regel gegen unbearbeitete Handyfotos in `.gitignore`.

## Nachgetragen aus dem Arbeitsrepository

- 19.12.2026, Arbeitsrepository Commit `4f2a173`: kein offener WLAN-Access-Point mehr ohne `src/zugang.h` (WLAN aus, offener AP nur mit `AP_OFFEN_ERLAUBT`), Platzhalter-Passwort bricht den Bau ab, `espressif32@7.1.2` gepinnt, Pfad `make -C firmware` statt `make -C Code/esp32s3`. Nur diese Änderungen sind übernommen, nicht der übrige neuere Stand des Arbeitsrepositorys.
- 20.12.2026, Arbeitsrepository Commits `20a6bdb` und `75ff54d` (Bezugsstand `75ff54d`): Hardware-Pakete `Hardware-gefertigt-V0.2-D01/` (Zeichnungssatz D01 der Knotenplatine V0.2) und `Hardware-Entwurf-E01/` (Entwurf E01 der Zusatzplatinen BMS, Sensor, Aktor), je ZIP und PDF, unverändert; dazu der Abschnitt „Hardware-Pakete D01 und E01“ in der README und der zugehörige Eintrag in `CLAUDE.md`, der Satz zu den Bezeichnern an diese Fassung angepasst (die Umbenennung nach DIN EN IEC 81346-2 fehlt hier). Die Archive sind vor der Übernahme Datei für Datei angesehen: keine Datenblätter, Herstellerunterlagen oder Buchseiten, Fotos nur die schon veröffentlichten unter `90-GitHub-9df91f2/`, Normen und Datenblätter nur verlinkt; `90-GitHub-9df91f2/` im ZIP D01 ist inhaltsgleich mit Commit `9df91f2` dieser Fassung, ohne die 15 Bestellunterlagen und Fotos. Der übrige neuere Stand des Arbeitsrepositorys ist weiter nicht übernommen.
- 21.12.2026, Arbeitsrepository Commit `693e85b` (Bezugsstand `693e85b`): Ordner `Laborheft/` (Messlabor mit zwölf Versuchen, Lernnotiz zu CAN 2.0B, CAN FD, SPI und I²C, Messprotokoll-Vorlage, I²C-Probe, Satzdateien) unverändert übernommen, dazu der Eintrag in `LICENSE`. Vor der Übernahme geprüft: keine Datenblätter, Herstellerunterlagen oder Zugangsdaten; Schriften mit ihren Lizenztexten. Der übrige neuere Stand des Arbeitsrepositorys ist weiter nicht übernommen.
- 21.12.2026, Arbeitsrepository Commit `6e7c5f9` (Bezugsstand `6e7c5f9`): Abschnitt „Laborheft“ in der README und Eintrag in `CLAUDE.md`, der Satz zu den Bezeichnern an diese Fassung angepasst. In `LICENSE` stehen Makefile, Skripte, Tests und I²C-Probe des Laborhefts jetzt unter MIT.
- 21.12.2026, Arbeitsrepository Commit `e913ca8` (Bezugsstand `e913ca8`): Größenregel im `<svg>`-Tag der 19 SVGs in `Laborheft/images/`, damit sie sich der Fenstergröße anpassen und 16:9 bleiben; Bildinhalt und PDFs unverändert.
- 21.12.2026, Arbeitsrepository Commit `43a717a` (Bezugsstand `43a717a`): `.gitattributes`, damit Git die CSV-Dateien in `Laborheft/protokolle/` mit CRLF auscheckt. Ohne sie schlug `make -C Laborheft pruefen` in einem frischen Klon fehl.

## Nicht enthalten

Die Dateien sind urheberrechtlich geschützt und dürfen nicht ohne Erlaubnis weitergegeben werden. Herkunft, URL und SHA-256 stehen weiter in `knoten/referenzen/QUELLEN.csv` (zitiert als „Nr. …“) bzw. in `doku/datenblaetter/INDEX.md`. Mit der SHA-256 lässt sich prüfen, ob eine neu geladene Datei dieselbe ist. Verweise in der Dokumentation auf diese Dateien führen hier ins Leere.

### Buchseiten und Lehrmaterial (`doku/datenblaetter/`)

- `doku/datenblaetter/Arbeitsblatt-Relais.pdf`
- `doku/datenblaetter/HT_Tabellenbuch_S271_Schaltzeichen.pdf`
- `doku/datenblaetter/HT_Tabellenbuch_S273_Klemmenbezeichnungen.pdf`
- `doku/datenblaetter/HT_Tabellenbuch_S280_Elektrische_Leitungen.pdf`
- `doku/datenblaetter/HT_Tabellenbuch_S281_Relais_Anhaengersteckdose_Sicherungen.pdf`
- `doku/datenblaetter/Europa_Tabellenbuch_Fahrzeugtechnik_30_Auflage_Titelseite.png`
- `doku/datenblaetter/Krafthand_Fahrzeugelektrik_S87_Temperatursensor_Spannungsteiler.png`

### Datenblätter, Anleitungen und Produktbilder (`doku/datenblaetter/`)

- `doku/datenblaetter/Adafruit_INA260_Strom-Spannungs-Leistungssensor.pdf`
- `doku/datenblaetter/Adafruit_PCA9685_16-Kanal_PWM-Servotreiber.pdf`
- `doku/datenblaetter/AZ-Delivery_FT232RL_USB-C_Adapter_Anleitung_DE.pdf`
- `doku/datenblaetter/Cytron_MDD3A_Motortreiber_Datenblatt_Rev1.0.pdf`
- `doku/datenblaetter/Faulhaber_2619SR_DC-Getriebemotor_12V_Datenblatt.pdf`
- `doku/datenblaetter/FTDI_FT232R_Datenblatt_v2.16.pdf`
- `doku/datenblaetter/Hella_Kurzinfo_Mini_Mikro_Hochleistungsrelais_J02263-01.26_DE.pdf`
- `doku/datenblaetter/Infineon_IRF4905_Rev2.1.pdf`
- `doku/datenblaetter/Infineon_IRLZ44N_PD-94831_mit_Important_Notice.pdf`
- `doku/datenblaetter/IR_IRLZ24N_MOSFET_Datenblatt_PD-91357C.pdf`
- `doku/datenblaetter/IR_IRLZ44N_PD-94831.pdf`
- `doku/datenblaetter/Kefa_KF235-5.0_Zeichnung_RevA.pdf`
- `doku/datenblaetter/Logic_Analyzer_8_Kanal_Datenblatt.pdf`
- `doku/datenblaetter/LongLife_LED_1845_Produktdatenblatt.pdf`
- `doku/datenblaetter/MG996R_Servo_Datenblatt_RBS10997.pdf`
- `doku/datenblaetter/Microchip_TC4426_TC4427_TC4428_DS20001422G.pdf`
- `doku/datenblaetter/onsemi_1N4001-1N4007_1N4001-D_Rev18.pdf`
- `doku/datenblaetter/onsemi_BC337-FSC-D_Rev3.pdf`
- `doku/datenblaetter/RaspberryPi5_XIAO_ESP32-S3_Pinbelegung.pdf`
- `doku/datenblaetter/Samsung_INR18650-35E_Spec_V1.0.pdf`
- `doku/datenblaetter/Siglent_SDS1000X-E_Schnellstart_DE.pdf`
- `doku/datenblaetter/SkyRC_IMAX_B6AC_V2_Bedienungsanleitung_DE.pdf`
- `doku/datenblaetter/TI_ADS1115_SBAS444E.pdf`
- `doku/datenblaetter/TI_INA226_SBOS547C.pdf`
- `doku/datenblaetter/TI_LM393_SLCS005AH.pdf`
- `doku/datenblaetter/UTC_2N7000_MOSFET_Datenblatt.pdf`
- `doku/datenblaetter/Akku_3S1P_18650_Verdrahtung_XT60_Balancer.png`
- `doku/datenblaetter/Akkuteile_Samsung_INR18650-35E_Produktseite.png`
- `doku/datenblaetter/AZ-Delivery_FT232RL_USB-C_Adapter_Oberseite.png`
- `doku/datenblaetter/AZ-Delivery_FT232RL_USB-C_Adapter_Rueckseite.png`
- `doku/datenblaetter/EEMB_LP103454_LiPo-Akku_3.7V_2000mAh.png`
- `doku/datenblaetter/LongLife_LED_1845_Streifen_Aufbau_6_Segmente.png`
- `doku/datenblaetter/LongLife_LED_1845_Streifen_Etikett.png`
- `doku/datenblaetter/Pololu_D36V50F6_Abwaertsregler_6V_5.5A.png`
- `doku/datenblaetter/RaspberryPi5_GPIO_Pinbelegung.png`
- `doku/datenblaetter/Seeed_XIAO_ESP32-S3_Pinbelegung.png`
- `doku/datenblaetter/Widerstandssortiment_0.25W_Inhaltsliste.png`

### Herstellerunterlagen der Knotenplatine (`knoten/referenzen/`, Verzeichnis `QUELLEN.csv`)

- `knoten/referenzen/BinderMPE_087-1-0xx_Stiftleisten.pdf`
- `knoten/referenzen/BinderMPE_094-1-0xx_Buchsenleisten.pdf`
- `knoten/referenzen/CNCTech_3020-XX-0100-00_Wannenstecker_2.54mm_gerade.pdf`
- `knoten/referenzen/CNCTech_3030-XX-0101-00_Pfostenbuchse_2.54mm.pdf`
- `knoten/referenzen/Espressif_ESP32-S3_Datasheet_en.pdf`
- `knoten/referenzen/FREI_DI_10MM.pdf`
- `knoten/referenzen/JLCPCB_KiCad9_Gerber_Drill_2026-11-14.html`
- `knoten/referenzen/JLCPCB_pcb-capabilities_2026-11-14.html`
- `knoten/referenzen/Keystone_Catalog_K75p62_THM_TestPoints_5010_5011.pdf`
- `knoten/referenzen/Keystone_Catalog_M65p56_THM_TestPoints_5010_5011.pdf`
- `knoten/referenzen/Kingbright_L-7104SURDK.pdf`
- `knoten/referenzen/Microchip_ATA6560_ATA6561_DS20005991A.pdf`
- `knoten/referenzen/Microchip_MCP2518FD_DS20006027B.pdf`
- `knoten/referenzen/MPE_149_Kurzschlussbruecke_2.54mm.pdf`
- `knoten/referenzen/Omron_B3F_en.pdf`
- `knoten/referenzen/onsemi_1N5817-1N5819_1N5817-D_Rev11.pdf`
- `knoten/referenzen/PhoenixContact_MKDS_1.5-2-5.08_1715721_DB-DE.pdf`
- `knoten/referenzen/Reichelt_DEBO_CAN_MCP2518_01.pdf`
- `knoten/referenzen/SEAWARD_SE5218.pdf`
- `knoten/referenzen/Seeed_Wiki_xiao_esp32s3_getting_started.html`
- `knoten/referenzen/Seeed_XIAO_ESP32S3_Plus_V1.1_SCH_260115.pdf`
- `knoten/referenzen/Seeed_XIAO_ESP32S3_v1.1_Dimensioning.dxf`
- `knoten/referenzen/Seeed_XIAO_ESP32S3_v1.4_SCH_260226.pdf`
- `knoten/referenzen/Seeed_XIAO_Series_KiCad_Footprints.zip`
- `knoten/referenzen/Soldered_CAN_MCP2518_V1.1.1_BOM.csv`
- `knoten/referenzen/Soldered_CAN_MCP2518_V1.2.0_BOM.csv`
- `knoten/referenzen/Soldered_CAN_MCP2518_V1.2.0_Schematic.pdf`
- `knoten/referenzen/Soldered_CAN_MCP2518FDT_V1.1.1.kicad_pcb`
- `knoten/referenzen/Soldered_CAN_MCP2518FDT_V1.1.1.kicad_sch`
- `knoten/referenzen/Soldered_Docs_mcp2518_hardware.html`
- `knoten/referenzen/Yageo_MF_2MFXX_TDS.pdf`

### Vorgaben (`doku/vorgaben/`)

- `doku/vorgaben/Seeed_Studio_XIAO_ESP32S3_Plus_V1.0_SCH&PCB_KICAD.zip` (Schaltplan und Platine des XIAO Plus von Seeed, Beleg S5)

## Folgen für die Prüfskripte

- **`check_lib.py`** (läuft in `build_platine.sh`) braucht zwei Herstellerdateien in `knoten/referenzen/`, sonst bricht es ab:
  - Nr. 25 `Seeed_XIAO_Series_KiCad_Footprints.zip` von <https://files.seeedstudio.com/wiki/XIAO-KiCad-Library/New_XIAO_Series_Footprints.zip>
  - Nr. 3f `Soldered_CAN_MCP2518FDT_V1.1.1.kicad_pcb` von <https://raw.githubusercontent.com/SolderedElectronics/CAN-Transceiver-MCP2518-board-hardware-design/63d637a92c9e52463a8bc64e01470c281853bd50/CAD/V1.1.1/CAN_MCP2518FDT.kicad_pcb>

  Die `.gitignore` in `knoten/referenzen/` hält solche Dateien aus dem Repository.
- **`check_lib.py`** vergleicht außerdem J1/J2 per `git show ee8f129:…` mit dem Stand der Auflegeprobe, **`check_neuaufbau.py`** klont den Commit `3da8b96`. Beide Commits gibt es nur im privaten Arbeitsrepository, in dieser Fassung schlagen diese Prüfungen fehl. Gleiches gilt für alle Commit-Kennungen in `CLAUDE.md`, den Berichten und der Dokumentation.
- Die Ergebnisse dieser Prüfungen stehen unverändert in `knoten/reports/` (Stand im Arbeitsrepository).
