# Studenjak – Lov na Blago (animirana mapa)

Remotion projekat koji pravi intro „mapa s blagom“ i kratke klipove za svaku stanicu.

## Šta dobijaš (`out/`)

| Fajl | Opis |
|---|---|
| `intro.mp4` | glavni intro, 1920×1080, 60 fps, ~4 s |
| `station_1.mp4` … `station_N.mp4` | klip pred svaki segment (2,5 s): kamera ide na stanicu N, oko nje crveni krug, prethodne stanice precrtane |
| `map.png` | cela mapa kao slika (za thumbnail) |
| `preview.png` | poslednji frejm intra (za brzu proveru) |

## Kako promeniti stanice

Sve je u **`stations.json`**:

```json
{
  "title": "Studenjak Lov na Blago",
  "stations": [
    { "name": "Peticija", "emoji": "📝" },
    { "name": "Prosidba (FINALE)", "emoji": "💍", "finale": true }
  ]
}
```

- `name` – tekst ispod ikonice (broj „1.“, „2.“… se dodaje sam).
- `emoji` – bilo koji emoji; skripta sama skine odgovarajuću **Google Noto** SVG ikonicu sa GitHub-a (`googlefonts/noto-emoji`) i čuva je u `assets/noto/`.
- `finale: true` – stanica je malo veća i ima zvezdu iza sebe.
- Umesto emojija možeš staviti svoju SVG sliku: `"icon": "assets/moja-ikonica.svg"`.
- Broj stanica može da se menja (raspored u 3 reda se pravi sam; najlepše izgleda sa 7–9).

## Ponovni render

Potreban je Node.js 18+.

```bash
cd studenjak-map
npm install          # samo prvi put
npm run render-all   # intro + svi klipovi + map.png
```

Ostale komande:

```bash
npm run preview      # samo out/preview.png (brzo, za proveru)
npm run studio       # Remotion Studio u browseru – pregled animacije uživo
node scripts/render.mjs all intro station_3   # samo izabrani fajlovi
```

Rezolucija je podrazumevano 1080p; za 4K: `RESOLUTION=2160 npm run render-all` (oko 4× sporije).
Kvalitet videa se podešava promenljivim `CRF` (manje = bolje, podrazumevano 18) i `X264_PRESET`, npr. `CRF=16 npm run render-all`.

Remotion sam skida svoj headless Chrome. Ako to ne uspe, postavi putanju do Chrome/Chromium-a:
`REMOTION_BROWSER=/putanja/do/chrome npm run render-all`.

## Gde je šta u kodu

- `src/layout.ts` – pozicije stanica i putanja (S-oblik u 3 reda)
- `src/Paper.tsx` – proceduralni papir (šum, fleke, pregibi, vinjeta)
- `src/MapScene.tsx` – naslov, isprekidana linija, ikonice, krug i X
- `src/state.ts` – tajming animacija (intro i klipovi stanica)
- Fontovi: New Rocker (naslov) i Caveat Brush (natpisi), preko `@fontsource`.
