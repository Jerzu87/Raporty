# Poranny przegląd wiadomości

Pełne raporty HTML: wiadomości z Polski i ze świata, dane makroekonomiczne, kalendarz oraz obserwowane instrumenty.

- **Najnowsze wydanie:** https://jerzu87.github.io/Raporty/
- **Archiwum:** https://jerzu87.github.io/Raporty/archiwum/
- **Przygotowanie nowych wydań:** poniedziałek–piątek, start o 07:00 w strefie `Europe/Warsaw`. Czas publikacji obejmuje przygotowanie raportu i wdrożenie Pages.

## Zawartość

`index.html` zawiera pełne najnowsze wydanie. Każdy raport ma także stały adres `archiwum/YYYY-MM-DD.html`. `archiwum/index.html` zawiera listę wydań, a `reports.json` ich metadane.

Każdy HTML jest samodzielny: style i skrypty są osadzone w pliku. Czytanie raportu nie wymaga bibliotek zewnętrznych. Źródła otwierają się jako zwykłe odnośniki; czytanie na głos zależy od możliwości przeglądarki i urządzenia.

## Publikacja gotowego raportu

W katalogu aktualnej kopii repozytorium uruchom:

```bash
python3 scripts/publish_report.py --date 2026-11-26 --input /sciezka/do/raportu.html --site-root .
```

Skrypt przygotowuje plik danego wydania, stronę główną, listę archiwalną i metadane. Nie wysyła zmian do GitHuba. Zapisz przygotowane pliki we wspólnym commicie na `main`, zachowując wcześniejsze wydania i bieżący stan gałęzi.

GitHub Pages: `Settings → Pages → Deploy from a branch → main → /(root)`. Plik `.nojekyll` pozwala publikować gotowy HTML bez przetwarzania Jekyll.

## Zakres raportu

Skrót, Polska, Świat, Makro, Kalendarz, Instrumenty, Wnioski, Źródła. Wspólny zestaw instrumentów: META, AVGO, NVDA, CCJ, BTC, CD PROJEKT, NOW oraz GDX LSE (VanEck Gold Miners UCITS ETF, ISIN IE00BQQP9F84).

Archiwalne wydania zachowują treść i układ istniejących plików, uzupełnione o nawigację między wydaniami. Nowsze wydania należy tworzyć zgodnie z `AGENTS.md`.
