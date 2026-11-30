# AI-Powered Multi-Platform Prospect Discovery API

A FastAPI service that accepts natural-language prospect discovery queries, understands target audience and location intent using an LLM (Groq), searches across multiple public platforms, extracts and validates publicly available contact details (email, phone, WhatsApp), filters for relevance, and consolidates duplicate profiles into a structured JSON response.

## Features

- **Natural Language Query Understanding**: Parses audience, interest, city, state, country, and target type (`individual` vs `business`) using Groq LLM with a deterministic fallback.
- **Multi-Platform Discovery**: Modular platform adapters for **Google**, **LinkedIn**, **X**, **YouTube**, **Instagram**, **Facebook**, **Threads**, and **WhatsApp** (`wa.me`).
- **Public Contact Extraction & Validation**: Extracts and validates public email addresses (`mailto:`), phone numbers (`tel:`), and WhatsApp links (`https://wa.me/...`).
- **Duplicate Detection & Consolidation**: Merges profiles belonging to the same individual/business using normalized names, shared handles, and email signals.
- **Relevance Filtering**: Scores and filters results against extracted interest, keywords, and location.
- **Graceful Degradation & Caching**: Per-platform error isolation, TTL caching for search results, and query-intent caching.

## Project Structure

```text
├── app/
│   ├── main.py                  # FastAPI app & POST /prospect-discovery endpoint
│   ├── config.py                # Pydantic settings from .env
│   ├── schemas.py               # Request/response & internal Pydantic models
│   ├── platforms/               # Modular platform discovery adapters
│   ├── services/                # LLM, query, search, extraction, relevance & deduplication
│   └── utils/                   # Validators & normalizers
├── tests/
│   └── test_prospect_discovery.py
├── .env.example
├── requirements.txt
└── README.md
```

## Setup & Execution

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Add your GROQ_API_KEY in .env
   ```

3. **Run the API server**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 4000 --reload
   ```

4. **Run unit tests**:
   ```bash
   python -m pytest -v
   ```

5. **Interactive API Docs**:
   Open `http://localhost:4000/docs`

## Sample Request & Response

**Request:**
```bash
curl -X POST http://localhost:4000/prospect-discovery \
  -H "Content-Type: application/json" \
  -d '{"query": "Startup founders in London UK"}'
```

**Response (abbreviated):**
```json
{
  "success": true,
  "query": "Startup founders in London UK",
  "total_prospects": 21,
  "prospects": [
    {
      "name": "Rare Founders",
      "location": "London UK",
      "social_link": [
        {
          "platform": "Instagram",
          "link": "https://www.instagram.com/rarefounders/"
        },
        {
          "platform": "Email",
          "link": "mailto:thelondonfounder@gmail.com"
        }
      ]
    }
  ]
}
```

## Platform Limitations

- Social platforms (LinkedIn, Instagram, Facebook, X, Threads) restrict unauthenticated direct scraping. This service uses authorized public web search (`ddgs`) to discover publicly indexed profiles and snippets without bypassing authentication or accessing private data.

---

## LLM Platform & Model Research (Cost, Speed & Accuracy)

### A. LLM Platform Comparison

| Criteria | OpenAI (`gpt-4o-mini`) | Google Gemini (`gemini-2.5-flash`) | Anthropic (`claude-3-5-haiku`) | Groq (`llama-3.1-8b-instant` / `llama-3.3-70b-versatile`) |
|---|---|---|---|---|
| **API Cost (per 1M tokens)** | \$0.15 input / \$0.60 output | \$0.15 input / \$0.60 output | \$0.80 input / \$4.00 output | ~\$0.05–\$0.59 input / \$0.08–\$0.79 output |
| **Response Speed (est.)** | Fast (~0.6–1.2s) | Very Fast (~0.4–0.9s) | Fast (~0.8–1.5s) | Ultra-Fast (~0.2–0.5s) |
| **Accuracy** | High for structured extraction | High for structured extraction | Very High | High (70B) / Good (8B) |
| **Context Window** | 128K | 1M | 200K | 128K |
| **JSON Support** | Native `json_object` / Structured Outputs | Native JSON Schema | Tool-use / JSON mode | Native `json_object` |
| **Recommendation** | Strong general choice | Best for large-context batching | Overkill cost for query parsing | **Best for low-latency, low-cost intent parsing** |

### B. Cost Optimization Strategies

1. **Query Intent Caching**: Cache parsed `QueryIntent` objects in memory so repeated queries incur zero LLM cost.
2. **Deterministic Validation & Scoring**: Use regex for email/phone/WhatsApp extraction and deterministic keyword/location scoring instead of LLM calls per profile.
3. **Compact Prompts**: Keep system prompts under 150 tokens and request strict JSON output.
4. **Tiered Models**: Use smaller/faster models (`llama-3.1-8b-instant` or `gemini-2.5-flash`) for query parsing, reserving larger models only for complex disambiguation if needed.

### C. Final LLM Recommendation

- **Recommended Provider & Model**: **Groq (`llama-3.1-8b-instant`)** for query parsing, with **`llama-3.3-70b-versatile`** or **Google `gemini-2.5-flash`** as fallback.
- **Estimated Token Usage per Request**: ~180 input tokens, ~90 output tokens.
- **Estimated Cost per Discovery Request**: ~\$0.00002 (less than 0.01 cents).
- **Expected Response Time**: ~0.2–0.5 seconds for intent parsing.
