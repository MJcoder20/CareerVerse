import { useEffect, useState } from "react";
import "./CareerCoach.css";
import {
  Sparkles,
  RefreshCw,
  AlertCircle,
  Plus,
  Trash2,
  ListTodo,
} from "lucide-react";
import {
  careerCoachService,
  type CareerCoachResponse,
  type LearningActivity,
  type LearningActivityProgress,
} from "../services/careerCoach";
import ReactMarkdown from "react-markdown";

function CareerCoach() {
  const [data, setData] = useState<CareerCoachResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [activities, setActivities] = useState<LearningActivity[]>([]);
  const [activityProgress, setActivityProgress] =
    useState<LearningActivityProgress | null>(null);

  const [activityLoading, setActivityLoading] = useState(true);
  const [activityError, setActivityError] = useState("");

  const [newActivityTitle, setNewActivityTitle] = useState("");
  const [newActivityDescription, setNewActivityDescription] = useState("");
  const [newActivitySkill, setNewActivitySkill] = useState("");

  const [savingActivity, setSavingActivity] = useState(false);

  const fetchInsights = async () => {
    try {
      setLoading(true);
      setError("");

      const result = await careerCoachService.getInsights();
      setData(result);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to load your career coaching insights."
      );
    } finally {
      setLoading(false);
    }
  };

  const fetchActivities = async () => {
    try {
      setActivityLoading(true);
      setActivityError("");

      const [activityResult, progressResult] = await Promise.all([
        careerCoachService.getActivities(),
        careerCoachService.getActivityProgress(),
      ]);

      setActivities(activityResult);
      setActivityProgress(progressResult);
    } catch (err: any) {
      setActivityError(
        err.response?.data?.detail ||
          "Unable to load your learning activities."
      );
    } finally {
      setActivityLoading(false);
    }
  };

  const handleCreateActivity = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!newActivityTitle.trim() || !newActivityDescription.trim()) {
      setActivityError("Please enter an activity title and description.");
      return;
    }

    try {
      setSavingActivity(true);
      setActivityError("");

      await careerCoachService.createActivity({
        title: newActivityTitle.trim(),
        description: newActivityDescription.trim(),
        skill: newActivitySkill.trim() || null,
      });

      setNewActivityTitle("");
      setNewActivityDescription("");
      setNewActivitySkill("");

      await fetchActivities();
    } catch (err: any) {
      setActivityError(
        err.response?.data?.detail ||
          "Unable to create your learning activity."
      );
    } finally {
      setSavingActivity(false);
    }
  };

  const handleUpdateActivity = async (
    id: number,
    status: LearningActivity["status"]
  ) => {
    try {
      setActivityError("");

      await careerCoachService.updateActivity(id, { status });

      await fetchActivities();
    } catch (err: any) {
      setActivityError(
        err.response?.data?.detail ||
          "Unable to update your learning activity."
      );
    }
  };

  const handleSaveEvidence = async (
    id: number,
    evidence: string
  ) => {
    try {
      setActivityError("");

      await careerCoachService.updateActivity(id, { evidence });

      await fetchActivities();
    } catch (err: any) {
      setActivityError(
        err.response?.data?.detail ||
          "Unable to save your activity evidence."
      );
    }
  };

  const handleDeleteActivity = async (id: number) => {
    if (!window.confirm("Are you sure you want to delete this activity?")) {
      return;
    }

    try {
      setActivityError("");

      await careerCoachService.deleteActivity(id);

      await fetchActivities();
    } catch (err: any) {
      setActivityError(
        err.response?.data?.detail ||
          "Unable to delete your learning activity."
      );
    }
  };

  useEffect(() => {
    fetchInsights();
    fetchActivities();
  }, []);

  return (
    <div className="cv-dashboard cv-coach-page">
      <main className="cv-main">
        <div className="cv-content">
          <div className="cv-page-heading">
            <div>
              <span className="cv-section-kicker">AI CAREER COACH</span>
              <h1>Your personalized career guidance</h1>
              <p>
                Get actionable advice based on your assessment results and
                career progress.
              </p>
            </div>

            <button
              className="cv-primary-button"
              onClick={fetchInsights}
              disabled={loading}
            >
              <RefreshCw size={16} />
              Refresh insights
            </button>
          </div>

          {loading && (
            <div className="cv-panel">
              <p>Analyzing your career progress...</p>
            </div>
          )}

          {!loading && error && (
            <div className="cv-panel">
              <AlertCircle size={20} />
              <p>{error}</p>
              <button
                className="cv-primary-button"
                onClick={fetchInsights}
              >
                Try again
              </button>
            </div>
          )}

          {!loading && data && (
            <>
              <div className="cv-panel cv-career-target">
                <div className="cv-panel-heading">
                  <div>
                    <span className="cv-section-kicker">
                      YOUR CAREER TARGET
                    </span>
                    <h2>{data.career_role}</h2>
                    <p>
                      Your personalized development journey starts here.
                    </p>
                  </div>

                  <div className="cv-career-icon">
                    <Sparkles size={26} />
                  </div>
                </div>

                <div className="cv-stats-grid">
                  <div>
                    <h3>{data.assessment_count}</h3>
                    <p>Assessments</p>
                  </div>

                  <div>
                    <h3>{data.completed_simulations}</h3>
                    <p>Completed simulations</p>
                  </div>

                  <div>
                    <h3>{data.current_xp}</h3>
                    <p>Current XP</p>
                  </div>
                </div>
              </div>

              <div className="cv-panel">
                <div className="cv-panel-heading cv-activity-card-header">
                  <div>
                    <span className="cv-section-kicker">
                      PERSONALIZED GUIDANCE
                    </span>
                    <h2>Your AI career coaching report</h2>
                  </div>
                  <Sparkles size={22} />
                </div>

                <div className="cv-coaching-content">
                  <ReactMarkdown>
                    {data.coaching
                      .replace(/\\#/g, "#")
                      .replace(/\\\*/g, "*")}
                  </ReactMarkdown>
                </div>
              </div>
            </>
          )}
          <div className="cv-panel">
            <div className="cv-panel-heading cv-activity-card-header">
              <div>
                <span className="cv-section-kicker">
                  YOUR DEVELOPMENT PLAN
                </span>
                <h2>Learning Activities</h2>
                <p>
                  Turn your career goals into practical tasks and track your progress.
                </p>
              </div>
              <ListTodo size={24} />
            </div>

            {activityLoading ? (
              <p>Loading your learning activities...</p>
            ) : (
              <>
                {activityProgress && (
                  <>
                    <div className="cv-stats-grid">
                      <div>
                        <h3>{activityProgress.total}</h3>
                        <p>Total activities</p>
                      </div>
                      <div>
                        <h3>{activityProgress.completed}</h3>
                        <p>Completed</p>
                      </div>
                      <div>
                        <h3>{activityProgress.in_progress}</h3>
                        <p>In progress</p>
                      </div>
                      <div>
                        <h3>{activityProgress.pending}</h3>
                        <p>Pending</p>
                      </div>
                    </div>

                    <div>
                      <div className="cv-panel-heading cv-activity-card-header">
                        <h3>Overall completion</h3>
                        <strong>
                          {activityProgress.completion_percentage}%
                        </strong>
                      </div>

                      <progress
                        value={activityProgress.completion_percentage}
                        max="100"
                        style={{ width: "100%" }}
                      />
                    </div>
                  </>
                )}
              </>
            )}
            <form onSubmit={handleCreateActivity} className="cv-activity-form">
              <h3>Create a learning activity</h3>

              <input
                type="text"
                placeholder="Activity title"
                value={newActivityTitle}
                onChange={(e) => setNewActivityTitle(e.target.value)}
                required
              />

              <textarea
                placeholder="Describe what you want to accomplish..."
                value={newActivityDescription}
                onChange={(e) => setNewActivityDescription(e.target.value)}
                required
                rows={3}
              />

              <input
                type="text"
                placeholder="Related skill (optional)"
                value={newActivitySkill}
                onChange={(e) => setNewActivitySkill(e.target.value)}
              />

              <button
                type="submit"
                className="cv-primary-button"
                disabled={savingActivity}
              >
                <Plus size={16} />
                {savingActivity ? "Creating..." : "Add activity"}
              </button>
            </form>
            {activityError && (
              <div className="cv-error-message">
                <AlertCircle size={18} />
                <p>{activityError}</p>
              </div>
            )}

            <div className="cv-activities-list">
              <h3>Your activities</h3>

              {activities.length === 0 ? (
                <p>
                  No learning activities yet. Create your first activity above!
                </p>
              ) : (
                activities.map((activity) => (
                  <div className="cv-panel cv-activity-card" key={activity.id}>
                    <div className="cv-panel-heading cv-activity-card-header">
                      <div>
                        <h3>{activity.title}</h3>
                        {activity.skill && <p>Skill: {activity.skill}</p>}
                      </div>

                      <button
                        type="button"
                        className="cv-icon-button"
                        onClick={() => handleDeleteActivity(activity.id)}
                        title="Delete activity"
                      >
                        <Trash2 size={18} />
                      </button>
                    </div>

                    <p className="cv-activity-description">{activity.description}</p>

                    <div className="cv-activity-status">
                      <label>Status</label>
                      <select
                        value={activity.status}
                        onChange={(e) =>
                          handleUpdateActivity(
                            activity.id,
                            e.target.value as LearningActivity["status"]
                          )
                        }
                      >
                        <option value="pending">Pending</option>
                        <option value="in_progress">In progress</option>
                        <option value="completed">Completed</option>
                      </select>
                    </div>

                    <div className="cv-activity-evidence">
                      <p>
                        <strong>Evidence:</strong>{" "}
                        {activity.evidence || "No evidence added yet."}
                      </p>

                      <button
                        type="button"
                        className="cv-secondary-button"
                        onClick={() => {
                          const evidence = window.prompt(
                            "Add evidence (project link, GitHub URL, or description):",
                            activity.evidence || ""
                          );

                          if (evidence !== null) {
                            handleSaveEvidence(activity.id, evidence);
                          }
                        }}
                      >
                        Add or edit evidence
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default CareerCoach;