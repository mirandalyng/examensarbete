## Här skriver vi vad som gjorts under dagen.

```md
### Datum - Rubrik

#### Medverkande:

#### Beskrivning:

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
```

### 6/10 - Setup av github projects och gruppkontakt

#### Medverkande:

Lisa, Miranda och Rickard

#### Beskrivning:

- Skapat repo och testat att det funkar för alla
- Satt upp github projects och skapat issues
- Bestämt git-regler
- Skrivit gruppkontrakt
- Påbörjat projektstuktur (mappar och filer)
- Lagt till git_commands.md

#### Information:

- Repo (vsc)
- Github projects

---

### 12/10 "Hämta data och göra eda"

#### Medverkande: Lisa, Rickard, Miranda

#### Beskrivning:

Vi hämtade data från Kaggle (Spotify) och Musicbrainz (API). Otydliga regler om vi får använda Deezers API för att spela upp låtar men vi har mailat dom och inväntar svar. Det vi kan göra är att använda Spotify för att spela upp låtar men då behövs "track_id" som saknas i API:et för Musicbrainz. Vi avvaktar tills vi får svar från Deezer men testar använda Kaggledatan och får kanske nöja oss med det sålänge. mer värt att lägga tid på AI-agenten än att hitta mer data?

Vi testade sedan koppla endast kaggle datan (track id ) mot spotify url för att få ut en url för varje låt baserat på tack_id i kaggle-dataset. Detta fungerade bra!

#### Information:

- Kolla gärna igenom eda för Kaggle och Musicbrainz.

- Kör en uv sync

- Ladda ner dataset (Discord) eller länk: https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset och skapa en mapp data/raw. Lägg dataset i raw-mappen.

---

### 26/10 "Byggt staging-lagret"

#### Medverkande: Rickard, Miranda, Lisa

#### Beskrivning:

- Byggt staging-modeller i dbt för artists, tracks och albums.
- Byggt mellantabellen stg_track_artists, som kopplar ihop låtar och artister.
  En låt kan ha flera artister, så id_artists i tracks delas upp till en rad per artist.
- Kontrollerat kopplingen mellan tracks och artists: ca 20 000 artistkopplingar saknas
  i artists.csv, men bland låtar med popularitet ≥ 50 berörs bara 440 (0,6 %).

---

### 27/10 "Fortsätter med staging & mart"

#### Medverkande: Rickard, Miranda, Lisa

#### Beskrivning:

**Staging:**

- Städning:
  Städar tabellerna med (trim, max, coalesce)
  tar endast med icke-nulla värden

**Mart:**

- **Rensar bort tecken:**
  Tar bestlutet om att ta bort andra bokstäver än latinska.
  Rensar bort tecken (ex koreanska, kinesiska) då detta blir svåra att tolka för en användare som inte kan språket.
  Detta görs i Mart då det är ett beslut om att inte behålla dessa.

- **Popularity:**
  - artist : > 50 and tracks > 20
  - tracks: > 50 and artist > 20

  Detta görs för att inte helt okända låtar och artister ska komma med i datan. Baserat på EDA och duckkdb - research innehåller datan extremt mycket mindre och okända artister/låtar.

- **Join:**
  Joinar samtliga staging-modeller till ett OBT (one big table) som ska användas för att visas i dashboarden.

- **Seeds:**
  Grupperar våra genres då dessa innehåller många sub- och mindre genre. Det är ett val vi gjort då AI-agenten och användaren inte ska behöva kunna dessa mindre genres för att få låtar som kan tillhöra dessa.

  I seed filen ingår också priority för att den ska veta var den ska grupperas ihop med.

  Vi väljer att endast ha kvar main_genre som genre

#### Information

**OM uppdateringar gjorts!**
Kör om pipelinen:
uv run dlt/load_data.py

Kör dbt - filera

uv run dbt --select {model_name}

kör seed:
dbt seed

---

### 3/11 - 26 - Updating Mart, dbt-testing. Filter för genre, årtionde

#### Medverkande: Lisa, Rickard, Miranda

#### Beskrivning:

- gjort ett dokument för källor (sources.md)

  **Mart**

- popularity 50-30
- Release year >= 1950
- lagt till kolumn 'decade'

**Dbt-testing**

- Tester för unique och not null
- Relationships i track_artists

**Filters**

- årtionde
- genre

**Randomize**

- randomize låtar baserat på filterad dataframe från årtione och genre

**Antal låtar**

- antal låtar som användaren vill ha
- här läses random, filter årtionde och filter genre in

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil

