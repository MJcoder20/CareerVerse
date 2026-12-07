
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  ArrowLeft,
  BookOpen,
  CalendarDays,
  ExternalLink,
  Flag,
  Loader2,
  Plus,
  Sparkles,
  Target,
  Trash2,
} from "lucide-react";

import {
  careerCoachService,
  type LearningActivity,
  type LearningMilestone,
  type LearningMilestoneSuggestion,
} from "../services/careerCoach";

function getLocalDateString(): string {
  const now = new Date();
  const localDate = new Date(
    now.getTime() - now.getTimezoneOffset() * 60000
  );

  return localDate.toISOString().slice(0, 10);
}

function getMilestoneStatus(
  milestone: LearningMilestone
): string {
  if (milestone.completed) return "Completed";

  if (!milestone.due_date) return "No deadline";

  const today = getLocalDateString();

  if (milestone.due_date < today) return "Overdue";
  if (milestone.due_date === today) return "Due today";

  return "Upcoming";
}

function generateMilestoneDueDates(
  count: number,
  targetDate: string | null
): string[] {
  if (count <= 0) return [];

  const today = getLocalDateString();
  const todayDate = new Date(`${today}T00:00:00Z`);

  const hasFutureTarget = Boolean(
    targetDate && targetDate > today
  );

  const endDate = hasFutureTarget
    ? new Date(`${targetDate}T00:00:00Z`)
    : null;

  const totalDays = endDate
    ? Math.round(
        (endDate.getTime() - todayDate.getTime()) /
          (1000 * 60 * 60 * 24)
      )
    : 0;

  return Array.from({ length: count }, (_, index) => {
    const daysFromToday = endDate
      ? Math.ceil((totalDays * (index + 1)) / count)
      : 7 * (index + 1);

    const dueDate = new Date(todayDate);
    dueDate.setUTCDate(
      dueDate.getUTCDate() + daysFromToday
    );

    return dueDate.toISOString().slice(0, 10);
  });
}

