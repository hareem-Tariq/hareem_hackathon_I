import os
import re
import logging
import tiktoken
from typing import List, Dict, Any
from pathlib import Path
from dataclasses import dataclass

import markdown
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

@dataclass
class Document:
    content: str
    metadata: Dict[str, Any]
    source: str

@dataclass
class Chunk:
    content: str
    metadata: Dict[str, Any]
    chunk_id: str

class DocumentProcessor:
    def __init__(self, max_tokens_per_chunk: int = 500, chunk_overlap: int = 50):
        self.max_tokens_per_chunk = max_tokens_per_chunk
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")
        
    def load_markdown_files(self, docs_path: str) -> List[Document]:
        """Load all markdown files from the Docusaurus docs directory"""
        documents = []
        docs_dir = Path(docs_path)
        
        if not docs_dir.exists():
            logger.error(f"Docs directory does not exist: {docs_path}")
            return documents
            
        # Recursively find all markdown files
        for md_file in docs_dir.rglob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract frontmatter and content
                frontmatter, main_content = self._parse_frontmatter(content)
                
                # Get relative path from docs directory
                relative_path = md_file.relative_to(docs_dir)
                
                metadata = {
                    "file_path": str(relative_path),
                    "file_name": md_file.name,
                    "chapter": self._extract_chapter(str(relative_path)),
                    **frontmatter
                }
                
                documents.append(Document(
                    content=main_content,
                    metadata=metadata,
                    source=str(md_file)
                ))
                
                logger.info(f"Loaded document: {relative_path}")
                
            except Exception as e:
                logger.error(f"Error loading {md_file}: {e}")
                
        return documents
    
    def _parse_frontmatter(self, content: str) -> tuple[Dict[str, Any], str]:
        """Parse frontmatter from markdown content"""
        frontmatter = {}
        
        if content.startswith('---'):
            try:
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    frontmatter_text = parts[1].strip()
                    main_content = parts[2].strip()
                    
                    # Simple YAML parsing for common frontmatter fields
                    for line in frontmatter_text.split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            frontmatter[key.strip()] = value.strip().strip('"\'')
                else:
                    main_content = content
            except:
                main_content = content
        else:
            main_content = content
            
        return frontmatter, main_content
    
    def _extract_chapter(self, file_path: str) -> str:
        """Extract chapter information from file path"""
        path_parts = Path(file_path).parts
        for part in path_parts:
            if part.startswith('chapter-'):
                return part
        return "intro"
    
    def chunk_documents(self, documents: List[Document]) -> List[Chunk]:
        """Chunk documents into smaller pieces for better retrieval"""
        chunks = []
        
        for doc in documents:
            doc_chunks = self._chunk_document(doc)
            chunks.extend(doc_chunks)
            
        logger.info(f"Created {len(chunks)} chunks from {len(documents)} documents")
        return chunks
    
    def _chunk_document(self, document: Document) -> List[Chunk]:
        """Chunk a single document into smaller pieces"""
        # Convert markdown to plain text for better chunking
        html = markdown.markdown(document.content)
        soup = BeautifulSoup(html, 'html.parser')
        plain_text = soup.get_text()
        
        # Split by paragraphs first
        paragraphs = [p.strip() for p in plain_text.split('\n\n') if p.strip()]
        
        chunks = []
        current_chunk = ""
        current_tokens = 0
        
        for paragraph in paragraphs:
            paragraph_tokens = len(self.encoding.encode(paragraph))
            
            # If adding this paragraph would exceed the limit, save current chunk
            if current_tokens + paragraph_tokens > self.max_tokens_per_chunk and current_chunk:
                chunk_id = f"{document.metadata['file_path']}#{len(chunks)}"
                chunks.append(Chunk(
                    content=current_chunk.strip(),
                    metadata={
                        **document.metadata,
                        "chunk_id": chunk_id,
                        "chunk_index": len(chunks)
                    },
                    chunk_id=chunk_id
                ))
                
                # Start new chunk with overlap
                if self.chunk_overlap > 0:
                    overlap_text = self._get_overlap_text(current_chunk, self.chunk_overlap)
                    current_chunk = overlap_text + "\n\n" + paragraph
                    current_tokens = len(self.encoding.encode(current_chunk))
                else:
                    current_chunk = paragraph
                    current_tokens = paragraph_tokens
            else:
                if current_chunk:
                    current_chunk += "\n\n" + paragraph
                else:
                    current_chunk = paragraph
                current_tokens += paragraph_tokens
        
        # Add the final chunk
        if current_chunk:
            chunk_id = f"{document.metadata['file_path']}#{len(chunks)}"
            chunks.append(Chunk(
                content=current_chunk.strip(),
                metadata={
                    **document.metadata,
                    "chunk_id": chunk_id,
                    "chunk_index": len(chunks)
                },
                chunk_id=chunk_id
            ))
        
        return chunks
    
    def _get_overlap_text(self, text: str, overlap_tokens: int) -> str:
        """Get the last N tokens from text for overlap"""
        tokens = self.encoding.encode(text)
        if len(tokens) <= overlap_tokens:
            return text
        
        overlap_token_ids = tokens[-overlap_tokens:]
        return self.encoding.decode(overlap_token_ids)