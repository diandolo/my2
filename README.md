# Assistente Digitale al Percorso Clinico in Pronto Soccorso — POC

Proof of Concept di un assistente digitale che supporta il personale del Pronto
Soccorso (PS) lungo il percorso clinico-assistenziale di un paziente con sospetta
patologia infettiva potenzialmente evolutiva (scenario sepsi).

- **Frontend**: React (Vite)
- **Backend**: Python / FastAPI
- **Componente AI**: LangGraph orchestrato su **Azure OpenAI**
- **Modalità offline**: se Azure OpenAI non è configurato, il backend risponde in
  modalità *mock* deterministica (contenuti clinicamente plausibili) così che la
  demo funzioni sempre, anche senza credenziali.

> Il sistema **non assegna** diagnosi, codici colore o decisioni terapeutiche:
> propone elementi da valutare, sempre motivati e riconducibili alla
> documentazione validata. La decisione finale resta all'operatore sanitario.

---

## Cosa mostra la demo

Due **profili utente** (il sistema personalizza le viste in base al ruolo):

- **Infermiere di triage** — inserisce motivo di accesso, sintomi, anamnesi e
  parametri vitali; conferma il codice di priorità.
- **Medico di Pronto Soccorso** — prende in carico il paziente, visualizza i
  suggerimenti, consulta le motivazioni cliniche e decide il percorso.

Due **modalità di supporto**:

1. **Proattivo** — suggerimenti/notifiche generati automaticamente al verificarsi
   di eventi clinici o applicativi (trigger).
2. **Conversazionale** — l'operatore interroga l'assistente sul caso paziente.

### Flusso funzionale (5 fasi)

| Fase | Trigger | Output dell'assistente |
|------|---------|------------------------|
| 1. Accesso e triage | Completamento scheda di triage | Suggerisce di valutare un codice di priorità coerente (es. giallo), motivato da parametri e sintomi |
| 2. Presa in carico medica | Presa in carico / apertura scheda | Propone esami da valutare (ematochimici, indici di flogosi, funzione renale, lattato, urine, emocolture) con motivazione, fonte, azioni accetta/ignora/approfondisci |
| 3. Arrivo risultati e rivalutazione | Nuovi referti / aggiornamento parametri | **Alert** contestuale: quadro compatibile con sospetta infezione severa/sepsi; suggerisce rivalutazione priorità, accertamenti mancanti, verifica protocollo, monitoraggio |
| 4. Suggerimento percorso | Set minimo di dati aggiornati | Suggerisce di valutare l'attivazione del percorso aziendale sepsi, monitoraggio, terapia da protocollo, consulenza, OBI/ricovero |
| 5. Checklist e chiusura | Selezione destinazione finale | Checklist di completezza del verbale di PS |

Ogni suggerimento riporta **motivazione clinica sintetica**, **fonte documentale**
e le azioni **Accetta / Ignora / Approfondisci** (che apre la chat).

---

## Architettura

```
┌────────────────────────┐        HTTP/JSON        ┌────────────────────────────┐
│   Frontend (React)     │  ───────────────────►   │      Backend (FastAPI)     │
│                        │                         │                            │
│  RoleSelect / Header   │                         │  routers: patient,         │
│  PhaseStepper          │                         │           assistant, events│
│  PatientPanel          │                         │  services/assistant.py     │
│  SuggestionList (proatt)│                        │                            │
│  ChatPanel (convers.)  │                         │  ┌──────────────────────┐  │
│  EventControls         │                         │  │  LangGraph agent      │  │
│  Checklist / Timeline  │                         │  │  retrieve ─► suggest  │  │
└────────────────────────┘                         │  │           └► converse │  │
                                                    │  └──────────┬───────────┘  │
                                                    │             ▼              │
                                                    │   Azure OpenAI  |  mock    │
                                                    │   Knowledge base (RAG)     │
                                                    └────────────────────────────┘
```

**LangGraph** (`backend/app/graph/clinical_graph.py`) — un `StateGraph` con:
- `retrieve`: recupera dalla knowledge base validata le fonti pertinenti
  (grounding di ogni risposta);
- router → `suggest` (supporto proattivo, output strutturato di suggerimenti) o
  `converse` (supporto conversazionale).

Ogni nodo chiama Azure OpenAI quando disponibile e altrimenti applica regole
cliniche deterministiche (`graph/clinical_rules.py`), così la demo è coerente
anche offline.

La **knowledge base** (`backend/app/data/knowledge.py`) è un piccolo corpus di
snippet in stile linee-guida (Manuale di Triage, protocollo sepsi, bundle,
percorso diagnostico, criteri di destinazione, checklist) con un retriever
keyword-based. In produzione andrebbe sostituita da un indice RAG sui protocolli
aziendali reali.

Lo **stato paziente** è simulato in memoria (`backend/app/data/patient.py`): un
singolo caso (donna 78 anni, fragile, febbre/brividi, dolore addomino-lombare) che
evolve al ricevere gli eventi clinici.

---

## Avvio

### Prerequisiti
- Python 3.11+
- Node.js 18+

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # opzionale: inserire le credenziali Azure OpenAI
uvicorn app.main:app --reload --port 8000
```

- API docs (Swagger): http://localhost:8000/docs
- Health / modalità AI: http://localhost:8000/api/health

### Frontend

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

Il dev server di Vite fa da proxy per `/api` verso `http://localhost:8000`
(configurabile con `VITE_PROXY_TARGET`).

---

## Configurazione Azure OpenAI

Impostare in `backend/.env`:

```
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://<resource>.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-08-01-preview
AZURE_OPENAI_DEPLOYMENT=<nome-deployment-del-modello-chat>
```

Senza queste variabili il backend gira in **modalità mock** (badge "AI: mock
offline" nell'header). Con le variabili impostate il badge diventa
"AI: Azure OpenAI" e i suggerimenti/risposte sono generati dal modello,
mantenendo il grounding sulle fonti documentali.

---

## Struttura del progetto

```
backend/
  app/
    main.py                 # FastAPI app + CORS + health
    config.py               # settings (env / Azure)
    models.py               # modelli Pydantic condivisi
    data/
      knowledge.py          # knowledge base validata + retriever
      patient.py            # paziente simulato + eventi + store in-memory
    graph/
      clinical_graph.py     # StateGraph LangGraph (retrieve → suggest/converse)
      clinical_rules.py     # regole cliniche deterministiche (fallback/mock)
      llm.py                # client Azure OpenAI con fallback
      context.py            # serializzazione contesto paziente per i prompt
    services/assistant.py   # orchestrazione + gestione eventi
    routers/                # patient, assistant, events
frontend/
  src/
    App.jsx, store.jsx, api.js, constants.js
    components/             # RoleSelect, Header, PhaseStepper, PatientPanel,
                           # SuggestionList/Card, ChatPanel, EventControls,
                           # TriageForm, Checklist, Timeline
```

---

## Note e limiti (è una POC)

- Dati paziente e knowledge base sono **simulati**; nessuna integrazione con
  sistemi reali (Cartella Clinica di PS, LIS, ecc.).
- Stato in memoria: si azzera al riavvio del backend o con il pulsante
  **Reset demo**.
- Nessuna autenticazione reale: la selezione del ruolo è simulata.
- Il contenuto clinico è illustrativo e **non** costituisce indicazione medica.