- backend/filters
- dbt/models/mart

ps: kör uv sync och kör om dbt filerna med 'uv run dbt run'

---

### 5 nov - Testing with vector embedding in lanceDB

#### Medverkande: Miranda

#### Beskrivning:

- Testade quick setup från lanceDB dokumentation
- sentence-transformers används som provider för att skapa vector embeddings
- lancedb databas skapas
- test med ai - hjälp för att se om den kan hitta med hjälp av vector - sökning

#### Information:

- I mappen eda ligger en lance_db mapp.

---

### 6/11 - Skapa vektor embedding i Lancedb

#### Medverkande: Lisa, Rickard, Miranda

#### Beskrivning:

- Testat skapa vektor embeddings med våran data i ipynb först och sedan i .py
- Börja testa streamlit med datan
- Ändrat så att artist id inte tar med dubletter, samt tar bort låttitlar som har med 'Remasterd' då det ger felaktiga dubletter
- Möte med Kokchun

#### Information: -

- eda/lance_db
- backend/lancedb_connect.py

#### To Do / Nästa steg

- Performance (varför tar det så långt tid, dock kanske testa api först)
- API - endpoints osv med fastAPI för att separera frond-och-backend
- Börja med Agenten och Vector-sök (som ett verktyg) / RAG

- OPTIMERING: polars/ pandas + duckdb?

#### Fråga till gruppen: fritext eller bara filter?

- Vektorerna i `quiz`-tabellen används bara om användaren kan skriva fritext, t.ex. "hårdrock" eller "glad sommarmusik", och agenten söker med ett verktyg (`search_tracks`).
- Bygger vi inte fritext används de inte till något. Filtren behöver dem inte, och följdfrågorna med Wikipedia behöver egna vektorer i en annan tabell.
- Med nuvarande `search_text` (titel, artist, genre, album) fungerar sök på genre och namn, inte på stämning. För "glad" eller "lugn" behöver vi `valence`/`energy` från tracks.csv som ord i `search_text`.
- Fritext står i dag under "Vad är inte MVP" i projektplanen.
- Beslut behövs: ska fritext med i MVP, senare, eller inte alls?

### 10/11 ""

#### Medverkande: Lisa, Rickard, Miranda

#### Beskrivning:

- Flyttade frontend-filer til backend och ändrat sökvägar för att det ska fungera i streamlit

#### Information:

- i app.py i frontend ska ALLA importer och dess kommentarer till behållas för att sökvägen ska fungera. Denna ordning måste vara så. Den ändrar orning utan kommentarerna.

---

### 10/11 - städning i marten och repo, skapa endpoint och testa i Swagger UI, bygga funktioner och testa filtrering i frontend (streamlit)

#### Medverkande: Miranda, Rickard, Lisa

#### Beskrivning:

##### Mart:

- filtrering/städning i marten - ta bort remixer, live-versioner, dubbletter i track_name
- kasta låtar med genre 'other'

##### Städning i repo:

- flytta om mappar och ändra sökvägar

##### Skapa endpoint och testa i fastapi (swagger UI)

- i backend/api.py - skapat get endpoint för filtrering av genres, årtionden och antal låtar (med randomize)

##### Frontend

- skapa funktion för att testa filter i streamlit med requests

#### Information:

##### För att köra om mart - parquet-filen och lancedb:

```bash
cd dbt
uv run dbt run
cd piplines
uv run export_mart.py
cd backend
uv run lancedb_conn_vectorembeddings.py
uv run load_lancedb.py
```

##### För att testa i swagger ui:

```bash
cd backend
uv run uvicorn api:app --reload
```

##### För att testa i streamlit:

```bash
cd frontend
uv run streamlit run app.py
```

---

### 11/11 - Påbörja AI-agent, endpoint för att generera quiz med följdfrågor och testa i swagger och streamlit

#### Medverkande: Lisa, Miranda, Rickard

#### Beskrivning:

- Börjat skapa en ai-agent med enklare prompt för att se om den kan ta fram följdfrågor baserat på subsetet.
- skapat basemodel (classes) för struktured output
- testat i fronend och swagger ui

#### Information:

- backen/agent
- backend/api
- fronend/app

#### Todo:

- utforska sök på internet för agenten (just nu söker den bara baserat på metadatan (ibland internet) i subsetet vilket inte är korrekt)
- classes ? Är dessa rätt utformade ?
- dataclasses
- Multiagent delegation ?
- Skapa tools och promts
- Testa i logfire
- Följdfrågorna som genereras:
  - inte använda metadatan
  - endast årtal , artist?

