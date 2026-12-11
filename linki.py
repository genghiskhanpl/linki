#!/usr/bin/env python3
"""Strona "Linki" dla bio na Instagramie (Retronics i inne profile).

Uzycie:
  python linki.py nowosc --profil retronics --tytul "Bajtek 1987" --link "https://retronics.eu/?a=item&id=394&l=pl" --kampania bajtek-1987
  python linki.py usun --profil retronics --nr 1        # usuwa nowosc nr 1 (liczac od gory)
  python linki.py pokaz [--profil retronics]
  python linki.py zbuduj                                # generuje strone do folderu strona/

Dane: linki-dane.json obok skryptu. Strona: strona/<profil>/index.html,
strona/index.html przekierowuje na pierwszy profil.
Do linkow w domenie retronics.eu skrypt sam dokleja UTM (source/medium z profilu,
campaign = --kampania).
"""
import argparse
import base64
import datetime
import html
import json
import pathlib
import shutil
import sys
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

TU = pathlib.Path(__file__).resolve().parent
DANE = TU / "linki-dane.json"
WYJSCIE = TU  # strona budowana w katalogu repozytorium (GitHub Pages z main /)

DOMENY_UTM = ("retronics.eu", "nordberg.com.pl")


def wczytaj():
    return json.loads(DANE.read_text(encoding="utf-8"))


