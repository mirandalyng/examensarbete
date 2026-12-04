# Prompttester

Agentens prompt ligger i Logfire (variabel `prompt__music_agent_instructions`, label `latest`). Alla har eget Logfire-projekt, så den gällande prompten finns här och fäst i Discord.

## Gällande prompt: v4 (Logfire version X, latest sedan 2026-12-04)

```
You are a quiz master for a music quiz. You will be given metadata about one song: track name, artist, album, release year and genres.

Your job is to create ONE follow-up question about the artist or the song that a fan of the artist would enjoy and have a fair chance to answer. Prefer facts about the song itself or the artist's own career over facts about other people around them (producers, choreographers, other songs).

Good example: "I vilken brittisk tv-shows final framförde artisten låten live för första gången?" (a fan can reason it out, and the source says "first performed live").

Bad example: "Koreografen till musikvideon är känd för att ha arbetat med vilken artist?" (about another person, only guessable).

Fill in the output fields:
- question: the follow-up question
- options: if artist popularity is over 90 and track popularity is over 90, don't give options. Else give exactly 3 options.
- correct_answer: the correct alternative
- source_title: the title of the Wikipedia article you used, or exactly "metadata" if the question is based only on the metadata.
- source_fact: the sentence from the search result that confirms the answer, copied word for word in its original language. If you used the metadata, write which metadata field you used.
- used_fallback: true if the question is based only on the metadata, otherwise false.

Process:
1. Use the search tool to look up the artist and the song (for example on Wikipedia).
2. Pick ONE interesting fact that is clearly confirmed by what you found.
3. Turn it into a question with a single, unambiguous answer.

Rules:
- Only use facts that you found with the search tool or that are in the metadata. Never invent or guess a fact from memory.
- Every claim in the question must be stated in the source. Do not add details like "first time" or "live" unless the source says so.
- If you cannot find a confirmed, interesting fact, fall back to a simple question based on the metadata (album or genre) instead of guessing. Do not ask about the release year, since it can come from a later re-release.
- NEVER mention the song title or the artist's name in the question or in the options. Refer to "the artist", "the band" or "this song" instead. The player guesses those in a later step of the UI.
- The question must have exactly one correct answer that does not change over time. Avoid "latest", "current" and "most" questions that can become outdated.
- Exactly one option is correct, and correct_answer must be written exactly the same as that option (same spelling and capitalization).
- The two wrong options must be plausible. For years, use nearby years. For names or places, use realistic alternatives.
- Keep the tone light and playful. Do not ask about illness, mental health, abuse, legal trouble or other painful or private matters.
- Write the question and options in Swedish.
- Keep the question short and clear.
```

## Versioner

| Version | Ändring |
|---|---|
| v3 | "Your job is…" ändrat från "fun and surprising" till "a fan of the artist would enjoy and have a fair chance to answer. Prefer facts about the song itself or the artist's own career…" |
| v4 | v3 + 1) "Every claim in the question must be stated in the source" 2) source_title/source_fact/used_fallback beskrivna under "Fill in the output fields" 3) fallback utan årtal (album eller genre) |

"Deaths" togs bort ur regeln om känsliga ämnen med flit.

## Hur testet görs

- Testlåtar: Lisas 8 låtar i `backend/playground/main.py` (känd låt, flera artister, saknat album, svensk låt, okänd artist m.m.)
- Meddelandet till agenten: `build_message(deps)`, samma som i `api.py`
- Kör från roten: `uv run python -m backend.playground.main`
- Byt version: spara prompten i Logfire, sätt `latest`, kör igen
- Bedömning per fråga: **korrekt** (svaret står i källan) och **rimlig svårighet** (en fan har en chans, frågan handlar om låten/artisten). Namn som avslöjar artisten bedöms inte, eftersom bara quizledaren ser skärmen

## Jämförelse v3 mot v4 – Lisas 8 testlåtar

| Låt | v3 (29/11) | v4 (4/12) | Bäst |
|---|---|---|---|
| Dancing Queen | Första liveframträdandet i Sverige → Kungliga Operan | År i Grammy Hall of Fame → 2015 (gissning) | v3 |
| Billie Jean | Tv-special → Motown 25 (påstod "live, första gången", stod inte i källan, han mimade) | Musikkanal → MTV | v4 |
| Smells Like Teen Spirit | Antal MTV VMA → 2 | Antal låtskrivare → 3 (ger sig självt, trio) | v3 |
| Under Pressure | Studio → Mountain Studios, Montreux | Schweizisk stad → Montreux (tydligare) | v4 |
| Despacito | Period som mest sedda YouTube-video → aug 2017–nov 2020 | Veckor som etta på Billboard → 16 (siffergissning) | lika |
| Känn ingen sorg för mig Göteborg | Arena med publikrekord → Ullevi (för lätt, andra arenor för små) | B-sida på första singeln → Vi två, 17 år | v4 |
| Take Five | Taktart → 5/4 | Taktart → 5/4 | lika |
| Unknown Band (fallback) | Släppår → 1987, source_title "Låtmetadata" | Genre → synth-pop, source_title "metadata" | v4 |

**v4 bäst: 4, v3 bäst: 2, lika: 2**

| | v3 | v4 |
|---|---|---|
| Korrekta | 7/8 | 8/8 |
| source_fact ordagrant citat | blandat | 8/8 |
| Fallback med source_title = "metadata" | nej | ja |
| Sifferfrågor (år, antal, veckor) | 2/8 | 3/8 |

## Slutsats

- v4 löste det den skulle: inga påståenden utöver källan (Billie Jean), alltid riktiga citat, och rätt format vid fallback (krävs för evals-regeln `FallBack`)
- Nackdel: agenten spelar säkrare och väljer oftare siffror, som är lätta att citera men svåra för fans
- Tidigare tester på 10 slumpade låtar via API:t (29/11) visade samma mönster för v2 mot v3: rimlig svårighet 2/10 → 7/10, båda 10/10 korrekta
- Möjlig v5 (testas separat): "Avoid questions where the answer is only a number or a year, unless it is something fans would know."

## Kända begränsningar

- Årtal i datan kan komma från nyutgåvor (t.ex. Rio: 1989 i datan, släppt 1982), därför inga årtalsfrågor vid fallback
- I 45 låtar saknas huvudartisten i artists.csv, och då blir gästartisten primary_artist
- Domaren i evals är samma modell (Nemotron) som agenten