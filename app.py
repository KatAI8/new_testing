import streamlit as st
import os
import pandas as pd
import json
from shopping_assistant import ShoppingAssistant
from ollama_client import OllamaClient
from data_processor import ProductDataProcessor

# Set page configuration
st.set_page_config(
    page_title="AI Shopping Assistant",
    page_icon="🛒",
    layout="wide"
)

# CSS for product cards
st.markdown("""
<style>
.product-card {
    border: 1px solid #ddd;
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 20px;
    box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    transition: transform 0.3s;
}
.product-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 6px 12px rgba(0,0,0,0.15);
}
.product-image {
    width: 100%;
    height: 200px;
    object-fit: cover;
    border-radius: 5px;
    margin-bottom: 10px;
}
.product-title {
    font-weight: bold;
    font-size: 1.2em;
    margin-bottom: 5px;
}
.product-price {
    color: #e63946;
    font-weight: bold;
    font-size: 1.1em;
    margin-bottom: 5px;
}
.product-rating {
    color: #fca311;
    margin-bottom: 5px;
}
.product-category {
    background-color: #e9ecef;
    padding: 3px 8px;
    border-radius: 10px;
    font-size: 0.8em;
    display: inline-block;
    margin-bottom: 10px;
}
.product-stock {
    color: #2a9d8f;
    font-size: 0.9em;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state variables
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'products' not in st.session_state:
    st.session_state.products = []

# App title and description
st.title("🛒 AI Shopping Assistant")
st.markdown("""
This AI shopping assistant helps you find products based on your needs.
Simply describe what you're looking for, and the assistant will recommend products from our catalog.
""")

# Sidebar for configuration
st.sidebar.header("Configuration")

# Ollama model selection
ollama_model = st.sidebar.selectbox(
    "Select Ollama Model",
    ["llama3.2-vision", "deepseek-r1:14b", "gemma3:27b", "gemma3:12b"],
    index=0
)

# Number of recommendations
num_recommendations = st.sidebar.slider(
    "Number of Recommendations",
    min_value=1,
    max_value=10,
    value=5
)

# Load product data and initialize assistant
if 'assistant' not in st.session_state:
    try:
        # Initialize data processor with transformed product data
        data_processor = ProductDataProcessor()
        data_processor.load_data('transformed_products_20250805_165617.csv')
        data_processor.build_faiss_index()
        
        # Initialize Ollama client
        ollama_client = OllamaClient(model=ollama_model)
        
        # Initialize shopping assistant
        assistant = ShoppingAssistant(data_processor, ollama_client)
        st.session_state.assistant = assistant
        st.sidebar.success("Shopping Assistant loaded successfully!")
    except Exception as e:
        st.sidebar.error(f"Error loading Shopping Assistant: {str(e)}")
        st.stop()

# Function to display product cards
def display_product_cards(products):
    # Display a message if no products are available
    if not products:
        st.info("No products found for your query. Try a different search!")
        return
        
    # Sort products by relevance score if available
    if 'relevance_score' in products[0]:
        sorted_products = sorted(products, key=lambda x: x.get('relevance_score', 0), reverse=True)
    else:
        sorted_products = products
    
    # Display products in columns
    cols = st.columns(3)  # Display 3 products per row
    for i, product in enumerate(sorted_products):
        with cols[i % 3]:
            # Get relevance score if available
            relevance = product.get('relevance_score', 0)
            relevance_display = f" - Relevance: {relevance:.2f}" if relevance > 0 else ""
            
            # Extract description details if in JSON format
            description_display = product.get('description', '')
            if isinstance(description_display, str) and description_display.startswith('[{'):
                try:
                    import json
                    desc_json = json.loads(description_display.replace("'", '"'))
                    desc_text = ""
                    # Extract product details from JSON
                    for item in desc_json:
                        if 'Product Details' in item:
                            desc_text = item['Product Details']
                            break
                    if not desc_text and len(desc_json) > 0:
                        # Use first item if no product details found
                        for key, value in desc_json[0].items():
                            desc_text = value
                            break
                    description_display = desc_text
                except:
                    pass
            
            # Truncate description if too long
            if len(str(description_display)) > 150:
                description_display = str(description_display)[:150] + "..."
                
            # Get size information
            size_info = product.get('size', '')
            
            st.markdown(f"""
            <div class="product-card">
                <img src="{product.get('image_url', '')}" class="product-image">
                <div class="product-title">{product.get('name', '')}</div>
                <div class="product-price">${product.get('price', '')}</div>
                <div class="product-category">{product.get('category', '')}</div>
                <div class="product-color">Color: {product.get('color', '')}</div>
                <div class="product-size">Size: {size_info}</div>
                <div class="product-stock">SKU: {product.get('SKU', '')}</div>
                <div>{description_display}</div>
            </div>
            """, unsafe_allow_html=True)

# Display chat messages and products
st.subheader("Chat with the Shopping Assistant")

# Display previous chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Display current product recommendations if any
if st.session_state.products:
    st.subheader("Recommended Products")
    display_product_cards(st.session_state.products)

# Chat input
if prompt := st.chat_input("What are you looking for today?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.write(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Get product recommendations and LLM response
                products, response = st.session_state.assistant.get_product_recommendations(prompt, num_products=num_recommendations)
                
                # Display LLM response
                st.write(response)
                
                # Store products in session state
                st.session_state.products = products
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
                # Display product recommendations
                st.subheader("Recommended Products")
                display_product_cards(products)
                
            except Exception as e:
                error_msg = f"Error generating recommendations: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Instructions in the sidebar
st.sidebar.markdown("""
## How to use
1. Make sure Ollama is running on your machine
2. Select your preferred model from the dropdown
3. Ask the assistant about products you're interested in
4. The assistant will recommend products based on your query

## Example queries:
- "I need a new pair of running shoes"
- "What's a good water bottle for the gym?"
- "I'm looking for electronics under $50"
""")
