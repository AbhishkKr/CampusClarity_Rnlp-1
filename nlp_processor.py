from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import logging
import re

logger = logging.getLogger(__name__)

class NLPProcessor:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
        self.questions = []
        self.answers = []
        self.question_vectors = None

    def preprocess_text(self, text):
        try:
            # Convert to lowercase
            text = text.lower()
            
            # Remove special characters and digits
            text = re.sub(r'[^a-zA-Z\s]', '', text)
            
            # Split into words
            words = text.split()
            
            return ' '.join(words)
        except Exception as e:
            logger.error(f"Error in text preprocessing: {e}")
            return text

    def train(self, qa_pairs):
        try:
            self.questions = [pair[0] for pair in qa_pairs]
            self.answers = [pair[1] for pair in qa_pairs]
            
            # Preprocess questions
            processed_questions = [self.preprocess_text(q) for q in self.questions]
            
            # Create TF-IDF vectors
            self.question_vectors = self.vectorizer.fit_transform(processed_questions)
            
            logger.info(f"Trained on {len(qa_pairs)} QA pairs")
        except Exception as e:
            logger.error(f"Error in training: {e}")

    def get_best_response(self, query, threshold=0.3):
        try:
            if not self.questions or not self.answers:
                return "I'm still learning. Please try again later.", 0.0
            
            # Preprocess query
            processed_query = self.preprocess_text(query)
            
            # Transform query to vector
            query_vector = self.vectorizer.transform([processed_query])
            
            # Calculate similarities
            similarities = cosine_similarity(query_vector, self.question_vectors)[0]
            
            # Get best match
            best_match_idx = np.argmax(similarities)
            confidence = similarities[best_match_idx]
            
            if confidence >= threshold:
                return self.answers[best_match_idx], confidence
            else:
                return "I'm not quite sure about that. Could you please rephrase your question?", confidence
                
        except Exception as e:
            logger.error(f"Error in getting response: {e}")
            return "I apologize, but I'm having trouble processing your question right now.", 0.0

    def extract_entities(self, text):
        try:
            # Simple word extraction based on common patterns
            words = text.lower().split()
            
            # Basic rules for identifying potential entities
            nouns = []
            verbs = []
            
            # Very simple rules (this is not as accurate as NLTK but will work for basic cases)
            for word in words:
                if word.endswith(('tion', 'ment', 'ity', 'ness', 'ship')):
                    nouns.append(word)
                elif word.endswith(('ing', 'ed', 'ate', 'ize', 'ify')):
                    verbs.append(word)
            
            return {
                'nouns': nouns,
                'verbs': verbs
            }
        except Exception as e:
            logger.error(f"Error in entity extraction: {e}")
            return {'nouns': [], 'verbs': []}

    def analyze_sentiment(self, text):
        try:
            # Simple rule-based sentiment analysis
            positive_words = {'good', 'great', 'excellent', 'amazing', 'wonderful', 'excited', 'happy', 'love', 'best'}
            negative_words = {'bad', 'poor', 'terrible', 'awful', 'horrible', 'worried', 'sad', 'hate', 'worst'}
            
            words = text.lower().split()
            
            pos_count = sum(1 for word in words if word in positive_words)
            neg_count = sum(1 for word in words if word in negative_words)
            
            if pos_count > neg_count:
                return 'positive'
            elif neg_count > pos_count:
                return 'negative'
            else:
                return 'neutral'
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return 'neutral'
