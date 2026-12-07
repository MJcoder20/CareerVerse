
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.assessment import Assessment
from app.models.simulation import SimulationSession


ASSESSMENT_PROFILES = {
    "architect": {
        "max_score": 30,
        "skills": {
            "design_planning": {
                "label": "Design Planning",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced architectural programming, sustainable design strategies, building regulations, and integrated project planning.",
                    "intermediate": "Practice developing architectural briefs, preparing concept proposals, evaluating building materials, and balancing project constraints.",
                    "beginner": "Learn architectural design principles, project requirements analysis, basic building systems, and sustainable design fundamentals.",
                },
                "roadmap": {
                    "tasks": [
                        "Analyze an architectural project brief and identify its functional, environmental, and budget requirements.",
                        "Create concept sketches and design proposals for a small residential or community building.",
                        "Compare sustainable materials and evaluate their cost, durability, and environmental impact.",
                    ],
                    "project": "Develop a complete concept proposal for a small sustainable community center, including its design brief, site analysis, and material selection.",
                    "goal": "Complete three architectural concept projects and justify your design decisions using functional, environmental, and budget considerations.",
                },
            },
            "spatial_design": {
                "label": "Spatial Design",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced spatial organization, circulation analysis, universal design, environmental performance, and complex building layouts.",
                    "intermediate": "Practice space planning, circulation design, accessibility, architectural visualization, and the coordination of functional building zones.",
                    "beginner": "Strengthen your understanding of scale, proportion, spatial relationships, floor plans, and basic architectural drawing.",
                },
                "roadmap": {
                    "tasks": [
                        "Create a functional floor plan for a small building with clearly defined spaces and circulation paths.",
                        "Redesign a building layout to improve accessibility, natural lighting, and user movement.",
                        "Produce basic architectural drawings and a 3D visualization of a proposed space.",
                    ],
                    "project": "Design a small public facility with floor plans, circulation diagrams, and a basic 3D architectural model.",
                    "goal": "Complete three spatial design projects demonstrating functional layouts, accessibility, and effective use of space.",
                },
            },
            "problem_solving": {
                "label": "Problem Solving",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop expertise in resolving complex design constraints, evaluating structural and environmental trade-offs, and coordinating multidisciplinary solutions.",
                    "intermediate": "Practice evaluating design alternatives, resolving construction constraints, and balancing safety, sustainability, and project budgets.",
                    "beginner": "Build structured problem-solving skills by identifying design constraints, comparing alternatives, and explaining architectural decisions.",
                },
                "roadmap": {
                    "tasks": [
                        "Identify design constraints in an architectural case study and propose practical solutions.",
                        "Compare alternative materials and building strategies based on cost, durability, and sustainability.",
                        "Revise an architectural concept in response to client feedback while preserving its essential requirements.",
                    ],
                    "project": "Prepare an architectural problem-solving case study showing how you resolved budget, accessibility, and sustainability challenges.",
                    "goal": "Complete three architectural design challenges and document the constraints, alternatives, and reasoning behind your solutions.",
                },
            },
        },
        "summaries": {
            "advanced": (
                "Excellent performance. You demonstrated strong architectural "
                "planning, spatial design, and practical problem-solving skills."
            ),
            "good": (
                "Good performance. You showed solid architectural foundations "
                "with opportunities to improve design planning and spatial development."
            ),
            "developing": (
                "Developing performance. You demonstrated potential but should "
                "strengthen architectural design, spatial organization, and decision-making."
            ),
            "beginner": (
                "Your performance indicates that more practice is needed with "
                "architectural principles, spatial design, and structured problem-solving."
            ),
        },
    },


    "medical-doctor": {
        "max_score": 30,
        "skills": {
            "clinical_reasoning": {
                "label": "Clinical Reasoning",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Strengthen clinical reasoning through complex case analysis, evidence-based practice, differential diagnosis concepts, and critical evaluation of clinical information under appropriate supervision.",
                    "intermediate": "Practice interpreting clinical case information, identifying relevant findings, comparing possible explanations, and explaining decisions using evidence-based principles.",
                    "beginner": "Learn the foundations of clinical reasoning, medical terminology, basic human anatomy and physiology, and structured approaches to understanding patient cases.",
                },
                "roadmap": {
                    "tasks": [
                        "Analyze three educational patient case studies and identify the key symptoms, relevant history, and information requiring further assessment.",
                        "Practice organizing clinical findings and comparing possible explanations using reputable educational medical resources.",
                        "Review evidence-based clinical case discussions and explain how available information supports different clinical considerations.",
                    ],
                    "project": "Prepare an educational clinical case analysis demonstrating structured reasoning, interpretation of findings, and evidence-based discussion.",
                    "goal": "Complete three clinical case analyses and clearly explain your reasoning using reliable medical learning resources.",
                },
            },
            "patient_assessment": {
                "label": "Patient Assessment",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop a deeper understanding of comprehensive patient assessment, clinical documentation, interpretation of observations, and multidisciplinary communication through supervised training.",
                    "intermediate": "Practice structured history-taking concepts, understanding vital signs, recognizing relevant clinical findings, and organizing patient information.",
                    "beginner": "Study basic anatomy, physiology, medical terminology, patient communication, and the principles of structured patient assessment.",
                },
                "roadmap": {
                    "tasks": [
                        "Study the structure of a patient medical history, including presenting concerns, relevant background, and current symptoms.",
                        "Review educational examples of vital signs and learn how healthcare professionals document observations.",
                        "Practice organizing fictional patient information into a clear, structured assessment summary.",
                    ],
                    "project": "Create a fictional patient assessment portfolio containing a structured medical history, documented observations, and an organized clinical summary.",
                    "goal": "Complete three fictional patient assessment exercises demonstrating accurate organization, clear documentation, and effective communication.",
                },
            },
            "patient_safety": {
                "label": "Patient Safety",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced patient safety principles, clinical risk management, healthcare quality improvement, infection prevention, and multidisciplinary safety communication.",
                    "intermediate": "Develop your understanding of patient safety protocols, escalation procedures, infection prevention, and identifying potential risks in healthcare scenarios.",
                    "beginner": "Learn the fundamentals of patient safety, professional responsibility, confidentiality, infection prevention, and effective healthcare teamwork.",
                },
                "roadmap": {
                    "tasks": [
                        "Study fundamental patient safety principles and identify potential risks in fictional healthcare scenarios.",
                        "Review educational case studies involving communication errors, infection prevention, and patient identification.",
                        "Analyze a fictional healthcare incident and propose improvements using established patient safety principles.",
                    ],
                    "project": "Develop a patient safety improvement proposal for a fictional healthcare facility, identifying risks and recommending evidence-based improvements.",
                    "goal": "Complete three patient safety case studies and demonstrate an understanding of risk awareness, professional responsibility, and effective teamwork.",
                },
            },
        },
        "summaries": {
            "advanced": (
                "Excellent performance. You demonstrated strong clinical "
                "reasoning, patient assessment knowledge, and patient safety awareness."
            ),
            "good": (
                "Good performance. You showed solid foundations in clinical "
                "reasoning and patient assessment, with opportunities to strengthen patient safety knowledge."
            ),
            "developing": (
                "Developing performance. You demonstrated potential but should "
                "strengthen clinical reasoning, structured assessment, and patient safety principles."
            ),
            "beginner": (
                "Your performance indicates that more practice is needed with "
                "clinical fundamentals, patient assessment concepts, and healthcare safety principles."
            ),
        },
    },


    "nurse": {
        "max_score": 30,
        "skills": {
            "patient_monitoring": {
                "label": "Patient Monitoring",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop advanced knowledge of patient monitoring, trends in clinical observations, early recognition of deterioration, and appropriate escalation through supervised clinical learning.",
                    "intermediate": "Practice interpreting educational examples of vital signs, recognizing changes in patient condition, documenting observations, and understanding escalation procedures.",
                    "beginner": "Learn the fundamentals of vital signs, basic anatomy and physiology, patient observation, and the importance of regular monitoring.",
                },
                "roadmap": {
                    "tasks": [
                        "Study the purpose and meaning of common vital signs using reputable nursing education resources.",
                        "Review fictional patient observation charts and identify changes that may require clinical review.",
                        "Practice writing clear observation summaries and explaining when concerns should be escalated.",
                    ],
                    "project": "Create an educational patient-monitoring portfolio using fictional observation charts, documented trends, and appropriate escalation considerations.",
                    "goal": "Complete three patient-monitoring case studies demonstrating accurate observation, recognition of concerning changes, and clear documentation.",
                },
            },
            "clinical_observation": {
                "label": "Clinical Observation",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Strengthen comprehensive clinical observation, patient assessment, interpretation of findings, and structured communication through supervised nursing practice.",
                    "intermediate": "Practice gathering relevant patient information, recognizing changes in physical condition, documenting findings, and communicating observations clearly.",
                    "beginner": "Build foundations in patient observation, basic assessment concepts, medical terminology, and effective patient communication.",
                },
                "roadmap": {
                    "tasks": [
                        "Study structured approaches to collecting patient information and documenting relevant observations.",
                        "Analyze fictional nursing case studies and identify important changes in a patient's reported symptoms and condition.",
                        "Practice preparing concise patient handover summaries using a structured communication framework such as SBAR.",
                    ],
                    "project": "Develop a fictional nursing case portfolio containing patient observation notes, structured handovers, and assessment summaries.",
                    "goal": "Complete three clinical observation exercises demonstrating attention to detail, clear documentation, and effective communication.",
                },
            },
            "patient_safety": {
                "label": "Patient Safety",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced patient safety, infection prevention, clinical risk management, quality improvement, and multidisciplinary coordination in healthcare environments.",
                    "intermediate": "Develop knowledge of patient identification, infection prevention, safe documentation, escalation procedures, and continuity of care.",
                    "beginner": "Learn fundamental nursing responsibilities, patient dignity, confidentiality, infection prevention, and basic healthcare safety principles.",
                },
                "roadmap": {
                    "tasks": [
                        "Study fundamental patient safety principles, including patient identification, confidentiality, and infection prevention.",
                        "Review fictional healthcare incidents and identify potential risks involving communication, documentation, and continuity of care.",
                        "Prepare a patient safety checklist based on reputable healthcare education resources and established safety principles.",
                    ],
                    "project": "Create a patient safety improvement proposal for a fictional hospital ward, identifying potential risks and suggesting practical improvements.",
                    "goal": "Complete three patient safety case studies demonstrating risk awareness, professional responsibility, and safe teamwork.",
                },
            },
        },
        "summaries": {
            "advanced": (
                "Excellent performance. You demonstrated strong patient monitoring, "
                "clinical observation, and patient safety awareness."
            ),
            "good": (
                "Good performance. You showed solid nursing foundations, with "
                "opportunities to strengthen patient monitoring and clinical observation."
            ),
            "developing": (
                "Developing performance. You demonstrated potential but should "
                "strengthen observation, documentation, and patient safety knowledge."
            ),
            "beginner": (
                "Your performance indicates that more practice is needed with "
                "nursing fundamentals, patient monitoring, and safe patient care."
            ),
        },
    },


    "software-engineer": {
        "max_score": 30,
        "skills": {
            "problem_solving": {
                "label": "Problem-solving",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Practice unfamiliar incidents with incomplete evidence and multiple possible root causes.",
                    "intermediate": "Practice breaking complex problems into smaller investigation steps.",
                    "beginner": "Work through structured debugging exercises and explain your reasoning at each step.",
                },
                "practice_challenges": {
                    "advanced": "Investigate a production incident with incomplete evidence, identify at least three possible root causes, and justify your final solution.",
                    "intermediate": "Analyze a simulated application failure using the 5 Whys technique and document the investigation steps.",
                    "beginner": "Complete a guided debugging exercise: identify an error, trace its cause, and explain how you would fix it.",
                },
                "roadmap": {
                    "tasks": [
                        "Solve three debugging challenges with incomplete information.",
                        "Practice identifying root causes using the 5 Whys technique.",
                        "Analyze two technical incidents and document alternative solutions.",
                    ],
                    "project": "Build a Python incident investigation tool that analyzes errors and suggests possible root causes.",
                    "goal": "Complete three incident investigations and explain the reasoning behind each solution.",
                },
            },
            "technical_diagnosis": {
                "label": "Technical diagnosis",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore distributed tracing, application observability, database profiling, and performance analysis.",
                    "intermediate": "Practice reading application logs, database metrics, and error traces.",
                    "beginner": "Strengthen your understanding of application architecture, databases, and debugging fundamentals.",
                },
                "practice_challenges": {
                    "advanced": "Investigate a simulated distributed-system failure using logs, database metrics, and traces. Identify the bottleneck and propose a measurable reliability improvement.",
                    "intermediate": "Diagnose a simulated database connection problem by examining connection pools, application logs, and monitoring metrics.",
                    "beginner": "Use a guided debugging exercise to inspect application logs, identify an error, and explain its likely cause.",
                },
                "roadmap": {
                    "tasks": [
                        "Practice reading application logs and identifying errors.",
                        "Learn how to inspect database connections and query performance.",
                        "Explore application monitoring and distributed tracing fundamentals.",
                    ],
                    "project": "Build a Python application monitoring dashboard that tracks errors, response times, and database performance.",
                    "goal": "Identify and explain at least three performance or reliability problems in a test application.",
                },
            },
            "risk_management": {
                "label": "Risk management",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Practice incident communication, recovery planning, rollback strategies, and post-incident reviews.",
                    "intermediate": "Evaluate the operational risks and consequences of technical decisions before acting.",
                    "beginner": "Practice identifying production risks and choosing safe investigation steps before making changes.",
                },
                "practice_challenges": {
                    "advanced": "Lead a simulated production incident involving service downtime and potential data loss. Develop a recovery strategy, define rollback criteria, and prepare stakeholder communications.",
                    "intermediate": "Evaluate three possible recovery actions for a production incident. Compare their operational risks and justify the safest approach.",
                    "beginner": "Review a simulated production incident, identify three potential risks, and choose safe investigation steps before making changes.",
                },
                "roadmap": {
                    "tasks": [
                        "Study production deployment and rollback strategies.",
                        "Practice evaluating the risks of restarting services and modifying databases.",
                        "Write an incident communication and recovery plan.",
                    ],
                    "project": "Create an incident response simulator with recovery options, risk levels, and decision outcomes.",
                    "goal": "Create a recovery plan for three simulated production incidents.",
                },
            },
        },
        "summaries": {
            "advanced": (
                "Excellent performance. You demonstrated strong technical "
                "reasoning and professional decision-making."
            ),
            "good": (
                "Good performance. You demonstrated solid professional "
                "judgment with opportunities for further improvement."
            ),
            "developing": (
                "Developing performance. You demonstrated useful "
                "problem-solving skills but should strengthen your approach."
            ),
            "beginner": (
                "Your performance indicates that more practice is needed "
                "with technical investigation and professional decisions."
            ),
        },
    },

    "data-analyst": {
        "max_score": 30,
        "skills": {
            "data_analysis": {
                "label": "Data analysis",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced SQL, statistical analysis, data modeling, and business intelligence techniques.",
                    "intermediate": "Practice analyzing datasets, identifying trends, and validating findings using SQL and Python.",
                    "beginner": "Strengthen your foundations in data cleaning, descriptive statistics, spreadsheets, and basic SQL.",
                },
                "roadmap": {
                    "tasks": [
                        "Analyze a sales dataset using Python and pandas.",
                        "Practice SQL queries involving filtering, grouping, joins, and aggregations.",
                        "Create visualizations that reveal trends and patterns in business data.",
                    ],
                    "project": "Build a sales analytics dashboard using Python, pandas, and Power BI or Tableau.",
                    "goal": "Complete three data analysis projects and explain the business insights discovered in each.",
                },
            },
            "critical_thinking": {
                "label": "Critical thinking",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Practice evaluating competing hypotheses, validating statistical assumptions, and identifying potential bias in business data.",
                    "intermediate": "Improve your ability to distinguish correlation from causation and validate conclusions against evidence.",
                    "beginner": "Practice asking structured questions, checking assumptions, and identifying unsupported conclusions.",
                },
                "roadmap": {
                    "tasks": [
                        "Investigate a business problem using at least two competing hypotheses.",
                        "Practice identifying missing values, outliers, and misleading averages.",
                        "Write short explanations connecting analytical evidence to conclusions.",
                    ],
                    "project": "Create a business case study that investigates a real dataset and documents the reasoning behind your conclusions.",
                    "goal": "Complete three evidence-based investigations and explain why your conclusions are supported by the data.",
                },
            },
            "communication": {
                "label": "Communication",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Practice presenting complex analytical findings to executives and translating insights into measurable business recommendations.",
                    "intermediate": "Improve your ability to explain visualizations, summarize findings, and communicate recommendations clearly.",
                    "beginner": "Practice writing concise summaries of data findings and explaining charts in plain language.",
                },
                "roadmap": {
                    "tasks": [
                        "Write a one-page executive summary for a dataset you analyzed.",
                        "Create three charts and explain the business meaning of each.",
                        "Practice presenting analytical findings to a non-technical audience.",
                    ],
                    "project": "Build a business intelligence report with an executive summary, visualizations, and actionable recommendations.",
                    "goal": "Present three data analysis reports with clear findings and practical recommendations.",
                },
            },
        },
        "summaries": {
            "advanced": (
                "Excellent performance. You demonstrated strong analytical "
                "reasoning, evidence-based thinking, and business communication."
            ),
            "good": (
                "Good performance. You demonstrated solid data analysis "
                "skills with opportunities to strengthen your insights and recommendations."
            ),
            "developing": (
                "Developing performance. You showed potential in analyzing "
                "business data but should strengthen your investigation and reasoning."
            ),
            "beginner": (
                "Your performance indicates that more practice is needed "
                "with data analysis, critical thinking, and communicating insights."
            ),
        },
    },


    "data-scientist": {
        "max_score": 30,
        "skills": {
            "statistical_analysis": {
                "label": "Statistical Analysis",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced statistical inference, hypothesis testing, Bayesian methods, and experimental design.",
                    "intermediate": "Practice descriptive statistics, probability, hypothesis testing, and interpreting statistical results using Python.",
                    "beginner": "Strengthen your foundations in probability, descriptive statistics, distributions, and data interpretation.",
                },
                "roadmap": {
                    "tasks": [
                        "Analyze a dataset using descriptive statistics and identify meaningful patterns.",
                        "Practice hypothesis testing and confidence interval calculations using Python.",
                        "Investigate relationships between variables and explain your statistical findings.",
                    ],
                    "project": "Conduct an exploratory and statistical analysis of a real-world dataset using Python, pandas, and SciPy.",
                    "goal": "Complete three statistical analysis projects and explain the assumptions and conclusions behind each.",
                },
            },
            "machine_learning": {
                "label": "Machine Learning",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore ensemble methods, hyperparameter optimization, model interpretability, feature engineering, and production ML workflows.",
                    "intermediate": "Practice classification, regression, model evaluation, feature selection, and cross-validation using scikit-learn.",
                    "beginner": "Learn supervised and unsupervised learning fundamentals, data preprocessing, and basic model training with Python.",
                },
                "roadmap": {
                    "tasks": [
                        "Train a classification model using a labeled dataset and scikit-learn.",
                        "Compare logistic regression, decision trees, and random forest models.",
                        "Evaluate models using precision, recall, F1-score, and cross-validation.",
                    ],
                    "project": "Build a customer churn prediction model using Python and scikit-learn, including preprocessing and model evaluation.",
                    "goal": "Build and evaluate three machine learning projects using different algorithms and explain their performance.",
                },
            },
            "critical_thinking": {
                "label": "Critical Thinking",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Practice evaluating competing hypotheses, identifying data leakage, assessing model bias, and validating complex analytical conclusions.",
                    "intermediate": "Improve your ability to question assumptions, compare modeling approaches, and interpret results objectively.",
                    "beginner": "Practice structured problem-solving, identifying unsupported assumptions, and making evidence-based decisions.",
                },
                "roadmap": {
                    "tasks": [
                        "Investigate a dataset using multiple hypotheses before selecting a modeling approach.",
                        "Identify potential data leakage, sampling bias, and misleading correlations in a machine learning project.",
                        "Compare two predictive models and justify which one is more appropriate for a given problem.",
                    ],
                    "project": "Create a machine learning case study documenting assumptions, model comparisons, limitations, and evidence-based conclusions.",
                    "goal": "Complete three data science investigations and justify your analytical and modeling decisions.",
                },
            },
        },
        "summaries": {
            "advanced": (
                "Excellent performance. You demonstrated strong statistical "
                "reasoning, machine learning knowledge, and evidence-based "
                "problem-solving."
            ),
            "good": (
                "Good performance. You showed solid data science foundations "
                "with opportunities to improve statistical analysis and model evaluation."
            ),
            "developing": (
                "Developing performance. You demonstrated potential but should "
                "strengthen statistical reasoning, machine learning, and analytical judgment."
            ),
            "beginner": (
                "Your performance indicates that more practice is needed with "
                "statistics, machine learning fundamentals, and evidence-based problem-solving."
            ),
        },
    },


    "ai-ml-engineer": {
        "max_score": 30,
        "skills": {
            "machine_learning": {
                "label": "Machine Learning",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced model evaluation, hyperparameter optimization, feature engineering, and production ML monitoring.",
                    "intermediate": "Practice model training, validation, class imbalance handling, and evaluating precision, recall, and F1-score.",
                    "beginner": "Strengthen your foundations in supervised learning, classification, training datasets, and model evaluation.",
                },
                "roadmap": {
                    "tasks": [
                        "Train and evaluate a classification model using scikit-learn.",
                        "Practice evaluating models using confusion matrices, precision, recall, and F1-score.",
                        "Experiment with class weighting and resampling on an imbalanced dataset.",
                    ],
                    "project": "Build a customer churn prediction system with model evaluation, imbalance handling, and a documented validation process.",
                    "goal": "Complete three machine-learning experiments and compare their performance using appropriate evaluation metrics.",
                },
            },
            "problem_solving": {
                "label": "Problem-solving",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Practice diagnosing complex ML failures involving data drift, feature interactions, and unexpected model behavior.",
                    "intermediate": "Improve your ability to investigate prediction errors and identify the causes of poor model performance.",
                    "beginner": "Practice breaking machine-learning problems into data investigation, model evaluation, and improvement steps.",
                },
                "roadmap": {
                    "tasks": [
                        "Investigate prediction errors using a confusion matrix.",
                        "Practice identifying data quality issues and class imbalance.",
                        "Compare different approaches to improving a poorly performing classification model.",
                    ],
                    "project": "Create a machine-learning diagnostic tool that analyzes prediction errors and suggests possible improvements.",
                    "goal": "Complete three model investigations and document the root cause and proposed solution for each.",
                },
            },
            "critical_thinking": {
                "label": "Critical thinking",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Evaluate trade-offs between model performance, fairness, reliability, and business impact before deployment.",
                    "intermediate": "Practice selecting appropriate evaluation metrics and validating model improvements using unseen data.",
                    "beginner": "Strengthen your ability to question model results, identify assumptions, and avoid conclusions based on a single metric.",
                },
                "roadmap": {
                    "tasks": [
                        "Compare accuracy, precision, recall, and F1-score on an imbalanced dataset.",
                        "Practice separating training, validation, and test data correctly.",
                        "Write a short report explaining the limitations and risks of a machine-learning model.",
                    ],
                    "project": "Develop an ML evaluation report comparing multiple models and explaining their performance, limitations, and deployment risks.",
                    "goal": "Evaluate three machine-learning models and justify which one should be selected based on evidence.",
                },
            },
        },
        "summaries": {
            "advanced": (
                "Excellent performance. You demonstrated strong machine-learning "
                "knowledge, systematic problem-solving, and evidence-based decisions."
            ),
            "good": (
                "Good performance. You demonstrated solid machine-learning "
                "reasoning with opportunities to improve model evaluation and validation."
            ),
            "developing": (
                "Developing performance. You showed potential in investigating "
                "model behavior but should strengthen your technical reasoning."
            ),
            "beginner": (
                "Your performance indicates that more practice is needed "
                "with machine-learning fundamentals, model evaluation, and critical thinking."
            ),
        },
    },

    "cybersecurity-analyst": {
        "max_score": 30,
        "skills": {
            "threat_analysis": {
                "label": "Threat Analysis",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Study advanced threat hunting, malware indicators, and threat intelligence analysis.",
                    "intermediate": "Practice analyzing suspicious emails, URLs, and security logs.",
                    "beginner": "Study common cyber threats, phishing techniques, and basic attack indicators.",
                },
                "roadmap": {
                    "tasks": [
                        "Study common attack types and the cybersecurity threat landscape.",
                        "Practice identifying phishing indicators in sample emails.",
                        "Learn basic network traffic and security log analysis.",
                    ],
                    "project": "Build a phishing email analysis tool that identifies suspicious links and sender characteristics.",
                    "goal": "Identify common cyber threats and explain their potential impact.",
                },
            },
            "incident_response": {
                "label": "Incident Response",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Practice leading incident investigations and developing comprehensive response procedures.",
                    "intermediate": "Practice investigating security incidents in controlled lab environments.",
                    "beginner": "Learn the stages of incident response: preparation, detection, containment, eradication, and recovery.",
                },
                "roadmap": {
                    "tasks": [
                        "Study incident response frameworks and procedures.",
                        "Practice investigating a simulated phishing incident.",
                        "Learn how to document security findings and response actions.",
                    ],
                    "project": "Create an incident response playbook for a simulated phishing attack.",
                    "goal": "Investigate and respond to basic cybersecurity incidents systematically.",
                },
            },
            "risk_management": {
                "label": "Risk Management",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop security risk assessment strategies and layered organizational security controls.",
                    "intermediate": "Study multi-factor authentication, access control, and security policies.",
                    "beginner": "Learn security risk assessment and basic mitigation principles.",
                },
                "roadmap": {
                    "tasks": [
                        "Study basic cybersecurity risk assessment methods.",
                        "Learn authentication, access control, and email security controls.",
                        "Practice recommending preventive measures for common security risks.",
                    ],
                    "project": "Prepare a cybersecurity improvement plan for a small organization.",
                    "goal": "Evaluate security risks and recommend practical preventive controls.",
                },
            },
        },
        "summaries": {
            "advanced": "You demonstrate strong cybersecurity investigation, incident response, and risk management skills.",
            "good": "You have a solid cybersecurity foundation and can handle common security incidents with confidence.",
            "developing": "You understand some cybersecurity concepts but need more practice investigating and containing threats.",
            "beginner": "Focus on cybersecurity fundamentals, threat identification, and structured incident response.",
        },
    },

    "ui-ux-designer": {
        "max_score": 30,
        "skills": {
            "user_research": {
                "label": "User Research",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced user research methods, behavioral analytics, and evidence-based design decisions.",
                    "intermediate": "Practice conducting user interviews, analyzing feedback, and interpreting user behavior.",
                    "beginner": "Learn user research fundamentals, user personas, and basic research methods.",
                },
                "roadmap": {
                    "tasks": [
                        "Study user research methods and the principles of user-centered design.",
                        "Practice creating user personas and mapping customer journeys.",
                        "Analyze usability problems using feedback and behavioral data.",
                    ],
                    "project": "Conduct user research for an e-commerce checkout experience and document your findings.",
                    "goal": "Identify user needs and translate research findings into actionable design improvements.",
                },
            },
            "interaction_design": {
                "label": "Interaction Design",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced interaction patterns, accessibility standards, and complex prototyping techniques.",
                    "intermediate": "Practice designing intuitive user flows, wireframes, and interactive prototypes.",
                    "beginner": "Learn interaction design principles, visual hierarchy, and basic wireframing.",
                },
                "roadmap": {
                    "tasks": [
                        "Study usability principles and interaction design fundamentals.",
                        "Create wireframes for a simple checkout experience.",
                        "Build an interactive prototype using Figma.",
                    ],
                    "project": "Design and prototype a simplified e-commerce checkout experience.",
                    "goal": "Create intuitive interfaces that help users complete tasks efficiently.",
                },
            },
            "usability_testing": {
                "label": "Usability Testing",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop structured usability evaluation strategies and analyze quantitative and qualitative test results.",
                    "intermediate": "Practice moderated usability testing and measuring task completion rates.",
                    "beginner": "Learn usability testing fundamentals, test planning, and basic user observation.",
                },
                "roadmap": {
                    "tasks": [
                        "Study usability testing methods and common usability metrics.",
                        "Prepare test scenarios for an e-commerce checkout prototype.",
                        "Conduct usability tests and document improvement opportunities.",
                    ],
                    "project": "Run a usability study comparing two checkout designs and present the results.",
                    "goal": "Evaluate interface usability and recommend improvements based on user testing evidence.",
                },
            },
        },
        "summaries": {
            "advanced": "You demonstrate strong user research, interaction design, and usability evaluation skills.",
            "good": "You have a solid UI/UX foundation and can design and evaluate user-friendly experiences.",
            "developing": "You understand some design principles but need more practice researching users and validating interfaces.",
            "beginner": "Focus on user-centered design fundamentals, wireframing, and basic usability testing.",
        },
    },


    "graphic-designer": {
        "max_score": 30,
        "skills": {
            "visual_design": {
                "label": "Visual Design",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced typography, color theory, visual systems, branding guidelines, and professional design production workflows.",
                    "intermediate": "Practice visual hierarchy, typography, color combinations, composition, and creating consistent brand assets.",
                    "beginner": "Learn fundamental design principles, color theory, typography, alignment, contrast, and visual balance.",
                },
                "roadmap": {
                    "tasks": [
                        "Study typography, color theory, composition, and visual hierarchy.",
                        "Recreate three different poster layouts to practice spacing, alignment, and contrast.",
                        "Develop a consistent visual style across multiple brand assets.",
                    ],
                    "project": "Create a complete visual identity for a fictional business, including a logo, color palette, typography, and social media graphics.",
                    "goal": "Build three cohesive visual design projects and explain the design decisions behind each.",
                },
            },
            "creative_thinking": {
                "label": "Creative Thinking",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore conceptual design, creative direction, visual storytelling, and original solutions to complex branding challenges.",
                    "intermediate": "Practice brainstorming, developing mood boards, exploring alternative concepts, and translating ideas into visual designs.",
                    "beginner": "Strengthen creative observation, visual inspiration research, sketching, and basic idea generation techniques.",
                },
                "roadmap": {
                    "tasks": [
                        "Create mood boards for three different brand personalities.",
                        "Sketch multiple logo concepts for the same fictional business.",
                        "Practice transforming abstract brand values into visual concepts.",
                    ],
                    "project": "Develop three distinct creative directions for a fictional brand and explain the reasoning behind each concept.",
                    "goal": "Build a portfolio demonstrating original concepts and the ability to solve visual communication problems.",
                },
            },
            "communication": {
                "label": "Communication",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop professional design presentations, defend creative decisions using evidence, and manage complex client feedback.",
                    "intermediate": "Practice presenting design concepts, explaining visual choices, and incorporating constructive feedback.",
                    "beginner": "Learn to explain design decisions clearly, ask clients useful questions, and communicate project requirements.",
                },
                "roadmap": {
                    "tasks": [
                        "Prepare a short presentation explaining a logo and its visual identity.",
                        "Practice explaining typography and color choices in relation to a target audience.",
                        "Collect feedback on a design and document the improvements made.",
                    ],
                    "project": "Create a client-style brand identity presentation containing design concepts, mockups, and explanations of your decisions.",
                    "goal": "Present three design projects professionally and demonstrate the ability to communicate and respond to client feedback.",
                },
            },
        },
        "summaries": {
            "advanced": "Excellent performance. You demonstrated strong visual design, original creative thinking, and professional communication.",
            "good": "Good performance. You have a solid graphic design foundation with opportunities to strengthen your creative concepts and client presentations.",
            "developing": "Developing performance. You show creative potential but should practice visual composition, originality, and explaining design decisions.",
            "beginner": "Focus on design fundamentals, creative exploration, and communicating visual ideas clearly.",
        },
    },


    "digital-marketing-specialist": {
        "max_score": 30,
        "skills": {
            "campaign_analysis": {
                "label": "Campaign Analysis",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop advanced marketing analytics skills, attribution models, and data-driven campaign strategies.",
                    "intermediate": "Practice analyzing conversion rates, click-through rates, and customer acquisition costs.",
                    "beginner": "Learn digital marketing metrics, campaign reporting, and basic performance analysis.",
                },
                "roadmap": {
                    "tasks": [
                        "Study key digital marketing metrics and campaign performance indicators.",
                        "Practice analyzing advertising campaign data and conversion funnels.",
                        "Learn how to interpret marketing analytics and identify performance issues.",
                    ],
                    "project": "Create a digital marketing performance dashboard using sample advertising campaign data.",
                    "goal": "Analyze campaign performance and identify opportunities for improvement.",
                },
            },
            "audience_targeting": {
                "label": "Audience Targeting",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Develop advanced audience segmentation strategies using customer behavior, demographics, and predictive insights.",
                    "intermediate": "Practice building customer segments and selecting relevant targeting criteria.",
                    "beginner": "Learn customer personas, audience research, and basic segmentation principles.",
                },
                "roadmap": {
                    "tasks": [
                        "Study customer segmentation and audience research methods.",
                        "Create customer personas for a sample product or service.",
                        "Practice developing targeted advertising strategies for different audience segments.",
                    ],
                    "project": "Develop an audience segmentation and targeting plan for an e-commerce brand.",
                    "goal": "Identify relevant customer segments and develop effective audience targeting strategies.",
                },
            },
            "marketing_optimization": {
                "label": "Marketing Optimization",
                "max_score": 15,
                "recommendations": {
                    "advanced": "Explore advanced experimentation, conversion rate optimization, and return-on-investment modeling.",
                    "intermediate": "Practice A/B testing, landing page optimization, and measuring cost per acquisition.",
                    "beginner": "Learn campaign optimization fundamentals and how to measure marketing outcomes.",
                },
                "roadmap": {
                    "tasks": [
                        "Study A/B testing and conversion rate optimization fundamentals.",
                        "Practice calculating cost per acquisition and return on ad spend.",
                        "Learn how to use campaign results to recommend marketing improvements.",
                    ],
                    "project": "Create an optimization proposal for an underperforming digital advertising campaign.",
                    "goal": "Evaluate campaign results and recommend improvements that increase marketing effectiveness.",
                },
            },
        },
        "summaries": {
            "advanced": "You demonstrate strong campaign analysis, audience targeting, and marketing optimization skills.",
            "good": "You have a solid digital marketing foundation and can make informed campaign improvement decisions.",
            "developing": "You understand some marketing concepts but need more practice analyzing and optimizing campaigns.",
            "beginner": "Focus on digital marketing fundamentals, audience research, and campaign performance metrics.",
        },
    },

}


