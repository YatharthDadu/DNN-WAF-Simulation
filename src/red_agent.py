import random
import urllib.parse
import binascii

class RedAgent:
    """
    The RedAgent uses Q-Learning (Reinforcement Learning) to adapt its attacks.
    It learns which evasion mutations are most successful against the Blue Agent
    by maintaining a Q-Table that rewards successful bypasses.
    """
    def __init__(self):
        # STATES: Base Attack Categories
        self.attack_categories = {
            "SQLi": [
                "' OR '1'='1",
                "admin' --",
                "1; DROP TABLE users",
                "' UNION SELECT username, password FROM users--",
                "1' AND 1=1--"
            ],
            "XSS": [
                "<script>alert(1)</script>",
                "<img src=x onerror=alert('XSS')>",
                "<body onload=alert('test')>",
                "\"><script>alert(document.cookie)</script>",
                "<svg onload=alert(1)>"
            ],
            "Cmd": [
                "; cat /etc/passwd",
                "| dir C:\\Windows",
                "& ping 127.0.0.1",
                "$(whoami)",
                "`id`"
            ]
        }
        
        self.benign_payloads = [
            "GET /index.html HTTP/1.1",
            "POST /login user=john&pass=secret",
            "GET /images/logo.png",
            "GET /about-us",
            "POST /api/upload name=document.pdf"
        ]

        # ACTIONS: Evasion Mutations
        self.actions = [
            "None",
            "URL Encoding", 
            "Hex Encoding", 
            "Inline Comment Injection", 
            "Case Randomization"
        ]

        # INITIALIZE Q-TABLE
        # Maps State (Attack Type) -> Action (Mutation) -> Q-Value
        self.q_table = {
            state: {action: 0.0 for action in self.actions} 
            for state in self.attack_categories.keys()
        }

        # Q-Learning Hyperparameters
        self.epsilon = 0.3  # 30% chance to explore a random mutation
        self.alpha = 0.1    # Learning rate
        self.gamma = 0.0    # Discount factor (0 because rewards are immediate, no future states)

    def choose_action(self, state):
        """Epsilon-greedy strategy to choose a mutation action."""
        if random.random() < self.epsilon:
            # EXPLORE: Pick a random mutation action
            return random.choice(self.actions)
        else:
            # EXPLOIT: Pick the mutation with the highest Q-value for this specific state
            state_actions = self.q_table[state]
            max_q = max(state_actions.values())
            
            # There might be multiple actions tied for max_q (especially at the start when all are 0.0)
            best_actions = [a for a, q in state_actions.items() if q == max_q]
            return random.choice(best_actions)

    def apply_mutation(self, payload, action):
        """Applies the chosen evasion technique to the payload."""
        if action == "None":
            return payload
        elif action == "URL Encoding":
            return urllib.parse.quote(payload)
        elif action == "Hex Encoding":
            # Simple hex encoding equivalent, e.g. 'A' -> '%41'
            return "".join([f"%{binascii.hexlify(c.encode()).decode()}" for c in payload])
        elif action == "Inline Comment Injection":
            # Bypasses basic WAF regex by injecting SQL/HTML style comments into spaces
            return payload.replace(" ", "/* */")
        elif action == "Case Randomization":
            # Changes casing randomly: 'select' -> 'SeLeCt'
            mutated = ""
            for char in payload:
                if char.isalpha():
                    mutated += char.upper() if random.random() > 0.5 else char.lower()
                else:
                    mutated += char
            return mutated
            
        return payload

    def generate_attack(self):
        """Generates an attack, records its state and action, and applies mutation."""
        # 1. State: Pick a random attack category
        state = random.choice(list(self.attack_categories.keys()))
        base_payload = random.choice(self.attack_categories[state])
        
        # 2. Action: Choose a mutation based on Q-learning policy
        action = self.choose_action(state)
        
        # 3. Apply mutation
        mutated_payload = self.apply_mutation(base_payload, action)
        
        # We return the state and action alongside the payload so main.py can feed them back into the reward loop
        return mutated_payload, state, action

    def generate_benign(self):
        """Returns normal traffic (unrelated to Q-learning)."""
        return random.choice(self.benign_payloads)

    def update_q_table(self, state, action, reward):
        """
        Updates the Q-Value using the Q-Learning Bellman equation.
        Reward is +1 if the payload bypassed the firewall, -1 if it was blocked.
        """
        current_q = self.q_table[state][action]
        
        # Simplified Q-learning formula for immediate rewards
        new_q = current_q + self.alpha * (reward - current_q)
        
        self.q_table[state][action] = new_q

    def print_q_table(self):
        """Logs the Q-table to the terminal to visualize the Red Agent's learning progress."""
        print("\n=== RED AGENT Q-TABLE (LEARNING STATE) ===")
        for state, actions in self.q_table.items():
            print(f"--- State: {state} ---")
            for action, q_val in actions.items():
                print(f"  {action:<25}: {q_val:+.4f}")
        print("==========================================\n")
