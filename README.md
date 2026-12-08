# Meme Generator 😂

## Opis projekta

Meme Generator je spletna aplikacija, razvita s programskim jezikom Python in ogrodjem Flask. Uporabniku omogoča nalaganje slik ali animiranih GIF-ov, dodajanje zgornjega in spodnjega besedila ter ustvarjanje lastnih memov.

Aplikacija za obdelavo slik uporablja knjižnico Pillow. Podpira formate JPG, JPEG, PNG in GIF ter ohranja animacijo pri obdelavi GIF datotek.

## Uporabljene tehnologije

- Python 3.12
- Flask
- Pillow
- HTML5
- CSS3
- Docker

## Funkcionalnosti

- Nalaganje slik in animiranih GIF-ov.
- Dodajanje zgornjega in spodnjega besedila.
- Samodejno prilagajanje velikosti pisave.
- Uporaba pisave Anton.
- Ohranjanje animacije pri obdelavi GIF-ov.
- Prikaz ustvarjenega mema v brskalniku.
- Prenos ustvarjenega mema.

## Struktura projekta

```text
Meme_generator/
├── app.py
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── fonts/
│   └── Anton-Regular.ttf
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── uploads/
```

## Zagon aplikacije lokalno

1. Namestimo Python.
2. Namestimo potrebne knjižnice:

```bash
pip install -r requirements.txt
```

3. Zaženemo aplikacijo:

```bash
python app.py
```

4. V brskalniku odpremo:

```text
http://localhost:5000
```

## Zagon aplikacije z Dockerjem

Izdelava Docker image:

```bash
docker build -t meme-generator .
```

Zagon Docker kontejnerja:

```bash
docker run -d -p 5000:5000 --name meme-generator-container meme-generator
```

Dostop do aplikacije:

```text
http://localhost:5000
```

Preverjanje delujočih kontejnerjev:

```bash
docker ps
```

## Avtor

Projekt je bil izdelan v okviru predmeta Razvoj programske opreme.