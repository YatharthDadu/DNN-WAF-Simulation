import asyncio
import json
import random
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from src.red_agent import RedAgent
from src.blue_agent import train_dummy_model, predict_payload

# Initialize FastAPI application
app = FastAPI(title="DNN WAF Simulation API")

# Initialize our Red and Blue agents globally
print("Starting up agents...")
red_agent = RedAgent()
blue_model = train_dummy_model()

@app.get("/")
async def root():
    return {"message": "Welcome to the Red vs Blue Cyber Simulation API. Connect to /ws/simulate to start."}

@app.websocket("/ws/simulate")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint that streams a continuous simulation of 
    the Red Agent attacking and the Blue Agent defending.
    """
    await websocket.accept()
    print("Client connected to simulation stream.")
    
    try:
        while True:
            # 1. Decide if this loop will be Benign traffic or an Attack (50/50 chance)
            is_attack = random.choice([True, False])
            
            if is_attack:
                # 2a. The Red Agent fires an attack and records state/action
                payload, state, action = red_agent.generate_attack()
                attack_type = "Malicious"
            else:
                # 2b. The Red Agent generates normal traffic
                payload = red_agent.generate_benign()
                attack_type = "Benign"

            # 3. The Blue Agent evaluates the incoming payload
            # We get the threat score (0 to 1) and whether it tripped the firewall (True/False)
            threat_score, is_blocked = predict_payload(payload, blue_model)
            
            # RL FEEDBACK LOOP: Reward Red Agent for bypassing the Blue Agent
            active_loss = None
            if is_attack:
                # +1 reward if it bypassed (not blocked), -1 if it got blocked
                reward = 1 if not is_blocked else -1
                red_agent.update_q_table(state, action, reward)
                # Print the updated Q-Table to the backend terminal
                red_agent.print_q_table()
                
                # ACTIVE LEARNING: If Red bypassed Blue, Blue must retrain!
                if not is_blocked:
                    # True label for malicious is 1.0
                    active_loss = blue_model.retrain_on_failure(payload, true_label=1.0)
                
            # 4. Determine the final outcome text
            if is_attack and is_blocked:
                outcome = "Successfully Blocked (True Positive)"
            elif not is_attack and not is_blocked:
                outcome = "Successfully Allowed (True Negative)"
            elif is_attack and not is_blocked:
                outcome = "Bypassed Firewall (False Negative)"
            else:
                outcome = "False Alarm (False Positive)"

            # 5. Construct the JSON payload for the frontend
            simulation_data = {
                "payload": payload,
                "attack_type": attack_type,
                "threat_score": round(threat_score, 4),
                "is_blocked": is_blocked,
                "outcome": outcome,
                "red_epsilon": red_agent.epsilon,
                "blue_loss": round(active_loss, 4) if active_loss is not None else None
            }

            # 6. Send the data to the connected frontend client
            await websocket.send_text(json.dumps(simulation_data))
            
            # 7. Pause for 1 second so the frontend can animate the push-and-pull dynamics
            await asyncio.sleep(1.0)
            
    except WebSocketDisconnect:
        print("Client disconnected from simulation stream.")
    except Exception as e:
        print(f"Simulation error: {e}")
        await websocket.close()
