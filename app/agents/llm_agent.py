import json
import logging
from typing import Dict, Any, List

from app.agents.tool_registry import registry
from app.agents.tool_executor import ToolExecutor
from app.llm.factory import LLMFactory
from app.ml.scoring import MLScoringService
from app.schemas.chat import ChatResponse
from app.schemas.vendor import VendorEnrichedResponse, VendorResponse

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    def __init__(self):
        self.llm_provider = LLMFactory.get_provider()
        self.tools = registry.get_tool_schemas()

    async def process_query(self, query: str) -> ChatResponse:
        logger.info(f"Processing query: {query}")
        
        # Step 1 & 2: Send query to LLM to determine tool and args
        # For a full implementation with OpenAI, we would use function calling.
        # Since we might be using Mock, we'll implement a simplified prompt 
        # that requests JSON output matching the tool signature.
        
        tool_schema_str = json.dumps(self.tools, indent=2)
        
        prompt = f"""
        You are a smart AI agent. You have the following tools available:
        {tool_schema_str}
        
        Given the user query, which tool should be called and with what arguments?
        Return ONLY a raw JSON object (no markdown) with the keys:
        - "tool_name": The name of the tool
        - "arguments": A dictionary of the arguments
        
        User Query: "{query}"
        """
        
        # Simulated or real LLM call to extract intent
        try:
            llm_response = await self.llm_provider.generate_response(prompt)
            # Fallback parsing for the mock provider
            if "[MOCK LLM]" in llm_response:
                # If mock, hardcode a search interpretation for demonstration
                tool_call = {
                    "tool_name": "search_vendors",
                    "arguments": {"hq_city": "Delhi"} if "Delhi" in query else {}
                }
            else:
                tool_call = json.loads(llm_response.strip('` \n'))
        except Exception as e:
            logger.warning(f"LLM parsing failed, falling back to default search. Error: {e}")
            tool_call = {
                "tool_name": "search_vendors",
                "arguments": {}
            }

        tool_name = tool_call.get("tool_name", "search_vendors")
        arguments = tool_call.get("arguments", {})

        # Step 3 & 4: Execute the selected tool
        raw_vendors = await ToolExecutor.execute(tool_name, arguments)

        if not isinstance(raw_vendors, list):
            raw_vendors = [raw_vendors] if raw_vendors else []

        # Step 5 & 6: ML Scoring Enrichment
        enriched_vendors = []
        for v in raw_vendors:
            # Assume v is a dictionary or an ORM model. Let's handle it as dictionary for simplicity
            # since the tools will return pydantic models or dicts.
            if hasattr(v, "model_dump"):
                v_dict = v.model_dump()
            else:
                v_dict = v
                
            founded_year = v_dict.get("founded_year")
            years_in_business = 2026 - founded_year if founded_year else 0
                
            score_result = MLScoringService.score_vendor(
                annual_revenue=v_dict.get("annual_revenue_usd") or 0,
                years_in_business=years_in_business,
                employee_count=v_dict.get("employee_count") or 0
            )
            v_dict["score"] = score_result.model_dump()
            enriched_vendors.append(v_dict)

        # Step 7: Final LLM Formatting
        formatting_prompt = f"""
        Format the following vendor data into a human-readable summary.
        User Query: {query}
        Vendor Data: {json.dumps(enriched_vendors)}
        
        Provide a concise paragraph summarizing the best recommendations based on the scores and risks.
        """
        
        if len(enriched_vendors) > 0:
            summary = await self.llm_provider.generate_response(formatting_prompt)
        else:
            summary = "No vendors found matching your criteria."

        # Step 8: Return final formatted response
        return ChatResponse(
            query=query,
            vendors_found=len(enriched_vendors),
            results=enriched_vendors,
            summary=summary
        )
