"""Paquet rag : charge .env avant tout module, pour que CHROMA_DIR, EMB_MODEL et RAG_SEUIL soient lus.

python-dotenv fait partie des dépendances du RAG (requirements-rag.txt) ; sans lui, les variables
d'environnement de la session restent lues, et l'API de planification démarre quand même.
"""
try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - installation sans le RAG
    pass
else:
    load_dotenv()