def zapisz(dane):
    DANE.write_text(json.dumps(dane, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def z_utm(link, profil, kampania):
    utm = profil.get("utm")
    if not utm or not kampania:
        return link
    cz = urlsplit(link)
    host = cz.hostname or ""
    if not any(host == d or host.endswith("." + d) for d in DOMENY_UTM):
        return link
    q = [(k, v) for k, v in parse_qsl(cz.query, keep_blank_values=True) if not k.startswith("utm_")]
    q += [("utm_source", utm["source"]), ("utm_medium", utm["medium"]), ("utm_campaign", kampania)]
    return urlunsplit((cz.scheme, cz.netloc, cz.path, urlencode(q, safe="/:"), cz.fragment))


CSS = """
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:#f3f4f1;color:#3a3a3a;
 font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif;display:flex;justify-content:center}
main{width:100%;max-width:480px;padding:24px 18px 40px}
header{text-align:center;background:#fff;border-radius:14px;padding:22px 18px 18px;
 box-shadow:0 1px 4px rgba(0,0,0,.08);margin-bottom:18px}
header img{width:220px;max-width:70%;height:auto;display:block;margin:0 auto 10px}
header p{margin:0;font-size:14px;color:#666;line-height:1.45}
h2{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#3f8a2a;margin:20px 4px 10px}
a.k{display:block;text-decoration:none;color:#2f2f2f;background:#fff;border:2px solid #dfe3da;
 border-radius:12px;padding:15px 16px;margin:0 0 12px;font-weight:600;font-size:16px;line-height:1.3;text-align:center}
a.k:active{background:#eef5ea}
a.k.n{background:#4a9c2d;border-color:#3f8a2a;color:#fff}
footer{text-align:center;font-size:12px;color:#888;margin-top:26px;line-height:1.5}
footer a{color:#3f8a2a}
"""


def obraz(sciezka):
    """Obrazek wklejony w HTML (data URI), zeby strona byla jednym plikiem."""
    if sciezka.startswith("http"):
        return sciezka
    dane = (TU / sciezka).read_bytes()
    typ = "jpeg" if sciezka.lower().endswith((".jpg", ".jpeg")) else "png"
    return f"data:image/{typ};base64," + base64.b64encode(dane).decode()


def strona_profilu(klucz, p):
    e = html.escape
    nowosci = "".join(
        f'<a class="k n" href="{e(z_utm(n["link"], p, n.get("kampania")))}">{e(n["tytul"])}</a>'
        for n in p.get("nowosci", [])
    )
    stale = "".join(
        f'<a class="k" href="{e(z_utm(s["link"], p, s.get("kampania")))}">{e(s["tytul"])}</a>'
        for s in p.get("stale", [])
    )
    sekcja_n = f"<h2>Nowości</h2>{nowosci}" if nowosci else ""
    kadr = p.get("logo_kadr")  # [szerokosc_px, proporcja w/h, img_width%, margin-left%, margin-top%]
    if p.get("logo") and kadr:
        w, prop, iw, ml, mt = kadr
        logo = (f'<div style="width:{w}px;max-width:80%;aspect-ratio:{prop};overflow:hidden;margin:0 auto 10px">'
                f'<img src="{obraz(p["logo"])}" alt="{e(p["nazwa"])}" style="width:{iw}%;max-width:none;'
                f'margin:-{mt}% 0 0 -{ml}%"></div>')
    else:
        logo = (f'<img src="{obraz(p["logo"])}" alt="{e(p["nazwa"])}">' if p.get("logo")
                else f'<h1>{e(p["nazwa"])}</h1>')
    ikona = f'<link rel="icon" href="{obraz(p["favicon"])}">' if p.get("favicon") else ""
    stopka = e(p.get("stopka", p["nazwa"]))
    if p.get("www"):
        stopka += f'<br><a href="{e(p["www"])}">{e(p["www"].split("//")[-1].rstrip("/"))}</a>'

    return f"""<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(p["nazwa"])}: linki</title>
<meta name="description" content="{e(p.get("podpis", ""))}">
<meta name="robots" content="noindex">{ikona}
<style>{CSS}</style></head>
<body><main>
<header>{logo}<p>{e(p.get("podpis", ""))}</p></header>
{sekcja_n}
<h2>Na stałe</h2>{stale}
<footer>{stopka}</footer>
</main></body></html>
"""


def zbuduj(dane):
    WYJSCIE.mkdir(exist_ok=True)
    for klucz, p in dane.items():
        d = WYJSCIE / klucz
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(strona_profilu(klucz, p), encoding="utf-8")
    pierwszy = next(iter(dane))
    (WYJSCIE / "index.html").write_text(
        f'<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={pierwszy}/">'
        f'<a href="{pierwszy}/">{pierwszy}</a>\n', encoding="utf-8")
    (WYJSCIE / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Zbudowano: {', '.join(dane)} -> {WYJSCIE}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("nowosc")
    n.add_argument("--profil", required=True)
    n.add_argument("--tytul", required=True)
    n.add_argument("--link", required=True)
    n.add_argument("--kampania")
    u = sub.add_parser("usun")
    u.add_argument("--profil", required=True)
    u.add_argument("--nr", type=int, required=True)
    pk = sub.add_parser("pokaz")
    pk.add_argument("--profil")
    sub.add_parser("zbuduj")
    a = ap.parse_args()

    dane = wczytaj()
    if a.cmd in ("nowosc", "usun") and a.profil not in dane:
        sys.exit(f"Nie ma profilu {a.profil}. Sa: {', '.join(dane)}")

    if a.cmd == "nowosc":
        p = dane[a.profil]
        lista = [x for x in p.get("nowosci", []) if x["link"] != a.link]
        lista.insert(0, {"tytul": a.tytul, "link": a.link, "kampania": a.kampania,
                         "data": datetime.date.today().isoformat()})
        p["nowosci"] = lista[: p.get("nowosci_max", 3)]
        zapisz(dane)
        zbuduj(dane)
    elif a.cmd == "usun":
        p = dane[a.profil]
        del p["nowosci"][a.nr - 1]
        zapisz(dane)
        zbuduj(dane)
    elif a.cmd == "zbuduj":
        zbuduj(dane)
    else:
        for k, p in dane.items():
            if a.profil and k != a.profil:
                continue
            print(f"[{k}] {p['nazwa']}")
            for i, x in enumerate(p.get("nowosci", []), 1):
                print(f"  N{i}. {x['tytul']}  ->  {z_utm(x['link'], p, x.get('kampania'))}")
            for x in p.get("stale", []):
                print(f"  -  {x['tytul']}  ->  {z_utm(x['link'], p, x.get('kampania'))}")


if __name__ == "__main__":
    main()
