# RAG Admin Pipeline - Development Phase

## Description
Pre-RAG admin pipeline for ingesting, processing, chunking, embedding, and upserting documents into a vector database. Built with LangGraph, FastAPI, and swappable tool architecture.

## Features (Development Phase)
- ✅ 5-node sequential pipeline (ingest → preprocess → chunk → embed → upsert)
- ✅ Swappable tools via factory pattern
- ✅ Configuration-driven tool selection
- ✅ Basic FastAPI interface
- ✅ Support for PDFs, images, JSON, web scraping
- ✅ Multiple embedding providers (OpenAI, HuggingFace)
- ✅ Vector DB support (Qdrant, Pinecone)

## Setup Instructions

### Prerequisites
- Python 3.10+
- Qdrant (Docker: `docker run -p 6333:6333 qdrant/qdrant`)
- OpenAI API key

### Installation