def generate_assessment(db: Session, session: SimulationSession):
    if session.status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Assessment is only available for completed simulations.",
        )

    existing = (
        db.query(Assessment)
        .filter(Assessment.session_id == session.id)
        .first()
    )

    if existing:
        improvement_areas = []

        for skill, skill_data in (existing.skill_scores or {}).items():
            label = skill_data.get("label", skill)
            percentage = skill_data.get("percentage", 0)

            if percentage >= 85:
                improvement_areas.append(
                    f"Continue challenging your {label.lower()} skills by handling "
                    f"more complex scenarios, evaluating alternative approaches, "
                    f"and explaining the trade-offs behind your decisions."
                )
            elif percentage >= 65:
                improvement_areas.append(
                    f"Improve consistency in {label.lower()} when handling complex situations."
                )
            else:
                improvement_areas.append(
                    f"{label} needs further development."
                )

        existing.improvement_areas = improvement_areas

        profile = ASSESSMENT_PROFILES.get(session.career_slug)

        if profile:
            updated_recommendations = []

            for recommendation in existing.recommendations or []:
                updated = dict(recommendation)
                skill_config = profile["skills"].get(updated.get("skill"))

                if skill_config:
                    challenge_levels = skill_config["practice_challenges"]
                    level = updated.get("level", "beginner")

                    updated["practice_challenge"] = challenge_levels.get(
                        level,
                        challenge_levels["beginner"],
                    )

                updated_recommendations.append(updated)

            existing.recommendations = updated_recommendations

        db.commit()
        db.refresh(existing)

        return existing

    profile = ASSESSMENT_PROFILES.get(session.career_slug)

    if not profile:
        raise HTTPException(
            status_code=400,
            detail=f"Assessment profile is not configured for career: {session.career_slug}",
        )

    state = session.state or {}
    skill_scores = state.get("skill_scores", {})

    evaluated_skills = {}
    strengths = []
    improvement_areas = []
    recommendations = []

    for skill, config in profile["skills"].items():
        maximum = config["max_score"]
        score = min(max(skill_scores.get(skill, 0), 0), maximum)
        percentage = round((score / maximum) * 100)

        label = config["label"]

        evaluated_skills[skill] = {
            "label": label,
            "score": score,
            "max_score": maximum,
            "percentage": percentage,
        }

        if percentage >= 85:
            level = "advanced"
            strengths.append(
                f"Strong {label.lower()} demonstrated during the simulation."
            )
            improvement_areas.append(
                f"Continue challenging your {label.lower()} skills by handling "
                f"more complex scenarios, evaluating alternative approaches, "
                f"and explaining the trade-offs behind your decisions."
            )

        elif percentage >= 65:
            level = "intermediate"
            strengths.append(
                f"Developing competence in {label.lower()}."
            )
            improvement_areas.append(
                f"Improve consistency in {label.lower()} when handling complex situations."
            )

        else:
            level = "beginner"
            improvement_areas.append(
                f"{label} needs further development."
            )

        roadmap = config["roadmap"]

        recommendations.append({
            "skill": skill,
            "title": f"Improve {label}",
            "level": level,
            "action": config["recommendations"][level],
            "practice_challenge": config["practice_challenges"][level],
            "learning_tasks": roadmap["tasks"],
            "portfolio_project": roadmap["project"],
            "completion_goal": roadmap["goal"],
        })

    overall_score = session.score
    max_score = profile["max_score"]
    overall_percentage = round((overall_score / max_score) * 100)

    summaries = profile["summaries"]

    if overall_percentage >= 90:
        summary = summaries["advanced"]
    elif overall_percentage >= 75:
        summary = summaries["good"]
    elif overall_percentage >= 50:
        summary = summaries["developing"]
    else:
        summary = summaries["beginner"]

    assessment = Assessment(
        session_id=session.id,
        overall_score=overall_score,
        max_score=max_score,
        percentage=overall_percentage,
        skill_scores=evaluated_skills,
        strengths=strengths,
        improvement_areas=improvement_areas,
        recommendations=recommendations,
        summary=summary,
    )

    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return assessment
