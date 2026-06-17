from typing import Callable, Dict, Any

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Dict[str, Any]] = {}
        self._tool_functions: Dict[str, Callable] = {}

    def register(self, name: str, description: str, parameters: Dict[str, Any]):
        def decorator(func: Callable):
            self._tools[name] = {
                "name": name,
                "description": description,
                "parameters": parameters
            }
            self._tool_functions[name] = func
            return func
        return decorator

    def get_tool_schemas(self):
        return list(self._tools.values())

    def get_tool_function(self, name: str) -> Callable:
        return self._tool_functions.get(name)

# Global registry instance
registry = ToolRegistry()
