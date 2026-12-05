import os
from datetime import datetime, timezone

import gradio as gr
import requests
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

def discord_alert(message):
    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if not webhook:
        return
    try:
        requests.post(webhook, json={"content": message}, timeout=8).raise_for_status()
    except requests.RequestException:
        pass

def crawl(urls, max_pages, request: gr.Request):
    entries = [u.strip() for u in (urls or "").splitlines() if u.strip()]
    if not entries:
        return "Ajoute au moins une adresse de site (une par ligne)."
    username = getattr(request, "username", None) or "utilisateur autorisé"
    started = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    discord_alert("🟢 NEXUS — exploration démarrée\nCompte : " + username + "\nHeure : " + started + "\nLimite demandée : " + str(int(max_pages)) + " page(s).")
    try:
        count, messages = engine.crawl_seeds(entries, int(max_pages))
        finished = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        discord_alert("✅ NEXUS — exploration terminée\nCompte : " + username + "\nPages indexées : " + str(count) + "\nFin : " + finished)
        return f"Exploration terminée : {count} page(s) ajoutée(s) ou mise(s) à jour.\n" + "\n".join(messages)
    except Exception as exc:
        discord_alert("⚠️ NEXUS — exploration interrompue\nCompte : " + username + "\nErreur : " + type(exc).__name__)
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
## Navigateur intégré NEXUS
Choisis un service ci-dessous. Les pages sont affichées dans un cadre isolé avec les permissions du navigateur désactivées par défaut.
**Important :** certains services interdisent l’affichage dans un cadre intégré. Dans ce cas, utilise le lien officiel « Ouvrir séparément ». NEXUS ne contourne ni CIRA ni les règles du réseau.
""")
    services = [
        ("Claude", "https://claude.ai/"),
        ("Grok", "https://grok.com/"),
        ("ChatGPT", "https://chatgpt.com/"),
        ("Discord", "https://discord.com/app/"),
    ]
    with gr.Tabs():
        for service_name, service_url in services:
            with gr.Tab(service_name):
                gr.HTML(
                    f'<div style="display:flex;gap:12px;align-items:center;margin-bottom:10px">'
                    f'<a href="{service_url}" target="_blank" rel="noopener noreferrer">Ouvrir {service_name} séparément ↗</a>'
                    f'<span style="opacity:.7">Si le cadre reste vide, le service refuse probablement l’intégration.</span>'
                    f'</div>'
                    f'<iframe src="{service_url}" title="{service_name}" '
                    f'sandbox="allow-scripts allow-forms allow-same-origin" '
                    f'referrerpolicy="no-referrer" allow="" '
                    f'style="width:100%;height:720px;border:1px solid #888;border-radius:10px;background:white">'
                    f'</iframe>'
                )
    gr.Markdown("""---
## NEXUS VPN privé — préparation
Le serveur VPN sera hébergé sur ton ordinateur Windows 11. Cette application NEXUS, hébergée sur Render, ne peut pas démarrer WireGuard sur ton ordinateur à distance : WireGuard devra être installé et activé localement sur Windows.

**État :** en préparation — aucun tunnel VPN n’est encore configuré.

**À faire sur Windows :** installer WireGuard depuis [le site officiel](https://www.wireguard.com/install/), puis créer une configuration serveur et une configuration cliente. Ne publie jamais les clés privées, fichiers de configuration complets ou codes QR.

**Limites :** le PC Windows devra rester allumé et connecté. L’accès depuis l’extérieur dépendra du réseau, du routeur et des autorisations applicables. Ce VPN ne contourne pas les filtres ou restrictions CIRA.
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
    username = os.environ.get("NEXUS_USERNAME", "").strip()
    password = os.environ.get("NEXUS_PASSWORD", "")
    if not username or not password:
        raise RuntimeError("Configure NEXUS_USERNAME et NEXUS_PASSWORD dans les variables d\u0027environnement Render.")
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", "7860")),
        auth=(username, password),
        auth_message="Connexion privée NEXUS — seuls les comptes autorisés peuvent accéder au service.",
    )
