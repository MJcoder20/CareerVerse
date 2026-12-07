export interface SimulationOption {
  id: string;
  label: string;
}

export interface SimulationEvidence {
  incident_report?: {
    title: string;
    status: string;
    severity: string;
    reported_at: string;
    summary: string;
    impact: string;
  };
  monitoring?: {
    title: string;
    metrics: {
      label: string;
      value: string;
    }[];
  };
  team_messages?: {
    sender: string;
    role: string;
    time: string;
    message: string;
  }[];
}

export interface SimulationResponse {
  session_id: number;
  career: string;
  scenario: string;
  status: string;
  current_step: number;
  total_steps: number;
  completed_steps: number;
  progress: number;
  score: number;
  title: string;
  message: string;
  evidence?: SimulationEvidence;
  options: SimulationOption[];
  feedback?: string | null;
  manager_dialogue?: string | null;

  level_up?: {
    previous_level: number;
    new_level: number;
    xp_earned: number;
  };
  newly_unlocked_achievements?: string[];
}