---

### 13/11 - Logfire

#### Medverkande: Lisa 

#### Beskrivning: 
- skapade projekt i logfire 
- uppdaterade agent.py, deps.py och prompt.py för att testa prompts i logfire
- testade prompt i playground/main.py 

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- från logfire: en api-nyckel och en write-token (till .env)
- för mer info: se agent_logfire.md i docs
- för att kolla att rätt prompt används:
```bash 
cd backend && uv run python -c "from agent.prompts import get_prompt; print(get_prompt())"
```
--- 

### 13/11 - Ändring i /generated_quiz (api.py)

#### Medverkande: Miranda

#### Beskrivning:
- Tidigare: Sorterade låtarna på popularitet (track_popularity + artist_popularity), valde den populäraste halvan och körde agenten på en låt i taget med for och await. Svaret innehöll även answer_artist och answer_track.
- Nu: Alla låtar skickas till agenten samtidigt med asyncio.gather. Inget urval på popularitet görs, och svaret innehåller bara följdfrågan (result.output.model_dump()).
- Obs: Frontend matchar frågor och låtar via zip(tracks, followups), vilket fungerar eftersom gather behåller ordningen.

#### Att göra: Begränsa antalet samtidiga anrop med en semafor, eftersom Wikipedia-sökningarna gör varje anrop långsammare.

---
### 13/11 - Testa wikipedia api för följdfrågor

#### Medverkande: Rickard

#### Beskrivning:
- Testade ifall agenten kan skriva frågor utifrån riktig fakta istället för låtens metadata.
- Hämtade artistens wikipedia-sammanfattning i koden och skickade texten till agenten i prompten.

---

### 17/11 - Logfire (funkar för alla) - agent + tool flr wikipedia

#### Medverkande: Lisa, Miranda, Rickard

- Bytt till duckdb från parquet
- Logfire: Fixade 401-felen. Appen använde fel token, och prompten hämtades inte eftersom variabelnamnet inte matchade och v1 inte var släppt till labeln latest. Prompten läses nu från Logfire (variabel prompt__music_agent_instructions).

- Agent: La till ett Wikipedia-verktyg (search_wikipedia i tools.py) så att agenten kan söka fakta innan den skriver en följdfråga. Det registreras via tools=[search_wikipedia] i agent.py.

- Prompt: Ny prompt med roll, process (sök, välj ett bekräftat faktum, skriv frågan) och regler. Exakt 4 alternativ, aldrig artistnamn eller låttitel i frågan, svenska, fallback till metadata om inget hittas.

- Påbörjat README och städat i projektet (lagt filer vi ej använder i 'Not_needed')

---

### 24/11 - Testa prompts

#### Medverkande: Lisa, Miranda, Rickard

#### Beskrivning:
- Vi testade två olika prompts och jämförde dem i logfire
- Kontrollerade att alla regler följdes

#### Todo:
- Öka popularitet på både artist och låt
- Fortsätta testa prompts
- Definera vilka cases och dataclasses vi ska använda till LLM Judge


### 27/11 - Skapa bättre förutsättningar för agenten och prompt-testning
#### Medverkande: Lisa
#### Beskrivning:
- **I marten:**
  - primary_artist för agentens sökning på wikipedia 
  - artist_list ger agenten hela bilden för sammarbeten osv men ställer inte till det i sökningen. 
  - höjt popularity till 60/40 för att minska antalet okända låtar. 
(kollat antal låtar och per genre/årtionde i duckdb ui (66127 låtar kvar))

**för agenten**
- backend/agent/deps.py 
  - uppdaterat class Musicdata (lagt till primary_artist, artist_list och title_normalized)
  - uppdaterat FollowUps:
    - source_title: str # Wikipedia-article title, or "metadata"
    - source_fact: str # lines that confirm the answerr
    - used_fallback: bool # True if the question is from the 'metadata'
  - model_validator för check av följdfrågor och options
- frontend/app.py
  - ändrat namn i frontend från artist_names till artist_list - artist_names finns inte längre men används i marten
- agent.py
  - uppdaterat music_agent_instructions så att agenten vet vad vi räknar som populär/känd och snyggare formatering 

**I playground/main.py**
- lade till flera olika testlåtar (mha clude) så vi kan testa olika promptar på samma uttsättning låtar
- bara att ändra PROMPT för att testa andra frågor på samma test-låtar! 

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- backend/agents.py
- backend/deps.py
- frontend/app.py (endast namnbyte)
- backend/playground/main.py

