# linki

Strony „Linki” do bio na Instagramie (Retronics i inne profile), hostowane na GitHub Pages.

- Retronics: https://genghiskhanpl.github.io/linki/retronics/

Podmiana nowości:

```
python linki.py nowosc --profil retronics --tytul "Tytuł" --link "https://retronics.eu/?a=item&id=394&l=pl" --kampania nazwa-kampanii
git commit -am "Nowość: Tytuł" && git push
```

Dane w `linki-dane.json`. Skrypt sam dokleja UTM do linków retronics.eu i nordberg.com.pl.
