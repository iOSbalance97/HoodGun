# HoodGun

Juego de mundo abierto en Villa de Vallecas, Santa Eugenia y el Ensanche de Vallecas (Madrid). Godot 4.5, pensado para iPhone.

## Instalar
Descarga `HoodGun.ipa` de la última versión en **Releases** y ábrelo con SideStore o LiveContainer.

## Qué es real y qué es provisional
| Parte | Origen |
|---|---|
| Trazado y nombres de calles, pasos de cebra, semáforos, árboles, bancos, comercios | OpenStreetMap |
| Planta de los edificios y número de plantas | Catastro (INSPIRE) |
| 1.770 farolas | OpenStreetMap; el resto se añade donde el mapa no tiene ninguna |
| Altura en metros | Plantas del Catastro × altura tipo |
| Ancho de las calles | Carriles, limitado por las aceras y fachadas reales |
| **Fachadas, coches aparcados y toldos** | **Provisionales**, generados según uso y año del edificio |
| Relieve y puentes | Sin hacer: el terreno es plano |

En Pausa, «Marcar fachadas sin foto» pinta en rosa todo lo que falta por calcar.

## Regenerar el mapa
    python3 herramientas/generar_mapa.py <carpeta con osm.json y cat/> mapa

## Créditos
- © colaboradores de OpenStreetMap (ODbL)
- © Dirección General del Catastro
- Texturas: Poly Haven (CC0)
- Base de los personajes: MakeHuman (CC0)
