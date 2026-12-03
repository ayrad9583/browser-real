import os
import gradio as gr
from nexus.engine import SearchEngine

DATA_DIR = os.environ.get("NEXUS_DATA_DIR", "data")
engine = SearchEngine(DATA_DIR)

def search(query, limit):
    query = (query or "").strip()
    if not query:
        return "Écris quelques mots pour lancer une recherche.", []
    results = engine.search(query, int(limit))
    if not results:
        return "Aucun résultat dans l'index NEXUS pour le moment. Lance une exploration de sites ci-dessous.", []
    lines = []
    for i, item in enumerate(results, 1):
        lines.append(f"### {i}. [{item['title']}]({item['url']})\n{item['snippet']}\n")
    return "\n".join(lines), [[r["title"], r["url"], r["score"]] for r in results]

def crawl(urls, max_pages):
    entries = [u.strip() for u in (urls or "").splitlines() if u.strip()]
    if not entries:
        return "Ajoute au moins une adresse de site (une par ligne)."
    try:
        count, messages = engine.crawl_seeds(entries, int(max_pages))
        return f"Exploration terminée : {count} page(s) ajoutée(s) ou mise(s) à jour.\n" + "\n".join(messages)
    except Exception as exc:
        return f"Exploration interrompue : {type(exc).__name__}: {exc}"

def stats():
    return engine.stats()

with gr.Blocks(title="NEXUS SEARCH", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# NEXUS SEARCH\n### Recherche indépendante — version 1\nNEXUS recherche uniquement dans son propre index. Il ne transmet pas les requêtes à Google, Bing ou à un autre moteur.")
    with gr.Row():
        query = gr.Textbox(label="Rechercher", placeholder="Ex. histoire des océans", scale=5)
        limit = gr.Slider(5, 20, value=10, step=1, label="Résultats")
    search_btn = gr.Button("Rechercher", variant="primary")
    answer = gr.Markdown()
    table = gr.Dataframe(headers=["Titre", "Adresse", "Score"], interactive=False, label="Résultats")
    search_btn.click(search, [query, limit], [answer, table])
    query.submit(search, [query, limit], [answer, table])
    gr.Markdown("""---
## Accès rapide aux services
Ouvre les services officiels dans un nouvel onglet. Ces raccourcis ne nécessitent aucune clé API et ne contournent pas les règles du réseau.

| Service | Accès |
|---|---|
| Claude | [Ouvrir Claude](https://claude.ai/) |
| Grok | [Ouvrir Grok](https://grok.com/) |
| ChatGPT | [Ouvrir ChatGPT](https://chatgpt.com/) |
| Discord | [Ouvrir Discord](https://discord.com/app/) |

**À propos du réseau :** NEXUS ne nécessite pas de VPN pour fonctionner sur un réseau qui autorise son adresse Render. Il ne désactive pas et ne contourne pas CIRA ou les filtres réseau. Si un service est bloqué par l'administrateur du réseau, il restera inaccessible depuis ce réseau.
""")
    gr.Markdown("---\n## Ajouter des sites à l'index NEXUS\nPour démarrer, donne des pages publiques. Le robot respecte `robots.txt`, limite son exploration au domaine de départ et ralentit ses requêtes.")
    seeds = gr.Textbox(lines=4, label="Adresses de départ (une par ligne)", placeholder="https://example.org\nhttps://www.python.org")
    max_pages = gr.Slider(1, 30, value=10, step=1, label="Nombre maximal de pages")
    crawl_btn = gr.Button("Explorer et indexer")
    crawl_status = gr.Textbox(label="Rapport du robot", lines=6, interactive=False)
    crawl_btn.click(crawl, [seeds, max_pages], crawl_status)
    gr.Markdown("## État de l'index")
    stats_box = gr.Textbox(value=stats, label="Pages indexées", interactive=False)
    refresh = gr.Button("Actualiser")
    refresh.click(stats, outputs=stats_box)
    gr.Markdown("---\n**Confidentialité :** NEXUS ne stocke pas les recherches soumises. Les sites explorés et leurs extraits sont conservés dans la base locale du serveur. L'hébergeur peut toutefois conserver des journaux techniques.")

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", "7860")))
