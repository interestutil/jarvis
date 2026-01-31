"""
Brain Module - Intent Parser
Parses user input into structured JSON intent objects
"""

import re
from typing import Dict, Any


def parse_intent(text: str) -> Dict[str, Any]:
    """
    Parse user input text into a structured intent object.
    
    Args:
        text: Raw user command string
        
    Returns:
        Dictionary containing intent type, action, and target
    """
    text_lower = text.strip().lower()
    original_text = text.strip()
    
    # Exit
    if text_lower in ["exit", "quit", "bye", "goodbye", "stop"]:
        return {"type": "exit", "action": "exit", "target": None}
    
    # ============ MESSAGING ============
    # Check messaging BEFORE memory queries to avoid conflicts
    # "send message to John on WhatsApp saying hello"
    # "message john on whatsapp saying hey"
    # "message john on whatsapp hello world"
    # "message Osama Ghost Samy on whatsapp"
    msg_pattern = r"(?:send\s+)?message\s+(?:to\s+)?(.+?)\s+on\s+(\w+)(?:\s+(?:saying\s+)?(.+))?"
    match = re.search(msg_pattern, text_lower)
    if match:
        # Extract message - could be after "saying" or just after platform
        contact = match.group(1).strip()
        platform = match.group(2).lower()
        message_part = match.group(3) if match.group(3) else ""
        # If message starts with "saying", remove it
        if message_part.startswith("saying "):
            message_part = message_part[7:]
        return {
            "type": "messaging",
            "action": "send_message",
            "contact": contact,
            "platform": platform,
            "message": message_part.strip(),
            "target": f"{contact} on {platform}"
        }
    
    # ============ MEMORY QUERIES ============
    # Check memory queries AFTER messaging to avoid conflicts
    memory_keywords = ["what", "show", "when", "how many", "list", "find", "last"]
    activity_keywords = ["create", "sent", "open", "search", "project", "app", "meeting", "event", "alarm"]
    # Note: "message" removed from activity_keywords to avoid conflict with messaging intent
    
    if any(kw in text_lower for kw in memory_keywords) and any(kw in text_lower for kw in activity_keywords):
        return {"type": "memory", "action": "query", "target": original_text}
    
    # ============ PROJECTS ============
    # "create Flutter project MyApp"
    # "create python project DataAnalyzer"
    project_pattern = r"(?:create|new)\s+(flutter|dotnet|\.net|react|python|node|nodejs|node\.js)\s+(?:project\s+)?(\w+)"
    match = re.search(project_pattern, text_lower)
    if match:
        return {
            "type": "project",
            "action": "create_project",
            "project_type": match.group(1).replace(".", ""),
            "target": match.group(2)
        }
    
    # ============ CALENDAR ============
    # "add meeting with Adam tomorrow at 3pm"
    # "schedule event team meeting tomorrow at 3pm"
    if any(word in text_lower for word in ["add", "schedule", "meeting", "appointment", "event"]):
        calendar_pattern = r"(?:add|schedule|create)\s+(.+?)\s+(?:on|at|for|tomorrow|today)\s*(.+)?"
        match = re.search(calendar_pattern, text_lower)
        if match:
            return {
                "type": "calendar",
                "action": "add_event",
                "target": match.group(1),
                "time": match.group(2) if match.group(2) else ""
            }
    
    # "show calendar" or "what's on my calendar"
    if "calendar" in text_lower and any(w in text_lower for w in ["show", "view", "what", "check"]):
        return {"type": "calendar", "action": "show_calendar", "target": original_text}
    
    # ============ ALARMS ============
    # "set alarm for 7am tomorrow"
    # "remind me to call mom in 2 hours"
    alarm_pattern = r"(?:set\s+alarm|remind\s+me)\s+(?:for|to)\s+(.+?)\s+(?:at|in|for)\s+(.+)"
    match = re.search(alarm_pattern, text_lower)
    if match:
        return {
            "type": "alarm",
            "action": "set_alarm",
            "target": match.group(1),
            "time": match.group(2)
        }
    
    # "show alarms" or "list alarms"
    if "alarm" in text_lower and any(w in text_lower for w in ["show", "list", "view", "check"]):
        return {"type": "alarm", "action": "show_alarms", "target": None}
    
    # ============ OPEN APPS ============
    if text_lower.startswith(("open ", "launch ", "start ")):
        parts = original_text.split(maxsplit=1)
        if len(parts) > 1:
            return {"type": "dynamic", "action": "open", "target": parts[1].strip()}
    
    # ============ SEARCH ============
    search_engines = ["google", "youtube", "bing", "duckduckgo"]
    
    for engine in search_engines:
        if text_lower.startswith(engine):
            query = original_text[len(engine):].strip()
            return {"type": "dynamic", "action": "search", "target": query, "search_engine": engine}
    
    if text_lower.startswith("search "):
        query = original_text[7:].strip()
        for engine in search_engines:
            if f"on {engine}" in query.lower():
                query = query.replace(f"on {engine}", "").replace(f"on {engine.upper()}", "").strip()
                return {"type": "dynamic", "action": "search", "target": query, "search_engine": engine}
        return {"type": "dynamic", "action": "search", "target": query, "search_engine": "google"}
    
    # ============ CREATE FOLDER ============
    if text_lower.startswith("create ") and "project" not in text_lower:
        return {"type": "dynamic", "action": "create_folder", "target": original_text[7:].strip()}
    
    # ============ SYSTEM COMMANDS ============
    if text_lower.startswith("system "):
        return {"type": "dynamic", "action": "system", "target": original_text[7:].strip()}
    
    if text_lower.startswith("run "):
        return {"type": "dynamic", "action": "run", "target": original_text[4:].strip()}
    
    # ============ ANALYTICS ============
    if "stats" in text_lower or "statistics" in text_lower or "analytics" in text_lower:
        return {"type": "analytics", "action": "show_stats", "target": None}
    
    if "history" in text_lower:
        if "search" in text_lower:
            return {"type": "analytics", "action": "search_history", "target": None}
        elif "message" in text_lower:
            return {"type": "analytics", "action": "message_history", "target": None}
        elif "project" in text_lower:
            return {"type": "analytics", "action": "project_history", "target": None}
        else:
            return {"type": "analytics", "action": "command_history", "target": None}
    
    # ============ FALLBACK ============
    return {"type": "dynamic", "action": "search", "target": original_text, "search_engine": "google"}


def enhance_intent(intent: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enhance intent with additional context or metadata.
    Future: Could use AI/ML for better understanding.
    
    Args:
        intent: Base intent object
        
    Returns:
        Enhanced intent with metadata
    """
    intent["confidence"] = 1.0
    return intent