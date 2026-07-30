import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# ==========================================
# 1. Text Vectorization (TF-IDF)
# ==========================================
vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(1, 3), max_features=500)

# ==========================================
# 2. PyTorch Deep Neural Network (DNN) Model
# ==========================================
class WebPayloadClassifier(nn.Module):
    def __init__(self, input_dim):
        super(WebPayloadClassifier, self).__init__()
        
        # Multi-Layer Perceptron (MLP) Architecture
        self.fc1 = nn.Linear(input_dim, 128)
        self.relu1 = nn.ReLU() 
        
        self.fc2 = nn.Linear(128, 64)
        self.relu2 = nn.ReLU()
        
        self.fc3 = nn.Linear(64, 1)
        self.sigmoid = nn.Sigmoid() 
        
        # Active Learning Components (Phase 7)
        # Storing the optimizer and loss function directly on the class
        # so it can self-correct when it makes a mistake during the live simulation.
        self.criterion = nn.BCELoss()
        self.optimizer = optim.Adam(self.parameters(), lr=0.01)
        
    def forward(self, x):
        x = self.fc1(x)
        x = self.relu1(x)
        x = self.fc2(x)
        x = self.relu2(x)
        x = self.fc3(x)
        x = self.sigmoid(x)
        return x

    def retrain_on_failure(self, payload, true_label):
        """
        Active Learning mechanism. When the Blue Agent makes a mistake, 
        it immediately recalculates the gradient and adjusts its weights.
        """
        self.train() # Switch model back to training mode
        
        # Vectorize the raw text payload that bypassed the WAF
        vectorized_text = vectorizer.transform([payload]).toarray()
        text_tensor = torch.FloatTensor(vectorized_text)
        label_tensor = torch.FloatTensor([[true_label]])
        
        # PyTorch Retraining steps
        self.optimizer.zero_grad()               # Clear old gradients
        prediction = self.forward(text_tensor)   # Forward pass (predict again)
        loss = self.criterion(prediction, label_tensor) # Calculate how wrong it was
        loss.backward()                          # Backpropagation
        self.optimizer.step()                    # Adjust the neural network weights
        
        print(f"\n[BLUE AGENT RETRAINING] Adapting to bypassed payload! Loss: {loss.item():.4f}\n")
        return loss.item()


# ==========================================
# 3. Dummy Training Loop
# ==========================================
def train_dummy_model():
    print("Initializing dummy training data...")
    dummy_payloads = [
        "GET /index.html HTTP/1.1", 
        "POST /login user=admin pass=123",
        "GET /images/logo.png",
        "SELECT * FROM users WHERE id = 1' OR '1'='1",
        "<script>alert('XSS')</script>",
        "' UNION SELECT null, null--"
    ]
    dummy_labels = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
    
    # Fit the vectorizer and transform payloads into tensors
    X = vectorizer.fit_transform(dummy_payloads).toarray()
    actual_dim = X.shape[1]
    X_tensor = torch.FloatTensor(X)
    y_tensor = torch.FloatTensor(dummy_labels).view(-1, 1) # Reshape labels to match output
    
    # Initialize the model
    model = WebPayloadClassifier(input_dim=actual_dim)
    
    print("Training initial model...")
    epochs = 50
    for epoch in range(epochs):
        model.optimizer.zero_grad()
        predictions = model(X_tensor)
        loss = model.criterion(predictions, y_tensor)
        loss.backward()
        model.optimizer.step()
        
    print("Initial Training complete!\n")
    return model

# ==========================================
# 4. Predict Payload Function
# ==========================================
def predict_payload(text, model, threshold=0.5):
    """
    Takes a raw web payload, vectorizes it, and passes it through the trained model.
    Returns a threat score (0 to 1) and a boolean indicating if it should be blocked.
    """
    vectorized_text = vectorizer.transform([text]).toarray()
    text_tensor = torch.FloatTensor(vectorized_text)
    
    model.eval() # Switch to evaluation mode
    
    with torch.no_grad():
        prediction = model(text_tensor)
        
    threat_score = prediction.item()
    is_blocked = threat_score >= threshold
    
    return threat_score, is_blocked
