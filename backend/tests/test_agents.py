import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from storage import MemStorage, Claim
from ai_agents import MultiAgentVerificationSystem, search_facts, VerificationResult

class TestStorage:
    """Tests for the in-memory storage module."""
    
    def setup_method(self):
        """Set up a fresh storage instance for each test."""
        self.storage = MemStorage()
    
    def test_create_claim(self):
        """Test creating a new claim."""
        claim = self.storage.create_claim(
            text="Test claim text for verification",
            category="health",
            status="under_review",
        )
        
        assert claim.id is not None
        assert claim.text == "Test claim text for verification"
        assert claim.category == "health"
        assert claim.status == "under_review"
        assert claim.submitted_at is not None
    
    def test_get_claim(self):
        """Test retrieving a claim by ID."""
        created = self.storage.create_claim(
            text="Another test claim",
            category="disaster",
        )
        
        retrieved = self.storage.get_claim(created.id)
        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.text == created.text
    
    def test_get_claim_not_found(self):
        """Test retrieving a non-existent claim."""
        result = self.storage.get_claim("non-existent-id")
        assert result is None
    
    def test_update_claim(self):
        """Test updating a claim."""
        claim = self.storage.create_claim(
            text="Claim to update",
            category="social",
        )
        
        updated = self.storage.update_claim(
            claim.id,
            status="verified",
            credibility_score=85,
        )
        
        assert updated is not None
        assert updated.status == "verified"
        assert updated.credibility_score == 85
    
    def test_get_all_claims(self):
        """Test retrieving all claims."""
        self.storage.create_claim(text="Claim 1", category="health")
        self.storage.create_claim(text="Claim 2", category="disaster")
        self.storage.create_claim(text="Claim 3", category="social")
        
        claims = self.storage.get_all_claims()
        assert len(claims) == 3
    
    def test_get_claims_by_category(self):
        """Test filtering claims by category."""
        self.storage.create_claim(text="Health claim 1", category="health")
        self.storage.create_claim(text="Health claim 2", category="health")
        self.storage.create_claim(text="Disaster claim", category="disaster")
        
        health_claims = self.storage.get_claims_by_category("health")
        assert len(health_claims) == 2
        for claim in health_claims:
            assert claim.category == "health"
    
    def test_create_verification(self):
        """Test creating a verification record."""
        claim = self.storage.create_claim(text="Test claim", category="health")
        
        verification = self.storage.create_verification(
            claim_id=claim.id,
            agent_type="fact_verification",
            result={"verdict": "VALID", "isValid": True},
            confidence=85,
            explanation="Claim verified successfully",
        )
        
        assert verification.id is not None
        assert verification.claim_id == claim.id
        assert verification.agent_type == "fact_verification"
        assert verification.result["verdict"] == "VALID"
    
    def test_get_verifications_by_claim(self):
        """Test retrieving verifications for a claim."""
        claim = self.storage.create_claim(text="Test claim", category="health")
        
        self.storage.create_verification(
            claim_id=claim.id,
            agent_type="data_collection",
            result={"searchTerms": ["term1", "term2"]},
        )
        self.storage.create_verification(
            claim_id=claim.id,
            agent_type="fact_verification",
            result={"verdict": "VALID"},
        )
        
        verifications = self.storage.get_verifications_by_claim(claim.id)
        assert len(verifications) == 2
    
    def test_create_source(self):
        """Test creating a source."""
        source = self.storage.create_source(
            name="Test Source",
            type="web",
            url="https://example.com",
            reliability=80,
        )
        
        assert source.id is not None
        assert source.name == "Test Source"
        assert source.url == "https://example.com"
    
    def test_create_agent_activity(self):
        """Test creating agent activity."""
        claim = self.storage.create_claim(text="Test claim", category="health")
        
        activity = self.storage.create_agent_activity(
            agent_type="data_collection",
            action="Starting data collection",
            claim_id=claim.id,
            status="processing",
        )
        
        assert activity.id is not None
        assert activity.agent_type == "data_collection"
        assert activity.claim_id == claim.id
    
    def test_get_dashboard_stats(self):
        """Test getting dashboard statistics."""
        self.storage.create_claim(text="Claim 1", category="health")
        claim2 = self.storage.create_claim(text="Claim 2", category="disaster")
        self.storage.update_claim(claim2.id, status="false")
        
        stats = self.storage.get_dashboard_stats()
        
        assert stats["totalClaims"] == 2
        assert stats["activeAlerts"] == 1
    
    def test_get_trust_cards(self):
        """Test getting trust cards."""
        claim = self.storage.create_claim(text="Test claim", category="health")
        self.storage.create_verification(
            claim_id=claim.id,
            agent_type="contextual_explanation",
            result={},
            explanation="This is the summary",
        )
        
        trust_cards = self.storage.get_trust_cards()
        
        assert len(trust_cards) == 1
        assert trust_cards[0]["claim"]["id"] == claim.id
        assert trust_cards[0]["summary"] == "This is the summary"
    
    def test_claim_to_dict(self):
        """Test claim serialization."""
        claim = self.storage.create_claim(
            text="Test claim",
            category="health",
            credibility_score=75,
        )
        
        claim_dict = claim.to_dict()
        
        assert claim_dict["id"] == claim.id
        assert claim_dict["text"] == "Test claim"
        assert claim_dict["category"] == "health"
        assert claim_dict["credibilityScore"] == 75
        assert "submittedAt" in claim_dict


