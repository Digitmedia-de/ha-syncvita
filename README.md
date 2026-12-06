# Syncvita für Home Assistant

Diese Integration sendet neue Messwerte aus Home Assistant (z. B. Waage, Pulsoximeter, Trinkflasche) automatisch an [Syncvita](https://syncvita.de) und zeigt die Apple-Health-Daten, die die Syncvita-iPhone-App hochlädt, als Entitäten in Home Assistant an. Die Einrichtung läuft komplett über die Oberfläche, ein Eintrag pro Person.

## Funktionen

- **Senden:** Gewicht, Körperfett, Herzfrequenz, Blutsauerstoff, Blutzucker und Trinkmenge, jeweils genau einmal, mit dem Messzeitpunkt aus Home Assistant. Bei Netzproblemen landen Werte in einer Warteschlange und gehen später gesammelt raus.
- **Lesen:** die in Syncvita gespeicherten Werte (Gewicht, Körperfett, Herzfrequenz, Blutsauerstoff, Blutzucker, Schritte heute, Trinkmenge heute) – egal ob sie aus Home Assistant, der App oder einer anderen Quelle stammen. Mit freigegebenem Apple-Health-Export zusätzlich: Status des Exports, letzte Werte je Typ (z. B. Ruhepuls, HRV, VO2max), Schritte heute, Schlaf der letzten Nacht und Workouts.
- **Ereignisse:** `syncvita_workout_finished` und `syncvita_sleep_recorded` für Automationen, zusätzlich als Ereignis-Entitäten.
- **Aktionen:** `syncvita.send_value` und `syncvita.backfill`.

## Anwendungsfälle

- **Messwerte ohne Hersteller-App in Apple Health bringen:** Waage, Pulsoximeter oder Trinkflasche hängen schon an Home Assistant. Die Integration reicht jede neue Messung an Syncvita weiter, und die Syncvita-iPhone-App trägt sie in Apple Health ein.
- **Apple-Health-Daten in Automationen nutzen:** nach einem Workout die Lüftung im Bad hochfahren, nach einer kurzen Nacht die Morgenroutine anpassen oder abends ans Trinken erinnern, solange „Trinkmenge heute“ unter dem eigenen Ziel liegt.
- **Gesundheitswerte neben den übrigen Daten des Haushalts sehen:** Gewicht, Ruhepuls, HRV oder Schlafdauer stehen als Sensoren bereit, für Dashboards und den Verlauf.
- **Mehrere Personen sauber trennen:** Jede Person bekommt einen eigenen Eintrag und ein eigenes Gerät. Eine gemeinsame Waage kann ihre Messung per Automation und `syncvita.send_value` an die richtige Person schicken.

## Voraussetzungen

- Home Assistant 2026.3 oder neuer
- Ein Syncvita-API-Key pro Person (woher er kommt, steht unter [Felder der Einrichtung](#felder-der-einrichtung))
- Für den Lese-Teil: in der Syncvita-iPhone-App freigegebener Apple-Health-Export

## Installation über HACS

1. HACS öffnen → Menü oben rechts → **Benutzerdefinierte Repositories**.
2. URL `https://github.com/Digitmedia-de/ha-syncvita` eintragen, Typ **Integration**, hinzufügen.
3. „Syncvita“ suchen, herunterladen und Home Assistant neu starten.

## Einrichtung

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Syncvita**.
2. Name der Person und API-Key eingeben. Der Key wird über `GET /stats` geprüft.
3. Optional pro Messart einen Sensor wählen. Bleiben alle Felder leer, sendest du Werte nur über die Aktion `syncvita.send_value` (z. B. aus Automatisierungen). Sensoren mit falscher Einheit werden abgelehnt; Syncvita-eigene Sensoren werden nicht angeboten, damit keine Kreisläufe entstehen.

Für eine zweite Person die Integration einfach noch einmal hinzufügen.

### Felder der Einrichtung

| Feld | Bedeutung und Herkunft |
| --- | --- |
| Name der Person | Frei wählbar, z. B. der Vorname. Wird zum Titel des Eintrags und zum Namen des Geräts („Syncvita <Name>“). |
| API-Key | Der persönliche Syncvita-Key der Person (30 Zeichen). Du erzeugst ihn auf [www.syncvita.de](https://www.syncvita.de) über **API Key generieren**. Die Website zeigt ihn nur einmal an, und die iPhone-App zeigt ihn nicht im Klartext. Bewahre ihn deshalb auf, z. B. im Passwortmanager. Der Key eines Eintrags lässt sich später nicht austauschen. |
| Gewicht, Körperfett, Herzfrequenz, Blutsauerstoff, Blutzucker, Trinkmenge | Je ein Sensor aus Home Assistant, dessen neue Werte gesendet werden. Alle Felder sind optional. Welche Einheiten ein Sensor haben darf, steht unter [Messarten](#messarten). |

Trage denselben Key ein, der in der Syncvita-iPhone-App der Person hinterlegt ist. Der Key ist zugleich das Konto: Nur mit demselben Key landen die gesendeten Werte im Apple Health dieser Person, und nur dann sieht Home Assistant ihren Apple-Health-Export.

Über **⋮ → Neu konfigurieren** änderst du später nur den Namen. Ein Eintrag bleibt bei seinem Key, damit Verlauf und Warteschlange nicht bei einem anderen Konto landen. Hast du den falschen Key eingerichtet, entfernst du den Eintrag und legst ihn neu an. Wird ein Key ungültig, fragt Home Assistant von selbst nach einem neuen (erneute Anmeldung).

### Messarten

| Messart | Schlüssel | Grundeinheit | Erlaubter Bereich | Einheiten, die ein Sensor haben darf |
| --- | --- | --- | --- | --- |
| Gewicht | `weight` | kg | 0–500 | kg, g, lb, lbs |
| Körperfett | `body_fat` | % | 0–100 | % |
| Herzfrequenz | `heart_rate` | bpm | 20–300 | bpm, beats/min |
| Blutsauerstoff | `blood_oxygen` | % | 0–100 | % |
| Blutzucker | `blood_sugar` | mg/dL | 10–600 | mg/dL, mmol/L |
| Trinkmenge | `hydration` | mL | 0–10000 | mL, L |

Sensorwerte rechnet die Integration in die Grundeinheit um (g in kg, mmol/L in mg/dL, L in mL). Pfund überträgt sie unverändert als Pfund. Werte außerhalb des Bereichs sendet sie nicht.

## Optionen

Unter **Konfigurieren** gibt es drei Bereiche:

- **Sensoren:** Zuordnung ändern.
- **Senden:** Fehlerbenachrichtigung an/aus (Standard an) und Höchstalter für Werte in der Warteschlange (Standard 72 Stunden).
- **Apple-Health-Export:** Lesen an/aus, Schlaf und Workouts an/aus.

Abgefragt wird fest alle 15 Minuten, sowohl der Apple-Health-Export als auch die gespeicherten Werte. Wer ein anderes Intervall braucht, schaltet in den Systemoptionen des Eintrags die automatische Abfrage ab und ruft per Automation `homeassistant.update_entity` auf. Die beiden Abrufe laufen getrennt: Ein Sensor der gespeicherten Werte als Ziel (z. B. „Gewicht“) liest die gespeicherten Werte neu, eine Entität aus dem Export (z. B. „Letzter Upload aus Apple Health“) den Apple-Health-Export. Die Sensoren des Sende-Teils, der Button und die Ereignis-Entitäten lösen keinen Abruf aus.

Welche Typ-Sensoren aktiv sind, steuerst du wie gewohnt über **Entitäten → aktivieren/deaktivieren**. Standardmäßig aktiv sind Ruhepuls, HRV, Sauerstoffsättigung, Atemfrequenz, VO2max und Schritte heute. Die Sensoren für Schlaf und Workouts schaltest du über die Optionen ein und aus.

## Entitäten

Alle Entitäten hängen am Gerät „Syncvita <Name>“.

| Entität | Inhalt |
| --- | --- |
| Letzte Übertragung | Zeitpunkt des letzten erfolgreichen Sendens |
| Gesendete Werte | Zähler seit Einrichtung |
| Warteschlange | offene Werte, Attribut `oldest` |
| Letzter Fehler | Kurztext, Attribut `http_status` |
| Verbleibende API-Anfragen | standardmäßig deaktiviert |
| Warteschlange jetzt senden | Button |
| Gewicht, Körperfett, Herzfrequenz, Blutsauerstoff, Blutzucker | letzter in Syncvita gespeicherter Wert, Attribute `measured_at` und `stale` (nach 48 Stunden ohne neuen Wert); unbekannt, solange es keinen Wert gibt |
| Schritte heute / Trinkmenge heute | Summe der heute in Syncvita gespeicherten Einträge, Attribut `measured_at` |
| Export aktiv | an/aus, Attribut `released_types` |
| Letzter Upload aus Apple Health | Zeitpunkt, Attribut `age_minutes` |
| Gespeicherte Exportwerte | Summe, Attribut `counts` |
| `<Typ> (Apple Health)` / `<Typ> heute (Apple Health)` | je Apple-Health-Typ mit Werten, Attribute `measured_at` und `stale` (nach 48 Stunden ohne neuen Wert) |
| Schlaf letzte Nacht | Stunden, Attribute `night`, `bedtime`, `wake_time`, `stages_minutes` |
| Letztes Workout / Workouts heute | Aktivität mit Start, Ende, Dauer, kcal, Distanz, Puls / Anzahl |
| Workout / Schlaf | Ereignis-Entitäten zu den beiden Ereignissen |

## Ereignisse

```yaml
automation:
  - alias: Workout fertig
    triggers:
      - trigger: event
        event_type: syncvita_workout_finished
    actions:
      - action: notify.mobile_app_iphone
        data:
          message: >
            {{ trigger.event.data.activity_type }}:
            {{ trigger.event.data.duration_minutes }} min,
            {{ trigger.event.data.energy_kcal }} kcal
```

`syncvita_sleep_recorded` liefert `night`, `duration_hours`, `bedtime`, `wake_time` und `stages_minutes`. Beide Ereignisse enthalten `config_entry_id`.

## Aktionen

### `syncvita.send_value` (Wert senden)

Sendet einen einzelnen Wert an Syncvita, unabhängig von der Sensor-Zuordnung. Gedacht für Automationen, manuelle Einträge und Tests.

| Feld | Pflicht | Bedeutung |
| --- | --- | --- |
| `config_entry_id` | ja | Der Syncvita-Eintrag der Person, an die gesendet wird. In der Oberfläche wählst du die Person aus einer Liste. |
| `measure` | ja | Die Messart: einer der Schlüssel aus der Tabelle [Messarten](#messarten). |
| `value` | ja | Der Wert in der Grundeinheit der Messart, z. B. Gewicht in kg und Trinkmenge in mL. Er muss im erlaubten Bereich liegen. |
| `measured_at` | nein | Zeitpunkt der Messung. Ohne Angabe gilt der Moment des Aufrufs. Eine Zeit ohne Zeitzone gilt als Ortszeit von Home Assistant. |

```yaml
action: syncvita.send_value
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  measure: weight
  value: 80.4
  measured_at: "2026-10-10 07:15:00"
```

Die Aktion gibt nichts zurück. Sie bricht mit einer Fehlermeldung ab, wenn der Eintrag nicht geladen ist, der Wert außerhalb des Bereichs liegt oder die API den Wert ablehnt. Ist Syncvita gerade nicht erreichbar, ist das kein Fehler: Der Wert kommt in die Warteschlange und geht später raus. Derselbe Wert mit demselben Messzeitpunkt wird nur einmal gesendet.

### `syncvita.backfill` (Nachholen)

Liest die Historie der zugeordneten Sensoren aus dem Recorder und sendet alle Werte, die noch nicht gesendet wurden. Damit holst du Messungen nach, die während eines Ausfalls von Home Assistant eingetroffen sind oder vor der Einrichtung liegen.

| Feld | Pflicht | Bedeutung |
| --- | --- | --- |
| `config_entry_id` | ja | Der Syncvita-Eintrag der Person, an die gesendet wird. |
| `start` | ja | Erster Tag, der gelesen wird (ab 0 Uhr Ortszeit). Weiter zurück als die Aufbewahrungszeit des Recorders reicht die Historie nicht. |
| `measures` | nein | Liste von Messarten, auf die sich das Nachholen beschränkt. Ohne Angabe sind es alle zugeordneten. Messarten ohne zugeordneten Sensor werden übergangen. |

```yaml
action: syncvita.backfill
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  start: "2026-10-01"
  measures: [weight, body_fat]
response_variable: ergebnis
```

Für die Historie gelten dieselben Regeln wie beim Live-Senden (Einheit, Bereich, nur geänderte Werte). Auf Wunsch gibt die Aktion eine Antwort zurück:

| Feld der Antwort | Bedeutung |
| --- | --- |
| `sent` | Anzahl der gesendeten Werte |
| `skipped` | Anzahl der Werte, die schon früher gesendet wurden |
| `failed` | Anzahl der Werte, die Syncvita abgelehnt hat |

Ist Syncvita nicht erreichbar, bricht die Aktion mit einer Fehlermeldung ab. Nichts kommt dabei in die Warteschlange, du kannst sie gefahrlos erneut aufrufen.

Die `config_entry_id` findest du am einfachsten in den **Entwicklerwerkzeugen → Aktionen**: Person auswählen und in den YAML-Modus wechseln.

## Datenschutz und Recorder

Die gelesenen Gesundheitswerte landen wie alle Zustände im Home-Assistant-Recorder. Das gilt auch für die Ereignis-Entitäten (Workout, Schlaf) und den Binärsensor „Export aktiv“. Zusätzlich speichert der Recorder die Bus-Ereignisse `syncvita_workout_finished` und `syncvita_sleep_recorded` samt Inhalt in seiner `events`-Tabelle. Wer das nicht möchte, schließt Entitäten und Ereignistypen aus:

```yaml
recorder:
  exclude:
    entity_globs:
      - sensor.syncvita_*
      - event.syncvita_*
      - binary_sensor.syncvita_*
    event_types:
      - syncvita_workout_finished
      - syncvita_sleep_recorded
```

Die Globs passen, solange die Entity-IDs mit `syncvita_` beginnen. Wer sie umbenannt hat, ergänzt die eigenen IDs unter `entities:`.

Diagnosedaten enthalten nur Typnamen, Anzahlen und Zeitpunkte, keine Messwerte und keinen API-Key.

## Grenzen

- Misst die Waage zweimal exakt denselben Wert, ändert sich der Zustand in Home Assistant nicht. Es gibt dann kein Ereignis und nichts wird gesendet.
- Messungen, die eintreffen, während Home Assistant nicht läuft, werden nicht automatisch gesendet. `syncvita.backfill` holt sie nach.
- Als Messzeitpunkt gilt `last_changed`, also der Moment, in dem Home Assistant den Wert gesehen hat. Bei Cloud-Integrationen wie Withings kann das einige Minuten nach der eigentlichen Messung sein.
- Schritte (`/steps`) werden nicht gesendet, weil die API dafür Zeitfenster statt Einzelwerte erwartet.

## Abweichungen von der Spezifikation

1. „<Typ> heute“ nutzt `latest.value` aus `/health-export/metrics` (laut API die Summe des letzten Tags). `/daily` wird nur für Schlaf und Workouts abgefragt.
2. Die Auswahl der Typ-Sensoren läuft über die Entity-Registry statt über eine Mehrfachauswahl im Options-Flow.
3. Das Abfrageintervall ist fest auf 15 Minuten gesetzt und keine Option, `/settings` wird stündlich gelesen. Für die gespeicherten Werte fragt die Integration pro Intervall nur `/stats` ab; die Einträge einer Messart liest sie nur, wenn sich deren Anzahl geändert hat, und sonst einmal pro Stunde. So bleibt der Lese-Teil sicher unter 50 Anfragen pro Stunde. Nach einem erfolgreichen Senden liest sie die gesendeten Messarten nach etwa 5 Sekunden direkt neu (ohne `/stats`); mehrere Sendungen in diesem Zeitraum teilen sich eine Abfrage, und bei weniger als 30 verbleibenden Anfragen entfällt sie.
4. Der erste Export-Abruf blockiert das Setup nicht (`async_refresh` statt `async_config_entry_first_refresh`), damit der Sende-Teil auch bei Netzproblemen sofort Werte einreiht.
5. Blutdruck, Stehstunden und Achtsamkeit bekommen in v0.1.0 keine eigenen Sensoren.
6. Der Hinweis auf Sensoren, die schon an eine andere Person senden, ist ein eigener Bestätigungsschritt.
7. Der Reparatur-Dialog für fehlende Sensoren fragt den Ersatz direkt ab, statt den Options-Flow zu öffnen.
8. Workouts werden für die letzten 7 Tage gelesen, damit „Letztes Workout“ auch nach Mitternacht gefüllt bleibt.
9. Fehlerbenachrichtigungen sind nur auf Deutsch.
10. Wird bei der erneuten Anmeldung ein neuer Key eingegeben, übernimmt der Eintrag dessen Kennung. Ein Key, der schon zu einem anderen Eintrag gehört, wird abgelehnt. Die Neukonfiguration ändert nur den Namen.

## Fehlersuche

<details>
<summary><strong>„Der API-Key ist ungültig.“ oder Home Assistant verlangt eine erneute Anmeldung</strong></summary>

**Ursache:** Syncvita kennt den Key nicht. Meist ist er unvollständig kopiert, oder das Konto wurde samt Key gelöscht.

**Lösung:**

1. Den Key noch einmal vollständig einfügen: 30 Zeichen, ohne Leerzeichen davor oder dahinter.
2. Ist der Key verloren oder gelöscht, auf [www.syncvita.de](https://www.syncvita.de) einen neuen erzeugen. Ein neuer Key ist ein neues, leeres Konto. Trage ihn deshalb auch in der Syncvita-iPhone-App ein.

</details>

<details>
<summary><strong>„Syncvita ist nicht erreichbar.“</strong></summary>

**Ursache:** Home Assistant erreicht `api.syncvita.de` nicht, z. B. wegen fehlender Internetverbindung, DNS-Filter oder Firewall. Dieselbe Meldung erscheint, wenn Syncvita den Anschluss vorübergehend sperrt: Nach zehn Versuchen mit ungültigem Key innerhalb von 15 Minuten lehnt die API alle Anfragen dieser IP-Adresse für 15 Minuten ab, auch mit richtigem Key.

**Lösung:** Verbindung des Home-Assistant-Rechners prüfen und die Eingabe wiederholen. Nach mehreren Fehlversuchen 15 Minuten warten. Besteht der Eintrag schon, versucht die Integration es von selbst weiter.

</details>

<details>
<summary><strong>„Dieser API-Key ist bereits eingerichtet.“</strong></summary>

**Ursache:** Ein anderer Eintrag verwendet diesen Key schon. Jeder Key gehört zu genau einer Person.

**Lösung:** Für eine weitere Person einen eigenen Key erzeugen. Um nur den Namen eines Eintrags zu ändern, beim Eintrag **⋮ → Neu konfigurieren** wählen.

</details>

<details>
<summary><strong>„Dieser Sensor hat eine nicht unterstützte Einheit.“</strong></summary>

**Ursache:** Der gewählte Sensor liefert eine Einheit, die sich für diese Messart nicht umrechnen lässt, oder gar keine.

**Lösung:** Einen Sensor mit einer Einheit aus der Tabelle [Messarten](#messarten) wählen. Fehlt dem Sensor nur die Einheit, hilft ein Template-Sensor, der sie ergänzt.

</details>

<details>
<summary><strong>Die Apple-Health-Entitäten sind „Nicht verfügbar“, „Export aktiv“ steht auf aus</strong></summary>

**Ursache:** Für diesen Key ist in der Syncvita-iPhone-App kein Apple-Health-Export freigegeben, oder die App verwendet einen anderen Key als Home Assistant.

**Lösung:**

1. In der iPhone-App den Apple-Health-Export einschalten und die gewünschten Typen freigeben.
2. Prüfen, dass App und Home Assistant denselben Key verwenden.
3. Bis zu eine Stunde warten oder den Eintrag neu laden: Die Freigabe wird nur stündlich gelesen.

Fehlen die Export-Entitäten ganz, ist unter **Konfigurieren → Apple-Health-Export** das Lesen ausgeschaltet. Fehlt ein einzelner Typ, gibt es dafür noch keine Werte, oder der Sensor ist unter **Entitäten** deaktiviert.

</details>

<details>
<summary><strong>Werte kommen nicht an, „Warteschlange“ ist größer als 0</strong></summary>

**Ursache:** Syncvita war beim Senden nicht erreichbar, oder das Anfragelimit des Keys ist fast erschöpft. Nach einem fehlgeschlagenen Versuch nennt „Letzter Fehler“ den Grund und das Attribut `http_status` den Statuscode.

**Lösung:** In der Regel nichts tun: Die Integration versucht es nach 1, 2, 5, 15, 30 und danach alle 60 Minuten erneut, bei erschöpftem Limit, sobald es sich erneuert. Der Button „Warteschlange jetzt senden“ stößt den Versuch sofort an und meldet einen Fehler, wenn das Senden erneut scheitert. „Verbleibende API-Anfragen“ (standardmäßig deaktiviert) zeigt, ob das Limit der Grund ist.

</details>

<details>
<summary><strong>Reparaturhinweis „Syncvita hat alte Werte von … verworfen“</strong></summary>

**Ursache:** Werte lagen länger in der Warteschlange als das eingestellte Höchstalter (Standard 72 Stunden) und wurden nicht mehr gesendet.

**Lösung:** Mit `syncvita.backfill` und einem Startdatum vor dem Ausfall nachholen. Wer längere Ausfälle überbrücken will, erhöht das Höchstalter unter **Konfigurieren → Senden**.

</details>

<details>
<summary><strong>Benachrichtigung „Syncvita hat den Wert … abgelehnt“</strong></summary>

**Ursache:** Die API hat den Wert eines Sensors geprüft und zurückgewiesen. Der Grund steht in der Benachrichtigung und im Log. Abgelehnte Werte werden nicht erneut gesendet. Bei `syncvita.send_value` gibt es keine Benachrichtigung: Dort bricht die Aktion selbst mit dem Grund ab.

**Lösung:** Den Wert des Sensors auf Plausibilität prüfen. War er richtig, mit `syncvita.send_value` von Hand nachreichen.

</details>

<details>
<summary><strong>Eine Messung fehlt in Syncvita, obwohl kein Fehler angezeigt wird</strong></summary>

**Ursache:** Die Integration sendet nur, wenn sich der Zustand des Sensors ändert. Sie sendet nicht, wenn der Sensor zweimal exakt denselben Wert meldet, wenn der Wert außerhalb des erlaubten Bereichs liegt (Warnung im Log) oder wenn Home Assistant zum Zeitpunkt der Messung nicht lief.

**Lösung:** Nach einem Ausfall `syncvita.backfill` aufrufen. Einen einzelnen Wert reichst du mit `syncvita.send_value` nach.

</details>

<details>
<summary><strong>Reparaturhinweis „Syncvita-Sensor von … fehlt“</strong></summary>

**Ursache:** Ein zugeordneter Sensor existiert nicht mehr, z. B. nach dem Entfernen eines Geräts oder einer Umbenennung der Entity-ID.

**Lösung:** Den Reparaturhinweis öffnen und einen Ersatz-Sensor wählen. Bleibt das Feld leer, wird diese Messart nicht mehr gesendet.

</details>

<details>
<summary><strong>Werte stehen in Syncvita, aber nicht in Apple Health</strong></summary>

**Ursache:** In Apple Health trägt die Syncvita-iPhone-App die Werte ein, nicht Home Assistant. Die App hat die neuen Werte noch nicht abgeholt.

**Lösung:** Die Syncvita-App auf dem iPhone öffnen und den Abgleich abwarten. Prüfen, dass die App denselben Key verwendet und in Apple Health schreiben darf.

</details>

Hilfsmittel für alles Weitere:

- Diagnose herunterladen: **Geräte & Dienste → Syncvita → ⋮ → Diagnose herunterladen**. Sie enthält keine Messwerte und keinen API-Key.
- Ausführliches Log:

  ```yaml
  logger:
    logs:
      custom_components.syncvita: debug
  ```

## Entfernen

1. **Einstellungen → Geräte & Dienste → Syncvita** öffnen und beim Eintrag der Person **⋮ → Löschen** wählen. Bei mehreren Personen für jeden Eintrag einzeln.
2. Wird die Integration gar nicht mehr gebraucht: in HACS bei „Syncvita“ **⋮ → Entfernen** wählen und Home Assistant neu starten.

Mit dem Eintrag verschwinden das Gerät, seine Entitäten, offene Reparaturhinweise und der lokale Speicher der Integration. Werte, die noch in der Warteschlange lagen, gehen dabei verloren. Auch die Liste der bereits gesendeten Werte ist danach weg: Nach einer erneuten Einrichtung würde `syncvita.backfill` frühere Werte ein zweites Mal senden, und Syncvita speichert sie dann doppelt.

Nicht entfernt wird:

- **Die Daten bei Syncvita und der API-Key.** Der Key bleibt gültig, die iPhone-App arbeitet weiter. Gespeicherte Daten löschst du in der Syncvita-App oder auf [www.syncvita.de](https://www.syncvita.de) unter **Daten verwalten**; dort lässt sich auch der Key samt allen Daten löschen.
- **Der bisherige Verlauf im Recorder.** Er läuft mit der normalen Aufbewahrungszeit aus oder lässt sich mit `recorder.purge_entities` sofort löschen.
- **Eigene Automationen und Einstellungen**, die Syncvita-Entitäten, -Ereignisse oder -Aktionen verwenden, sowie ein `recorder`-Ausschluss aus dem Abschnitt [Datenschutz und Recorder](#datenschutz-und-recorder).

## Lizenz

MIT, siehe [LICENSE](LICENSE).
