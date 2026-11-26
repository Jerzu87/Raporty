# Instrukcje publikacji raportu

## Miejsce publikacji

- Repozytorium: `Jerzu87/Raporty`, gałąź `main`.
- Zachowaj wielką literę w ścieżce publicznej: `https://jerzu87.github.io/Raporty/`.
- `index.html`: pełne najnowsze wydanie. `archiwum/YYYY-MM-DD.html`: trwałe wydanie dzienne. `archiwum/index.html`: lista. `reports.json`: metadane.
- Przed edycją pobierz aktualny stan gałęzi i metadane. Nie usuwaj wcześniejszych wydań ani niezwiązanych plików. Zapisuj wszystkie pliki bieżącej publikacji jednym commitem, bez force push. Przy konflikcie pobierz nowy HEAD i ponownie zbuduj zmianę na jego podstawie.

## Przygotowanie treści

- Przygotowuj raport wyłącznie od poniedziałku do piątku, według daty w `Europe/Warsaw`. Harmonogram startuje o 07:00 czasu polskiego. W weekend nie twórz raportu ani wiadomości.
- Weryfikuj wiadomości z ostatnich 24 godzin, notowania, odczyty makro i terminy w aktualnych wiarygodnych źródłach. Oddziel datę wydarzenia od daty publikacji. Nie wymyślaj odczytów, konsensusu, notowań, dat wyników ani adresów źródeł.
- Pisz zwięźle po polsku, ale zachowuj cały wymagany zakres: Skrót, Polska, Świat, Makro, Kalendarz, Instrumenty, Wnioski, Źródła.
- Polska i Świat: najważniejsze wydarzenia polityczne, gospodarcze, społeczne, technologiczne i międzynarodowe, z krótkim wyjaśnieniem znaczenia.
- Makro: najważniejsze odczyty opublikowane poprzedniego dnia, wartość, okres, oczekiwania jeśli dostępne, znaczenie i „Do czego służy / co mierzy”. Jeżeli nie było istotnych publikacji, napisz to wprost. Nie podstawiaj starszych danych jako wczorajszych.
- Kalendarz: dziś i kolejne dwa dni kalendarzowe. Godziny w strefie Europe/Warsaw. Wybieraj dane o najwyższym znaczeniu: CPI/PCE/PPI, NFP i istotny rynek pracy, decyzje banków centralnych, PKB, sprzedaż detaliczna, ISM/PMI, JOLTS, ważne płace i dane mieszkaniowe. Dane regionalne i drugorzędne tylko wyjątkowo. Dodaj „Do czego służy / co mierzy”. Stóp procentowych nie trzeba objaśniać.
- Instrumenty, dokładnie osiem: META, Broadcom (AVGO), NVIDIA (NVDA), Cameco (CCJ), BTC, CD PROJEKT, ServiceNow (NOW), GDX na LSE — VanEck Gold Miners UCITS ETF, ISIN IE00BQQP9F84. Wspólna sekcja, ten sam zwięzły poziom szczegółowości dla każdego.
- Każdy instrument: cena z walutą, zmiana z okresem odniesienia, 1–2 zdania o nowym wydarzeniu lub katalizatorze, data ostatniego raportu finansowego i następna oficjalna data. Przy nieznanym kolejnym terminie użyj w odpowiednim polu „brak potwierdzonej daty”. Dla BTC i ETF-u rozróżnij brak raportów spółki od brakujących danych.
- GDX: wyłącznie londyńskie notowanie UCITS, nigdy amerykański GDX z NYSE Arca. Gdy brak wiarygodnego notowania, zaznacz brak potwierdzenia. Nie dodawaj osobnej analizy ani powtarzanego przypisu tłumaczącego wybór notowania. Wybieraj tylko istotny katalizator z rynku złota lub producentów.
- Nie monitoruj Realty Income. Nie powtarzaj osobnych zastrzeżeń dotyczących niepotwierdzonych dat wyników META/AVGO/NOW.
- Wnioski mają wynikać z opisanych faktów; odróżniaj interpretacje od danych. Źródła: działające klikalne adresy i przypisanie do twierdzeń w treści.

## HTML i kontrola

- Samodzielny HTML bez zewnętrznych zależności CSS/JS/fontów. Czytelny układ mobilny, duża czcionka, jedna kolumna/karty, dostępne etykiety i nawigacja sekcji, zmiana wielkości tekstu i motywu. Czytanie aktualnej sekcji na głos, jeśli dostępne w przeglądarce.
- Nigdy nie skracaj zawartości z powodu formatu HTML. Wszystkie sekcje i osiem instrumentów muszą być obecne. Nie publikuj pustych szablonów ani treści zastępczych.
- Użyj `scripts/publish_report.py` do przygotowania archiwum, nawigacji i metadanych. Skrypt nie jest generatorem wiadomości i nie wykonuje operacji sieciowych.
- Przed wysłaniem sprawdź strukturę, datę, kompletność sekcji i instrumentów, poprawność lokalnych linków oraz składnię JS. Nie traktuj tych kontroli jako weryfikacji prawdziwości wiadomości.
- Po wysłaniu sprawdź wynik wdrożenia Pages i właściwą datę w `meta[name=report-date]` publicznego wydania. Sam commit nie jest potwierdzeniem publikacji. Uwzględnij opóźnienie publikacji oraz pamięć podręczną.
- Jeżeli błąd wystąpi przed zapisem, pozostaw poprzednią publikację. Jeśli zawiedzie wdrożenie, zgłoś problem i nie przedstawiaj niezweryfikowanego URL jako działającego.

## Wiadomość dla użytkownika

- Po potwierdzeniu publikacji wyślij tylko krótki komunikat z datą i linkiem „Otwórz raport” do trwałego wydania `archiwum/YYYY-MM-DD.html`.
- Przy nieudanej publikacji podaj krótką informację o błędzie i udostępnij zwykły, kompletny plik HTML, jeżeli został przygotowany. Bez ZIP-a i bez duplikowania raportu w czacie.
- Nie zmieniaj harmonogramu i nie twórz drugiego zadania bez prośby użytkownika.
