import requests
import json

class OllamaClient:
    def __init__(self, model="llama2", host="http://localhost:11434"):
        """
        Initialize the Ollama client.
        
        Args:
            model (str): The model to use for generation
            host (str): The host where Ollama is running
        """
        self.model = model
        self.host = host
        self.api_url = f"{host}/api/generate"
        
    def generate(self, prompt, system_prompt=None, temperature=0.7, max_tokens=500):
        """
        Generate a response using Ollama.
        
        Args:
            prompt (str): The prompt to send to the model
            system_prompt (str, optional): System prompt for context
            temperature (float): Controls randomness (0.0 to 1.0)
            max_tokens (int): Maximum number of tokens to generate
            
        Returns:
            str: The generated response
        """
        headers = {"Content-Type": "application/json"}
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        if system_prompt:
            payload["system"] = system_prompt
            
        try:
            response = requests.post(self.api_url, headers=headers, data=json.dumps(payload))
            response.raise_for_status()
            
            # Ollama returns streaming responses, so we need to parse them
            full_response = ""
            for line in response.text.strip().split('\n'):
                if line:
                    try:
                        data = json.loads(line)
                        if 'response' in data:
                            full_response += data['response']
                    except json.JSONDecodeError:
                        continue
                        
            return full_response
            
        except requests.exceptions.RequestException as e:
            return f"Error communicating with Ollama: {str(e)}"
            
    def is_available(self):
        """Check if Ollama is available."""
        try:
            response = requests.get(f"{self.host}/api/tags")
            return response.status_code == 200
        except:
            return False
