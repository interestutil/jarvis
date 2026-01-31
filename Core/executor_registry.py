"""
Executor Registry - Dynamic Command Execution System
Maps intent types to executor functions using decorator pattern
"""

from typing import Dict, Callable, Any
from .utils import logger, format_response


_EXECUTOR_REGISTRY: Dict[str, Callable] = {}


def register_executor(intent_type: str):
    """
    Decorator to register an executor function for a specific intent type.
    
    Args:
        intent_type: The type of intent this executor handles
        
    Usage:
        @register_executor("dynamic")
        def handle_dynamic(intent):
            # implementation
    """
    def decorator(func: Callable) -> Callable:
        _EXECUTOR_REGISTRY[intent_type] = func
        logger.info(f"Registered executor for intent type: '{intent_type}'")
        return func
    return decorator


def execute_intent(intent: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute an intent by calling the appropriate registered executor.
    
    Args:
        intent: Intent dictionary from brain.parse_intent()
        
    Returns:
        Response dictionary with success status and message
    """
    intent_type = intent.get("type", "unknown")
    
    if intent_type == "exit":
        return format_response(True, "Goodbye! Shutting down Jarvis.")
    
    executor = _EXECUTOR_REGISTRY.get(intent_type)
    
    if executor:
        try:
            logger.info(f"Executing intent type: '{intent_type}'")
            result = executor(intent)
            return result
        except Exception as e:
            logger.error(f"Executor error: {str(e)}", exc_info=True)
            return format_response(False, f"Error executing command: {str(e)}")
    else:
        logger.warning(f"No executor registered for intent type: '{intent_type}'")
        return format_response(False, f"Unknown command type: {intent_type}")


def list_registered_executors() -> list:
    """
    Get list of all registered executor types.
    
    Returns:
        List of registered intent types
    """
    return list(_EXECUTOR_REGISTRY.keys())


def get_executor(intent_type: str) -> Callable | None:
    """
    Get a specific executor function by intent type.
    
    Args:
        intent_type: The intent type to look up
        
    Returns:
        Executor function or None if not found
    """
    return _EXECUTOR_REGISTRY.get(intent_type)