import json
from typing import Dict, List, Optional
from db_service import get_all_resumes


# --- Target Profile Definition (New) ---

def define_target_profile(target_area: str) -> Dict:
    """Defines the keywords and weights for a specific case competition type."""
    # Weights for a Marketing/Strategy Case Competition (Total = 100)
    if target_area.lower() == "marketing":
        return {
            "title": "Marketing & Strategy Case Competition",
            "weights": {
                "skills_relevance": 40,
                "aptitude": 30,  # Based on LLM's 'reputation' score
                "soft_factors": 15,  # Based on Interests/Achievements
                "diversity_bonus": 15
            },
            "keywords": [
                "marketing", "product", "strategy", "positioning",
                "consumer", "analytics", "consulting", "finance"
            ],
            "interest_keywords": ["case studies", "strategy", "geopolitics", "analysis", "psychology", "business"]
        }
    # Add other profiles (e.g., 'finance', 'operations') here later.
    return {"weights": {}, "keywords": [], "interest_keywords": []}


# --- Scoring Core (New) ---

def calculate_individual_alignment(cv_data: Dict, target_profile: Dict) -> Dict:
    """Calculates one CV's score against the target profile (Max 85 before diversity bonus)."""
    weights = target_profile['weights']
    keywords = target_profile['keywords']
    interest_keywords = target_profile['interest_keywords']

    # 1. Skills & Experience Relevance (Max 40)
    score_skills_exp = 0
    all_text = " ".join(cv_data.get('skills', [])).lower()
    for exp in cv_data.get('experience', []):
        all_text += f" {exp.get('title', '').lower()}"

    # +5 points for each primary keyword found, capped at 40
    for keyword in keywords:
        if keyword in all_text:
            score_skills_exp += 5
    score_skills_exp = min(score_skills_exp, weights["skills_relevance"])

    # 2. Aptitude Score (Reputation) (Max 30)
    # Scale LLM's 1.0-5.0 reputation score up to the max weight of 30
    reputation = cv_data.get('reputation', 1.0)
    score_aptitude = (reputation / 5.0) * weights["aptitude"]

    # 3. Soft Factors (Interests/Certifications) (Max 15)
    score_soft = 0
    soft_text = " ".join(cv_data.get('interests', [])).lower()
    soft_text += " ".join(cv_data.get('certifications', [])).lower()

    # +3 points for each relevant interest/certification keyword
    for keyword in interest_keywords:
        if keyword in soft_text:
            score_soft += 3
    score_soft = min(score_soft, weights["soft_factors"])

    return {
        "name": cv_data['name'],
        "roll_no": cv_data['roll_no'],
        "total_individual_score": round(score_skills_exp + score_aptitude + score_soft, 2),
        "scores_breakdown": {
            "skills_exp_relevance": round(score_skills_exp, 2),
            "aptitude": round(score_aptitude, 2),
            "soft_factors": round(score_soft, 2)
        }
    }


def calculate_team_diversity(cv1: Dict, cv2: Dict) -> float:
    """Calculates a diversity bonus (Max 15) based on experience domain overlap."""
    # Use job titles/company names to determine primary domains
    domain_texts = [
        " ".join(e.get('title', '') + e.get('company', '') for e in cv1.get('experience', [])).lower(),
        " ".join(e.get('title', '') + e.get('company', '') for e in cv2.get('experience', [])).lower()
    ]

    # Check for keywords that represent distinct domains
    domain_keywords = {
        'tech': ['software', 'developer', 'engineer', 'coding'],
        'consulting': ['consultant', 'ey', 'deloitte', 'kpmg', 'pwc'],
        'finance': ['finance', 'investing', 'analysis', 'accounting']
    }

    domains_1 = set()
    domains_2 = set()

    # Simple domain tagging for CV 1
    for domain, keywords in domain_keywords.items():
        if any(k in domain_texts[0] for k in keywords):
            domains_1.add(domain)

    # Simple domain tagging for CV 2
    for domain, keywords in domain_keywords.items():
        if any(k in domain_texts[1] for k in keywords):
            domains_2.add(domain)

    # Diversity logic: If the primary domains are different, award a high bonus
    if not domains_1.intersection(domains_2) or len(domains_1.union(domains_2)) > len(domains_1):
        return 15.0  # High Diversity Bonus (e.g., Tech + Consulting)
    else:
        return 5.0  # Low Diversity Bonus (e.g., Tech + Tech or both non-relevant)


# --- Main Service Function (Updated) ---

def get_team_suitability_score(name_1: str, name_2: str, target_area: str = "marketing") -> Optional[Dict]:
    """
    Fetches two resumes and calculates a Team Suitability Score for a specific target area.
    """
    all_resumes = get_all_resumes()

    # 1. Identify the two resumes
    cv1 = next((r for r in all_resumes if r['name'].lower() == name_1.lower()), None)
    cv2 = next((r for r in all_resumes if r['name'].lower() == name_2.lower()), None)

    if not cv1 or not cv2:
        return {"error": "One or both resumes not found in the database. Ensure names match the extracted data."}

    target_profile = define_target_profile(target_area)
    if not target_profile['weights']:
        return {"error": f"Target profile '{target_area}' not defined."}

    print(f"\nCalculating Suitability for {cv1['name']} and {cv2['name']} for a {target_profile['title']}...")

    # 2. Calculate Individual Alignment
    score_person_1 = calculate_individual_alignment(cv1, target_profile)
    score_person_2 = calculate_individual_alignment(cv2, target_profile)

    # 3. Calculate Team Synergy/Diversity Bonus (Max 15)
    diversity_bonus = calculate_team_diversity(cv1, cv2)

    # 4. Calculate Final Team Score
    # The final team score is the SUM of individual alignment scores PLUS the diversity bonus.
    # We take the average of the individual scores to represent the team's baseline
    # and add the diversity bonus to ensure the maximum is capped near 100.

    avg_individual_score = (score_person_1['total_individual_score'] + score_person_2['total_individual_score']) / 2

    # Max possible individual score is 85 (before bonus). Max team score is capped near 100.
    final_team_score = avg_individual_score + diversity_bonus

    return {
        "target_competition": target_profile['title'],
        "team_suitability_score": round(min(final_team_score, 100), 2),  # Cap at 100
        "max_potential_score": 70,
        "team_components": [score_person_1, score_person_2],
        "synergy_breakdown": {
            "diversity_bonus": round(diversity_bonus, 2),
            "note": "High diversity bonus (15.0) indicates distinct pre-MBA domains (e.g., Tech vs. Consulting)."
        }
    }


# --- Example Usage (Run this file directly) ---
if __name__ == "__main__":
    # ⚠️ NOTE: You must run main.py twice to save at least two CVs first!

    # Assuming you have Vishal Vijayvergiya and Shrey Soni in your DB
    name_a = "Shrey Soni"
    name_b = "Vishal Vijayvergiya"
    target_comp = "marketing"  # Options: "marketing"

    comparison_result = get_team_suitability_score(name_a, name_b, target_comp)

    print("\n" + "=" * 50)
    print("--- Targeted Team Suitability Score ---")
    print("=" * 50)
    print(json.dumps(comparison_result, indent=4))