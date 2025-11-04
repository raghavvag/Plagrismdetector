from transformers import T5Tokenizer, T5ForConditionalGeneration
from typing import List, Dict, Any, Optional
import torch

from app.core.config import settings


class RewritingService:
    """AI-powered text rewriting and paraphrasing service"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
    
    def _load_model(self):
        """Lazy load T5 model"""
        if self.model is None:
            print(f"Loading rewriting model: {settings.REWRITING_MODEL}")
            self.tokenizer = T5Tokenizer.from_pretrained(settings.REWRITING_MODEL)
            self.model = T5ForConditionalGeneration.from_pretrained(settings.REWRITING_MODEL)
            
            # Use GPU if available
            if torch.cuda.is_available():
                self.model = self.model.cuda()
    
    async def generate_suggestions(
        self, 
        text: str, 
        context: Optional[str] = None,
        num_alternatives: int = 3
    ) -> List[Dict[str, Any]]:
        """Generate multiple rewriting suggestions"""
        self._load_model()
        
        # Prepare input
        input_text = f"paraphrase: {text}"
        if context:
            input_text = f"paraphrase with context: {context}. Text: {text}"
        
        # Tokenize
        inputs = self.tokenizer(
            input_text, 
            return_tensors="pt", 
            max_length=512, 
            truncation=True
        )
        
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}
        
        # Generate multiple alternatives
        outputs = self.model.generate(
            **inputs,
            max_length=200,
            num_return_sequences=num_alternatives,
            num_beams=num_alternatives * 2,
            temperature=0.8,
            do_sample=True,
            top_k=50,
            top_p=0.95
        )
        
        # Decode results
        suggestions = []
        for i, output in enumerate(outputs):
            rewritten = self.tokenizer.decode(output, skip_special_tokens=True)
            
            # Generate explanation
            explanation = self._generate_explanation(text, rewritten, i)
            
            suggestions.append({
                "text": rewritten,
                "explanation": explanation,
                "confidence": 1.0 - (i * 0.1),  # Simple confidence scoring
                "changes": self._identify_changes(text, rewritten)
            })
        
        return suggestions
    
    async def paraphrase_with_tips(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Paraphrase with educational tips"""
        suggestions = await self.generate_suggestions(text, context, num_alternatives=3)
        
        # Generate educational tips
        tips = self._generate_educational_tips(text, suggestions)
        
        return {
            "original": text,
            "suggestions": suggestions,
            "educational_tips": tips,
            "techniques_used": self._identify_techniques(text, suggestions)
        }
    
    def _generate_explanation(self, original: str, rewritten: str, rank: int) -> str:
        """Generate explanation for the rewrite"""
        explanations = [
            "This version uses different vocabulary while preserving the original meaning.",
            "This alternative restructures the sentence for better clarity.",
            "This option provides a more formal academic tone."
        ]
        
        if rank < len(explanations):
            return explanations[rank]
        return "An alternative phrasing of your original text."
    
    def _identify_changes(self, original: str, rewritten: str) -> Dict[str, Any]:
        """Identify what changed between texts"""
        orig_words = set(original.lower().split())
        new_words = set(rewritten.lower().split())
        
        return {
            "words_replaced": len(orig_words - new_words),
            "words_added": len(new_words - orig_words),
            "length_change": len(rewritten) - len(original)
        }
    
    def _generate_educational_tips(self, original: str, suggestions: List[Dict]) -> List[str]:
        """Generate educational tips based on rewrites"""
        tips = [
            "💡 Try using synonyms for key terms to avoid repetition",
            "📝 Consider restructuring sentences: change active to passive voice or vice versa",
            "🎯 Break long sentences into shorter ones for clarity",
            "✨ Use transitional phrases to connect ideas smoothly",
            "📚 Replace common words with more academic vocabulary when appropriate"
        ]
        
        return tips[:3]  # Return top 3 tips
    
    def _identify_techniques(self, original: str, suggestions: List[Dict]) -> List[str]:
        """Identify paraphrasing techniques used"""
        techniques = []
        
        for sugg in suggestions:
            rewritten = sugg["text"]
            
            # Simple heuristics
            if len(rewritten.split()) < len(original.split()) - 2:
                techniques.append("Sentence condensation")
            elif len(rewritten.split()) > len(original.split()) + 2:
                techniques.append("Sentence expansion")
            
            # Check for structural changes
            if rewritten.split()[0].lower() != original.split()[0].lower():
                techniques.append("Sentence restructuring")
        
        return list(set(techniques))[:3]
