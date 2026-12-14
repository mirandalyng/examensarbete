# Setup CI/CD, steg för steg
 
Ordning: Ruff → CI-workflow → Docker → testa CI → Terraform → Azure Portal → GitHub secrets → CD.
Alla kommandon körs i projektets rot om inget annat står.
 
# Del 1: CI

## Ruff och pre-commit

1. Installera ruff 
```bash
uv add --dev ruff
````

2. Kontrollera att detta finns i `pyproject.toml` i roten:

```python
[dependency-groups]
dev = ["ruff>=0.17.6", "pre-commit"] 

[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = [
    "E",  # pycodestyle errors, E501 line too long, E711 comparison to None
    "F",  # pyflakes, F401 - imported but unused, F841 - local variable assigned but not used
    "I",  # import sorting
    "B",  # bugbear - design problems
    "UP", # pyupgrade - modernize code
]
```

3. Skapa `.pre-commit-config.yaml` i roten: 

```python 

repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.6 # use the version you have in uv.lock
    hooks:
      - id: ruff-check # linting
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format # formatting (optional, remove if you don't use ruff format)
```

4. Installera och kontrollera 

```bash
uv sync --all-packages        # installerar alla paket i .venv (rot, backend, frontend)
uv run pre-commit install     # kopplar in Git-hooken så ruff körs vid varje commit (en gång per klon)
uv run ruff check . --fix     # letar fel (lint) och rättar det som går automatiskt
uv run ruff format .          # snyggar till koden (indrag, radbrytningar, citattecken)
uv run ruff check .           # sista kontroll, ändrar inget

```

## CI Workflow 
- Skapa `.github/workflows/ci.yaml` med din CI-kod.
- Skapa inte `cd.yaml` än (en tom fil ger fel, och en färdig körs vid merge innan Azure finns).

- create folders in root:
    - .github/workflows
- i .github/workflows: 
    - ci.yaml -  https://github.com/AIgineerAB/AI_ops/blob/main/14_ci_cd/.github/workflows/ci.yaml 


## GitHub secrets för CI
1. In Github
Repo → Settings → Secrets and variables → Actions → New repository secret
 
- `NVIDIA_API_KEY`
- `COHERE_API_KEY`
- `LOGFIRE_TOKEN`

**Namnet på NVIDIA-nyckeln måste vara samma som koden läser**
Står det `NVIDIA_API` så använder du det namnet i `.env`, secrets och `ci.yaml`


2. Skydda main 

Settings → Branches (eller Rules) → skydda `main` och kräv att CI går igenom.

--- 

# Del 2: Docker (Utan ändringar för CD)

1. Bygg docker: 
```bash
docker compose up -d --build
docker compose ps
```
2. Check: 
Öppna http://localhost:8000/docs och http://localhost:8501. Ställ en fråga i appen.

3. För att stänga ner docker:
```bash
docker compose down
```

---

# Del 3: Testa CI

1. Commit : 
```bash
git checkout -b {your_ci_test_branch}
git add .
git commit -m "add ci"
git push -u origin {your_ci_test_branch}
```

- Om pre-commit ändrar filer stoppas committen. Kör `git add .` och committa igen.

2. I Github pull request:
    -  GitHub → **Pull requests** → New pull request mot `main`.
    -  Följ körningen under **Actions**: `lint` → `evals-tests` → `docker-test`.
    - När allt är grönt: Merge.

--- 

# Del 4: CD

## Terraform & Dockerändring 

1. Pulla från main efter mergen  
2. Skapa ny branch för cd  
```bash
git checkout -b {your_cd_branch}            # ny branch för CD
```

3. Skapa infra mapp i root 
https://github.com/AIgineerAB/AI_ops/tree/main/14_ci_cd/infra

```tree
.
├── acr.tf
├── api.tf
├── input-variables.tf
├── outputs.tf
├── providers.tf
├── random.tf
├── resource-group.tf
├── terraform.tfstate
├── terraform.tfstate.backup
└── web_app.tf
```

4. gå in i infra mappen
```bash
cd infra
terraform init                     # laddar ner providers
terraform apply -auto-approve      # skapar allt utan yes-fråga
terraform output                   # visar bl.a. acr_name
```


5. Byt image namnen
I docker-compose.yaml: 
`acr_name` från output + latest tag 

  - Såhär: 
    {} ska bort och ersättas med acr_name från outputen. 

```yaml
# Image frontend : 
image: {acr_name_here}/frontend:latest

# Image backend: 
image: {acr_name_here}/backend:latest
```


## Azure Portal

1. Skapa identiteten
- Sök på Managed Identities i portalen -> Create/Add new
- Subscription: samma som Terraform använde.
- Resource group: välj rg-juai.
- Region: Sweden Central (eller den som går)
- Name: till exempel id-juai-github.
- Review + create → Create.

2. Roll - Contributor 
- Resource groups → rg-juai → Access control (IAM).
- Add → Add role assignment.
- Privileged administrator roles → Contributor → Next.
- Managed identity → Select members → välj id-juai-github → Select.
- Review + assign.

3. koppla identity till github
- Identity - settings - federal credentials 
- Add credentials 
- Välj scenario: GitHub Actions deploying Azure resources.
- Oranization = ditt Githubnamn
- Repository: repots namn.
- Entity: Branch, och skriv main
- Name: till exempel github-main → Add.

## GitHub secrets för CD

ACR = Azure Container Registry

| Secret | Värde | Var du hittar värdet |
|---|---|---|
| `REGISTRY_URL` | `<acrnamn>.azurecr.io` | Ditt ACR → **Access keys** → **Login server** |
| `REGISTRY_USERNAME` | `<acrnamn>` | Ditt ACR → **Access keys** → **Username** |
| `REGISTRY_PASSWORD` | Lösenordet från Access keys | Ditt ACR → **Access keys** → **password** |
| `AZURE_CLIENT_ID` | Identitetens Client ID | **Managed Identities** → `id-juai-github` → **Overview** → **Client ID** |
| `AZURE_TENANT_ID` | Tenant ID | Azure Portal → **Microsoft Entra ID** → **Overview** → **Tenant ID** |
| `AZURE_SUBSCRIPTION_ID` | Subscription ID | **Managed Identities** → `id-juai-github` → **Overview** → **Subscription ID** |

## Kör CD första gången 
- Skapa cd.yaml - https://github.com/AIgineerAB/AI_ops/blob/main/14_ci_cd/.github/workflows/cd.yaml

- Sedan: 
```bash
git add .
git commit -m "add cd"
git push -u origin {din_cd_branch}
```

- PR → vänta på grön CI → Merge → CD körs. Kontrollera att `backend` och `frontend` finns under ACR → Repositories.


## Azure Portal: backend (`juai-api`)
 
1. slå på identity 
Sök **Container Apps** → `juai-api` → vänstermenyn **Settings** (eller **Security**) → **Identity** → **System assigned** → **On** → **Save** → **Yes**
 
2. Ge AcrPull
Sök **Container registries** → ditt ACR → **Access control (IAM)** → **Add** → **Add role assignment** → **AcrPull** → **Next** → **Managed identity** → **Select members** → Container App → `juai-api` → **Select** → **Review + assign**
 
3. Image och miljövariabler
**Container Apps** → `juai-api` → **Application** → **Containers** (eller **Revisions and replicas**) → **Edit and deploy** → klicka på containern `api`
- Fliken för image: Registry = ditt ACR, Image = `backend`, Authentication = **Managed identity** (om valet visas)
- **Environment variables** → **Add**, källa **Manual entry**:
  - `NVIDIA_API_KEY` (använd `NVIDIA_API` om koden läser det namnet)
  - `COHERE_API_KEY`
  - `LOGFIRE_TOKEN`
- **Save** → **Create**
 
4. Ingress och adress
**Container Apps** → `juai-api` → **Networking** (eller **Settings**) → **Ingress** → Enabled, trafik från överallt, **Target port** `8000` → **Save**
Sedan **Overview** → kopiera **Application Url**. Testa `<adressen>/docs`.


## Azure Portal: frontend (`juai-webapp-...`)
 
1. Kontrollera identity
Sök **App Services** → `juai-webapp-...` → **Settings** → **Identity** → **System assigned** ska vara **On**
 
2. Ge AcrPull
**Container registries** → ditt ACR → **Access control (IAM)** → **Add** → **Add role assignment** → **AcrPull** → **Next** → **Managed identity** → **Select members** → App Service → webbappen → **Select** → **Review + assign**
 
3. Koppla till backend
**App Services** → webbappen → **Settings** → **Environment variables** → **App settings** → **Add** → Name `API_URL`, Value = backendens `https://...`-adress (utan `/` på slutet) → **Apply** → **Apply**
 
4. Automatisk uppdatering
**App Services** → webbappen → **Deployment** → **Deployment Center** → **Continuous deployment** **On** → **Save**
Går det inte att slå på: **Settings** → **Configuration** → slå på **SCM Basic Auth Publishing Credentials**.
 
5. Starta om och testa
**App Services** → webbappen → **Overview** → **Restart** → öppna **Default domain**
Fungerar det inte: **Monitoring** → **Log stream**.


--- 
# Del 5: Testa CD med en ny commit

Gör en liten synlig ändring, till exempel rubriken i frontend.
```bash
git checkout main && git pull
git checkout -b test-cd
git add .
git commit -m "test cd"
git push -u origin test-cd
```


PR → grön CI → Merge → grön CD → ladda om webbappen (kan ta några minuter).

[Back to README ->](../README.md)
