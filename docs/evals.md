# EVALS 
### Vad du gjort

| Regel / Del | Vad det gör | Läser | Status |
| :--- | :--- | :--- | :--- |
| `OptionsRule` | Kontrollerar att `options` är `None` om både artist- och låtpopularitet är större än 90, och annars består av exakt 3 alternativ | `inputs.client`, `output.options` | Klar |
| `NoNames` | Kontrollerar att varken artistnamn eller låttitel nämns i frågan, svarsalternativen eller svaret | `inputs.client`, hela outputen | Klar |
| `MusicAgentInput` | Dataklass som paketerar `prompt` och `client` (`MusicData`) som indata till `run_agent` | `prompt`, `client` | Klar |
| `cases.py` | Definierar tre testfall (`famous_song_no_options`, `three_options_song` och `prompt_injection`) med `MusicAgentInput` och `MusicData` | `inputs` | Påbörjad |
| `evals.py` | Konfigurerar `Dataset`, `MaxDuration(60)`, `MaxModelRequests(3)` samt LLM-judges (`grounded`, `light_tone`, `right_article`, `options_disctractions`) | `dataset`, `output` | Påbörjad |

### Nästa steg att göra

* **Language:** Kontrollerar att frågan, alternativen och svaret är skrivna på svenska med hjälp av `langdetect`. Kräver att importen i `eval_models.py` byts från `charset_normalizer` till `langdetect`, att `EvaluatorContext` använder `MusicAgentInput` och att `Language()` läggs till i `evaluators` i `evals.py` (läser hela outputen).
* **FallbackConsistent:** Kontrollerar att `output.used_fallback` är sant om och bara om `output.source_title == "metadata"`, så flaggan och källtypen aldrig motsäger varandra (läser `output`).
* **Källa angiven:** Kontrollerar att när `output.used_fallback` är falskt så är `output.source_title` inte `"metadata"` och `output.source_fact` är inte tom, så ett icke-fallback-svar faktiskt har en källa och ett källfaktum (läser `output`).

