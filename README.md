# AI Shopping Assistant with RAG Framework

This project implements a Retrieval-Augmented Generation (RAG) framework for a shopping assistant that recommends products from a CSV file using Ollama for the LLM component.

## Project Structure

- `product.csv` - Sample product database
- `data_processor.py` - Handles loading and processing product data, creating embeddings, and searching
- `ollama_client.py` - Client for interacting with Ollama LLM
- `shopping_assistant.py` - Main shopping assistant class that combines data processing and LLM
- `app.py` - Streamlit web interface for the shopping assistant
- `requirements.txt` - Required Python packages

## Prerequisites

1. Python 3.8 or higher
2. [Ollama](https://ollama.ai/) installed and running on your machine
3. A model pulled in Ollama (e.g., llama2, mistral, gemma, phi)

## Installation

1. Install the required packages:

```bash
pip install -r requirements.txt
```

2. Make sure Ollama is running on your machine:

```bash
ollama run llama2
```

(You can exit this after confirming it works, as the app will connect to the Ollama server)

## Usage

1. Start the Streamlit app:

```bash
streamlit run app.py
```

2. Open your browser and navigate to the URL shown in the terminal (usually http://localhost:8501)

3. Interact with the shopping assistant by typing your product queries

## How It Works

1. **Data Processing**: The system loads product data from a CSV file and creates embeddings for each product using sentence-transformers.

2. **Vector Search**: When a user makes a query, the system finds the most semantically similar products using FAISS.

3. **LLM Integration**: The relevant products are sent to Ollama along with the user query to generate a helpful, conversational response.

4. **Web Interface**: A user-friendly Streamlit interface allows for easy interaction with the shopping assistant.

## Customization

- Add more products to `product.csv` to expand the product catalog
- Modify the system prompt in `shopping_assistant.py` to change the assistant's personality
- Select different Ollama models from the sidebar in the web interface
