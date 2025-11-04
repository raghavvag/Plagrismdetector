from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer
import spacy
from typing import List, Dict, Any
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import re

from app.models.document import Document
from app.models.report import PlagiarismReport, Source, MatchedSource
from app.core.config import settings


class DetectionService:
    """Multi-level plagiarism detection service"""
    
    def __init__(self, db: Session):
        self.db = db
        self.embedding_model = None
        self.nlp = None
    
    def _load_models(self):
        """Lazy load AI models"""
        if self.embedding_model is None:
            print(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        
        if self.nlp is None:
            print(f"Loading spaCy model: {settings.SPACY_MODEL}")
            self.nlp = spacy.load(settings.SPACY_MODEL)
    
    async def analyze_document(self, document: Document) -> PlagiarismReport:
        """Analyze document for plagiarism"""
        self._load_models()
        
        text = document.text_content
        if not text:
            raise ValueError("Document has no text content")
        
        # Split into sentences
        sentences = self._split_sentences(text)
        
        # Run detection methods
        verbatim_results = await self._detect_verbatim(sentences)
        semantic_results = await self._detect_semantic(sentences)
        structural_results = await self._detect_structural(text)
        
        # Calculate scores
        verbatim_score = self._calculate_score(verbatim_results)
        semantic_score = self._calculate_score(semantic_results)
        structural_score = self._calculate_score(structural_results)
        
        # Overall score (weighted average)
        overall_score = (
            verbatim_score * 0.4 +
            semantic_score * 0.4 +
            structural_score * 0.2
        )
        
        # Create detailed report data
        report_data = {
            "verbatim_matches": verbatim_results,
            "semantic_matches": semantic_results,
            "structural_analysis": structural_results,
            "sentences": sentences,
            "explanations": self._generate_explanations(
                verbatim_results, semantic_results, structural_results
            )
        }
        
        # Create report
        report = PlagiarismReport(
            document_id=document.id,
            overall_score=overall_score,
            verbatim_score=verbatim_score,
            semantic_score=semantic_score,
            structural_score=structural_score,
            report_data=report_data
        )
        
        self.db.add(report)
        
        # Mark document as processed
        document.processed = True
        
        self.db.commit()
        self.db.refresh(report)
        
        return report
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        doc = self.nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents if len(sent.text.strip()) > 10]
        return sentences
    
    async def _detect_verbatim(self, sentences: List[str]) -> List[Dict[str, Any]]:
        """Detect verbatim (copy-paste) plagiarism"""
        matches = []
        
        # Get existing sources from database
        sources = self.db.query(Source).all()
        
        for idx, sentence in enumerate(sentences):
            # N-gram matching
            ngrams = self._generate_ngrams(sentence, n=5)
            
            for source in sources:
                if not source.content:
                    continue
                
                source_ngrams = self._generate_ngrams(source.content, n=5)
                
                # Find overlapping n-grams
                overlap = len(set(ngrams) & set(source_ngrams))
                if overlap > 0:
                    similarity = overlap / len(ngrams) if ngrams else 0
                    
                    if similarity > settings.VERBATIM_THRESHOLD:
                        matches.append({
                            "sentence_index": idx,
                            "sentence": sentence,
                            "source_id": str(source.id),
                            "source_title": source.title,
                            "similarity": similarity,
                            "type": "verbatim",
                            "explanation": f"This sentence has {similarity*100:.1f}% word overlap with '{source.title}'"
                        })
        
        return matches
    
    async def _detect_semantic(self, sentences: List[str]) -> List[Dict[str, Any]]:
        """Detect semantic (paraphrased) plagiarism"""
        matches = []
        
        if not sentences:
            return matches
        
        # Generate embeddings for input sentences
        sentence_embeddings = self.embedding_model.encode(sentences)
        
        # Get sources and their embeddings
        sources = self.db.query(Source).limit(100).all()  # Limit for performance
        
        for source in sources:
            if not source.content:
                continue
            
            # Split source into sentences
            source_sentences = self._split_sentences(source.content)
            if not source_sentences:
                continue
            
            # Generate embeddings
            source_embeddings = self.embedding_model.encode(source_sentences)
            
            # Calculate similarity
            similarities = cosine_similarity(sentence_embeddings, source_embeddings)
            
            for idx, sentence in enumerate(sentences):
                max_sim = np.max(similarities[idx])
                
                if max_sim > settings.SEMANTIC_THRESHOLD:
                    best_match_idx = np.argmax(similarities[idx])
                    matches.append({
                        "sentence_index": idx,
                        "sentence": sentence,
                        "source_id": str(source.id),
                        "source_title": source.title,
                        "source_sentence": source_sentences[best_match_idx],
                        "similarity": float(max_sim),
                        "type": "semantic",
                        "explanation": f"This sentence is semantically similar ({max_sim*100:.1f}%) to content in '{source.title}'"
                    })
        
        return matches
    
    async def _detect_structural(self, text: str) -> Dict[str, Any]:
        """Detect structural plagiarism"""
        doc = self.nlp(text)
        
        # Extract structural features
        structure = {
            "num_sentences": len(list(doc.sents)),
            "num_paragraphs": text.count('\n\n') + 1,
            "avg_sentence_length": np.mean([len(sent) for sent in doc.sents]),
            "pos_distribution": self._get_pos_distribution(doc),
            "dependency_patterns": self._get_dependency_patterns(doc),
            "score": 0.0  # Placeholder - would compare with sources
        }
        
        # Simple structural similarity check
        # In a real system, compare with source documents
        sources = self.db.query(Source).limit(50).all()
        max_structural_sim = 0.0
        
        for source in sources:
            if not source.content:
                continue
            
            source_doc = self.nlp(source.content)
            source_structure = {
                "avg_sentence_length": np.mean([len(sent) for sent in source_doc.sents]),
                "pos_distribution": self._get_pos_distribution(source_doc),
            }
            
            # Simple structural similarity
            sim = self._compare_structures(structure, source_structure)
            max_structural_sim = max(max_structural_sim, sim)
        
        structure["score"] = max_structural_sim
        structure["explanation"] = f"Document structure similarity: {max_structural_sim*100:.1f}%"
        
        return structure
    
    def _generate_ngrams(self, text: str, n: int = 5) -> List[str]:
        """Generate n-grams from text"""
        words = re.findall(r'\w+', text.lower())
        ngrams = [' '.join(words[i:i+n]) for i in range(len(words)-n+1)]
        return ngrams
    
    def _get_pos_distribution(self, doc) -> Dict[str, float]:
        """Get part-of-speech distribution"""
        total = len([token for token in doc if not token.is_punct])
        if total == 0:
            return {}
        
        pos_counts = {}
        for token in doc:
            if not token.is_punct:
                pos_counts[token.pos_] = pos_counts.get(token.pos_, 0) + 1
        
        return {pos: count/total for pos, count in pos_counts.items()}
    
    def _get_dependency_patterns(self, doc) -> List[str]:
        """Extract dependency patterns"""
        patterns = []
        for sent in doc.sents:
            for token in sent:
                if token.dep_ in ['ROOT', 'nsubj', 'dobj']:
                    patterns.append(f"{token.dep_}_{token.pos_}")
        return patterns[:20]  # Limit to first 20
    
    def _compare_structures(self, struct1: Dict, struct2: Dict) -> float:
        """Compare two document structures"""
        # Simple comparison based on sentence length
        length_diff = abs(struct1["avg_sentence_length"] - struct2["avg_sentence_length"])
        length_sim = 1.0 - min(length_diff / 50.0, 1.0)
        
        # POS distribution similarity
        pos_sim = self._compare_distributions(
            struct1.get("pos_distribution", {}),
            struct2.get("pos_distribution", {})
        )
        
        return (length_sim + pos_sim) / 2.0
    
    def _compare_distributions(self, dist1: Dict, dist2: Dict) -> float:
        """Compare two probability distributions"""
        all_keys = set(dist1.keys()) | set(dist2.keys())
        if not all_keys:
            return 0.0
        
        diff = sum(abs(dist1.get(k, 0) - dist2.get(k, 0)) for k in all_keys)
        return 1.0 - (diff / 2.0)
    
    def _calculate_score(self, results: Any) -> float:
        """Calculate plagiarism score from results"""
        if isinstance(results, dict):
            return results.get("score", 0.0) * 100
        elif isinstance(results, list):
            if not results:
                return 0.0
            return min(len(results) * 10, 100)  # Simple scoring
        return 0.0
    
    def _generate_explanations(self, verbatim: List, semantic: List, structural: Dict) -> List[Dict]:
        """Generate user-friendly explanations"""
        explanations = []
        
        if verbatim:
            explanations.append({
                "type": "verbatim",
                "title": "Exact Match Detected",
                "description": f"Found {len(verbatim)} sentences with exact or near-exact matches to other sources.",
                "severity": "high" if len(verbatim) > 5 else "medium"
            })
        
        if semantic:
            explanations.append({
                "type": "semantic",
                "title": "Paraphrased Content Detected",
                "description": f"Found {len(semantic)} sentences that are semantically similar to other sources, suggesting paraphrasing without proper attribution.",
                "severity": "high" if len(semantic) > 5 else "medium"
            })
        
        if structural.get("score", 0) > settings.STRUCTURAL_THRESHOLD:
            explanations.append({
                "type": "structural",
                "title": "Structural Similarity Detected",
                "description": "The document structure and writing patterns are similar to existing sources.",
                "severity": "low"
            })
        
        return explanations
