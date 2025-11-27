import time
import random
import threading
from datetime import datetime

from storage import storage
from ai_agents import verification_system

def log(message: str):
    formatted_time = datetime.now().strftime("%I:%M:%S %p")
    print(f"{formatted_time} [seed] {message}")

def seed_initial_data():
    """Seed the database with initial sample claims."""
    sources = storage.get_all_sources()
    
    sample_claims = [
        {
            "text": "Earthquake measuring 7.5 magnitude hits coastal region, tsunami warning issued for nearby islands",
            "category": "disaster",
            "status": "under_review",
            "source_count": 0,
        },
        {
            "text": "New variant of virus detected in multiple countries with increased transmission rate",
            "category": "health",
            "status": "under_review",
            "source_count": 0,
        },
        {
            "text": "Social media rumor claims water supply contaminated in major city centers",
            "category": "social",
            "status": "under_review",
            "source_count": 0,
        },
    ]
    
    for claim_data in sample_claims:
        claim = storage.create_claim(
            text=claim_data["text"],
            category=claim_data["category"],
            status=claim_data["status"],
            source_count=claim_data["source_count"],
        )
        
        storage.create_agent_activity(
            agent_type="data_collection",
            action="Claim submitted for verification",
            claim_id=claim.id,
            status="completed",
            metadata={"category": claim.category},
        )
        
        def verify_claim_async(claim_to_verify, delay):
            time.sleep(delay)
            try:
                verification_result = verification_system.verify_claim(
                    claim_text=claim_to_verify.text,
                    claim_category=claim_to_verify.category,
                    sources=sources,
                )
                
                for result in verification_result.get("verificationResults", []):
                    storage.create_verification(
                        claim_id=claim_to_verify.id,
                        agent_type=result["agentType"],
                        result=result["result"],
                        confidence=result.get("confidence"),
                        sources=result.get("sources"),
                        explanation=result.get("explanation"),
                    )
                    
                    storage.create_agent_activity(
                        agent_type=result["agentType"],
                        action=f"Completed {result['agentType'].replace('_', ' ')}",
                        claim_id=claim_to_verify.id,
                        status="completed",
                        metadata={"confidence": result.get("confidence")},
                    )
                
                storage.update_claim(
                    claim_to_verify.id,
                    status=verification_result["finalStatus"],
                    credibility_score=verification_result["credibilityScore"],
                    source_count=len(sources),
                    verified_at=datetime.now(),
                )
                
                storage.create_agent_activity(
                    agent_type="public_communication",
                    action="Trust Card published",
                    claim_id=claim_to_verify.id,
                    status="completed",
                    metadata={
                        "status": verification_result["finalStatus"],
                        "score": verification_result["credibilityScore"],
                    },
                )
                
                log(f"Seeded and verified claim: {claim_to_verify.text[:50]}...")
                
            except Exception as e:
                log(f"Error seeding claim: {e}")
        
        delay = random.random() * 3
        thread = threading.Thread(target=verify_claim_async, args=(claim, delay))
        thread.daemon = True
        thread.start()
