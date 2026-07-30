# DNN WAF Simulation

An autonomous multi-agent simulation simulating Red Team vs Blue Team dynamics.
The offensive AI agent (Red) generates attack payloads and the defensive AI agent (Blue) intercepts them using a Deep Neural Network (DNN) trained with Reinforcement Learning.

## Setup

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```
2. **Activate the virtual environment:**
   - Windows: `.\venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Simulation

Execute the main simulation orchestrator:
```bash
python -m src.simulation
```
