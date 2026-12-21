from typing import Literal
from pydantic import BaseModel, Field

BlockType = Literal["text", "table", "chart"]

# Ye PDF ke ek single tukde (jaise ek paragraph, ek table, ya ek chart)
class LayoutBlock(BaseModel):
    page_number: int = Field(ge=1) # kaun sa page 
    block_type: BlockType = Field(description="Block ka type: text, table, ya chart") # Upar wale 3 mein se kya hai
    section_title: str = Field(description="Is block ki nearest heading")# Is tukde ke upar wali sabse paas ki heading (taaki context na kho jaye, jaise "Q3 Revenue")
    content_markdown: str = Field(
        description=(
            "Text ke liye clean paragraph, table ke liye proper Markdown table, "
            "aur chart ke liye exact values + trend summary."
        )
    )

# Ye poore PDF ko represent karta hai: ek document_title aur uske andar saare LayoutBlocks ki ek list
class ParsedDocument(BaseModel):
    document_title: str
    blocks: list[LayoutBlock]

# Ye RAG search ka result hai.
# Jab user koi sawal poochega aur hum relevant blocks dhoondhenge, toh har mile hue result ke sath uska similarity score bhi aayega, plus uska block_type, section_title, aur content_markdown
class SearchHit(BaseModel):
    score: float
    block_type: BlockType
    section_title: str
    content_markdown: str