# Changelog

Alle nennenswerten Änderungen an dieser Integration. Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionen folgen [Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

## [0.1.6] – 2026-12-06

### Geändert

- **Neu konfigurieren** ändert nur noch den Namen, der API-Key lässt sich dort nicht mehr austauschen. Der Key ist das Syncvita-Konto: Mit einem anderen Key zeigten die Entitäten die Daten eines anderen Kontos, und Werte aus der Warteschlange gingen an dieses. Wer einen falschen Key eingerichtet hat, entfernt den Eintrag und legt ihn neu an. Wird ein Key ungültig, fragt Home Assistant wie bisher über die erneute Anmeldung nach einem neuen.

## [0.1.5] – 2026-12-06

### Geändert

- `syncvita.send_value` bricht jetzt mit einer Fehlermeldung ab, wenn die API den Wert ablehnt. Bisher gab es nur eine Benachrichtigung. Automationen, die die Aktion aufrufen, halten an dieser Stelle an; mit `continue_on_error: true` laufen sie weiter. Ist Syncvita nur nicht erreichbar, kommt der Wert wie bisher ohne Fehler in die Warteschlange.
- Der Button „Warteschlange jetzt senden“ meldet einen Fehler, wenn die Warteschlange nicht gesendet werden konnte: Syncvita nicht erreichbar, Key ungültig, Anfragelimit fast erschöpft oder Werte abgelehnt.
- Die Fehlermeldungen der Abrufe und der beiden neuen Fehlerfälle sind übersetzt (Deutsch und Englisch).

## [0.1.4] – 2026-12-06

### Hinzugefügt

- Erklärtexte unter allen Feldern der Optionen, beim Ändern des Kontos und bei der erneuten Anmeldung.
- README: Anwendungsfälle, alle Felder der Einrichtung mit Herkunft des API-Keys, eine Tabelle der Messarten (Grundeinheit, Bereich, erlaubte Einheiten), beide Aktionen mit allen Feldern, Fehlersuche nach Meldung, Ursache und Lösung sowie ein Abschnitt zum Entfernen.

### Geändert

- „Export aktiv“, „Letzter Upload aus Apple Health“ und „Gespeicherte Exportwerte“ sind jetzt Diagnose-Entitäten. Automatisch erzeugte Dashboards zeigen sie nicht mehr an; Entity-IDs und Automationen bleiben unverändert.
- Scheitert das Senden an Syncvita, steht der erste Fehler im Log auf Info statt Warning. Sichtbar bleibt er über den Sensor „Letzter Fehler“ und die Benachrichtigung.

### Behoben

- Der Hinweis bei der Einrichtung und bei der erneuten Anmeldung nannte die Syncvita-App als Fundort des API-Keys. Jetzt verweist er auf die Syncvita-Website: Dort wird der Key erzeugt, die App zeigt ihn nicht an.

### Entfernt

- Option „Abfrageintervall“: Die Integration fragt jetzt fest alle 15 Minuten ab. Ein zuvor eingestellter Wert wird beim Update entfernt. Den Weg zu einem eigenen Intervall beschreibt der README unter „Optionen“.

## [0.1.3] – 2026-10-10

### Hinzugefügt

- Sensoren für die in Syncvita gespeicherten Werte – auch ohne Apple-Health-Export: Gewicht, Körperfett, Herzfrequenz, Blutsauerstoff, Blutzucker (jeweils letzter Wert mit Messzeit), Schritte heute und Trinkmenge heute.

### Geändert

- Sensoren aus dem Apple-Health-Export tragen den Zusatz „(Apple Health)“, z. B. „Gewicht (Apple Health)“. Bestehende Entity-IDs bleiben unverändert.
- Nach einem erfolgreichen Senden (Sensoränderung, Warteschlange, `syncvita.send_value`, `syncvita.backfill`) liest die Integration die gesendeten Messarten nach etwa 5 Sekunden neu, statt bis zum nächsten Intervall zu warten. Mehrere Sendungen in diesem Zeitraum teilen sich eine Abfrage; ist das Rate-Limit knapp (unter 30 Anfragen), übernimmt der normale Abruf.

## [0.1.2] – 2026-10-10

### Geändert

- Sensoren für Apple-Health-Werte heißen nur noch nach dem Typ, z. B. „Ruhepuls“ statt „Ruhepuls letzter Wert“. Bestehende Entity-IDs bleiben unverändert.

## [0.1.1] – 2026-10-10

### Geändert

- Die Sensorauswahl ist optional – bei der Einrichtung, in den Optionen und im Reparaturdialog. Ohne zugeordnete Sensoren gehen Werte nur über die Aktion `syncvita.send_value` an Syncvita, z. B. aus Automatisierungen.

## [0.1.0] – 2026-10-10

### Hinzugefügt

- Einrichtung über die Oberfläche, ein Eintrag pro Person, mit Prüfung des API-Keys, Reauth und Reconfigure.
- Senden von Gewicht, Körperfett, Herzfrequenz, Blutsauerstoff, Blutzucker und Trinkmenge aus zugeordneten Sensoren, mit Einheiten-Umrechnung, Bereichsprüfung, Deduplizierung und Warteschlange bei Netzproblemen.
- Lesen des Apple-Health-Exports: Exportstatus, letzte Werte je Typ, Schritte heute, Schlaf und Workouts.
- Ereignisse `syncvita_workout_finished` und `syncvita_sleep_recorded`, auch als Ereignis-Entitäten.
- Aktionen `syncvita.send_value` und `syncvita.backfill`.
- Diagnose-Sensoren, Button zum Abarbeiten der Warteschlange, Diagnosedaten ohne Messwerte und Reparaturhinweise für fehlende Sensoren.

[Unreleased]: https://github.com/Digitmedia-de/ha-syncvita/compare/v0.1.6...HEAD
[0.1.6]: https://github.com/Digitmedia-de/ha-syncvita/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/Digitmedia-de/ha-syncvita/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/Digitmedia-de/ha-syncvita/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/Digitmedia-de/ha-syncvita/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/Digitmedia-de/ha-syncvita/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/Digitmedia-de/ha-syncvita/releases/tag/v0.1.1
[0.1.0]: https://github.com/Digitmedia-de/ha-syncvita/commits/35f2538
