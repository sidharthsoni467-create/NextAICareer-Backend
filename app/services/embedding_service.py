from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Any
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os

from app.core.config import settings

class EmbeddingService:
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.kmeans_model = None
        self.cluster_centroids = None
        
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for given text"""
        if not text or not text.strip():
            # Return zero vector for empty text
            return [0.0] * self.model.get_sentence_embedding_dimension()
        
        embedding = self.model.encode(text)
        return embedding.tolist()
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        # Filter out empty texts and replace with placeholder
        processed_texts = []
        for text in texts:
            if text and text.strip():
                processed_texts.append(text)
            else:
                processed_texts.append("empty content")
        
        embeddings = self.model.encode(processed_texts)
        return embeddings.tolist()
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between two embeddings"""
        embedding1 = np.array(embedding1).reshape(1, -1)
        embedding2 = np.array(embedding2).reshape(1, -1)
        
        similarity = cosine_similarity(embedding1, embedding2)[0][0]
        return float(similarity)
    
    def train_job_clusters(self, job_embeddings: List[List[float]]) -> None:
        """Train K-means clustering on job embeddings"""
        if len(job_embeddings) < settings.NUM_CLUSTERS:
            # If we have fewer jobs than clusters, use the number of jobs
            n_clusters = min(len(job_embeddings), settings.NUM_CLUSTERS)
        else:
            n_clusters = settings.NUM_CLUSTERS
        
        embeddings_array = np.array(job_embeddings)
        
        self.kmeans_model = KMeans(
            n_clusters=n_clusters, 
            random_state=42, 
            n_init=10
        )
        
        cluster_labels = self.kmeans_model.fit_predict(embeddings_array)
        self.cluster_centroids = self.kmeans_model.cluster_centers_
        
        # Save the model
        self._save_clustering_model()
        
        return cluster_labels
    
    def predict_job_cluster(self, job_embedding: List[float]) -> int:
        """Predict which cluster a job belongs to"""
        if self.kmeans_model is None:
            self._load_clustering_model()
        
        if self.kmeans_model is None:
            raise ValueError("K-means model not trained. Please train the model first.")
        
        embedding_array = np.array(job_embedding).reshape(1, -1)
        cluster_id = self.kmeans_model.predict(embedding_array)[0]
        return int(cluster_id)
    
    def get_cluster_centroid(self, cluster_id: int) -> List[float]:
        """Get centroid embedding for a specific cluster"""
        if self.cluster_centroids is None:
            self._load_clustering_model()
        
        if self.cluster_centroids is None or cluster_id >= len(self.cluster_centroids):
            raise ValueError(f"Invalid cluster_id: {cluster_id}")
        
        return self.cluster_centroids[cluster_id].tolist()
    
    def calculate_section_score(self, resume_section_embedding: List[float], 
                              cluster_centroid: List[float]) -> float:
        """Calculate similarity score between resume section and job cluster"""
        similarity = self.calculate_similarity(resume_section_embedding, cluster_centroid)
        # Convert similarity to score (0-100)
        score = max(0, min(100, (similarity + 1) * 50))  # Scale from [-1,1] to [0,100]
        return score
    
    def calculate_weighted_score(self, section_scores: Dict[str, float]) -> float:
        """Calculate final weighted score from individual section scores"""
        weights = {
            'experience': settings.EXPERIENCE_WEIGHT,
            'skills': settings.SKILLS_WEIGHT,
            'education': settings.EDUCATION_WEIGHT,
            'projects': settings.PROJECTS_WEIGHT,
            'certifications': settings.CERTIFICATIONS_WEIGHT
        }
        
        weighted_score = 0.0
        total_weight = 0.0
        
        for section, score in section_scores.items():
            if section in weights and score is not None:
                weighted_score += score * weights[section]
                total_weight += weights[section]
        
        if total_weight > 0:
            final_score = weighted_score / total_weight
        else:
            final_score = 0.0
        
        return min(100, max(0, final_score))
    
    def get_match_type(self, score: float) -> str:
        """Determine match type based on score"""
        if score >= 90:
            return "PERFECT MATCH"
        elif score >= 75:
            return "STRONG MATCH"
        else:
            return "GOOD MATCH"
    
    def _save_clustering_model(self):
        """Save the K-means model to disk"""
        model_dir = "models"
        os.makedirs(model_dir, exist_ok=True)
        
        model_path = os.path.join(model_dir, "kmeans_job_clusters.pkl")
        with open(model_path, 'wb') as f:
            pickle.dump({
                'kmeans_model': self.kmeans_model,
                'cluster_centroids': self.cluster_centroids
            }, f)
    
    def _load_clustering_model(self):
        """Load the K-means model from disk"""
        model_path = os.path.join("models", "kmeans_job_clusters.pkl")
        
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
                self.kmeans_model = model_data['kmeans_model']
                self.cluster_centroids = model_data['cluster_centroids']
    
    def generate_resume_embeddings(self, parsed_resume: Dict[str, Any]) -> Dict[str, List[float]]:
        """Generate embeddings for different resume sections"""
        embeddings = {}
        
        # Experience embedding
        experience_text = ""
        for exp in parsed_resume.get("experience", []):
            experience_text += f"{exp.get('position', '')} at {exp.get('company', '')}. "
            experience_text += f"{exp.get('description', '')} "
        embeddings['experience'] = self.generate_embedding(experience_text)
        
        # Skills embedding
        skills_data = parsed_resume.get("skills", {})
        skills_text = ""
        for skill_category in skills_data.values():
            if isinstance(skill_category, list):
                skills_text += " ".join(skill_category) + " "
        embeddings['skills'] = self.generate_embedding(skills_text)
        
        # Education embedding
        education_text = ""
        for edu in parsed_resume.get("education", []):
            education_text += f"{edu.get('degree', '')} in {edu.get('field_of_study', '')} "
            education_text += f"from {edu.get('institution', '')}. "
        embeddings['education'] = self.generate_embedding(education_text)
        
        # Projects embedding
        projects_text = ""
        for project in parsed_resume.get("projects", []):
            projects_text += f"{project.get('name', '')}: {project.get('description', '')} "
            projects_text += f"Technologies: {', '.join(project.get('technologies', []))} "
        embeddings['projects'] = self.generate_embedding(projects_text)
        
        # Certifications embedding
        certifications_text = ""
        for cert in parsed_resume.get("certifications", []):
            certifications_text += f"{cert.get('name', '')} from {cert.get('issuer', '')} "
        embeddings['certifications'] = self.generate_embedding(certifications_text)
        
        return embeddings

# Initialize embedding service
embedding_service = EmbeddingService()