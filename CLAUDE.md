# Kalejdo – webbsida och Android-app

Kalejdo är ett kalejdoskop. Speglarna visar en tårtbit av en rund behållare med små SVG-prylar,
och bilden byggs upp av 6 eller 8 speglade tårtbitar. Exakt samma kod (`index.html` + `props/` + `store/`)
körs som **webbsida** och, inuti ett tunt WebView-skal, som **Android-app**.

- Ägare: Dick (GitHub `skitknas-ctrl`)
- Källa: https://github.com/skitknas-ctrl/Kalejdo, gren `main`. Repot är **publikt**.
- Den här mappen (`P:\_proj\kalejdo.app\_annat\app\`) är Dicks arbetskopia. Därifrån utvecklas både webbsidan och appen,
  därifrån pushas ändringar till GitHub och därifrån laddas webbsidan upp till VPS:en.
  Redigera inte filerna direkt på servern.
- Webbsidan är helt statisk. Den har ingen backend, ingen databas, inget PHP, inga cookies, inga externa
  beroenden, inget CDN och inga typsnitt utifrån.

## Arbetssätt med Dick

- Svara på svenska. Börja varje svar med dagens datum i formatet ÅÅMMDD (t.ex. 261110).
- Skriv i punktform med bokstäver (A, B, C …). Bokstäverna löper vidare genom hela konversationen:
  slutade förra svaret på D börjar nästa på E, och efter Z kommer AA, AB osv. Underpunkter skrivs B1, B2.
  Dick hänvisar till punkter, t.ex. "Angående R".
- Numrerade listor ska skrivas så att numren följer med vid kopiering.
- I Android-appar får innehåll aldrig ligga så högt upp att det krockar med statusfältet (klocka, batteri osv.).
- Gränssnittet i appen är på engelska. Kommentarerna i koden är på svenska.
- Testa ändringar i en webbläsare i mobilformat (t.ex. 412×892) innan de pushas.
  Kör sidan via en lokal webbserver: `python -m http.server 8765` i den här mappen, och öppna sedan `http://localhost:8765/`.
- Efter varje push till `main` bygger GitHub Actions en ny test-APK. Kontrollera att bygget går igenom
  (`gh run list -R skitknas-ctrl/Kalejdo -L 1`) och ge Dick länken:
  https://github.com/skitknas-ctrl/Kalejdo/releases/latest/download/kalejdo-debug.apk

## Filer

```
index.html              hela appen: HTML + CSS + JavaScript i en fil
props/index.json        listan över alla inbyggda prylar (kategorier -> filer); läses av index.html vid start
props/<kategori>/*.svg  de inbyggda prylarna, en SVG per pryl (viewBox 0 0 100 100)
store/catalog.json      butikens katalog: paket, pris, beskrivning, förhandsbilder
store/packs/<id>.json   butikspaketen (gratis = vanlig JSON med SVG-kod, betalda = krypterade)
store-src/<id>/         källfiler (SVG + pack.json) för GRATISpaket
tools/build_index.py    bygger om props/index.json från mapparna i props/
tools/build_pack.py     bygger ett butikspaket från en källmapp och för in det i store/catalog.json
tools/generators/       Python-skripten som ritade de inbyggda prylarna (hjälp om man vill rita om/fler)
app/                    Android-skalet (Kotlin), se "Android-appen" nedan
build.gradle.kts, settings.gradle.kts, gradle.properties, gradlew, gradlew.bat, gradle/wrapper/
                        Gradle-bygget för appen
.github/workflows/build.yml  GitHub Actions: bygger test-APK vid varje push och release-APK vid taggar
design/skarmbild.png    skärmbild till README
README.md               beskrivning för användare (svenska)
CLAUDE.md               den här filen
butik-kalla/            PRIVAT, bara på Dicks dator: källfiler och koder för BETALDA paket (står i .gitignore)
```

Kategorimapparna i `props/` är: `glass`, `gems`, `shapes`, `nature`, `food`, `critters`, `things`, `electro`,
`christmas` och `evaq8`. Visningsnamn och ordning finns i `tools/build_index.py`, och en mapp kan också ha en
`_category.txt` med sitt namn.

**`butik-kalla/` får ALDRIG laddas upp till webbservern eller läggas i GitHub-repot.** Repot är publikt,
och mappen innehåller de okrypterade betalpaketen och upplåsningskoderna. Den står i `.gitignore`.
Kontrollera med `git status` före varje commit att inget därifrån följer med.

## GitHub

### Första gången: gör mappen till en git-arbetskopia

Filerna i den här mappen kopierades hit utan git-historik. Vissa kopior (SVG-filer och PNG) fick dessutom
automatiskt ett metadata-block (C2PA) under kopieringen och skiljer sig därför från GitHub. Mappen `.github/`
(byggflödet) gick inte att kopiera hit alls. Allt som finns
här finns också på GitHub, utom `butik-kalla/`. Koppla därför mappen till repot och ta GitHubs versioner:

```
cd P:\_proj\kalejdo.app\_annat\app
git init -b main
git remote add origin https://github.com/skitknas-ctrl/Kalejdo.git
git fetch origin
git reset --hard origin/main
git branch --set-upstream-to=origin/main main
git status
```

`git reset --hard` skriver över alla filer som finns i repot med GitHubs versioner. Ospårade och ignorerade
filer, som `butik-kalla/`, lämnas orörda. Efteråt ska `git status` visa en ren arbetskopia.

### Inloggning

- Pushning kräver att Dick är inloggad på GitHub på datorn. Enklast är GitHub CLI: `gh auth login`
  (välj GitHub.com, HTTPS och logga in i webbläsaren). Därefter fungerar `git push`, och `gh` kan läsa
  Actions-status och releaser.
- Alternativt sköter Git Credential Manager (följer med Git för Windows) inloggningen första gången man pushar.
- Lägg aldrig in token eller lösenord i filer i den här mappen.
- Commit-författare: `git config user.name "Dick"` och `git config user.email <Dicks GitHub-mejl>`.
  Fråga Dick om adressen om den saknas. Han kan också använda GitHubs noreply-adress.

### Vardagsflöde

```
git pull
# ... ändra, testa lokalt ...
git status                      # kontrollera att butik-kalla/ inte är med
git add -A
git commit -m "Kort beskrivning på svenska"
git push
gh run list -R skitknas-ctrl/Kalejdo -L 1    # vänta tills bygget är "completed success"
```

- Skriv commit-meddelanden på svenska och beskriv vad som ändrats och varför.
- Commita direkt på `main`. Det är Dicks eget projekt och det finns inga pull request-rutiner.

### Byggen och releaser (GitHub Actions, `.github/workflows/build.yml`)

- **Varje push till `main`:** kör `tools/build_index.py` och `./gradlew test assembleDebug` med
  `-PbuildNumber=<körningsnummer>`. Testbygget publiceras som release `0.1.0-test.<n>` och är markerat som senaste.
  De tre senaste testreleaserna sparas och äldre tas bort. Stabil nedladdningslänk:
  https://github.com/skitknas-ctrl/Kalejdo/releases/latest/download/kalejdo-debug.apk
- Testbyggena signeras med testnyckeln `app/debug.keystore` (lösenord `android`, publik med flit), så att
  varje nytt testbygge kan installeras ovanpå det förra. Appen har id `io.github.skitknasctrl.kalejdo.debug`.
- **Tagg `v*`** (t.ex. `git tag v1.0.0 && git push origin v1.0.0`): bygger en release-APK
  (`io.github.skitknasctrl.kalejdo`) och skapar en GitHub-release. Den signeras om repot har secrets
  `RELEASE_KEYSTORE_BASE64`, `RELEASE_KEYSTORE_PASSWORD`, `RELEASE_KEY_ALIAS` och `RELEASE_KEY_PASSWORD`.
  Annars blir den osignerad. Den riktiga release-nyckeln finns inte än, och den får aldrig committas.
- Versionen sätts i `app/build.gradle.kts` (`baseVersion`, nu `0.1.0`).

## Android-appen

- Ett WebView-skal i `app/src/main/kotlin/io/github/skitknasctrl/kalejdo/MainActivity.kt`.
  Gradle-uppgiften `copyWeb` i `app/build.gradle.kts` kopierar `index.html`, `props/` och `store/` från repots
  rot till appens assets vid varje bygge. Ändringar i webbsidan följer alltså automatiskt med i appen.
  Det finns ingen separat kopia att hålla i synk.
- Sidan laddas via `WebViewAssetLoader` från `https://appassets.androidplatform.net/assets/index.html`.
  Därför fungerar `fetch()`, `localStorage` och WebCrypto som på en vanlig https-sida.
- Stående läge, skärmen hålls tänd, och system-insets (statusfält, utskärning, navigeringsfält) läggs som
  padding så att innehållet aldrig hamnar under statusfältet.
- `minSdk 29` (Android 10), `targetSdk`/`compileSdk 35`, Kotlin 2.0.21, AGP 8.7.3, Gradle 8.9, Java 17.
  Beroenden: appcompat, core-ktx, webkit. Inga Google Play-tjänster (appen ska kunna gå till F-Droid).
- Behörigheter: `VIBRATE` (skaka) och `INTERNET` (butiken när `STORE_REMOTE` pekar på en server).
- JavaScript-bryggan `window.KalejdoApp`:
  - `saveImage(base64Png, fileName)` sparar en bild i Bilder/Kalejdo via MediaStore, utan behörighetsfråga.
  - `openUrl(url)` öppnar en http(s)-länk i telefonens webbläsare (köpknappen i butiken).
  - Allt annat navigerande i WebView blockeras.
- Ikonen är en vektor (`res/drawable/ic_launcher_foreground.xml`): sex färgade tårtbitar i en mässingsring.
- Det finns ingen Android Studio-installation i flödet. Allt byggs i GitHub Actions. Lokalt bygge går också om
  JDK 17 och Android SDK finns: `gradlew.bat assembleDebug`.

## Webbsidan

### Hur sidan startar

1. `index.html` hämtar `props/index.json` med `fetch()` (relativ sökväg).
2. Prylarna hämtas också med `fetch()` (relativt, `props/...svg`), görs om till bilder och ritas på `<canvas>`.
3. Installerade butikspaket läses från `localStorage` (`kalejdo.packs.v1`) och läggs in som kategorier.
4. Användarens kalejdoskop (lager, prylar, inställningar) sparas i `localStorage` under nyckeln
   `kalejdo.v1`. Sparade kalejdoskop ("My kaleidoscopes") ligger i `kalejdo.saves.v1`, och koder till
   upplåsta betalpaket i `kalejdo.codes.v1`. Det finns ingen inloggning, och inget skickas till någon server.

Alla sökvägar är relativa. Därför fungerar sidan både i roten (`https://exempel.se/`) och i en
undermapp (`https://exempel.se/kalejdo/`) utan ändringar.

### Krav på webbservern

- **http(s), inte file://.** Öppnas `index.html` direkt från disk blockerar webbläsaren `fetch()`,
  och sidan visar då "Could not load the library".
- **HTTPS rekommenderas starkt.** Funktionen *Tilt to tumble* använder rörelsesensorn
  (`devicemotion`), som bara fungerar i säker kontext. På iPhone/iPad ber sidan om lov via
  `DeviceMotionEvent.requestPermission()` när funktionen slås på. Upplåsning av betalpaket (WebCrypto)
  kräver också https.
- **MIME-typer:** `.svg` ska skickas som `image/svg+xml`, `.json` som `application/json` och
  `.html` som `text/html; charset=utf-8`. Standard i nginx och Apache.
- **Cache:** `index.html`, `props/index.json` och `store/` bör inte cachas hårt (t.ex. `Cache-Control: no-cache`),
  så att uppdateringar syns direkt. SVG-filerna kan cachas längre.
- Komprimering (gzip/brotli) av `.html`, `.json` och `.svg` är bra men inte nödvändig.

Exempel för nginx (undermapp `/kalejdo/`):

```nginx
location /kalejdo/ {
    alias /var/www/kalejdo/;
    index index.html;
    location ~* \.(html|json)$ { add_header Cache-Control "no-cache"; }
    location ~* \.svg$        { add_header Cache-Control "public, max-age=604800"; }
}
```

För Apache räcker det att lägga filerna i en mapp under DocumentRoot.

### Uppladdning/uppdatering

- Endast `index.html`, `props/` och `store/` behövs på webbservern. `app/`, `tools/`, `store-src/`, Gradle-filerna,
  `.github/` och `CLAUDE.md` ska inte publiceras, och `butik-kalla/` aldrig.
- Ladda upp de tre med t.ex. `rsync -av --delete index.html props store user@vps:/var/www/kalejdo/`
  (utan snedstreck efter mappnamnen, så att mapparna följer med), eller med scp/sftp.
- Används `--delete` försvinner prylar som tagits bort i källan även på servern.
  Det är bra, eftersom `index.json` då inte pekar på saknade filer.
- Kontrollera efteråt att `https://<domän>/<mapp>/props/index.json` går att öppna och att sidan visar biblioteket.
- Publicera webbsidan från samma commit som finns på GitHub, så att webb och app är i takt.

### Lägga till prylar

1. Lägg en `.svg` i rätt kategorimapp (eller i en ny mapp, så blir det en ny kategori).
   Filnamnet blir namnet i biblioteket: `taco_truck.svg` blir *Taco truck*.
2. Kör `python tools/build_index.py`. Skriptet skriver om `props/index.json`.
   Actions kör det också före varje app-bygge.
3. Committa och pusha. Ladda upp både den nya SVG-filen och `props/index.json` till webbservern.

SVG-filerna ska vara fristående, utan externa bilder eller typsnitt, och helst ha en kvadratisk `viewBox`.
Kategorin `evaq8` (utrymnings- och brandsäkerhetssymboler) ritas alltid med originalfärgerna,
även när *Mix colours* är påslaget (`KEEP_COLOURS` i `index.html`). Storleken som nya prylar får per kategori
står i `CAT_SIZE` i `index.html`.

SVG-filerna i `props/` är källan. Skripten i `tools/generators/` ritade dem från början och kan användas som
utgångspunkt för nya prylar i samma stil. Kör dem inte rakt av, eftersom de skriver över befintliga filer.

## Butiken

- Butiken öppnas med chipet **Shop** först i biblioteket, eller via ⋯. Den läser `store/catalog.json`
  och visar paketen med förhandsbilder och pris (Free eller t.ex. 19 kr).
- **Gratispaket:** knappen *Get* hämtar `store/packs/<id>.json` och installerar paketet. Det sparas i
  webbläsaren/appen och fungerar sedan utan nät.
- **Betalda paket:** filen är krypterad (AES-256-GCM, nyckel från upplåsningskoden via PBKDF2-SHA256,
  200 000 varv). Användaren trycker *Buy*, som öppnar paketets `buyUrl` (t.ex. en Stripe Payment Link
  eller en Swish-sida), och skriver sedan in koden under *I have a code*. Koden normaliseras
  (versaler, bara A–Z/0–9).
- Det finns ingen server som kontrollerar köp. Alla köpare av ett paket får samma kod.
  Riktig köpkontroll per kund kräver en backend (Dick har diskuterat ett PHP + databas-API på VPS:en
  där servern kontrollerar koden och bara då lämnar ut SVG-filerna) eller Google Play Billing.
- Paket just nu: **Ocean** (gratis, 27 prylar sedan version 2 2026-11-11, ritade av `tools/generators/make_ocean.py`, källa i `store-src/ocean/`) och **Space** (19 kr, 14 prylar,
  källa och kod i `butik-kalla/`).

### Lägga till eller uppdatera ett paket

1. Skapa en källmapp med SVG-filerna och en `pack.json` (se dokumentationen överst i `tools/build_pack.py`).
   Gratispaket läggs i `store-src/<id>/`. Betalda paket läggs i `butik-kalla/<id>/`, aldrig i repot.
2. Bygg:
   - gratis: `python tools/build_pack.py store-src/<id>`
   - betalt: `python tools/build_pack.py butik-kalla/<id> --code <KOD>` (kräver `pip install cryptography`)
3. Höj `version` i `pack.json` när innehållet ändras. Användare som har paketet får då knappen *Update*.
   Betalda paket uppdateras automatiskt med den sparade koden. Byt därför inte kod för ett befintligt paket.
4. Committa `store/catalog.json` och `store/packs/<id>.json` (så att nästa app-bygge får med dem) och
   ladda upp samma filer till webbservern.

### Butiken i Android-appen

- Appen har en kopia av `store/` inbyggd, så butiken fungerar utan nät men visar bara de paket
  som fanns när appen byggdes.
- Sedan 2026-11-11 pekar `STORE_REMOTE` på `https://gr8eam.com/Kalejdo/api/store.php?f=` (katalog och paket byggs ur
  gr8eam_db för kategorier som admin bockat "Erbjud i Android-appens butik"). `loadCatalog()` slår ihop den inbyggda
  butiken med serverns; varje paket minns sin `base`. Serverns paket är gratis; versionen är en tidsstämpel som växer
  vid ändringar, så appen visar Update. Hela paketet sparas i localStorage, så håll paketen under ett par MB.
- Mix colours togs bort 2026-11-11 (Dick): prylar visas alltid i sina egna färger (`raster()` ignorerar hue, `keepColours` är utan verkan).
- Så här var det tänkt före 2026-11-11: sätt `STORE_REMOTE` i `index.html` till t.ex.
  `"https://<domän>/kalejdo/store/"`, committa och pusha. Servern måste då tillåta CORS för `store/`,
  eftersom appens sidor har ursprunget `https://appassets.androidplatform.net`:

```nginx
location /kalejdo/store/ {
    alias /var/www/kalejdo/store/;
    add_header Access-Control-Allow-Origin "*";
    add_header Cache-Control "no-cache";
}
```

## Bra att veta om koden (index.html)

- Behållaren har fyra lager med lägena *Tumble* och *Fixed* (Float borttaget 2026-11-12). Varje lager har en egen vinkel
  (`L.th`), vrids med huvudhastigheten × lagrets faktor (`L.speed`, 0,1–1,9) och kan gå åt motsatt
  håll (`L.rev`) eller vara låst (`L.locked`, STOP-märket). Högst 40 prylar per lager.
- Huvudreglaget (`S.spin`, 0–100) styr bara farten via `spinSpeed()`. Riktning finns bara per lager (`L.rev`).
  *Spin inertia* (`S.inertia`, 1–10) dämpar hur fort prylarna snurrar runt sin egen axel, och *Gravity*
  (`S.grav`, procent) skalar tyngdkraften i Tumble-lager.
- Fysiken körs i fast takt (120 Hz) i `physics()`. Bilden ritas i `frame()`: först behållaren på en
  dold canvas (`cham`), sedan speglas den i tårtbitar på `#view`, och dessutom ritas den lilla
  behållarbilden `#cell`. I den kan man vrida och trycka bort prylar.
- Helskärm (dubbeltryck) lägger mönstret sida vid sida: sexhörningar i bikakemönster vid 6 tårtbitar,
  och åttahörningar med snedställda kvadrater vid 8. Ett enkeltryck på kalejdoskopet stoppar eller startar rotationen.
- Sparade lägen migreras i `start()`. Äldre fält (negativ `spin`, `S.dir`, `lockTheta`) görs om.
  Lägg till migrering där om datamodellen ändras, så att användarnas sparade kalejdoskop fortsätter att fungera.
- `window.KalejdoApp` finns bara i Android-appen (se ovan). På webben laddas bilder ner som PNG och
  länkar öppnas i en ny flik.
- Butikspaketens prylar får kategori-id `pack-<id>` och pryl-id `pack-<id>/<namn>`. Prylarnas SVG-kod
  ligger i minnet (`PROPS[id].svg`) i stället för som fil.
- iPhone: rörelsesensorns axlar har omvänt tecken mot Android (`IOS` i koden), och sensorn kräver
  `requestPermission()` efter ett tryck.

## Vyval Kaleidoscope / Overview (2026-11-12)
Kalejdoskopet (#view) och översikten (#cellWrap/#cell) ligger båda i #stage, lika stora, och bara en visas (body.over).
Valet görs med två ikonknappar (#stageTabs) i scenens nedre vänstra hörn, i tomrummet mellan cirkeln och kvadraten;
helskärmsknappen #stageFull ligger i nedre högra hörnet och döljs när översikten visas (helskärm gäller bara kalejdoskopet). De låg först som flikrad ovanför scenen men hamnade bakom
statusfältet på Dicks telefon. Valet sparas i localStorage "kalejdo.stageTab". I helskärm döljs knapparna och översikten.
frame() ritar bara den synliga.
- 2026-11-17 (bara appen, Dicks skiss): #stageTabs flyttade till nedre HÖGRA hörnet, #stageFull uppe till höger (top 26 px, inte
  ända uppe i hörnet). Ögonknappen är borta: #visBox i nedre vänstra hörnet = texten "Visible layers" + fyra kryssrutor, en per
  lager. S.vis = [bool × 4] (ej i sparade kalejdoskop); gamla S.view görs om vid start (visFromView) och tas bort. layerShown(i)
  läser S.vis. Knappraden är nu: stopp, riktning, läge, skaka, fyll, töm | fyll alla, töm alla. Webben är inte ändrad.
- 2026-11-12 (webb + app, samma ändringar): Float-läget borttaget (kvar: Tumble, Fixed; gamla sparningar med float blir
  tumble i migrateLayers). Skaka på ett Fixed-lager ger en halv sekunds puls: toWorld() + L.burst = sluttid, prylarna
  svävar som i gamla Float, sedan toLocal() (isFixed(L) = fixed utan puls; används överallt där koordinaterna tolkas).
  Knappen "Remove the last thing" borttagen; ny knapp "Empty all layers" (fyra soptunnor) bredvid "Empty layer".
  Kameraknappen flyttad till en meny i helskärm (#fullMenuBtn uppe till höger): "Save picture (seamless tile)" sparar
  exakt en period av mönstret (6 bitar: 3R × √3R, 8 bitar: 4a × 4a, skalat till hela pixlar) via drawPatternTo(ctx,W,H,R);
  "Background colour" (input type=color, S.bg.c = huvudfärg i ytterkanten) + "Centre brightness" (S.bg.l, HSL-ljushet i
  mitten) sätter S.light = -1; "Light" bläddrar tillbaka bland förinställda ljus. bg ingår i SAVE_FIELDS.
  Översikten: tryck på en pryl ger menyn Delete/Resize/Rotate i alla lägen (#ctx); på Fixed-lager flyttas prylar med drag;
  högerklick (PC) ger samma meny. Rotationen står still medan menyn är öppen (ctxOpen).
- 2026-11-12 (helskärm i appen): KalejdoApp.setFullscreen(on) i MainActivity döljer/visar systemfälten (statusfält +
  navigeringsknappar) med WindowInsetsControllerCompat; svep från kanten visar dem tillfälligt. Anropas från toggleFull().
  Insets-lyssnaren ger då 0 i padding så sidan får hela skärmen. Helskärmsmenyns knapp ligger 14 px + safe-area från kanten.
- 2026-11-12 (omgång 3, webb + app): helskärmsmenyn har reglage Hue/Saturation/Lightness för den sparade bakgrundsfärgen
  (plus färgrutan); reglagen skrivs inte om under drag. Ögat har tre lägen i S.view ("all"/"only"/"others", ej i sparningar;
  layerShown(i)); ikonen eyeIcon() visar fyra ögon med valt lagers öga på mässing. L.visible används inte längre.
  Lägesknappen #modeBtn (Tumble/Fixed, mässing) ersätter #modeSeg och ligger i knappraden, som nu är 38 px hög:
  öga, stopp, riktning, läge, fyll, töm | töm alla.
- 2026-11-12 (biblioteket från webben): loadLibrary() hämtar https://gr8eam.com/Kalejdo/api/bibliotek.php?action=index vid varje
  start (8 s timeout; API:et och svg.php svarar med Access-Control-Allow-Origin: *). Admin på webben styr via Synlig vilka
  kategorier appen visar. Utan nät: senast hämtade index i localStorage kalejdo.lib.v1, annars props/index.json. SVG:er cachas
  i Cache API "kalejdo-svg" (fetchSvg). Inbyggda prylar som inte finns i webbindexet läggs in dolt (it.hidden) så att sparade
  kalejdoskop fungerar; de visas inte i biblioteket eller i "Fill". Butikspaket (PACKS) fungerar som förut.

## Pro, konto och QR-inloggning (2026-11-12)

- Butiken (store/, paket, upplåsningskoder) är avskaffad. Det finns två nivåer: gratis och **Pro** (engångsköp i Google Play,
  produkt-id `pro`). Gratisutbudet är detsamma som besökare ser på gr8eam.com/Kalejdo. `store/` byggs inte längre in i appen.
- Kategorierna har på servern (gr8eam.com/Kalejdo/admin) lägena Gratis, Pro och Dev (Dev = bara admin). Appen hämtar biblioteket
  för sitt konto: `POST api/konto.php action=index konto=<id.hemlighet>`. Kontot är anonymt och skapas vid första start
  (`kalejdo.konto.v1` i localStorage).
- Köpet: sidan anropar `KalejdoApp.proBuy()`, skalet (MainActivity.kt, Play Billing Library 9) kör köpflödet och skickar
  kvittot till `window.kalejdoPurchase(token)`. Sidan skickar det till servern (`action=kop`), som kontrollerar det mot
  Google Play Developer API (kräver `api/play_secrets.php` på servern) och märker kontot som Pro. Vid varje start frågar
  skalet Google Play om Pro redan är köpt (`proInit`), så en ny telefon eller ominstallation låser upp sig själv.
- Webben har ingen egen inloggning för användare: sidan visar en QR-kod (More > Show QR code), appen skannar den
  (`KalejdoApp.scanQr()`, Googles kodläsare, ingen kamerabehörighet) och bekräftar med `action=par_bekrafta`. Kräver Pro.
  Inloggad på webben kan man bygga ett eget bibliotek med bilder; det kommer med i appens bibliotek (kategori `own<id>`).
- Bygget för Google Play: jobbet `play` i `.github/workflows/build.yml` (körs för hand eller vid tagg `v*`) ger en signerad
  AAB (`-PplayRelease`, versionsnamn `playVersion` i app/build.gradle.kts, versionskod = körningsnumret).
  Uppladdningsnyckeln ligger i GitHub secrets och i `butik-kalla/play-upload/` (privat, aldrig i repot).
- Appen riktar sig mot Android 16 (targetSdk 36), som Google Play kräver för nya appar sedan 2026-08-31.

## Pro som prenumeration, delning och levande bakgrund (2026-11-12)

- Butiken (`store/`, Shop-chipet, paketen) är avskaffad; avsnitten om den ovan är historik. Biblioteket hämtas från
  gr8eam.com för kontots nivå (gratis eller Pro).
- Pro = månadsprenumeration i Google Play, produkt-id `pro` (SUBS). `MainActivity.queryPro()` väljer erbjudandet med gratis
  första period om Google Play listar det (provmånaden), annars basplanen, och skickar `{"price","trial"}` till
  `window.kalejdoPrice`. Servern (gr8eam.com/Kalejdo/api/konto.php) avgör om Pro är aktivt.
- Dela (Pro): knappen Share i My kaleidoscopes sparar kalejdoskopet på kontot och öppnar Androids delningsruta
  (`KalejdoApp.share`). Länken slutar fungera när prenumerationen upphör.
- Levande bakgrund (Pro): More > "Use as live wallpaper" sparar kalejdoskopet i localStorage `kalejdo.wallpaper.v1` och
  öppnar Androids bakgrundsväljare. `KalejdoWallpaper.kt` visar `index.html?wallpaper=1` (konstanten `WALL` i sidan: bara
  mönstret i helskärm, inget sparas) i en WebView på en virtuell skärm som ritar på bakgrundens yta.
  INTE PROVAD PÅ TELEFON när den skrevs.
- Samma gränssnittsändringar som webben: standardlager, värden vid reglagen, bakgrundsfärg i panelen, Duplicate,
  10 slumpade saker på varje lager.
- 2026-11-12 (egen domän): webben har flyttat från gr8eam.com/Kalejdo till **https://kalejdo.app/** (egen Docker-stack och
  databas kalejdo_db på VPS:en, lokal kod `P:\_proj\kalejdo.app`). `LIB_URL` pekar dit; API, delningslänkar
  (`https://kalejdo.app/?k=…`), QR-inloggning och integritetssidan (`https://kalejdo.app/privacy.html`) ligger där.
  Äldre rader ovan som nämner gr8eam.com/Kalejdo gäller numera kalejdo.app. Paketnamnet `com.gr8eam.kalejdo` är oförändrat.

## 2026-11-13: ändringar från webben + dolda systemfält (EJ byggt, EJ provat på telefon)
- index.html: Shake i lagerraden och bara valt lager; `gravScale()` kvadratisk under 100 % + `viscosity()` (faller som i olja);
  MAX_SPIN .65; helskärmsmenyn har Speed (`#fmSpin`) och Pattern size; Pattern size och Spin inertia borta ur More, `inertia()` = 8;
  hjälptexterna under Gravity och Field of view borta; webbens skärpelösning införd (`raster(id, px)`, `CH`/`sizeChamber()` med
  1,5 gångers översampling, helskärm upp till 3200 px, `drawPatternTo(..., snap)`); `.lrow .ib` får krympa på smala skärmar.
- MainActivity.kt: `hideSystemBars()` (status- och navigeringsfält dolda i hela appen, svep visar dem tillfälligt), anropas i
  onCreate, onWindowFocusChanged och från `AppBridge.setFullscreen`. Raden från 2026-11-12 om att setFullscreen visar fälten
  igen gäller inte längre. Kamerautskärningen ger fortfarande padding (trolig mörk remsa i överkant).
- Maskinen saknar JDK/Android SDK: bygget sker på GitHub efter push. Inget är committat.

## 2026-11-13 (omgång 2): fart, namnbytet till "+", aldrig admin
- `MAX_SPIN` .975 (+50 % mot .65; Dick: för långsamt i mobilen). Gäller bara appen.
- Betalnivån heter "+" ("Kalejdo +") i all text användaren ser (index.html och MainActivity.kt). Interna namn är oförändrade:
  produkt-id `pro`, variabeln `PRO`, `proBuy` osv.
- Admin finns bara på webben. Appen har inget adminläge i koden, och servern (`kj_admin()` i kalejdo.app/api/bas.php) svarar
  aldrig admin på anrop från appens WebView (ursprung appassets.androidplatform.net eller X-Requested-With = paketnamnet).

## 2026-11-13 (sent): synpunktsknapp i testfasen, + på kategorichipen
- `TESTFAS = true` i index.html: en fet knapp `#fb` ("Tell us what you think", 56 px, hela bredden) ligger sist i `#app`, där annonsbannern
  ska ligga i skarpt läge. Den öppnar `https://kalejdo.app/feedback.php?app=<version>` via `KalejdoApp.openUrl` (versionen från nya
  bryggfunktionen `appVersion()`). `body.fb` gör att `layout()` drar 56 px från kalejdoskopets höjd; knappen döljs i helskärm och visas
  inte i levande bakgrund. När bannern byggs: sätt TESTFAS false och låt bannern ta samma plats.
- `chipLabel(c)`: kategorier med status `pro` får ett orangegult + efter namnet (ett + sist i namnet ritas inte dubbelt).

## 2026-11-17: objektmenyn som panel, lagrets storlek
- Objektmenyn (`#ctx`) täcker hela nedre delen (`#panel`, klassen `low`; får inte heta `sheet`). Innehåll: namn + stäng, Delete,
  Duplicate, reglagen Size och Rotation direkt, "Move to" + en knapp per annat lager (Undo i toasten).
- `#size`/`S.size` (storlek på nya saker) är borta. `#lsize` under opaciteten = lagrets storlek (`L.size`, 50–200 %): skalar alla
  saker i lagret. Nya saker: kategorins grundstorlek × lagrets storlek, utan slump.
- Samma ändring finns i webben (kod\kalejdo.app\app.html), där menyn på bred skärm ligger framför kalejdoskopet.
- My kaleidoscopes är EN lista med meny (Open, Share, Stop sharing, Delete, Update), knappen "Save As", inga dubbla namn och
  rättad svart miniatyr. Se "My kaleidoscopes som en lista med meny" i kod\kalejdo.app\CLAUDE.md; koden är densamma utom
  plattformsdelen (svCanShare … svOpenRemote). confirm() fungerar inte i WebView – använd `svAsk`.

## Knappar i scenens hörn och fyra paneler (2026-11-18, Dick; webb + app)
- Verktygsraden (`.bar`), More-arket (`#sheet`), `#bgPop`, stoppknappen (`#lockBtn`) och reglageraden under lagerflikarna är BORTA.
  Kvar i `#panel`: lagerflikarna, raden skaka/fyll/töm (+ fyll alla/töm alla) och biblioteket.
- Scenens hörn: nere till höger helskärm (`#stageFull`) i hörnet, vyknapparna till vänster om och ovanför (15 px mellanrum; `#stageTabs`
  är ett genomskinligt lager, knapparna är absolut placerade). Uppe till höger `#topRight`: namnet (`#curName`, 14 px indrag),
  under det konto (`#userBtn`) + inställningar (`#setBtn`), under inställningar fil (`#fileBtn`). Uppe till vänster `#layerBtn`
  ("Layer 2", röd prick vid fart 0). Nere till vänster `#runBtn` (start/stopp, växlar symbol) ovanför "Visible layers" på en rad.
- `#dock` = panelen över `#panel` (bred webb: 560 px mitt i nederkanten), en sida i taget (`openDock(p)`, samma knapp stänger):
  `set` (Segments 3/4/6/8, Speed, Gravity, Field of view, bakgrundsfärg = `#bgCtl` som flyttas hit från helskärmsmenyn; appen även
  Tilt to tumble), `layer` (Direction, Mode, Relative speed, Opacity, Object size + lagerväljare 1–4 i huvudet), `file`, `user`
  (webb: Kalejdo +/QR, Admin, Privacy; app: det som låg i `#proSheet` + Privacy; `openPro()` öppnar den sidan).
- Fart 0: `#speed` går 0–19, `L.locked` finns inte längre (`migrateLayers` gör låst → `speed = 0`). Använd aldrig `L.speed || 1`.
- Fil: `S.name`/`S.cid`/`S.ck` = aktuellt kalejdoskop (namn, id i sparlistan, delningsnyckel för ett som bara finns delat).
  Open = listan (`#savesSheet`, kortmenyn har bara Open och Delete), Save skriver över det aktuella (delat: samma länk), Save As
  frågar efter namn (`#fNameRow`), Share-kryssrutan (`#fShare`) delar/slutar dela det aktuella, Copy share URL (`#fCopy`).
  `captureUndo()` tar med namnet så att Undo efter Open återställer det. `refreshFile()` ritar namn och Share-raden.
- 3 och 4 delar: 4 = kvadrater som speglas varannan; 3 = bit 1 och 2 är spegelbilder av bit 0 (en skarv rakt ner i den runda bilden),
  helskärm = trianglar speglade över varje kant (hörnfärger `(i − j) mod 3`). `snapshot()` och `makeShareImage()` har perioderna.
- Rättat: på bred webb låg panelen kvar i helskärm (regeln för `display:grid` vann över `body.full #panel`).
- Nya texter som Dick inte själv formulerat (förslag, ändras om han vill): panelrubrikerna Kaleidoscope/Account, Segments,
  Relative speed, Object size, Direction, Mode, Untitled, "Save the kaleidoscope first".
- Patchskript: scratchpad `kj_patch_ui.py <fil> web|app`.
- Rättat samma dag: uppe till vänster är `#topLeft` = etiketten `#layerName` ("Layer 2") och UNDER den inställningsknappen `#layerBtn`
  (tre reglage, röd prick `#layerDot` vid fart 0) som öppnar lagerpanelen. Etiketten är ingen knapp. Skript: `kj_patch_lbl.py`.
- Omgång 3 samma dag: lager- och filpanelen har EN rubrik per rad. Direction = `#dirSeg` (två knappar), Mode = `#modeSeg`
  (Tumble/Fixed), reglagen på var sin rad; `#modeBtn`/`#revBtn` finns inte längre. Filpanelen: Open, Save, Save As på var sin rad
  (`.frow`), efter Save den grå texten `#fSaveInfo` "Save latest updates to <namn>" (bara när det finns något sparat/delat att skriva över).
  Helskärmsmenyn har Segments (`#fmSlices`). Skript: `kj_patch_rader.py`.

## Save sparar på kontot (2026-11-18, Dick)
- För admin och +-konton (`svPubOn()`) sparar Save och Save As även på servern, så att listan under Open är densamma i alla
  webbläsare och i appen. Besökare/gratis sparar bara lokalt (localStorage `kalejdo.saves.v1`) som förut.
- Servern: `kalejdo_delat` rymmer nu alla sparade; kolumnen `delad` (1 = länken ?k= fungerar, 0 = bara ägaren). `delat_spara` tar
  POST `delad` (saknas fältet: nytt = delat, befintligt behåller läget – så fungerar äldre appar), tom `bild` skriver inte över.
  Nya åtgärder: `delat_delad` (nyckel, delad) och `delat_hamta` (konto.php, ägarens eget även odelat; admin läser odelat via GET delat).
  Odelade syns inte i `delat`, `delat_bild`, `forstasida` eller og-taggarna i index.php. `KJ_DELAT_MAX` = 100 per +-konto (admin obegränsat).
- Klienten: `v.k` = nyckeln till serverraden (INTE längre "är delat"); `svShared(k)` = `PUB`-raden har `delad`. `svSync()` (körs efter
  `loadPub()`, även vid start) laddar upp sparade som bara finns lokalt. En rad som tagits bort på en annan enhet märks `v.nosync`
  och laddas inte upp igen av sig självt. Share-kryssrutan sätter `delad` 1/0 – att sluta dela tar inte bort det sparade.
- Skript: scratchpad `kj_srv.py` (servern), `kj_patch_konto.py <fil> web|app`.

## iPhone-appen (2026-11-18, `ios/`)
- Samma `index.html` + `props/` som Android-appen, i ett WKWebView-skal (`ios/Kalejdo/App.swift`, UIKit, en fil). Sidan serveras
  via ett eget URL-schema, `com.gr8eam.kalejdo://app/index.html` (WKURLSchemeHandler läser appens mapp `web`). Schemat innehåller
  paketnamnet med flit: servern känner igen appen på Origin-huvudet (`kj_admin()` svarar aldrig admin). Ursprunget är säker
  kontext: localStorage, WebCrypto och Cache API fungerar (kontrollerat i simulator).
- Bryggan `window.KalejdoApp` på iPhone: `platform` ("ios"), `appVersion`, `openUrl`, `share`, `setFullscreen`, `saveImage` (lägger
  PNG:n i Bilder; svarar alltid true direkt, fel meddelas efteråt via `window.kalejdoBilling`). SAKNAS: `proBuy`, `proRestore`,
  `scanQr`, `setWallpaper`. I sidan: `APPLE` (sant bara i iPhone-appen) döljer köp-/återställ-/QR-knapparna och live wallpaper och
  visar en tillfällig rad om att Kalejdo + inte finns i iPhone-appen än. Texterna är inte godkända av Dick.
- Marginalerna mot klocka/kamera/hemstreck sköter sidan själv (`env(safe-area-inset-*)`); webbvyn ligger kant i kant.
- Projektet skapas med XcodeGen ur `ios/project.yml` (projektfilen checkas inte in). Bundle-id `com.gr8eam.kalejdo`, bara iPhone,
  stående, iOS 15+. Ikonen (`icon-1024.png`) är ritad efter Android-vektorn.
- `.github/workflows/ios.yml` (macos-latest; `macos-15` blev stående i kö): kopierar sidan till `ios/web`, bygger för simulator och
  för telefon (osignerat, bara kompileringskontroll), startar appen i en iPhone-simulator med `KALEJDO_DIAG` satt, tar skärmbilder
  och läser appens självtest (`Documents/diag.json`); bygget underkänns om biblioteket inte laddas eller sidan ger JavaScript-fel.
  Artefakt: `kalejdo-ios-simulator`.
- ÅTERSTÅR: Apple Developer-konto (krävs för TestFlight/App Store och för att alls kunna installera på en telefon), signering i
  bygget, köp av Kalejdo + med StoreKit + kontroll på servern, QR-inloggning (kameran), integritetsuppgifter i App Store Connect.
  Inget är provat på en riktig iPhone.

## Fotboll (2026-12-04, Dick)
- Ny inbyggd kategori `props/fotboll` (26 objekt: fotbollssaker och GAIS-saker i grönt och svart, ritade av
  `tools/generators/flat_fotboll.py <utmapp>`). Samma objekt ligger som kategorin Fotboll (gratis) på kalejdo.app, som är det
  appen normalt visar; den inbyggda kopian används utan nät. GAIS klubbmärke är inte ritat (klubbens varumärke).
- 2026-12-05: Duplicate i objektmenyn gjorde ingenting i appen: raden `if (!usable(it.p)) …` var kopierad från webben, men `usable()` och
  `lockedAlert()` finns bara där (besökarnas låsta objekt), så klicket gav ReferenceError. Raden är borttagen. Vid kopiering av kod från
  `app.html`: sök efter funktioner som bara finns på webben. Handsken är nu ett par (Dicks begäran), hörnflaggan har fjäderfot och
  makrillen är detaljerad med toningar (`makrill()` i ritskriptet).
