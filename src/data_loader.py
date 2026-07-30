import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
import torch

class DataLoader:
    def __init__(self, csv_path='data/dataset.csv', max_features=100):
        self.csv_path = csv_path
        self.vectorizer = TfidfVectorizer(max_features=max_features, analyzer='char_wb', ngram_range=(1, 3))
        self.df = None
        self.payloads = []
        self.labels = []
        
    def load_and_preprocess(self):
        self.df = pd.read_csv(self.csv_path)
        self.payloads = self.df['payload'].tolist()
        self.labels = self.df['label'].tolist()
        
        # Fit vectorizer on all data to have a consistent vocabulary
        self.vectorizer.fit(self.payloads)
        print(f"Data loaded. Found {len(self.df)} samples.")
        
    def get_batch(self, batch_size=32):
        """Returns a random batch of original payloads and labels."""
        indices = np.random.choice(len(self.df), batch_size, replace=False)
        batch_payloads = [self.payloads[i] for i in indices]
        batch_labels = [self.labels[i] for i in indices]
        return batch_payloads, batch_labels

    def vectorize(self, payloads):
        """Convert string payloads to PyTorch tensors."""
        if isinstance(payloads, str):
            payloads = [payloads]
        vectors = self.vectorizer.transform(payloads).toarray()
        return torch.FloatTensor(vectors)
