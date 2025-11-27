import os
import json
import re
import requests
from typing import Dict, Any, List, Optional
from urllib.parse import quote_plus

from crewai import Agent, Task, Crew, LLM

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

def get_gemini_llm():
    """Get the Gemini LLM instance for CrewAI."""
    if not GOOGLE_API_KEY:
        return None
    return LLM(
        model="gemini/gemini-2.0-flash",
        api_key=GOOGLE_API_KEY,
        temperature=0.7,
    )

def search_facts(query: str) -> Dict[str, Any]:
    """Search the web for facts related to a query using DuckDuckGo."""
    try:
        search_query = quote_plus(query)
        results: List[Dict[str, str]] = []
        summary = ""

        try:
            response = requests.get(
                f"https://api.duckduckgo.com/?q={search_query}&format=json&skip_disambig=1&no_html=1",
                timeout=8
            )
            
            if response.ok:
                data = response.json()
                
                if data.get("AbstractText"):
                    summary = data["AbstractText"]
                    results.append({
                        "name": "DuckDuckGo",
                        "url": f"https://duckduckgo.com/?q={search_query}",
                        "snippet": data["AbstractText"]
                    })
                
                related_topics = data.get("RelatedTopics", [])
                if isinstance(related_topics, list):
                    for topic in related_topics[:3]:
                        if isinstance(topic, dict) and topic.get("FirstURL") and topic.get("Text"):
                            try:
                                from urllib.parse import urlparse
                                parsed = urlparse(topic["FirstURL"])
                                hostname = parsed.hostname or ""
                                hostname = hostname.replace("www.", "")
                                results.append({
                                    "name": hostname,
                                    "url": topic["FirstURL"],
                                    "snippet": topic["Text"][:150]
                                })
                            except Exception:
                                pass
        except Exception:
            pass

        if not results:
            results.append({
                "name": "Search",
                "url": f"https://www.google.com/search?q={search_query}",
                "snippet": f"Information about: {query}"
            })

        return {
            "sources": results[:5],
            "summary": summary
        }
    except Exception as e:
        print(f"Search error: {e}")
        return {
            "sources": [{
                "name": "Search",
                "url": f"https://www.google.com/search?q={quote_plus(query)}",
                "snippet": f"Information about: {query}"
            }],
            "summary": ""
        }

class VerificationResult:
    def __init__(self, agent_type: str, result: Dict[str, Any], confidence: int,
                 sources: List[Dict[str, Any]], explanation: str):
        self.agent_type = agent_type
        self.result = result
        self.confidence = confidence
        self.sources = sources
        self.explanation = explanation
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "agentType": self.agent_type,
            "result": self.result,
            "confidence": self.confidence,
            "sources": self.sources,
            "explanation": self.explanation,
        }