function LearningActivityDetails() {
  const { activityId } = useParams<{ activityId: string }>();
  const navigate = useNavigate();

  const [activity, setActivity] = useState<LearningActivity | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const [targetDateInput, setTargetDateInput] = useState("");
  const [milestoneTitle, setMilestoneTitle] = useState("");
  const [milestoneDate, setMilestoneDate] = useState("");

  // AI milestone suggestions
  const [suggestions, setSuggestions] = useState<
    LearningMilestoneSuggestion[]
  >([]);
  const [selectedSuggestions, setSelectedSuggestions] = useState<string[]>([]);
  const [generatingSuggestions, setGeneratingSuggestions] = useState(false);

  useEffect(() => {
    const loadActivity = async () => {
      try {
        setLoading(true);
        setError("");

        const id = Number(activityId);

        if (!Number.isInteger(id) || id <= 0) {
          setError("Invalid learning activity.");
          return;
        }

        const activities = await careerCoachService.getActivities();

        const selectedActivity =
          activities.find((item) => item.id === id) ?? null;

        if (!selectedActivity) {
          setError("Learning activity not found.");
          return;
        }

        setActivity(selectedActivity);
        setTargetDateInput(selectedActivity.target_date || "");
      } catch (err: any) {
        setError(
          err.response?.data?.detail ||
            "Unable to load this learning activity."
        );
      } finally {
        setLoading(false);
      }
    };

    loadActivity();
  }, [activityId]);

  const handleToggleTask = async (taskIndex: number) => {
    if (!activity || saving) return;

    const updatedTasks = activity.tasks.map((task, index) =>
      index === taskIndex
        ? { ...task, completed: !task.completed }
        : task
    );

    try {
      setSaving(true);
      setError("");

      const updatedActivity =
        await careerCoachService.updateActivity(activity.id, {
          tasks: updatedTasks,
        });

      setActivity(updatedActivity);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to update this learning task."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleSaveEvidence = async () => {
    if (!activity || saving) return;

    const evidence = window.prompt(
      "Add a project link, GitHub URL, or description:",
      activity.evidence || ""
    );

    if (evidence === null) return;

    try {
      setSaving(true);
      setError("");

      const updatedActivity =
        await careerCoachService.updateActivity(activity.id, {
          evidence,
        });

      setActivity(updatedActivity);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to save your evidence."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleSaveTargetDate = async () => {
    if (!activity || saving) return;

    try {
      setSaving(true);
      setError("");

      const updatedActivity =
        await careerCoachService.updateActivity(activity.id, {
          target_date: targetDateInput || null,
        });

      setActivity(updatedActivity);
      setTargetDateInput(updatedActivity.target_date || "");
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to save the activity deadline."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleAddMilestone = async () => {
    if (!activity || saving) return;

    const title = milestoneTitle.trim();

    if (!title) {
      setError("Please enter a milestone title.");
      return;
    }

    const currentMilestones = activity.milestones || [];

    const alreadyExists = currentMilestones.some(
      (milestone) =>
        milestone.title.trim().toLowerCase() === title.toLowerCase()
    );

    if (alreadyExists) {
      setError("This milestone already exists.");
      return;
    }

    const newMilestone: LearningMilestone = {
      title,
      due_date: milestoneDate || null,
      completed: false,
    };

    try {
      setSaving(true);
      setError("");

      const updatedActivity =
        await careerCoachService.updateActivity(activity.id, {
          milestones: [...currentMilestones, newMilestone],
        });

      setActivity(updatedActivity);
      setMilestoneTitle("");
      setMilestoneDate("");
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to add this milestone."
      );
    } finally {
      setSaving(false);
    }
  };

  // Generate milestone suggestions using the local AI service
  const handleGenerateSuggestions = async () => {
    if (!activity || generatingSuggestions || saving) return;

    try {
      setGeneratingSuggestions(true);
      setError("");
      setSuggestions([]);
      setSelectedSuggestions([]);

      const response =
        await careerCoachService.generateMilestoneSuggestions(activity.id);

      if (!response.suggestions || response.suggestions.length === 0) {
        setError("No milestone suggestions were generated. Please try again.");
        return;
      }

      setSuggestions(response.suggestions);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to generate milestone suggestions. Please try again."
      );
    } finally {
      setGeneratingSuggestions(false);
    }
  };

  const handleToggleSuggestion = (title: string) => {
    setSelectedSuggestions((previous) =>
      previous.includes(title)
        ? previous.filter((item) => item !== title)
        : [...previous, title]
    );
  };

  // Save only the suggestions selected by the user
  const handleAddSelectedSuggestions = async () => {
    if (!activity || saving || selectedSuggestions.length === 0) return;

    const currentMilestones = activity.milestones || [];

    const suggestedDueDates = generateMilestoneDueDates(
      suggestions.length,
      activity.target_date
    );

    const selectedMilestones = suggestions
      .map((suggestion, index) => ({
        suggestion,
        dueDate: suggestedDueDates[index],
      }))
      .filter(({ suggestion }) =>
        selectedSuggestions.includes(suggestion.title)
      )
      .filter(
        ({ suggestion }) =>
          !currentMilestones.some(
            (milestone) =>
              milestone.title.trim().toLowerCase() ===
              suggestion.title.trim().toLowerCase()
          )
      )
      .map(({ suggestion, dueDate }): LearningMilestone => ({
        title: suggestion.title.trim(),
        due_date: dueDate,
        completed: false,
      }));

    if (selectedMilestones.length === 0) {
      setError(
        "All selected milestones already exist in your activity."
      );
      return;
    }

    try {
      setSaving(true);
      setError("");

      const updatedActivity =
        await careerCoachService.updateActivity(activity.id, {
          milestones: [...currentMilestones, ...selectedMilestones],
        });

      setActivity(updatedActivity);
      setSuggestions([]);
      setSelectedSuggestions([]);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to add the selected milestones."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleToggleMilestone = async (milestoneIndex: number) => {
    if (!activity || saving) return;

    const updatedMilestones = (activity.milestones || []).map(
      (milestone, index) =>
        index === milestoneIndex
          ? { ...milestone, completed: !milestone.completed }
          : milestone
    );

    try {
      setSaving(true);
      setError("");

      const updatedActivity =
        await careerCoachService.updateActivity(activity.id, {
          milestones: updatedMilestones,
        });

      setActivity(updatedActivity);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to update this milestone."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteMilestone = async (milestoneIndex: number) => {
    if (!activity || saving) return;

    const updatedMilestones = (activity.milestones || []).filter(
      (_, index) => index !== milestoneIndex
    );

    try {
      setSaving(true);
      setError("");

      const updatedActivity =
        await careerCoachService.updateActivity(activity.id, {
          milestones: updatedMilestones,
        });

      setActivity(updatedActivity);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to delete this milestone."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="cv-activity-details-loading">
        <Loader2 size={24} className="cv-details-spinner" />
        <p>Loading your learning activity...</p>
      </div>
    );
  }

  if (error && !activity) {
    return (
      <div className="cv-activity-details-error">
        <p>{error}</p>
        <button onClick={() => navigate("/career-coach")}>
          Back to Career Coach
        </button>
      </div>
    );
  }

  if (!activity) return null;

  const completedTasks = activity.tasks.filter(
    (task) => task.completed
  ).length;

  const totalTasks = activity.tasks.length;

  const progress =
    totalTasks > 0
      ? Math.round((completedTasks / totalTasks) * 100)
      : activity.status === "completed"
        ? 100
        : 0;

  const milestones = activity.milestones || [];

  const sortedMilestones = [...milestones].sort((a, b) => {
    if (!a.due_date && !b.due_date) return 0;
    if (!a.due_date) return 1;
    if (!b.due_date) return -1;

    return a.due_date.localeCompare(b.due_date);
  });

  const completedMilestones = milestones.filter(
    (milestone) => milestone.completed
  ).length;

  const milestoneProgress =
    milestones.length > 0
      ? Math.round(
          (completedMilestones / milestones.length) * 100
        )
      : 0;

  const availableSelectedCount = selectedSuggestions.filter(
    (title) =>
      !milestones.some(
        (milestone) =>
          milestone.title.trim().toLowerCase() === title.trim().toLowerCase()
      )
  ).length;

  return (
    <main className="cv-activity-details-page">
      <div className="cv-activity-details-container">
        <button
          className="cv-details-back-button"
          onClick={() => navigate("/career-coach")}
        >
          <ArrowLeft size={18} />
          Back to Career Coach
        </button>

        {error && (
          <div className="cv-details-error">
            {error}
          </div>
        )}

        <section className="cv-details-hero">
          <span className="cv-section-kicker">
            YOUR LEARNING JOURNEY
          </span>

          <div className="cv-details-title-row">
            <div>
              <h1>{activity.title}</h1>
              <p>{activity.description}</p>
            </div>

            <div className="cv-details-hero-icon">
              <BookOpen size={28} />
            </div>
          </div>

          {activity.skill && (
            <span className="cv-details-skill">
              {activity.skill}
            </span>
          )}

          <span className={`cv-details-status ${activity.status}`}>
            {activity.status.replace("_", " ")}
          </span>
        </section>

        <section className="cv-details-progress-panel">
          <div className="cv-details-section-heading">
            <div>
              <span className="cv-section-kicker">YOUR PROGRESS</span>
              <h2>Learning progress</h2>
            </div>

            <strong>{progress}%</strong>
          </div>

          <div className="cv-details-progress-track">
            <div
              className="cv-details-progress-fill"
              style={{ width: `${progress}%` }}
            />
          </div>

          <p>
            {completedTasks} of {totalTasks} learning tasks completed
          </p>
        </section>

        {/* Activity deadline */}
        <section className="cv-details-panel cv-deadline-panel">
          <div className="cv-details-section-heading">
            <div>
              <span className="cv-section-kicker">STAY ON TRACK</span>
              <h2>Activity deadline</h2>
            </div>

            <CalendarDays size={23} />
          </div>

          <p>
            Set a target date to keep your learning activity on schedule.
          </p>

          <div className="cv-deadline-controls">
            <input
              type="date"
              value={targetDateInput}
              onChange={(event) =>
                setTargetDateInput(event.target.value)
              }
              disabled={saving}
            />

            <button
              type="button"
              onClick={handleSaveTargetDate}
              disabled={
                saving ||
                targetDateInput === (activity.target_date || "")
              }
            >
              {saving ? "Saving..." : "Save deadline"}
            </button>
          </div>

          <div className="cv-deadline-current">
            <CalendarDays size={16} />
            {activity.target_date
              ? `Target completion: ${new Date(
                  `${activity.target_date}T00:00:00`
                ).toLocaleDateString()}`
              : "No overall deadline set"}
          </div>
        </section>

        {/* Milestones */}
        <section className="cv-details-panel cv-milestones-panel">
          <div className="cv-details-section-heading">
            <div>
              <span className="cv-section-kicker">KEY CHECKPOINTS</span>
              <h2>Learning milestones</h2>
            </div>

            <Flag size={23} />
          </div>

          <div className="cv-milestone-progress">
            <div>
              <strong>
                {completedMilestones}/{milestones.length}
              </strong>
              <span> milestones completed</span>
            </div>

            <strong>{milestoneProgress}%</strong>
          </div>

          <div className="cv-details-progress-track">
            <div
              className="cv-details-progress-fill"
              style={{ width: `${milestoneProgress}%` }}
            />
          </div>

          {milestones.length === 0 ? (
            <p className="cv-milestone-empty">
              No milestones yet. Add checkpoints to break this activity
              into smaller, achievable goals.
            </p>
          ) : (
            <div className="cv-milestone-list">
              {sortedMilestones.map((milestone) => {
                const originalIndex = milestones.indexOf(milestone);
                const status = getMilestoneStatus(milestone);

                return (
                  <div
                    className={`cv-milestone-item ${
                      milestone.completed ? "completed" : ""
                    }`}
                    key={`${activity.id}-milestone-${originalIndex}`}
                  >
                    <label className="cv-milestone-checkbox">
                      <input
                        type="checkbox"
                        checked={milestone.completed}
                        disabled={saving}
                        onChange={() =>
                          handleToggleMilestone(originalIndex)
                        }
                      />


                    </label>

                    <div className="cv-milestone-info">
                      <strong>{milestone.title}</strong>

                      <div className="cv-milestone-meta">
                        <span
                          className={`cv-milestone-status ${status
                            .toLowerCase()
                            .replace(" ", "-")}`}
                        >
                          {status}
                        </span>

                        {milestone.due_date && (
                          <span>
                            <CalendarDays size={13} />
                            {new Date(
                              `${milestone.due_date}T00:00:00`
                            ).toLocaleDateString()}
                          </span>
                        )}
                      </div>
                    </div>

                    <button
                      type="button"
                      className="cv-milestone-delete"
                      onClick={() =>
                        handleDeleteMilestone(originalIndex)
                      }
                      disabled={saving}
                      aria-label={`Delete milestone ${milestone.title}`}
                      title="Delete milestone"
                    >
                      <Trash2 size={17} />
                    </button>
                  </div>
                );
              })}
            </div>
          )}

          {/* AI milestone generator */}
          <div className="cv-ai-milestone-section">
            <div className="cv-ai-milestone-heading">
              <div>
                <h3>
                  <Sparkles size={19} />
                  Need help planning your milestones?
                </h3>
                <p>
                  Let CareerVerse AI break this learning activity into
                  practical checkpoints based on your learning goals.
                </p>
              </div>
            </div>

            <button
              type="button"
              className="cv-ai-milestone-button"
              onClick={handleGenerateSuggestions}
              disabled={generatingSuggestions || saving}
            >
              {generatingSuggestions ? (
                <>
                  <Loader2 size={17} className="cv-details-spinner" />
                  Generating suggestions...
                </>
              ) : (
                <>
                  <Sparkles size={17} />
                  Generate milestones with AI
                </>
              )}
            </button>

            {suggestions.length > 0 && (
              <div className="cv-ai-suggestions">
                <div className="cv-ai-suggestions-header">
                  <div>
                    <h3>Suggested milestones</h3>
                    <p>
                      Review the suggestions and select the checkpoints
                      you want to include in your learning plan.
                    </p>
                  </div>

                  <span>{suggestions.length} suggestions</span>
                </div>

                <div className="cv-ai-suggestion-list">
                  {suggestions.map((suggestion, index) => {
                    const alreadyAdded = milestones.some(
                      (milestone) =>
                        milestone.title.trim().toLowerCase() ===
                        suggestion.title.trim().toLowerCase()
                    );

                    return (
                      <label
                        className={`cv-ai-suggestion-item ${
                          selectedSuggestions.includes(suggestion.title)
                            ? "selected"
                            : ""
                        } ${alreadyAdded ? "already-added" : ""}`}
                        key={`${suggestion.title}-${index}`}
                      >
                        <input
                          type="checkbox"
                          checked={selectedSuggestions.includes(
                            suggestion.title
                          )}
                          disabled={saving || alreadyAdded}
                          onChange={() =>
                            handleToggleSuggestion(suggestion.title)
                          }
                        />


                        <span className="cv-ai-suggestion-content">
                          <strong>{suggestion.title}</strong>
                          <span>{suggestion.reason}</span>

                          {alreadyAdded && (
                            <small>Already added to your milestones</small>
                          )}
                        </span>
                      </label>
                    );
                  })}
                </div>

                <div className="cv-ai-suggestions-actions">
                  <span>
                    {selectedSuggestions.length} selected
                  </span>

                  <button
                    type="button"
                    onClick={handleAddSelectedSuggestions}
                    disabled={
                      saving ||
                      availableSelectedCount === 0
                    }
                  >
                    {saving
                      ? "Adding..."
                      : `Add ${availableSelectedCount} selected ${
                          availableSelectedCount === 1
                            ? "milestone"
                            : "milestones"
                        }`}
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Manual milestone creation */}
          <div className="cv-milestone-add-form">
            <h3>Add a milestone manually</h3>

            <input
              type="text"
              value={milestoneTitle}
              onChange={(event) =>
                setMilestoneTitle(event.target.value)
              }
              placeholder="e.g. Complete Python fundamentals"
              maxLength={200}
              disabled={saving}
            />

            <label htmlFor="milestone-due-date">
              Due date (optional)
            </label>

            <input
              id="milestone-due-date"
              type="date"
              value={milestoneDate}
              onChange={(event) =>
                setMilestoneDate(event.target.value)
              }
              disabled={saving}
            />

            <button
              type="button"
              onClick={handleAddMilestone}
              disabled={saving || !milestoneTitle.trim()}
            >
              <Plus size={17} />
              {saving ? "Saving..." : "Add milestone"}
            </button>
          </div>
        </section>

        <section className="cv-details-panel">
          <div className="cv-details-section-heading">
            <div>
              <span className="cv-section-kicker">ACTION PLAN</span>
              <h2>Learning roadmap</h2>
            </div>

            <Target size={23} />
          </div>

          {totalTasks === 0 ? (
            <p>No individual tasks have been added to this activity yet.</p>
          ) : (
            <div className="cv-details-task-list">
              {activity.tasks.map((task, index) => (
                <label
                  className={`cv-details-task ${
                    task.completed ? "completed" : ""
                  }`}
                  key={`${activity.id}-task-${index}`}
                >
                  <input
                    type="checkbox"
                    checked={task.completed}
                    disabled={saving}
                    onChange={() => handleToggleTask(index)}
                  />

                  <span>{task.title}</span>
                </label>
              ))}
            </div>
          )}
        </section>

        <section className="cv-details-panel">
          <div className="cv-details-section-heading">
            <div>
              <span className="cv-section-kicker">PORTFOLIO</span>
              <h2>Your evidence</h2>
            </div>

            <ExternalLink size={22} />
          </div>

          <p>
            Add a GitHub repository, project link, certificate, or notes
            demonstrating what you have accomplished.
          </p>

          <div className="cv-details-evidence-content">
            {activity.evidence || "No evidence submitted yet."}
          </div>

          <button
            className="cv-details-evidence-button"
            onClick={handleSaveEvidence}
            disabled={saving}
          >
            {saving ? "Saving..." : "Add or edit evidence"}
          </button>
        </section>

        <p className="cv-details-updated">
          Created: {new Date(activity.created_at).toLocaleDateString()}
          {activity.completed_at &&
            ` · Completed: ${new Date(
              activity.completed_at
            ).toLocaleDateString()}`}
        </p>
      </div>
    </main>
  );
}

export default LearningActivityDetails;
