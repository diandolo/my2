"""Mock validated documentary knowledge base.

Every assistant suggestion must be traceable to a validated document
(requirement: "riconducibili alla documentazione validata"). For the POC this
is a small in-memory corpus of guideline-style snippets with a naive keyword
retriever. In production this would be a proper RAG index over hospital
protocols, the Triage Manual, sepsis bundles, etc.
"""
from __future__ import annotations

from app.models import DocumentSource


class Document(DocumentSource):
    keywords: list[str]
    content: str


KNOWLEDGE_BASE: list[Document] = [
    Document(
        id="triage-manual",
        title="Manuale di Triage Intraospedaliero",
        reference="Manuale di Triage – criteri di attribuzione codice di priorità",
        keywords=[
            "triage", "codice", "priorità", "giallo", "febbre", "tachicardia",
            "parametri", "vitali", "pressione", "sintomi",
        ],
        content=(
            "L'attribuzione del codice di priorità considera parametri vitali "
            "alterati (febbre elevata, tachicardia, pressione borderline) e "
            "sintomi sistemici. Un quadro febbrile con tachicardia e segni di "
            "compromissione dello stato generale in paziente fragile orienta "
            "verso un codice di priorità elevato (es. codice giallo) da "
            "valutare e confermare da parte dell'operatore."
        ),
    ),
    Document(
        id="sepsis-screening",
        title="Protocollo Aziendale Sepsi – Screening precoce",
        reference="Percorso aziendale sospetta infezione severa/sepsi – criteri di screening",
        keywords=[
            "sepsi", "sepsis", "infezione", "severa", "qsofa", "sofa", "lattato",
            "flogosi", "screening", "shock", "protocollo", "bundle",
        ],
        content=(
            "Lo screening precoce della sepsi si basa sul sospetto di infezione "
            "associato a segni di disfunzione d'organo. Elementi di allarme: "
            "alterazione dello stato di coscienza, frequenza respiratoria "
            "elevata, pressione arteriosa sistolica ridotta (qSOFA), lattato "
            "aumentato, indici di flogosi elevati. In presenza di questi "
            "elementi valutare l'attivazione del percorso aziendale dedicato e "
            "il monitoraggio ravvicinato."
        ),
    ),
    Document(
        id="sepsis-bundle",
        title="Sepsis Six / Bundle di trattamento precoce",
        reference="Bundle di gestione precoce della sepsi (prime ore)",
        keywords=[
            "bundle", "emocolture", "antibiotico", "fluidi", "lattato",
            "ossigeno", "diuresi", "terapia", "sepsi", "monitoraggio",
        ],
        content=(
            "Il bundle di trattamento precoce prevede: emocolture prima "
            "dell'antibiotico, avvio di antibioticoterapia empirica ad ampio "
            "spettro, misurazione del lattato, somministrazione di fluidi nei "
            "quadri di ipoperfusione, ossigenoterapia se necessaria e "
            "monitoraggio della diuresi. Rappresenta un supporto alla "
            "decisione, che resta in capo al medico."
        ),
    ),
    Document(
        id="infective-workup",
        title="Percorso diagnostico paziente con sospetto focus infettivo",
        reference="Accertamenti di primo livello nel sospetto infettivo in PS",
        keywords=[
            "esami", "ematochimici", "emocromo", "flogosi", "pcr",
            "procalcitonina", "funzionalità", "renale", "creatinina", "lattato",
            "urine", "urinocoltura", "accertamenti", "diagnostici", "emocolture",
        ],
        content=(
            "Nel sospetto di focus infettivo gli accertamenti di primo livello "
            "includono: emocromo con formula, indici di flogosi (PCR, "
            "procalcitonina), funzionalità renale ed elettroliti, lattato, "
            "esame urine con urinocoltura ed emocolture. La scelta è orientata "
            "dal sospetto clinico e dai focolai probabili (es. urinario, "
            "addominale)."
        ),
    ),
    Document(
        id="reassessment-protocol",
        title="Rivalutazione clinica e monitoraggio in PS",
        reference="Criteri di rivalutazione della priorità e monitoraggio in Pronto Soccorso",
        keywords=[
            "rivalutazione", "monitoraggio", "priorità", "peggioramento",
            "referti", "parametri", "aggiornamento", "alert", "evolutivo",
        ],
        content=(
            "Alla disponibilità di nuovi referti o all'aggiornamento dei "
            "parametri vitali è indicata la rivalutazione del paziente: "
            "riconsiderare la priorità assistenziale, completare gli "
            "accertamenti mancanti, verificare l'attivazione di eventuali "
            "protocolli dedicati e intensificare il monitoraggio se il quadro "
            "è potenzialmente evolutivo."
        ),
    ),
    Document(
        id="disposition-obi",
        title="Criteri di destinazione: OBI, ricovero, consulenza",
        reference="Criteri di appropriatezza della destinazione del paziente in PS",
        keywords=[
            "obi", "osservazione", "ricovero", "consulenza", "specialistica",
            "trasferimento", "destinazione", "dimissione", "percorso",
        ],
        content=(
            "La destinazione del paziente (OBI, ricovero, consulenza "
            "specialistica, dimissione protetta) è definita in base alla "
            "stabilità clinica, alla risposta al trattamento, alla necessità di "
            "monitoraggio e al sospetto diagnostico. Nei quadri infettivi "
            "potenzialmente evolutivi è privilegiata l'osservazione ravvicinata."
        ),
    ),
    Document(
        id="closure-checklist",
        title="Checklist di completezza del verbale di PS",
        reference="Elementi minimi per la chiusura del caso in Pronto Soccorso",
        keywords=[
            "checklist", "chiusura", "verbale", "dimissione", "follow-up",
            "diagnosi", "completezza", "allarme", "esiti",
        ],
        content=(
            "Prima della chiusura del caso verificare: diagnosi o sospetto "
            "diagnostico, parametri vitali aggiornati, principali esiti degli "
            "esami, terapia somministrata, risposta clinica, consulenze, "
            "motivazione della destinazione, indicazioni di follow-up e segnali "
            "di allarme da comunicare al paziente in caso di dimissione."
        ),
    ),
]


def retrieve(query: str, limit: int = 3) -> list[Document]:
    """Very small keyword-overlap retriever over the mock knowledge base."""
    q = query.lower()
    scored: list[tuple[int, Document]] = []
    for doc in KNOWLEDGE_BASE:
        score = sum(1 for kw in doc.keywords if kw in q)
        # light boost if title words appear in the query
        score += sum(1 for w in doc.title.lower().split() if len(w) > 4 and w in q)
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda t: t[0], reverse=True)
    if not scored:
        return KNOWLEDGE_BASE[:limit]
    return [doc for _, doc in scored[:limit]]


def as_source(doc: Document) -> DocumentSource:
    return DocumentSource(id=doc.id, title=doc.title, reference=doc.reference)


def get_document(doc_id: str) -> Document | None:
    return next((d for d in KNOWLEDGE_BASE if d.id == doc_id), None)
