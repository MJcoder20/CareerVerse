import { api } from "./api";

export interface CareerCoachResponse {
  career_role: string;
  assessment_count: number;
  completed_simulations: number;
  current_xp: number;
  coaching: string;
}

export interface LearningActivity {
  id: number;
  career_goal_id: number | null;
  title: string;
  description: string;
  skill: string | null;
  status: "pending" | "in_progress" | "completed";
  evidence: string | null;
  created_at: string;
  updated_at: string | null;
  completed_at: string | null;
}

export interface LearningActivityCreate {
  title: string;
  description: string;
  skill?: string | null;
}

export interface LearningActivityUpdate {
  status?: "pending" | "in_progress" | "completed";
  evidence?: string | null;
}

export interface LearningActivityProgress {
  total: number;
  completed: number;
  in_progress: number;
  pending: number;
  completion_percentage: number;
}

export const careerCoachService = {
  async getInsights(): Promise<CareerCoachResponse> {
    const response = await api.get<CareerCoachResponse>(
      "/career-coach/insights"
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