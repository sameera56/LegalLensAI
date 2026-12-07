# LegalLens AI Project Architecture

## Overview
LegalLens AI is a legal intelligence platform designed to process legal documents, extract legal knowledge, find semantically relevant precedents, compare judgments, and answer grounded questions with citations.

## Core layers
1. Presentation layer
   - React dashboard and legal research UI
2. API layer
   - FastAPI routes for auth, document upload, search, comparison, and AI chat
3. Domain services
   - document extraction, chunking, legal metadata extraction, precedent retrieval, comparison logic
4. Data layer
   - PostgreSQL for relational data, vector database for embeddings and semantic retrieval
5. AI layer
   - extraction, summarization, retrieval, ranking, and answer generation based on evidence

## Legal requirements
- Ground every important answer in available sources
- Clearly distinguish verified information, AI interpretation, and missing data
- Never present AI claims as legal advice

## Key flows
- Upload judgment
- Extract text and metadata
- Create legal summary and entity map
- Generate timeline
- Store chunks and embeddings
- Run hybrid search for similar cases
- Rank precedent relevance and explain the score
- Answer user questions with citations
