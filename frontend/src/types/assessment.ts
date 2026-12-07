
export interface SkillAssessment {
  label: string;
  score: number;
  max_score: number;
  percentage: number;
}

export interface DecisionPerformance {
  step: number;
  option_id: string;
  score_awarded: number;
  feedback: string;
}

export interface AssessmentRecommendation {
  skill: string;
  title: string;
  level: "beginner" | "intermediate" | "advanced";
  action: string;
  practice_challenge: string;
  learning_tasks: string[];
  portfolio_project: string;
  completion_goal: string;
}

export interface AssessmentResponse {
  session_id: number;
  overall_score: number;
  max_score: number;
  percentage: number;
  skill_scores: Record<string, SkillAssessment>;
  strengths: string[];
  improvement_areas: string[];
  recommendations: AssessmentRecommendation[];
  summary: string;
  decision_performance: DecisionPerformance[];
  created_at: string;
}
