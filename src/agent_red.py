import random

class RedAgent:
    def __init__(self, action_space):
        # Action space defines mutations:
        # 0: No mutation
        # 1: URL Encode
        # 2: Add random comments (SQLi)
        # 3: Change casing
        # 4: Add whitespaces
        self.action_space = action_space
        
    def mutate(self, payload, action):
        if action == 0:
            return payload
        elif action == 1:
            # Simple URL encode simulation
            return payload.replace(" ", "%20").replace("'", "%27").replace("<", "%3C")
        elif action == 2:
            # Add SQL comments
            if "HTTP" in payload:
                parts = payload.split("HTTP")
                return parts[0] + "/*rand*/ HTTP" + parts[1]
            return payload + " /*rand*/"
        elif action == 3:
            # Random casing for keywords
            for keyword in ["SELECT", "UNION", "OR", "AND", "script", "alert"]:
                if keyword in payload:
                    cased = "".join(random.choice([k.upper(), k.lower()]) for k in keyword)
                    payload = payload.replace(keyword, cased)
            return payload
        elif action == 4:
            # Add whitespaces
            return payload.replace(" ", "   ")
        return payload
