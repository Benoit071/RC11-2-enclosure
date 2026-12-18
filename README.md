# Boîtier imprimable 3D pour la carte RC11-2 (AgOpenGPS, Teensy 4.1)

Boîtier pour la carte de contrôle de débit **RC11-2** du projet
[AgOpenGPS-Official/Rate_Control](https://github.com/AgOpenGPS-Official/Rate_Control).
Les cotes sont tirées du fichier KiCad `RC11.kicad_pcb` du dépôt d'origine.

![Aperçu](images/apercu_boitier.png)

## Contenu

| Dossier | Contenu |
|---|---|
| `stl/` | Pièces à imprimer (boîtier avec ou sans pattes, couvercle, bride arrière ×2, pièce de test AMPSEAL) |
| `step/` | Les mêmes pièces au format STEP |
| `rc11_2_enclosure.py` | Script CadQuery paramétrique qui génère tout (`python3 rc11_2_enclosure.py` → `build/`) |
| `officiel_v7/` | Boîtier officiel « RC11 box v7 » du dépôt d'origine (STEP + conversion STL) |

## Principe

- L'embase **AMPSEAL 23 voies** (TE 776087-1) traverse la paroi avant : la carte se pose à l'arrière sur deux rails latéraux puis glisse vers l'avant jusqu'à ce que le joint de l'AMPSEAL porte contre l'intérieur de la paroi.
- Deux **brides arrière** vissées dans le fond (M3, réglage ±2 mm) poussent la carte vers l'avant et maintiennent son bord.
- Paroi de 4 mm (TE : panneau de 2 à 5 mm), décrochée au droit du connecteur pour laisser la place au bornier KF2 et à la languette du 7805.
- 47 mm libres au-dessus du PCB (Cytron MDD10A/MD13S monté en étage, RJ45 vertical).
- Trou Ø20,5 à l'arrière pour un presse-étoupe M20 (câble Ethernet).
- Gorge pour cordon d'étanchéité Ø2 mm, couvercle fixé par 6 vis M3 dans inserts à chaud.
- Encombrement : 204 × 178 × 61 mm avec pattes de fixation.

## Deux versions du boîtier

| Fichier | Empreinte | Fixation |
|---|---|---|
| `RC11-2_boitier.stl` | 204 × 178 mm | 4 pattes extérieures, trous oblongs Ø5,5 |
| `RC11-2_boitier_sans_pattes.stl` | **186 × 178 mm** (plateau 210 × 210) | 4 trous fraisés M4 dans le fond |

Version sans pattes : visser le boîtier (vis M4 tête fraisée, ISO 10642) **avant** d'installer la carte ;
les têtes affleurent le fond et ne gênent pas le glissement de la carte. Mettre une goutte de silicone
ou une rondelle d'étanchéité sous chaque tête si le boîtier est exposé aux projections.
Entraxe des trous : 100 × 85 mm.

![Version sans pattes](images/apercu_sans_pattes.png)

## Avant d'imprimer le boîtier

La hauteur de la découpe AMPSEAL est estimée d'après le plan TE (non mesurée).
Imprimer d'abord `stl/RC11-2_test_decoupe_AMPSEAL.stl` et l'essayer sur la carte.
Ajuster si besoin `AMP_CUT_Z0`, `AMP_CUT_Z1`, `AMP_CUT_W` en tête du script.

## Impression

- PETG ou ASA conseillés.
- Boîtier : ouverture vers le haut, sans supports (pont de 45 mm au-dessus de la découpe AMPSEAL).
- Couvercle : tel quel, face extérieure sur le plateau.
- Quincaillerie : 8 inserts M3, 6 vis M3×10 (couvercle), 2 vis M3×16 (brides), ~70 cm de cordon Ø2 mm.

## Licence

GPL-3.0, comme le dépôt d'origine
[AgOpenGPS-Official/Rate_Control](https://github.com/AgOpenGPS-Official/Rate_Control),
dont proviennent les données de la carte et le boîtier officiel (`officiel_v7/`).
