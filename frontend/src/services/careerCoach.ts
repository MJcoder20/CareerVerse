
import { api } from "./api";

export interface CareerCoachResponse {
  career_role: string;
  assessment_count: number;
  completed_simulations: number;
  current_xp: number;
  coaching: string;
}

export interface LearningTask {
  title: string;
  completed: boolean;
}

export interface LearningMilestone {
  title: string;
  due_date: string | null;
  completed: boolean;
}

export interface LearningMilestoneSuggestion {
  title: string;
  reason: string;
}

export interface LearningMilestoneSuggestionsResponse {
  activity_id: number;
  suggestions: LearningMilestoneSuggestion[];
}

export interface LearningActivity {
  id: number;
  career_goal_id: number | null;
  title: string;
  description: string;
  skill: string | null;
  tasks: LearningTask[];
  target_date: string | null;
  milestones: LearningMilestone[];
  status: "pending" | "in_progress" | "completed";
  evidence: string | null;
  created_at: string;
  updated_at: string | null;
  completed_at: string | null;
}

export interface LearningActivityCreate {
  career_goal_id: number;
  title: string;
  description: string;
  skill?: string | null;
  tasks?: LearningTask[];
  target_date?: string | null;
  milestones?: LearningMilestone[];
}

export interface LearningActivitySuggestion {
  skill: string;
  skill_label: string;
  title: string;
  level: "beginner" | "intermediate" | "advanced";
  priority: "high" | "medium" | "advanced";
  percentage: number | null;
  action: string;
  learning_tasks: string[];
  portfolio_project: string;
  completion_goal: string;
}

export interface LearningActivitySuggestionsResponse {
  career_goal_id: number;
  career_role: string;
  has_assessment: boolean;
  suggestions: LearningActivitySuggestion[];
}

export interface LearningActivityUpdate {
  status?: "pending" | "in_progress" | "completed";
  evidence?: string | null;
  tasks?: LearningTask[];
  target_date?: string | null;
  milestones?: LearningMilestone[];
}

export interface LearningActivityProgress {
  total: number;
  completed: number;
  in_progress: number;
  pending: number;
  completion_percentage: number;
}

export const careerCoachService = {
  async getInsights(goalId?: number): Promise<CareerCoachResponse> {
    const response = await api.get<CareerCoachResponse>(
      "/career-coach/insights",
      {
        params: goalId ? { goal_id: goalId } : {},
      }
    );
    return response.data;
  },

  async getSuggestions(
    goalId: number
  ): Promise<LearningActivitySuggestionsResponse> {
    const response = await api.get<LearningActivitySuggestionsResponse>(
      "/career-coach/activities/suggestions",
      {
        params: { goal_id: goalId },
      }
    );

    return response.data;
  },

  async getActivities(): Promise<LearningActivity[]> {
    const response = await api.get<LearningActivity[]>(
      "/career-coach/activities"
    );
    return response.data;
  },

  async createActivity(
    data: LearningActivityCreate
  ): Promise<LearningActivity> {
    const response = await api.post<LearningActivity>(
      "/career-coach/activities",
      data
    );
    return response.data;
  },

  async updateActivity(
    id: number,
    data: LearningActivityUpdate
  ): Promise<LearningActivity> {
    const response = await api.patch<LearningActivity>(
      `/career-coach/activities/${id}`,
      data
    );
    return response.data;
  },

  async generateMilestoneSuggestions(
    id: number
  ): Promise<LearningMilestoneSuggestionsResponse> {
    const response =
      await api.post<LearningMilestoneSuggestionsResponse>(
        `/career-coach/activities/${id}/milestone-suggestions`
      );

    return response.data;
  },

  async deleteActivity(id: number): Promise<void> {
    await api.delete(`/career-coach/activities/${id}`);
  },

  async getActivityProgress(): Promise<LearningActivityProgress> {
    const response = await api.get<LearningActivityProgress>(
      "/career-coach/activities/progress"
    );
    return response.data;
  },
};
