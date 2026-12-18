"""Create the Azure AI Search index and upload policy clauses.

The index vectorizes text with your Azure OpenAI embedding deployment (integrated vectorization),
so the app sends plain text queries. Run once per environment, and again when wordings change.

    python scripts/index_policy_clauses.py --wordings data/dummy/policy_wordings
Env: AZURE_SEARCH_ENDPOINT, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_EMBEDDING_DEPLOYMENT, AZURE_SEARCH_INDEX
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from claimpilot.retrieval import parse_wordings


def main() -> None:
    from azure.identity import DefaultAzureCredential
    from azure.search.documents import SearchClient
    from azure.search.documents.indexes import SearchIndexClient
    from azure.search.documents.indexes.models import (
        AzureOpenAIVectorizer,
        AzureOpenAIVectorizerParameters,
        HnswAlgorithmConfiguration,
        SearchableField,
        SearchField,
        SearchFieldDataType,
        SearchIndex,
        SimpleField,
        VectorSearch,
        VectorSearchProfile,
    )

    ap = argparse.ArgumentParser()
    ap.add_argument("--wordings", default="data/dummy/policy_wordings")
    ap.add_argument("--dimensions", type=int, default=1536, help="match your embedding model")
    args = ap.parse_args()

    cred = DefaultAzureCredential()
    endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]
    name = os.getenv("AZURE_SEARCH_INDEX", "policy-clauses")
    vectorizer = AzureOpenAIVectorizer(vectorizer_name="aoai", parameters=AzureOpenAIVectorizerParameters(
        resource_url=os.environ["AZURE_OPENAI_ENDPOINT"],
        deployment_name=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        model_name=os.getenv("AZURE_OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")))
    index = SearchIndex(
        name=name,
        fields=[
            SimpleField(name="id", type=SearchFieldDataType.String, key=True),
            SimpleField(name="clause_id", type=SearchFieldDataType.String, filterable=True),
            SimpleField(name="product", type=SearchFieldDataType.String, filterable=True),
            SearchableField(name="title", type=SearchFieldDataType.String),
            SearchableField(name="text", type=SearchFieldDataType.String),
            SearchField(name="text_vector", type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                        searchable=True, vector_search_dimensions=args.dimensions,
                        vector_search_profile_name="default"),
        ],
        vector_search=VectorSearch(
            algorithms=[HnswAlgorithmConfiguration(name="hnsw")],
            profiles=[VectorSearchProfile(name="default", algorithm_configuration_name="hnsw",
                                          vectorizer_name="aoai")],
            vectorizers=[vectorizer],
        ),
    )
    SearchIndexClient(endpoint, cred).create_or_update_index(index)

    # Embed documents with the same deployment so query and document vectors match.
    from azure.identity import get_bearer_token_provider
    from openai import AzureOpenAI
    aoai = AzureOpenAI(azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"], api_version="2024-10-21",
                       azure_ad_token_provider=get_bearer_token_provider(
                           cred, "https://cognitiveservices.azure.com/.default"))
    docs = []
    for product, clauses in parse_wordings(Path(args.wordings)).items():
        for c in clauses:
            vec = aoai.embeddings.create(model=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
                                         input=f"{c.title}. {c.text}").data[0].embedding
            docs.append({"id": c.clause_id.replace(".", "_"), "clause_id": c.clause_id, "product": product,
                         "title": c.title, "text": c.text, "text_vector": vec})
    SearchClient(endpoint, name, cred).upload_documents(docs)
    print(f"Indexed {len(docs)} clauses into {name}")


if __name__ == "__main__":
    main()
