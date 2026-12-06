import { useAuth } from "../context/AuthContext";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./CareerCoach.css";
import {
  Sparkles,
  RefreshCw,
  AlertCircle,
  Plus,
  Trash2,
  ListTodo,
  LayoutDashboard,
  Compass,
  History,
  LogOut,
  Zap,
  Trophy,
  Target,
  ArrowUpRight,
  ArrowRight,
  X, Menu,
} from "lucide-react";
import { getCareerGoals, type CareerGoal } from "../services/goals";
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
  const [careerGoals, setCareerGoals] = useState<CareerGoal[]>([]);
  const [activityFilter, setActivityFilter] = useState<
    "all" | "assigned" | "unassigned"
  >("all");
  const [activityProgress, setActivityProgress] =
    useState<LearningActivityProgress | null>(null);

  const [activityLoading, setActivityLoading] = useState(true);
  const [activityError, setActivityError] = useState("");

  const [newActivityTitle, setNewActivityTitle] = useState("");
  const [newActivityDescription, setNewActivityDescription] = useState("");
  const [newActivitySkill, setNewActivitySkill] = useState("");

  const [savingActivity, setSavingActivity] = useState(false);
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const initials =
    user?.full_name
      ?.split(" ")
      .map((part) => part[0])
      .slice(0, 2)
      .join("")
      .toUpperCase() || "U";

  const closeSidebar = () => setSidebarOpen(false);

  const filteredActivities = activities.filter((activity) => {
    if (activityFilter === "assigned") {
      return activity.career_goal_id !== null;
    }

    if (activityFilter === "unassigned") {
      return activity.career_goal_id === null;
    }

    return true;
  });

  const getCareerRole = (goalId: number | null) => {
    if (goalId === null) return null;

    return careerGoals.find((goal) => goal.id === goalId)?.career_role ?? null;
  };

  const navigateFromSidebar = (path: string) => {
    navigate(path);
    closeSidebar();
  };

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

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

      const [activityResult, progressResult, goalsResult] = await Promise.all([
        careerCoachService.getActivities(),
        careerCoachService.getActivityProgress(),
        getCareerGoals(),
      ]);

      setActivities(activityResult);
      setActivityProgress(progressResult);
      setCareerGoals(goalsResult);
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
      {sidebarOpen && (
        <button
          className="cv-sidebar-overlay"
          onClick={closeSidebar}
          aria-label="Close navigation"
        />
      )}

      <aside className={`cv-sidebar ${sidebarOpen ? "cv-sidebar-open" : ""}`}>
        <div className="cv-brand">
          <div className="cv-brand-icon">
            <Sparkles size={21} />
          </div>
          <span>
            Career<span>Verse</span>
          </span>
          <button
            className="cv-mobile-close"
            onClick={closeSidebar}
            aria-label="Close menu"
          >
            <X size={20} />
          </button>
        </div>

        <div className="cv-sidebar-label">WORKSPACE</div>

        <nav className="cv-side-nav">
          <button
            className="cv-nav-item"
            onClick={() => navigateFromSidebar("/dashboard")}
          >
            <LayoutDashboard size={19} />
            <span>Dashboard</span>
          </button>

          <button
            className="cv-nav-item"
            onClick={() => navigateFromSidebar("/discovery")}
          >
            <Compass size={19} />
            <span>Career discovery</span>
            <ArrowUpRight size={15} className="cv-nav-arrow" />
          </button>

          <button
            className="cv-nav-item"
            onClick={() => navigateFromSidebar("/history")}
          >
            <History size={19} />
            <span>My simulations</span>
          </button>

          <button
            className="cv-nav-item"
            onClick={() => navigateFromSidebar("/achievements")}
          >
            <Trophy size={19} />
            <span>Achievements</span>
          </button>

          <button
            className="cv-nav-item"
            onClick={() => navigateFromSidebar("/goals")}
          >
            <Target size={19} />
            <span>Career Goals</span>
            <ArrowUpRight size={15} className="cv-nav-arrow" />
          </button>

          <button
            className="cv-nav-item active"
            onClick={() => navigateFromSidebar("/career-coach")}
          >
            <Sparkles size={19} />
            <span>AI Career Coach</span>
            <ArrowUpRight size={15} className="cv-nav-arrow" />
          </button>
        </nav>

        <div className="cv-sidebar-label cv-sidebar-label-spaced">
          YOUR GROWTH
        </div>

        <div className="cv-sidebar-tip">
          <div className="cv-tip-icon">
            <Zap size={17} />
          </div>
          <h4>Keep moving forward</h4>
          <p>Every experience brings you closer to your future career.</p>
          <button onClick={() => navigateFromSidebar("/discovery")}>
            Explore careers <ArrowRight size={14} />
          </button>
        </div>

        <div className="cv-sidebar-bottom">
          <div className="cv-user-mini">
            <div className="cv-avatar">{initials}</div>
            <div className="cv-user-info">
              <strong>{user?.full_name || "Career Explorer"}</strong>
              <span>Career Explorer</span>
            </div>
            <button
              className="cv-logout"
              onClick={handleLogout}
              title="Log out"
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </aside>

      <main className="cv-main">
        <div className="cv-content">
          <div className="cv-page-heading">
            <div className="cv-coach-heading-main">
              <button
                className="cv-mobile-menu"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open navigation"
              >
                <Menu size={21} />
              </button>

              <div>
                <span className="cv-section-kicker">AI CAREER COACH</span>
                <h1>Your personalized career guidance</h1>
                <p>
                  Get actionable advice based on your assessment results and
                  career progress.
                </p>
              </div>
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

              {error.toLowerCase().includes("create a career goal") ? (
                <button
                  className="cv-primary-button"
                  onClick={() => navigate("/dashboard")}
                >
                  Back to Dashboard
                </button>
              ) : (
                <button
                  className="cv-primary-button"
                  onClick={fetchInsights}
                >
                  Try again
                </button>
              )}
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

              <div className="cv-activity-filters">
                <button
                  type="button"
                  className={`cv-activity-filter ${
                    activityFilter === "all" ? "active" : ""
                  }`}
                  onClick={() => setActivityFilter("all")}
                >
                  All Activities ({activities.length})
                </button>

                <button
                  type="button"
                  className={`cv-activity-filter ${
                    activityFilter === "assigned" ? "active" : ""
                  }`}
                  onClick={() => setActivityFilter("assigned")}
                >
                  Assigned ({activities.filter(
                    (activity) => getCareerRole(activity.career_goal_id) !== null
                  ).length})
                </button>

                <button
                  type="button"
                  className={`cv-activity-filter ${
                    activityFilter === "unassigned" ? "active" : ""
                  }`}
                  onClick={() => setActivityFilter("unassigned")}
                >
                  Unassigned ({activities.filter(
                    (activity) => getCareerRole(activity.career_goal_id) === null
                  ).length})
                </button>
              </div>

              {activities.length === 0 ? (
                <p>
                  No learning activities yet. Create your first activity above!
                </p>
              ) : filteredActivities.length === 0 ? (
                <p>
                  No {activityFilter === "assigned" ? "assigned" : "unassigned"} activities found.
                </p>
              ) : (
                filteredActivities.map((activity) => {
                  const careerRole = getCareerRole(activity.career_goal_id);

                  return (
                    <div className="cv-panel cv-activity-card" key={activity.id}>
                      <div className="cv-panel-heading cv-activity-card-header">
                        <div>
                          <h3>{activity.title}</h3>

                          {activity.skill && <p>Skill: {activity.skill}</p>}

                          <span
                            className={`cv-activity-assignment ${
                              careerRole ? "" : "unassigned"
                            }`}
                          >
                            <Target size={13} />
                            {careerRole || "Unassigned"}
                          </span>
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

                      <p className="cv-activity-description">
                        {activity.description}
                      </p>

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
                  );
                })
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default CareerCoach;