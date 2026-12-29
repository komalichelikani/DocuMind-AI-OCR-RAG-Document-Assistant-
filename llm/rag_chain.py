import httpx
import logging
import traceback
from backend.config import settings
from retriever.search import retrieve_context

logger = logging.getLogger("documind.llm")

class RAGOrchestrator:
    def __init__(self):
        self.ollama_url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
        # Small internal knowledge base for agentic behavior and quick meta-questions
        self.internal_faq = {
            "who are you": "I am DocuMind AI, an assistant that helps you search and summarize your uploaded documents, and answer simple conversational questions.",
            "what can you do": "I can search uploaded documents, provide citations, summarize content, and answer basic conversational questions. Ask me about a document or say 'upload' to add files.",
            "hi": "Hello! How can I assist you today?",
            "hello": "Hello! How can I assist you today?",
            "help": "You can ask me to search your uploaded documents, summarize a page, or answer a general question. Try: 'Who submitted the soft skills assignment?'.",
            "what is your name": "My name is DocuMind AI.",
            "who made you": "I was created to help with document-based Q&A and basic conversational assistance.",
        }

    async def check_ollama_status(self) -> bool:
        """Checks if local Ollama service is running and accessible."""
        base_url = settings.OLLAMA_BASE_URL.rstrip('/')
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(f"{base_url}/api/tags")
                if response.status_code == 200:
                    models = response.json().get("models", [])
                    logger.info(f"Ollama connected. Available local models: {[m['name'] for m in models]}")
                    return True
                return False
        except Exception as e:
            logger.warning(f"Ollama server not reachable at {base_url}: {e}")
            return False

    async def answer_question(self, query: str, history: list, model: str = None, mode: str = None) -> dict:
        """
        Orchestrates the entire RAG pipeline:
        1. Retrieve top-K relevant chunks from FAISS.
        2. Format prompt context and conversation history.
        3. Invoke local Ollama LLM.
        4. Return response with citations.
        """
        target_model = model or settings.DEFAULT_LLM_MODEL
        
        # 1. Retrieve relevant chunks
        retrieved_chunks = retrieve_context(query)

        # Quick internal KB check (exact and keyword-based matching)
        def check_internal_kb(q: str):
            if not q:
                return None
            qn = q.strip().lower().rstrip('?.!')
            # exact match
            if qn in self.internal_faq:
                return self.internal_faq[qn]
            # keyword matches
            if any(kw in qn for kw in ("who are you", "what can you do", "what is your name", "who made you")):
                return self.internal_faq.get("who are you")
            if qn.startswith("hi") or qn.startswith("hello"):
                return self.internal_faq.get("hi")
            if "help" in qn:
                return self.internal_faq.get("help")
            return None

        kb_answer = check_internal_kb(query)
        if kb_answer:
            return {
                "answer": kb_answer,
                "chunks": [],
                "model_used": None,
                "status": "internal_kb"
            }

        # Helper: simple heuristic to detect conversational / greeting queries
        def is_conversational(q: str) -> bool:
            if not q:
                return False
            qq = q.strip().lower()
            greetings = ("hi", "hello", "hey", "hiya", "yo")
            # simple greeting or very short input -> conversational
            if qq.split()[0] in greetings or len(qq) <= 4:
                return True
            return False
        
        # If no chunks are retrieved (database empty), return immediate empty result
        if not retrieved_chunks:
            return {
                "answer": "No documents have been indexed yet. Please upload files to search.",
                "chunks": [],
                "model_used": target_model,
                "status": "empty_database"
            }

        # 2. Format Context for the Prompt (only if we'll use document grounding)
        formatted_context = ""
        for idx, chunk in enumerate(retrieved_chunks):
            formatted_context += (
                f"--- Chunk {idx + 1} ---\n"
                f"Source Document: {chunk['source']} (Page {chunk['page']})\n"
                f"OCR Confidence: {chunk['confidence'] * 100:.1f}%\n"
                f"Content: {chunk['content']}\n\n"
            )

        # Decide whether to use strict document-grounded prompt or a conversational fallback
        # Modes: 'conversational' (force convo), 'grounded' (force grounding), 'hybrid'/None (heuristic)
        if mode == 'conversational':
            use_conversational = True
        elif mode == 'grounded':
            use_conversational = False
        else:
            use_conversational = is_conversational(query)

        if use_conversational:
            system_content = (
                "You are DocuMind AI, a helpful and agentic assistant.\n"
                "Provide concise, user-friendly answers and take initiative when appropriate.\n"
                "If the user asks about documents, mention that you can search the uploaded content and ask them to provide more detail if needed.\n"
                "If you are unsure, be honest and offer to help with uploads, summaries, or document questions.\n"
            )
            # user message is just the raw query for conversational flow
            messages = [{"role": "system", "content": system_content}]
            for chat in history:
                messages.append({"role": chat["role"], "content": chat["content"]})
            messages.append({"role": "user", "content": query})
        else:
            # Document-grounded assistant (default behavior)
            system_content = (
                "You are 'DocuMind AI', a professional document analysis and retrieval assistant.\n"
                "Use the provided Document Context to answer the user's question accurately.\n"
                "Guidelines:\n"
                "- Answer the question based strictly on the provided context.\n"
                "- If the provided context does not contain enough information to answer the question, "
                "say: 'I cannot find the answer in the provided documents.' and do not invent facts.\n"
                "- Keep your answer structured, clear, and comprehensive.\n"
                "- Cite the source document names and page numbers in your answer when referencing specific information.\n"
            )

            messages = [{"role": "system", "content": system_content}]
            for chat in history:
                messages.append({"role": chat["role"], "content": chat["content"]})
            # Add current user prompt including context and query
            current_prompt = (
                f"Document Context:\n{formatted_context}\n"
                f"User Question: {query}\n\n"
                f"Answer:"
            )
            messages.append({"role": "user", "content": current_prompt})

        # 4. Invoke Ollama API
        try:
            logger.info(f"Invoking Ollama model '{target_model}'...")
            payload = {
                "model": target_model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.2,   # Low temperature for factual accuracy
                    "num_predict": 1024   # Maximum tokens to generate (Ollama API field)
                }
            }
            
            async with httpx.AsyncClient(timeout=240.0) as client:
                response = await client.post(self.ollama_url, json=payload)
                
                resp_text = '<unreadable response body>'
                try:
                    resp_text = response.text
                except Exception:
                    pass

                logger.info(f"Ollama response status: {response.status_code}; body length: {len(resp_text) if isinstance(resp_text, str) else 'N/A'}")

                resp_json = None
                try:
                    resp_json = response.json()
                    logger.info(f"Ollama response parsed JSON type: {type(resp_json)}")
                except Exception as e:
                    logger.warning(f"Failed to parse Ollama JSON response: {e}")

                # --- Extract the LLM-generated answer from the Ollama response ---
                answer = None

                if isinstance(resp_json, dict):
                    # 1. Direct extraction: Ollama /api/chat format
                    #    Response: { "message": { "role": "assistant", "content": "..." }, ... }
                    msg_obj = resp_json.get("message")
                    if isinstance(msg_obj, dict):
                        content = msg_obj.get("content")
                        if isinstance(content, str) and content.strip():
                            answer = content.strip()

                    # 2. Fallback: Ollama /api/generate format
                    #    Response: { "response": "..." }
                    if not answer:
                        gen_response = resp_json.get("response")
                        if isinstance(gen_response, str) and gen_response.strip():
                            answer = gen_response.strip()

                    # 3. Fallback: OpenAI-compatible format
                    #    Response: { "choices": [{ "message": { "content": "..." } }] }
                    if not answer and isinstance(resp_json.get("choices"), list):
                        for choice in resp_json.get("choices", []):
                            if isinstance(choice, dict):
                                choice_msg = choice.get("message")
                                if isinstance(choice_msg, dict):
                                    content = choice_msg.get("content")
                                    if isinstance(content, str) and content.strip():
                                        answer = content.strip()
                                        break
                                # Also try choice.text (some APIs)
                                choice_text = choice.get("text")
                                if isinstance(choice_text, str) and choice_text.strip():
                                    answer = choice_text.strip()
                                    break

                    # 4. Last-resort: check top-level "text", "answer", "output", "result" keys
                    if not answer:
                        for fallback_key in ["text", "answer", "output", "result", "content"]:
                            val = resp_json.get(fallback_key)
                            if isinstance(val, str) and val.strip():
                                answer = val.strip()
                                break

                # If JSON parsing failed entirely, use raw response text
                if not answer and isinstance(resp_text, str) and resp_text.strip():
                    answer = resp_text.strip()

                if not answer:
                    logger.error("Unexpected Ollama response structure or empty response.")
                    logger.error(f"Raw response text: {resp_text}")
                    logger.error(f"Parsed response JSON: {resp_json}")
                    raise ValueError("Unexpected response structure from Ollama API")

                logger.info(f"Ollama generated response successfully. Answer preview: {answer[:200] if answer else '(empty)'}...")
                
                return {
                    "answer": answer,
                    "chunks": retrieved_chunks,
                    "model_used": target_model,
                    "status": "success"
                }
                
                
                
                
                
        except httpx.ConnectError as e:
            err_msg = (
                "Could not connect to Ollama. Please verify that Ollama is running "
                f"locally at {settings.OLLAMA_BASE_URL} and that you have started the service."
            )
            logger.error(f"Ollama connection failed: {e}")
            return {
                "answer": err_msg,
                "chunks": retrieved_chunks,
                "model_used": target_model,
                "status": "connection_failed"
            }
        except httpx.ReadTimeout as e:
            err_msg = (
                "The Ollama request timed out. This can happen on CPU-only machines or when the model needs more time to generate. "
                f"Please try again with a smaller query or use a faster model. ({repr(e)})"
            )
            logger.error(f"Ollama read timeout: {repr(e)}")
            return {
                "answer": err_msg,
                "chunks": retrieved_chunks,
                "model_used": target_model,
                "status": "timeout"
            }
        except Exception as e:
            logger.error("Unexpected RAG error:\n%s", traceback.format_exc())
            return {
                "answer": f"An unexpected error occurred: {type(e).__name__}: {repr(e)}",
                "chunks": retrieved_chunks,
                "model_used": target_model,
                "status": "failed"
            }

# Singleton instance
rag_orchestrator = RAGOrchestrator()
