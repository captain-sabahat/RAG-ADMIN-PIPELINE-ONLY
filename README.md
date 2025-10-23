# RAG Admin Pipeline - Development Phase
# Project overview & setup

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



------------------------------------
# costing and configuration to handle the pipeline

# Example resource configuration
services:
  fastapi:
    deploy:
      resources:
        limits:
          cpus: "4"
          memory: 16G
        reservations:
          cpus: "2"
          memory: 8G
  
  monitoring_stack:  # VictoriaMetrics + Langfuse on single t3.small
    deploy:
      resources:
        limits:
          cpus: "1"
          memory: 2G
        reservations:
          cpus: "0.5"
          memory: 1G

# config/cost_optimization/resource_limits.yaml
cost_optimization:
  monitoring:
    enabled: true
    budget_monthly_usd: 20
    auto_disable_on_budget_exceeded: true
    
  async_settings:
    max_concurrent_embeddings: 10
    batch_size: 100
    enable_connection_pooling: true
    
  api_quotas:
    embedding_api:
      max_tokens_per_day: 10_000_000
      alert_threshold: 8_000_000