- för att testa prompten med test-datan i playground/main.py - stå i roten (den hitta inte annars):
```bash
uv run python -m backend.playground.main
```

#### Todo:
- för att ladda om marten (metadata-setet)
```bash
uv run dvt run --select quiz_tracks
```

Nästa steg:
- testa prompt-version i logfire och testa om det blir någon skillnad när vi kör playground/main.py
- när vi är nöjd - evals och llm judge! woopwoop

### 29/11 - Prompttest av två versioner, fix för öppna frågor

#### Medverkande: Rickard

#### Beskrivning:
- Fix i frontend/app.py: appen kraschade när agenten gav en öppen fråga (options = null när artist och låt båda har popularity > 90, Lisas ändring 27/11).

- Prompttest via API:t: samma 10 låtar (seed=1, inga filter) och samma kod, två promptversioner. Det enda som skilde var stycket "Your job is…".
  - v2 ("a fan of the artist would enjoy and have a fair chance to answer…"): 10/10 korrekta, 7/10 rimlig svårighet
  - v3 ("fun and surprising"): 10/10 korrekta, 2/10 rimlig svårighet

#### Information:
- frontend/app.py

#### Todo:
- Eventuellt lägga till i nästa promptversion: "Every claim in the question must be stated in the source"

---

### 1/12 - Docker

#### Medverkande: Lisa 

#### Beskrivning: 
- uppdaterat uv lock och pyproject.toml i roten och lagt till pyproject.toml i frontend och backend (för dockerfiles)
- skapat dockerfiles för frontend och backend 
- docker-compose.yaml fil
- lagt till .dockerignore
- lade till 'API_URL = os.getenv("API_URL", "http://localhost:8000")' i app.py

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- backend/pyproject.toml
- frontend/pyproject.toml
- pyproject.toml + uv-lock
- frontend/app.py
- dockerfiles/frontend, backend.dockerfile
- docker-compose.yaml
- .dockerignore

#### Todo: 
- för att få uppdaterade pyproject.toml och uv-lock:
```bash
uv sync --all-packages
```
- för att bygga images och starta container:
```bash
docker compose up -d --build 
```
NOTE: om du får upp Ragbit i frontend kör först:
```bash
docker compose down
```

#### Medverkande: Rickard

#### Beskrivning
- Ny funktion build_message i agent.py: meddelandet till agenten finns på ett ställe och används av både api.py och playground, så att testerna och appen skickar samma sak
- Fel huvudartist fixat: gästartisten blev primary_artist eftersom martet valde den mest populära (t.ex. 112 feat. Diddy → Diddy)
  - artist_position i stg_track_artists (ordningen från id_artists, där huvudartisten står först)
  - quiz_tracks: primary_artist = artisten med lägst position, och artist_list sorteras efter position
  - Känd begränsning: 45 låtar där huvudartisten saknas i artists.csv
- schema.yml: rättade modellnamn (stg_artists) och relationships (stg_tracks, stg_artists). Två tester satta till warn (71 låtar utan namn, 26 224 saknade artistkopplingar i rådatan)
- README: dlt körs från roten, dbt seed tillagd före dbt run

#### Information:
- backend/agent/agent.py
- backend/api.py
- backend/playground/main.py
- dbt/models/staging/stg_track_artists.sql
- dbt/models/marts/quiz_tracks.sql
- dbt/models/schema.yml
- README.md

#### Todo:
- Alla: kör uv run dbt run efter pull, annars saknas artist_position

---

### 1/12 - Evals/LLMJudge för music_agent

#### Medverkande: Miranda

#### Beskrivning:
- skapat `MusicAgentInput` samt kod-evaluators (`OptionsRule`, `NoNames` och `FallBack`) i `eval_models.py`
- skapat LLM-judges (`grounded`, `light_tone`, `right_article`, `distractors` och `language_swe`) till `llm_judges.py` och valt en LLM-judge (`include_input=False`) för språkkontroll på svenska i stället för en språkdetektor i kod
- uppdaterat `evals.py` med `FallBack()` och `*judges` i datasetets `evaluators`-lista
- satt upp grundläggande testfall i `cases.py` (`famous_song_no_options`, `three_options_song`, `prompt_injection`)

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- `backend/agent/eval_models.py`
- `backend/agent/llm_judges.py`
- `backend/agent/evals.py`
- `backend/agent/cases.py`

