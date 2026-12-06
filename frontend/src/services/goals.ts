
import { api } from "./api";

export interface CareerGoal {
  id: number;
  career_role: string;
  target_simulations: number;
  target_xp: number;
  completed_simulations: number;
  current_xp: number;
  completed_roadmap_tasks: number;
  total_roadmap_tasks: number;
  roadmap_progress: number;
  roadmap_session_id: number | null;
  simulation_progress: number;
  xp_progress: number;
  is_completed: boolean;
  created_at: string;
  updated_at: string | null;
}

export interface CareerGoalInput {
  career_role: string;
  target_simulations: number;
  target_xp: number;
}

export const getCareerGoals = async (): Promise<CareerGoal[]> => {
  const response = await api.get("/goals");
  return response.data;
};

export const createCareerGoal = async (
  goal: CareerGoalInput
): Promise<CareerGoal> => {
  const response = await api.post("/goals", goal);
  return response.data;
};

export const updateCareerGoal = async (
  goalId: number,
  goal: CareerGoalInput
): Promise<CareerGoal> => {
  const response = await api.put(`/goals/${goalId}`, goal);
  return response.data;
};

export const deleteCareerGoal = async (
  goalId: number
): Promise<void> => {
  await api.delete(`/goals/${goalId}`);
};