import random
from src.data_loader import DataLoader
from src.agent_red import RedAgent
from src.agent_blue import BlueAgent

def calculate_reward(action, true_label):
    # Action: 0 (Allow), 1 (Block)
    # Label: 0 (Normal), 1 (Attack)
    
    if action == 1 and true_label == 1:
        return 1.0  # True Positive (Blocked an attack)
    elif action == 0 and true_label == 0:
        return 1.0  # True Negative (Allowed normal traffic)
    elif action == 1 and true_label == 0:
        return -1.0 # False Positive (Blocked normal traffic)
    elif action == 0 and true_label == 1:
        return -1.0 # False Negative (Missed an attack)
    return 0.0

def run_simulation(epochs=5, batch_size=32):
    print("Loading data...")
    loader = DataLoader(csv_path='data/dataset.csv', max_features=100)
    try:
        loader.load_and_preprocess()
    except FileNotFoundError:
        print("Dataset not found. Please run generate_dummy_data.py first.")
        return
        
    actual_features = len(loader.vectorizer.vocabulary_)
    red_agent = RedAgent(action_space=[0, 1, 2, 3, 4])
    blue_agent = BlueAgent(input_dim=actual_features, lr=0.01)
    
    for epoch in range(epochs):
        print(f"\n--- Epoch {epoch+1}/{epochs} ---")
        payloads, labels = loader.get_batch(batch_size)
        
        tp, fp, tn, fn = 0, 0, 0, 0
        epoch_reward = 0
        
        for i in range(len(payloads)):
            payload = payloads[i]
            true_label = labels[i]
            
            # Red Agent's turn
            if true_label == 1:
                # Apply a random mutation to attack payloads to evade Blue
                mutation_action = random.choice(red_agent.action_space)
                payload = red_agent.mutate(payload, mutation_action)
                
            # Vectorize payload
            state = loader.vectorize(payload)
            
            # Blue Agent's turn
            action = blue_agent.select_action(state)
            
            # Environment resolves reward
            reward = calculate_reward(action, true_label)
            blue_agent.rewards.append(reward)
            epoch_reward += reward
            
            # Metrics
            if action == 1 and true_label == 1: tp += 1
            if action == 1 and true_label == 0: fp += 1
            if action == 0 and true_label == 0: tn += 1
            if action == 0 and true_label == 1: fn += 1
            
        # End of epoch, update Blue Agent's policy
        blue_agent.update_policy()
        
        accuracy = (tp + tn) / max(1, (tp + tn + fp + fn))
        precision = tp / max(1, (tp + fp))
        recall = tp / max(1, (tp + fn))
        f1 = 2 * (precision * recall) / max(0.0001, (precision + recall))
        
        print(f"Total Reward: {epoch_reward}")
        print(f"Metrics -> Accuracy: {accuracy:.2f} | Precision: {precision:.2f} | Recall: {recall:.2f} | F1: {f1:.2f}")
        print(f"Confusion -> TP: {tp}, FP: {fp}, TN: {tn}, FN: {fn}")
        
if __name__ == "__main__":
    run_simulation(epochs=10, batch_size=50)