#### Todo:
**För att köra testen gör:** 
**Allt kommer då att synas i terminalen**

```bash
uv run python -m backend.agent.evals
```
**Vill du se det i logfire**
- Öppna *live* i logfire
- Open experiment in evals (står på sidan när du klickar och ser flödet)
- Källor på LLM judge osv ligger i sources 

### 4/12 - Prompt test v4

#### Medverkande: Rickard

#### Beskrivning:
- v4 löste det den skulle: inga påståenden utöver källan (Billie Jean), alltid riktiga citat, och rätt format vid fallback (krävs för evals-regeln `FallBack`)
- Nackdel: agenten spelar säkrare och väljer oftare siffror, som är lätta att citera men svåra för fans

#### Information:
- Byt version: spara prompten i Logfire, sätt `latest`, kör igen
- Kör från roten: `uv run python -m backend.playground.main` för att testa

#### Todo:
- Möjlig v5 (testas separat): "Avoid questions where the answer is only a number or a year, unless it is something fans would know."

---

### 14/12 - Sparade quiz

#### Medverkande: Lisa

#### Beskrivning:
- lagt till funktion för att kunna spara genererade quiz

#### Information: - vilken fil du jobbat i - var finns ytterligare information - ex mapp/fil
- frontend/quiz.py och saved_quiz

### 14/12 - Ny domarmodell i evals, rubriker och städning

#### Medverkande: Rickard

#### Beskrivning:
- **Ny modell för LLM-domaren** (`llm_judges.py`): Nemotron → Inkling 2 Small (Thinking Machines). Domaren ska inte vara samma modell som agenten, eftersom den då har samma blinda fläckar och kan vara för snäll mot sina egna svar.
  - MiniMax M3.1 Flash testades först men gav 429 (Too Many Requests) på NVIDIAs gratisnivå. Domare som får 429 räknas inte som underkända, utan försvinner tyst ur resultatet.
- **Svenska verifierat:** modellkortet anger inte svenska. Testat med `fake_english_agent` (påhittat engelskt svar): `language_swe` underkände 3/3. Med agentens svenska svar godkändes 3/3.
- **Rubriker:**
  - `language_swe`: bedömer bara question, options och correct_answer. source_fact är på engelska med flit (ordagrant citat) och fick domaren att underkänna svenska frågor
  - `light_tone`: rubriken sa inte vad som skulle underkännas. Nu: FAIL vid sjukdom, psykisk ohälsa, övergrepp, juridiska problem. Död står inte med, eftersom den togs bort ur prompten med flit
  - `grounded`: FAIL om frågan ändrar betydelsen av source_fact
  - Resultat av ny evals-körning med skärpt `grounded`: 100% korrekt
- **Fynd:** Dancing Queen-frågan "I vilket land blev låten artistens enda etta?" var fel. Källan säger enda ettan *i USA*, och etta i 15 andra länder. `grounded` missade det, och `language_swe` underkände men av fel skäl (bedömde innehållet). Därför måste man läsa domarnas motiveringar och inte bara räkna bockar.
- **cases.py / evals.py:** evals skickar nu `build_message(...)`, samma meddelande som appen. `prompt` är extra text som läggs efter (används av prompt_injection).
- **README:** rätt eval-kommando, Logfire-steg (prompt + label latest), datakällorna var omkastade, bonusfrågans exempel matchar prompt v4, Known limitations (Spotify, årtal från nyutgåvor), GitDiagram hopfällbara.
- **.env.example:** rätt variabelnamn (`NVIDIA_API`, `LOGFIRE_TOKEN`).

#### Information:
- backend/agent/llm_judges.py
- backend/agent/evals.py
- backend/agent/cases.py
- README.md
- .env.example

## Domaren (LLMJudge)
- Byttes från Nemotron till Inkling 2 Small (Thinking Machines), så att agentens egen modell inte bedömer sina svar. MiniMax M3.1 Flash testades först men gav 429 (rate limit) på gratisnivån.
- Svenska anges inte i modellkortet, men verifierades: med agentens svenska svar blev language_swe godkänd i 3/3 fall. Med ett påhittat engelskt svar (fake_english_agent) blev den underkänd i 3/3.
- language_swe underkände först en svensk fråga, eftersom domaren räknade med det engelska citatet i source_fact. Rubriken förtydligades så att bara question, options och correct_answer bedöms.

#### Todo:
- Städning (Not_needed/, .lance-filer, gamla grenar m.m.)
- Sparade quiz: permanent lagring eller ändra texten i README
- Project structure (tree) i README