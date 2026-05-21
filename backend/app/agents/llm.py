"""LLM Integration module for Groq API and LangGraph."""
from typing import Any, Dict, List, Optional, AsyncGenerator
from app.config import settings


class LLMService:
    """Service for interacting with Large Language Models via Groq API."""

    def __init__(self):
        self.api_key = settings.groq_api_key
        self.model = settings.llm_model

    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """Generate a response using the LLM."""
        if self.api_key:
            return await self._groq_generate(messages, system_prompt, temperature, max_tokens)
        else:
            return self._fallback_generate(messages, system_prompt)

    async def generate_stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """Stream a response from the LLM."""
        if self.api_key:
            async for chunk in self._groq_stream(messages, system_prompt):
                yield chunk
        else:
            yield self._fallback_generate(messages, system_prompt)

    async def _groq_generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
    ) -> str:
        """Generate using Groq API."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            full_messages = []
            if system_prompt:
                full_messages.append({"role": "system", "content": system_prompt})
            full_messages.extend(messages)
            
            payload = {
                "model": self.model,
                "messages": full_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except Exception as e:
            return self._fallback_generate(messages, system_prompt, error=str(e))

    async def _groq_stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
    ) -> AsyncGenerator[str, None]:
        """Stream from Groq API."""
        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            full_messages = []
            if system_prompt:
                full_messages.append({"role": "system", "content": system_prompt})
            full_messages.extend(messages)
            
            payload = {
                "model": self.model,
                "messages": full_messages,
                "temperature": 0.7,
                "max_tokens": 4096,
                "stream": True,
            }
            
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST",
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=payload,
                ) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data = line[6:]
                            if data.strip() == "[DONE]":
                                break
                            try:
                                import json
                                chunk = json.loads(data)
                                delta = chunk["choices"][0]["delta"].get("content", "")
                                if delta:
                                    yield delta
                            except (json.JSONDecodeError, KeyError):
                                continue
        except Exception as e:
            yield self._fallback_generate(messages, system_prompt, error=str(e))

    def _fallback_generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        error: Optional[str] = None,
    ) -> str:
        """Fallback response when no API key is configured."""
        last_message = messages[-1]["content"] if messages else ""
        
        parts = [
            "*Jarvis AI is running in offline mode.*\n",
        ]
        
        if error:
            parts.append(f"_Note: LLM API error: {error}_\n")
        
        if not self.api_key:
            parts.append(
                "To enable full AI-powered responses, set your **GROQ_API_KEY** "
                "in the backend `.env` file.\n\n"
                "Get a free API key from: https://console.groq.com\n"
            )
        
        if system_prompt:
            parts.append(f"**Mode:** {system_prompt[:100]}...\n")
        
        parts.append(
            "**Available actions:**\n"
            "• Ask me to **research** any topic\n"
            "• **Summarize** the current page\n"
            "• **Analyze** code or GitHub repos\n"
            "• **Extract** YouTube transcripts\n"
            "• Save **notes** and manage research projects\n"
        )
        
        if last_message:
            parts.append(f"\nYou asked: _{last_message[:200]}_")
        
        return "\n".join(parts)
