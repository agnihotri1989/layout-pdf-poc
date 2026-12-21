import os
from typing import Literal
from dotenv import load_dotenv
from google import genai
from google.genai import types
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PayloadSchemaType,
    PointStruct,
    VectorParams,
)

from layout_pdf_poc.schemas import BlockType, LayoutBlock, SearchHit
load_dotenv()

COLLECTION_NAME = "layout_pdf_blocks"
EMBED_MODEL = "gemini-embedding-001"
EMBED_DIM = 768

class QdrantLayoutStore:
    def __init__(self) -> None:
        # yahan gemini client banega communicate karne ke liye
        self._genai = genai.Client()
        # yahan Qdrant client
        self._qdrant = QdrantClient(
            url=os.environ["QDRANT_URL"],
            api_key=os.environ["QDRANT_API_KEY"],
        )
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        if not self._qdrant.collection_exists(COLLECTION_NAME):
            self._qdrant.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=EMBED_DIM, distance=Distance.COSINE),
            )
            # Filterable payload index taaki Qdrant Cloud par block_type filter fast chale
            self._qdrant.create_payload_index(
                collection_name=COLLECTION_NAME,
                field_name="block_type",
                field_schema=PayloadSchemaType.KEYWORD,
            )

    def _embed(self, text: str, task_type: Literal["RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"]) -> list[float]:
        res = self._genai.models.embed_content(
            model=EMBED_MODEL,
            contents=text,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBED_DIM,
            ),
        )
        return list(res.embeddings[0].values)

    def index_blocks(self, blocks: list[LayoutBlock]) -> None:
        points: list[PointStruct] = []
        for idx, block in enumerate(blocks, start=1):
            # Section title + content ko saath embed karne se table/chart search accuracy badhti hai
            text_to_embed = f"[{block.block_type.upper()}] {block.section_title}\n{block.content_markdown}"
            vector = self._embed(text_to_embed, task_type="RETRIEVAL_DOCUMENT")
            points.append(
                PointStruct(id=idx, vector=vector, payload=block.model_dump()) # yahan model_dump se LayoutBlock dictionary mein convert ho jaayegi
            )
        self._qdrant.upsert(collection_name=COLLECTION_NAME, points=points)

    def search(
        self, query: str, block_type: BlockType | None = None, top_k: int = 2
    ) -> list[SearchHit]:
        query_vec = self._embed(query, task_type="RETRIEVAL_QUERY")

        query_filter = None
        if block_type:
            query_filter = Filter(
                must=[FieldCondition(key="block_type", match=MatchValue(value=block_type))]
            )

        response = self._qdrant.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vec,
            query_filter=query_filter,
            limit=top_k,
        )

        return [
            SearchHit(
                score=round(float(hit.score), 4),
                block_type=hit.payload["block_type"],
                section_title=hit.payload["section_title"],
                content_markdown=hit.payload["content_markdown"],
            )
            for hit in response.points
        ]

    