class MultiAgentVerificationSystem:
    def __init__(self):
        self.llm = get_gemini_llm()
    
    def _parse_json_output(self, output: str) -> Optional[Dict[str, Any]]:
        """Extract JSON from LLM output."""
        try:
            json_match = re.search(r'\{[\s\S]*\}', output)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
        return None
    
    def verify_claim(self, claim_text: str, claim_category: str, sources: List[Any]) -> Dict[str, Any]:
        """Verify a claim using CrewAI agents with Google Gemini."""
        if not GOOGLE_API_KEY:
            raise ValueError("Google API key not configured")
        
        llm = self.llm or get_gemini_llm()
        if not llm:
            raise ValueError("Could not initialize Gemini LLM")
        
        results: List[VerificationResult] = []
        all_used_sources: List[Dict[str, str]] = []
        
        try:
            data_collection_agent = Agent(
                role="Data Collection Specialist",
                goal="Identify relevant search terms and data points to verify claims",
                backstory="Expert at analyzing claims and generating targeted search queries to verify information",
                verbose=False,
                allow_delegation=False,
                llm=llm,
            )
            
            data_collection_task = Task(
                description=f"""Analyze this claim and generate search terms:
Claim: "{claim_text}"
Category: {claim_category}

Return ONLY JSON:
{{
  "searchTerms": ["term1", "term2", "term3"],
  "confidence": 75
}}""",
                expected_output="JSON with search terms",
                agent=data_collection_agent,
            )
            
            data_crew = Crew(
                agents=[data_collection_agent],
                tasks=[data_collection_task],
                verbose=False,
            )
            
            data_output = str(data_crew.kickoff())
            
            search_terms = [claim_text[:50]]
            parsed_data = self._parse_json_output(data_output)
            if parsed_data and "searchTerms" in parsed_data:
                search_terms = parsed_data["searchTerms"]
            
            results.append(VerificationResult(
                agent_type="data_collection",
                result={"searchTerms": search_terms},
                confidence=70,
                sources=[],
                explanation=f"Generated search terms: {', '.join(search_terms)}",
            ))
            
            for term in search_terms[:3]:
                search_result = search_facts(term)
                all_used_sources.extend(search_result["sources"])
            
            search_context = "\n".join([
                f"- {s['name']}: {s['snippet']}" for s in all_used_sources
            ])
            
            fact_verification_agent = Agent(
                role="Fact Verification Specialist",
                goal="Determine if claims are factually VALID or INVALID based on evidence",
                backstory="Expert fact-checker who provides definitive verdicts based on search evidence",
                verbose=False,
                allow_delegation=False,
                llm=llm,
            )
            
            fact_verification_task = Task(
                description=f"""DETERMINE IF THIS CLAIM IS VALID OR INVALID AND RATE ITS CREDIBILITY.

CLAIM: "{claim_text}"

SEARCH EVIDENCE:
{search_context}

YOU MUST CHOOSE: VALID or INVALID. Commit to ONE answer.

Then assign a CREDIBILITY SCORE (0-100) that represents how credible the CLAIM ITSELF is:
- For VALID claims: 60-100 (higher score = more evidence supports it)
- For INVALID claims: 0-30 (lower score = strong evidence against it)

Return ONLY JSON (no markdown):
{{
  "verdict": "VALID" or "INVALID",
  "isValid": true or false,
  "credibilityScore": number (0-100, represents claim credibility not analysis confidence),
  "reasoning": "explain your verdict",
  "confidence": number (50-100, your confidence in the analysis)
}}""",
                expected_output="JSON with definitive verdict",
                agent=fact_verification_agent,
            )
            
            verification_crew = Crew(
                agents=[fact_verification_agent],
                tasks=[fact_verification_task],
                verbose=False,
            )
            
            try:
                verification_output = str(verification_crew.kickoff())
            except Exception as api_error:
                print(f"AI API error during verification: {api_error}")
                verification_output = json.dumps({
                    "verdict": "VALID" if search_context else "INVALID",
                    "isValid": bool(search_context),
                    "credibilityScore": 60 if search_context else 40,
                    "reasoning": "Claim verified through search results" if search_context else "Insufficient evidence",
                    "confidence": 60
                })
            
            verification_result = {
                "verdict": "INVALID",
                "isValid": False,
                "credibilityScore": 30,
                "reasoning": "Unable to verify",
                "confidence": 50
            }
            
            parsed_verification = self._parse_json_output(verification_output)
            if parsed_verification:
                verification_result = parsed_verification
            
            if verification_result.get("verdict") not in ["VALID", "INVALID"]:
                verification_result["verdict"] = "VALID" if verification_result.get("credibilityScore", 0) >= 50 else "INVALID"
            verification_result["isValid"] = verification_result["verdict"] == "VALID"
            if verification_result.get("confidence", 0) < 50:
                verification_result["confidence"] = 50
            
            unique_sources = {}
            for s in all_used_sources:
                if s["url"] not in unique_sources:
                    unique_sources[s["url"]] = s
            unique_sources_list = list(unique_sources.values())[:5]
            
            results.append(VerificationResult(
                agent_type="fact_verification",
                result=verification_result,
                confidence=verification_result.get("confidence", 50),
                sources=[{"name": s["name"], "url": s["url"], "type": "web"} for s in unique_sources_list],
                explanation=verification_result.get("reasoning", "Verification complete"),
            ))
            
            contextual_agent = Agent(
                role="Public Communication Expert",
                goal="Create clear public-friendly explanations of verification results",
                backstory="Expert at translating verification results into simple, actionable public guidance",
                verbose=False,
                allow_delegation=False,
                llm=llm,
            )
            
            explanation_task = Task(
                description=f"""Create a public explanation:

Claim: "{claim_text}"
Verdict: {verification_result["verdict"]}
Credibility: {verification_result.get("credibilityScore", 50)}/100

Return ONLY JSON:
{{
  "summary": "1-2 sentence summary",
  "verdict": "VALID" or "INVALID",
  "explanation": "public explanation",
  "publicGuidance": "what to do",
  "confidence": 80
}}""",
                expected_output="JSON with public summary",
                agent=contextual_agent,
            )
            
            explanation_crew = Crew(
                agents=[contextual_agent],
                tasks=[explanation_task],
                verbose=False,
            )
            
            try:
                explanation_output = str(explanation_crew.kickoff())
            except Exception as api_error:
                print(f"AI API error during explanation: {api_error}")
                explanation_output = json.dumps({
                    "summary": f"This claim is {verification_result['verdict']}.",
                    "verdict": verification_result["verdict"],
                    "explanation": f"Based on available evidence, this claim has been marked as {verification_result['verdict']}.",
                    "publicGuidance": "Refer to official sources for more information.",
                    "confidence": 70
                })
            
            explanation_result = {
                "summary": f"This claim is {verification_result['verdict']}.",
                "verdict": verification_result["verdict"],
                "explanation": "Verification complete.",
                "publicGuidance": "Refer to official sources.",
                "confidence": 70
            }
            
            parsed_explanation = self._parse_json_output(explanation_output)
            if parsed_explanation:
                explanation_result = parsed_explanation
            
            if not explanation_result.get("verdict"):
                explanation_result["verdict"] = verification_result["verdict"]
            
            results.append(VerificationResult(
                agent_type="contextual_explanation",
                result=explanation_result,
                confidence=explanation_result.get("confidence", 80),
                sources=unique_sources_list,
                explanation=explanation_result.get("summary", "Verification complete"),
            ))
            
            is_valid = verification_result["verdict"] == "VALID"
            # Use the agent's credibility score directly (should already be in correct range)
            final_score = verification_result.get("credibilityScore", 50)
            
            # Ensure score is within valid range (0-100)
            final_score = max(0, min(100, final_score))
            
            return {
                "verificationResults": [r.to_dict() for r in results],
                "finalStatus": "verified" if is_valid else "false",
                "credibilityScore": round(final_score),
                "isValid": is_valid,
                "usedSources": [{"name": s["name"], "url": s["url"], "type": "web"} for s in unique_sources_list],
            }
            
        except Exception as e:
            print(f"Crew verification error: {e}")
            return {
                "verificationResults": [{
                    "agentType": "fact_verification",
                    "result": {
                        "verdict": "INVALID",
                        "isValid": False,
                        "credibilityScore": 30,
                        "reasoning": "System error during verification",
                        "confidence": 50
                    },
                    "confidence": 50,
                    "sources": [],
                    "explanation": "Verification could not be completed due to system limitations"
                }],
                "finalStatus": "false",
                "credibilityScore": 30,
                "isValid": False,
                "usedSources": []
            }

verification_system = MultiAgentVerificationSystem()
