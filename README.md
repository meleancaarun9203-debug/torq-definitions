# torq-definitions

Baza de definiții pentru Torq Diag: adrese și formule pe marcă/motor, doar pentru citire.

- `v1/defs/*.json` – un fișier pe familie de calculator (ex. `renault-k9k.json`): DID, modul, formulă, limite.
- `v1/index.json` – lista fișierelor cu sha256 și versiune (+ opțional anunțul de versiune nouă a aplicației).
- `v1/index.json.sig` – semnătura ECDSA P-256 a indexului. Aplicația ignoră orice fișier care nu se verifică.

Definițiile sunt doar date: nu pot trimite comenzi de scriere, aplicația le blochează oricum.

Publicare după o modificare:

```
python3 tools/sign.py <cheia-privată.pem>
python3 tools/sign.py <cheia-privată.pem> --app 39 1.2.17-test https://... "Ce e nou" [critical]
```

Cheia privată NU se pune niciodată în acest repository.

## Surse de date folosite în aplicație

- OBDb (https://github.com/OBDb) – adrese și formule VW / Audi, Peugeot / Citroën, Volvo și valori standard, licență CC BY-SA 4.0. Datele au fost selectate și adaptate.
- mgu-apps – tabelul de adrese pentru motoarele diesel BMW, licență MIT.

Celelalte surse sunt trecute în aplicație, în Setări, la informațiile legale.