class TestSearchFacts:
    """Tests for the search_facts function."""
    
    def test_search_facts_returns_sources(self):
        """Test that search_facts returns a sources list."""
        result = search_facts("climate change")
        
        assert "sources" in result
        assert "summary" in result
        assert isinstance(result["sources"], list)
        assert len(result["sources"]) > 0
    
    def test_search_facts_source_structure(self):
        """Test that sources have required fields."""
        result = search_facts("python programming")
        
        if result["sources"]:
            source = result["sources"][0]
            assert "name" in source
            assert "url" in source
            assert "snippet" in source


class TestVerificationResult:
    """Tests for the VerificationResult class."""
    
    def test_verification_result_creation(self):
        """Test creating a verification result."""
        result = VerificationResult(
            agent_type="fact_verification",
            result={"verdict": "VALID"},
            confidence=85,
            sources=[{"name": "Test", "url": "https://test.com"}],
            explanation="Test explanation",
        )
        
        assert result.agent_type == "fact_verification"
        assert result.confidence == 85
    
    def test_verification_result_to_dict(self):
        """Test verification result serialization."""
        result = VerificationResult(
            agent_type="data_collection",
            result={"searchTerms": ["term1"]},
            confidence=70,
            sources=[],
            explanation="Generated search terms",
        )
        
        result_dict = result.to_dict()
        
        assert result_dict["agentType"] == "data_collection"
        assert result_dict["confidence"] == 70
        assert result_dict["explanation"] == "Generated search terms"


class TestMultiAgentVerificationSystem:
    """Tests for the CrewAI multi-agent verification system."""
    
    def setup_method(self):
        """Set up the verification system."""
        self.system = MultiAgentVerificationSystem()
    
    def test_system_initialization(self):
        """Test that the system initializes correctly."""
        assert hasattr(self.system, 'llm')
    
    def test_parse_json_output_valid(self):
        """Test parsing valid JSON from LLM output."""
        output = 'Here is the result: {"verdict": "VALID", "confidence": 85}'
        result = self.system._parse_json_output(output)
        
        assert result is not None
        assert result["verdict"] == "VALID"
        assert result["confidence"] == 85
    
    def test_parse_json_output_invalid(self):
        """Test parsing invalid JSON returns None."""
        output = "This is not JSON at all"
        result = self.system._parse_json_output(output)
        
        assert result is None
    
    def test_parse_json_output_with_markdown(self):
        """Test parsing JSON wrapped in markdown."""
        output = '```json\n{"searchTerms": ["term1", "term2"]}\n```'
        result = self.system._parse_json_output(output)
        
        assert result is not None
        assert "searchTerms" in result
    
    @pytest.mark.skipif(
        not os.environ.get("GOOGLE_API_KEY"),
        reason="Google API key not available"
    )
    def test_verify_claim_integration(self):
        """Integration test for claim verification (requires API key)."""
        result = self.system.verify_claim(
            claim_text="The sky is blue during clear weather",
            claim_category="general",
            sources=[],
        )
        
        assert "verificationResults" in result
        assert "finalStatus" in result
        assert "credibilityScore" in result
        assert "isValid" in result
        assert result["finalStatus"] in ["verified", "false"]
    
    def test_verify_claim_without_api_key(self):
        """Test that verification fails gracefully without API key."""
        import importlib
        import ai_agents
        
        original_key = os.environ.get("GOOGLE_API_KEY")
        if original_key:
            del os.environ["GOOGLE_API_KEY"]
        
        try:
            importlib.reload(ai_agents)
            new_system = ai_agents.MultiAgentVerificationSystem()
            
            with pytest.raises(ValueError, match="Google API key not configured"):
                new_system.verify_claim(
                    claim_text="Test claim",
                    claim_category="health",
                    sources=[],
                )
        finally:
            if original_key:
                os.environ["GOOGLE_API_KEY"] = original_key
                importlib.reload(ai_agents)


