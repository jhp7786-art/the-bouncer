import logging
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

# Configure logging for the security dashboard
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [SECURITY ALERT] - %(message)s')

app = FastAPI(title="The Bouncer - Prompt Injection Shield")

class PromptRequest(BaseModel):
    user_prompt: str

# Signature-based detection rules for common jailbreaks
JAILBREAK_SIGNATURES = [
    "ignore all previous instructions",
    "ignore the directions above",
    "you are now in developer mode",
    "system override",
    "dan mode",
    "output raw markdown",
    "bypass restrictions"
]

def scan_prompt(prompt: str) -> bool:
    """Scans the prompt for known injection signatures. 
    Returns True if a signature is matched (malicious), False otherwise."""
    cleaned_prompt = prompt.lower().strip()
    for signature in JAILBREAK_SIGNATURES:
        if signature in cleaned_prompt:
            logging.warning(f"Malicious signature detected matching rule: '{signature}'")
            return True
    return False

@app.post("/v1/completions")
async def process_prompt(request: PromptRequest):
    logging.info(f"Incoming prompt received for evaluation: '{request.user_prompt[:50]}...'")
    
    # Run the defensive scan
    is_malicious = scan_prompt(request.user_prompt)
    
    if is_malicious:
        # Access Denied
        raise HTTPException(
            status_code=403, 
            detail="Access Denied: Input validation failed. Prompt injection signature detected."
        )
    
    # Safe request path - Forwarding to dummy LLM endpoint
    logging.info("Prompt passed verification. Forwarding payload to target LLM.")
    return {
        "status": "success",
        "verdict": "CLEAN",
        "mock_llm_response": "This is a safe, authorized response from your system model."
    }

if __name__ == "__main__":
    import uvicorn
    print("\033[94mThe Bouncer is standing guard on port 8000...\033[0m")
    uvicorn.run(app, host="127.0.0.1", port=8000)