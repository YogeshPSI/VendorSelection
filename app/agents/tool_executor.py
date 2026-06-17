from typing import Any, Dict
from app.agents.tool_registry import registry
import logging

logger = logging.getLogger(__name__)

class ToolExecutor:
    @staticmethod
    async def execute(tool_name: str, kwargs: Dict[str, Any]) -> Any:
        func = registry.get_tool_function(tool_name)
        if not func:
            raise ValueError(f"Tool {tool_name} not found in registry.")
        
        logger.info(f"Executing tool: {tool_name} with args: {kwargs}")
        
        try:
            # Await if it's an async function, else call directly
            import inspect
            if inspect.iscoroutinefunction(func):
                result = await func(**kwargs)
            else:
                result = func(**kwargs)
            return result
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            raise