class TestAPIEndpoints:
    """Tests for Flask API endpoints."""
    
    def setup_method(self):
        """Set up the Flask test client."""
        os.environ["TESTING"] = "true"
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        from app import app
        from storage import storage
        
        self.storage = storage
        self.storage.claims.clear()
        self.storage.verifications.clear()
        self.storage.sources.clear()
        self.storage.agent_activities.clear()
        
        app.config['TESTING'] = True
        self.client = app.test_client()
    
    def test_get_stats(self):
        """Test the /api/stats endpoint."""
        response = self.client.get('/api/stats')
        
        assert response.status_code == 200
        data = response.get_json()
        assert "totalClaims" in data
        assert "verifiedToday" in data
        assert "activeAlerts" in data
    
    def test_get_trust_cards_empty(self):
        """Test getting trust cards when empty."""
        response = self.client.get('/api/trust-cards')
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
    
    def test_get_agent_activity(self):
        """Test the /api/agent-activity endpoint."""
        response = self.client.get('/api/agent-activity')
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
    
    def test_get_news(self):
        """Test the /api/news endpoint."""
        response = self.client.get('/api/news')
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) > 0
        
        for item in data:
            assert "id" in item
            assert "title" in item
            assert "category" in item
    
    def test_create_claim_valid(self):
        """Test creating a valid claim."""
        response = self.client.post('/api/claims', json={
            "text": "This is a test claim for verification purposes",
            "category": "health",
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert "id" in data
        assert data["text"] == "This is a test claim for verification purposes"
        assert data["category"] == "health"
    
    def test_create_claim_too_short(self):
        """Test creating a claim with text too short."""
        response = self.client.post('/api/claims', json={
            "text": "Short",
            "category": "health",
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data
    
    def test_create_claim_invalid_category(self):
        """Test creating a claim with invalid category."""
        response = self.client.post('/api/claims', json={
            "text": "This is a valid length claim",
            "category": "invalid_category",
        })
        
        assert response.status_code == 400
    
    def test_get_recent_claims(self):
        """Test the /api/claims/recent endpoint."""
        self.storage.create_claim(text="Test claim 1 for testing", category="health")
        self.storage.create_claim(text="Test claim 2 for testing", category="disaster")
        
        response = self.client.get('/api/claims/recent')
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 2
    
    def test_trust_cards_filter_by_category(self):
        """Test filtering trust cards by category."""
        self.storage.create_claim(text="Health claim test", category="health")
        self.storage.create_claim(text="Disaster claim test", category="disaster")
        
        response = self.client.get('/api/trust-cards?category=health')
        
        assert response.status_code == 200
        data = response.get_json()
        for card in data:
            assert card["claim"]["category"] == "health"
    
    def test_trust_cards_search(self):
        """Test searching trust cards."""
        self.storage.create_claim(text="Earthquake hits region", category="disaster")
        self.storage.create_claim(text="New health policy announced", category="health")
        
        response = self.client.get('/api/trust-cards?search=earthquake')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert "earthquake" in data[0]["claim"]["text"].lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
