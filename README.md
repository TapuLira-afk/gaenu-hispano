# Gaeñu

Fuente de escritura a mano, derivada de [Gaegu](https://fonts.google.com/specimen/Gaegu),
con **marcas de acento en español** sintetizadas y composítas sobre los glifos
originales de Gaegu (que solo incluye el subconjunto latino, sin tildes).

![Preview de Gaeñu](preview.png)

## Características

- Estilo casual y dibujado a mano, ideal para textos Infantiles o interfaces con carácter.
- Cobertura completa de acentos españoles: **16/16**
  `á é í ó ú ü ñ ¿ ¡ Á É Í Ó Ú Ü Ñ`
- Los acentos se componen a partir de las marcas de acento de la fuente
  [Basic](https://fonts.google.com/specimen/Basic) (también OFL), ajustadas a
  las proporciones de altura de Gaegu, por lo que encajan de forma natural.
- Disponible en **TTF** y **WOFF2** (lista para web).

## Uso en web

```css
@font-face {
  font-family: "Gaeñu";
  src: url("./fonts/GaeNu.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

body {
  font-family: "Gaeñu", cursive;
}
```

> El nombre de familia interno es `Gaeñu` (con ñ); el archivo usa nombre ASCII
> (`GaeNu.woff2`) por compatibilidad con servidores y sistemas de archivos.

## Estructura del repositorio

```
├── fonts/            # GaeNu.ttf y GaeNu.woff2 (fuente final)
├── sources/          # gaegu-latin.woff2 y basic-400.woff2 (fuentes originales)
├── scripts/
│   ├── build_gaegu.py    # sintetiza los 16 glifos acentuados
│   ├── rename_gaeenu.py  # renombra la fuente a "Gaeñu" y verifica
│   └── build.sh          # pipeline completo de compilación
├── preview.png       # imagen de muestra
└── LICENSE           # SIL Open Font License 1.1
```

## Compilar desde las fuentes originales

Requiere Python 3 y [fontTools](https://fonttools.readthedocs.io/) (>= 4.x):

```bash
pip install fonttools brotli
./scripts/build.sh
```

El script copia las fuentes originales a `build/`, ejecuta la síntesis de
glifos, renombra la fuente y deja el resultado en `fonts/`.

## Licencia y atribución

Gaeñu es una **obra derivada** distribuida bajo la
[SIL Open Font License 1.1](LICENSE), que permite uso, estudio, modificación
y redistribución libres.

- **Gaegu**: Copyright 2018 The Gaegu Project Authors
- **Basic**: Copyright (c) 2011-2014, Sorkin Type Co, con *Reserved Font Name*
  «Basic». Conforme a la cláusula 5 de la OFL, esta obra derivada **no** utiliza
  el nombre reservado: se llama **Gaeñu**.