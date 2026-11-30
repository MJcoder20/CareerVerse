
CAREERS = [
    {
        "career": "Software Engineer",
        "description": "Design, build, test, and maintain software applications and systems.",
        "interests": ["software", "technology", "science", "engineering"],
        "strengths": ["problem_solving", "technical", "analysis"],
        "work_styles": ["independent", "collaborative", "flexible"],
        "priorities": ["learning", "income", "flexibility"],
        "reality_check": "Expect debugging, continuous learning, deadlines, and time spent investigating problems."
    },

    {
        "career": "AI / Machine Learning Engineer",
        "description": "Build, train, evaluate, and deploy machine-learning models that solve real-world problems.",
        "interests": ["software", "technology", "science", "engineering"],
        "strengths": ["problem_solving", "technical", "analysis"],
        "work_styles": ["independent", "collaborative", "structured"],
        "priorities": ["learning", "income", "impact"],
        "reality_check": "Expect experimentation, complex debugging, imperfect datasets, continuous learning, and careful model evaluation."
    },

    {
        "career": "Cybersecurity Analyst",
        "description": "Protect systems and networks by identifying threats, investigating security incidents, and reducing cybersecurity risks.",
        "interests": ["software", "technology", "engineering", "science"],
        "strengths": ["analysis", "problem_solving", "technical"],
        "work_styles": ["independent", "structured", "collaborative"],
        "priorities": ["impact", "learning", "stability"],
        "reality_check": "Expect continuous learning, detailed investigations, security alerts, incident pressure, and responsibility for protecting sensitive systems."
    },

    {
        "career": "UI/UX Designer",
        "description": "Design intuitive and accessible digital experiences by researching user needs, creating interfaces, and testing usability.",
        "interests": ["design", "software", "business"],
        "strengths": ["creativity", "communication", "analysis"],
        "work_styles": ["independent", "collaborative", "structured"],
        "priorities": ["creativity", "impact", "learning"],
        "reality_check": "Expect user research, wireframing, prototyping, design feedback, usability testing, and collaboration with developers and product teams."
    },

    {
        "career": "Digital Marketing Specialist",
        "description": "Plan, analyze, and optimize digital advertising campaigns by understanding audiences, measuring performance, and improving marketing results.",
        "interests": ["business", "design", "technology"],
        "strengths": ["analysis", "creativity", "communication"],
        "work_styles": ["collaborative", "structured", "independent"],
        "priorities": ["impact", "learning", "creativity"],
        "reality_check": "Expect campaign reporting, audience research, content collaboration, performance analysis, testing, and frequent optimization based on measurable results."
    },

    {
        "career": "Data Analyst",
        "description": "Analyze data, identify trends, and create reports that help organizations make better decisions.",
        "interests": ["science", "software", "business"],
        "strengths": ["analysis", "problem_solving", "technical", "organization"],
        "work_styles": ["independent", "collaborative", "structured"],
        "priorities": ["learning", "income", "impact"],
        "reality_check": "Expect cleaning messy data, checking accuracy, building reports, and explaining findings to non-technical stakeholders."
    },
    {
        "career": "Data Scientist",
        "description": "Use statistics, programming, and data to discover patterns and support decisions.",
        "interests": ["science", "software", "business"],
        "strengths": ["analysis", "problem_solving", "technical"],
        "work_styles": ["independent", "collaborative", "structured"],
        "priorities": ["learning", "income", "impact"],
        "reality_check": "Expect messy datasets, uncertain results, technical troubleshooting, and explaining complex findings."
    },
    {
        "career": "Architect",
        "description": "Design functional, safe, and visually engaging buildings and spaces while balancing creativity, sustainability, and practical requirements.",
        "interests": ["design", "art", "engineering"],
        "strengths": ["creativity", "problem_solving", "attention_to_detail"],
        "work_styles": ["independent", "collaborative", "structured"],
        "priorities": ["creativity", "impact", "learning"],
        "reality_check": "Expect client briefs, site analysis, technical drawings, design revisions, building regulations, budget constraints, and coordination with engineers and construction teams."
    },

    {
        "career": "Medical Doctor",
        "description": "Assess patients, interpret clinical information, and coordinate safe, evidence-based care as part of a healthcare team.",
        "interests": ["healthcare", "science", "helping_people"],
        "strengths": ["problem_solving", "attention_to_detail", "communication"],
        "work_styles": ["collaborative", "structured", "responsible"],
        "priorities": ["impact", "learning", "stability"],
        "reality_check": "Expect demanding medical studies, supervised clinical training, patient communication, detailed documentation, teamwork, shift work, and professional responsibilities."
    },

    {
        "career": "Nurse",
        "description": "Provide compassionate patient care, monitor health conditions, communicate clinical observations, and support safe recovery as part of a healthcare team.",
        "interests": ["healthcare", "science", "helping_people"],
        "strengths": ["empathy", "attention_to_detail", "communication", "organization"],
        "work_styles": ["collaborative", "structured", "fast_paced", "responsible"],
        "priorities": ["impact", "stability", "learning"],
        "reality_check": "Expect demanding nursing education, supervised clinical placements, patient monitoring, detailed documentation, emotional responsibility, teamwork, shift work, and professional accountability."
    },


    {
        "career": "Graphic Designer",
        "description": "Create visual concepts, brand identities, and digital graphics using typography, color theory, composition, and creative problem-solving.",
        "interests": ["design", "art", "technology"],
        "strengths": ["creativity", "communication", "attention_to_detail"],
        "work_styles": ["independent", "collaborative", "structured"],
        "priorities": ["creativity", "impact", "learning"],
        "reality_check": "Expect client briefs, design research, concept development, revisions, typography, branding, visual asset production, and presenting creative decisions."
    },
    {
        "career": "Teacher",
        "description": "Plan learning experiences, explain concepts, and support student development.",
        "interests": ["education", "science", "helping_people"],
        "strengths": ["communication", "empathy", "organization", "creativity"],
        "work_styles": ["collaborative", "structured", "fast_paced"],
        "priorities": ["impact", "stability", "learning"],
        "reality_check": "Expect lesson preparation, classroom management, repetitive tasks, and varied student needs."
    },
    {
        "career": "Lawyer",
        "description": "Research legal issues, prepare arguments, advise clients, and represent their interests.",
        "interests": ["law", "business"],
        "strengths": ["analysis", "communication", "organization"],
        "work_styles": ["structured", "independent", "collaborative"],
        "priorities": ["impact", "income", "stability"],
        "reality_check": "Expect extensive reading, detailed documentation, deadlines, negotiation, and difficult cases."
    }
]


def calculate_match(selected: list[str], career_values: list[str]) -> float:
    if not selected:
        return 0

    return len(set(selected) & set(career_values)) / len(set(selected))


def recommend_careers(data):
    weights = {
        "interests": 0.40,
        "strengths": 0.30,
        "work_styles": 0.15,
        "priorities": 0.15,
    }

    recommendations = []

    for career in CAREERS:
        score = 0
        reasons = []

        for category, weight in weights.items():
            selected = getattr(data, category)
            matches = set(selected) & set(career[category])

            score += calculate_match(
                selected, career[category]
            ) * weight

            if matches:
                reasons.append(
                    f"Your {category.replace('_', ' ')} align with this career."
                )

        recommendations.append({
            "career": career["career"],
            "description": career["description"],
            "match_score": round(score * 100),
            "reasons": reasons,
            "reality_check": career["reality_check"],
        })

    recommendations.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    return recommendations[:5]
