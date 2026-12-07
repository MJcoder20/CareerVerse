import { useEffect, useRef, useState } from "react";import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Award,
  CheckCircle,
  Lightbulb,
  Target,
  TrendingUp,
  Briefcase,
  BookOpen,
  Trophy,
} from "lucide-react";

import { assessmentService } from "../services/assessmentService";
import { roadmapService } from "../services/roadmap";
import type { AssessmentResponse } from "../types/assessment";

export default function Assessment() {
  const { sessionId } = useParams<{ sessionId: string }>();

  const [assessment, setAssessment] =
    useState<AssessmentResponse | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [roadmapError, setRoadmapError] = useState("");
  const [saveError, setSaveError] = useState("");
  const [saveStatus, setSaveStatus] = useState("");
  const [completedTasks, setCompletedTasks] =
    useState<Record<string, boolean>>({});

  const completedTasksRef = useRef<Record<string, boolean>>({});
  const saveQueueRef = useRef<Promise<void>>(Promise.resolve());

  useEffect(() => {
    let cancelled = false;

    async function loadData() {
      if (
        !sessionId ||
        !Number.isInteger(Number(sessionId)) ||
        Number(sessionId) <= 0
      ) {
        setError("Invalid simulation session.");
        setLoading(false);
        return;
      }

      setLoading(true);
      setError("");
      setRoadmapError("");

      completedTasksRef.current = {};
      setCompletedTasks({});

      const id = Number(sessionId);

      try {
        // Load the assessment independently.
        const assessmentData =
          await assessmentService.getAssessment(id);

        if (cancelled) return;

        setAssessment(assessmentData);
        setLoading(false);

        // Load roadmap progress separately.
        try {
          const progressData =
            await roadmapService.getProgress(id);

          if (cancelled) return;

          const loadedTasks = progressData.completed_tasks || {};

          completedTasksRef.current = loadedTasks;
          setCompletedTasks(loadedTasks);
        } catch (roadmapLoadError) {
          console.error(
            "Roadmap progress loading failed:",
            roadmapLoadError
          );

          if (!cancelled) {
            setRoadmapError(
              "Your assessment loaded successfully, but roadmap progress could not be retrieved. Your saved progress may not be visible."
            );
          }
        }
      } catch (assessmentLoadError) {
        console.error(
          "Assessment loading failed:",
          assessmentLoadError
        );

        if (!cancelled) {
          setError("Unable to load your assessment. Please try again.");
          setLoading(false);
        }
      }
    }

    loadData();

    return () => {
      cancelled = true;
    };
  }, [sessionId]);

  function toggleTask(taskId: string) {
    if (!sessionId) return;

    const updatedTasks = {
      ...completedTasksRef.current,
      [taskId]: !completedTasksRef.current[taskId],
    };

    // Update immediately so the UI stays responsive.
    completedTasksRef.current = updatedTasks;
    setCompletedTasks(updatedTasks);

    setSaveStatus("Saving...");
    setSaveError("");

    // Capture this exact state so queued requests save the correct snapshot.
    const tasksSnapshot = { ...updatedTasks };

    // Queue saves while allowing the queue to recover after failures.
    saveQueueRef.current = saveQueueRef.current
      .catch(() => {
        // Recover from a previous failed request.
      })
      .then(async () => {
        await roadmapService.saveProgress(
          Number(sessionId),
          tasksSnapshot
        );

        // Only update the status if this is still the latest state.
        if (
          JSON.stringify(tasksSnapshot) ===
          JSON.stringify(completedTasksRef.current)
        ) {
          setSaveStatus("All progress saved.");
          setSaveError("");
        }
      })
      .catch((saveProgressError) => {
        console.error(
          "Roadmap progress save failed:",
          saveProgressError
        );

        if (
          JSON.stringify(tasksSnapshot) ===
          JSON.stringify(completedTasksRef.current)
        ) {
          setSaveStatus("");
          setSaveError(
            "Unable to save progress. Your latest changes remain visible but may not be saved."
          );
        }
      });
  }

  if (loading) {
    return (
      <div className="assessment-loading">
        Loading your assessment...
      </div>
    );
  }

  if (error || !assessment) {
    return (
      <main className="assessment-page">
        <p className="assessment-error">
          {error || "Assessment not found."}
        </p>
        <Link to="/history" className="assessment-back">
          Back to simulation history
        </Link>
      </main>
    );
  }

  const allTasks = assessment.recommendations.flatMap(
    (item) =>
      item.learning_tasks.map(
        (_, index) => `${item.skill}-${index}`
      )
  );

  const completedCount = allTasks.filter(
    (taskId) => completedTasks[taskId]
  ).length;

  const overallRoadmapProgress = allTasks.length
    ? Math.round((completedCount / allTasks.length) * 100)
    : 0;

  const isRoadmapComplete =
    allTasks.length > 0 &&
    allTasks.every((taskId) => completedTasks[taskId]);

  const decisions = assessment.decision_performance ?? [];

  const performanceTimeline = decisions.map((decision, index) => ({
    ...decision,
    decisionNumber: index + 1,
    cumulativeScore: decisions
      .slice(0, index + 1)
      .reduce((total, item) => total + item.score_awarded, 0),
  }));

  return (
    <main className="assessment-page">
      <header className="assessment-header">
        <Link to="/history" className="assessment-back">
          <ArrowLeft size={18} /> Back to history
        </Link>

        <span className="assessment-eyebrow">
          CAREERVERSE · PERFORMANCE REPORT
        </span>

        <h1>Your professional assessment</h1>
        <p>Review your performance and discover how to improve.</p>
      </header>

      <section className="assessment-overview">
        <div className="assessment-score-card">
          <Award size={30} />
          <span className="assessment-label">
            Overall performance
          </span>
          <strong>{assessment.percentage}%</strong>
          <span>
            {assessment.overall_score}/{assessment.max_score} points
          </span>
        </div>

        <div className="assessment-summary-card">
          <h2>Performance summary</h2>
          <p>{assessment.summary}</p>
          <span>
            {Object.keys(assessment.skill_scores).length} skills evaluated
          </span>
        </div>
      </section>

      <section className="assessment-section">
        <h2><Target size={21} /> Skill breakdown</h2>
        <p className="assessment-section-description">
          Each skill is evaluated independently across your decisions.
          Skill points measure individual competencies and are separate
          from your overall simulation score.
        </p>
        <div className="assessment-skills">
          {Object.entries(assessment.skill_scores).map(([key, skill]) => {
            const percentage = skill.percentage;

            const level =
              percentage >= 85
                ? "advanced"
                : percentage >= 65
                ? "intermediate"
                : "beginner";

            return (
              <article className="assessment-skill" key={key}>
                <div className="assessment-skill-heading">
                  <strong>{skill.label}</strong>

                  <div className="skill-heading-right">
                    <span className={`assessment-level ${level}`}>
                      {level}
                    </span>
                    <span>{percentage}%</span>
                  </div>
                </div>

                <div className="assessment-progress">
                  <div
                    className="assessment-progress-fill"
                    style={{ width: `${percentage}%` }}
                  />
                </div>

                <small>
                  {skill.score}/{skill.max_score} points
                </small>
              </article>
            );
          })}
        </div>
      </section>

      <section className="assessment-section">
        <h2><Target size={21} /> Decision performance</h2>
        <p className="assessment-section-description">
          Review the decisions you made, the points you earned, and the feedback
          from each stage of the simulation.
        </p>

        <div className="assessment-decisions">
          {assessment.decision_performance?.length ? (
            assessment.decision_performance.map((decision, index) => (
              <article
                className="assessment-decision"
                key={`${decision.step}-${index}`}
              >
                <div className="assessment-decision-heading">
                  <strong>Decision {index + 1}</strong>
                  <span>{decision.score_awarded} points</span>
                </div>

                <p className="assessment-decision-option">
                  Selected option: {decision.option_id.replace(/_/g, " ")}
                </p>

                <p>{decision.feedback}</p>
              </article>
            ))
          ) : (
            <p className="assessment-section-description">
              Decision details are not available for this simulation.
            </p>
          )}
        </div>
      </section>

      <section className="assessment-section">
        <h2><TrendingUp size={21} /> Performance timeline</h2>

        <p className="assessment-section-description">
          Follow how your score accumulated as you progressed through the simulation.
        </p>

        <div className="performance-timeline">
          {performanceTimeline.map((decision, index) => (
            <article
              className="performance-timeline-item"
              key={`${decision.step}-${index}`}
            >
              <div className="timeline-marker">
                <span>{decision.decisionNumber}</span>
              </div>

              <div className="timeline-content">
                <div className="timeline-heading">
                  <strong>Decision {decision.decisionNumber}</strong>
                  <span>
                    +{decision.score_awarded} points
                  </span>
                </div>

                <p>
                  {decision.option_id.replace(/_/g, " ")}
                </p>

                <small>
                  Cumulative score: {decision.cumulativeScore}/{assessment.max_score}
                </small>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="assessment-section">
        <h2><CheckCircle size={21} /> Your strengths</h2>

        <div className="assessment-list">
          {assessment.strengths.map((item, index) => (
            <div className="assessment-list-item" key={index}>
              <CheckCircle size={18} />
              <p>{item}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="assessment-section">
        <h2><TrendingUp size={21} /> Improvement areas</h2>

        <div className="assessment-list">
          {assessment.improvement_areas.length > 0 ? (
            assessment.improvement_areas.map((item, index) => (
              <div className="assessment-list-item" key={index}>
                <Target size={18} />
                <p>{item}</p>
              </div>
            ))
          ) : (
            <div className="assessment-no-improvements">
              <CheckCircle size={20} />
              <div>
                <strong>Excellent work!</strong>
                <p>
                  No major improvement areas were identified.
                  Keep practicing to maintain your progress.
                </p>
              </div>
            </div>
          )}
        </div>
      </section>

      <section className="assessment-section roadmap-section">
        <div className="roadmap-header">
          <div>
            <span className="assessment-eyebrow">
              YOUR NEXT STEPS
            </span>
            <h2><BookOpen size={22} /> Skill development roadmap</h2>
            <p>
              Turn your assessment into practical learning activities.
            </p>
          </div>

          <div className="roadmap-total-progress">
            <strong>{overallRoadmapProgress}%</strong>
            <span>Overall progress</span>
          </div>
        </div>

        <div className="assessment-progress roadmap-total-bar">
          <div
            className="assessment-progress-fill"
            style={{ width: `${overallRoadmapProgress}%` }}
          />
        </div>

        <p className="roadmap-task-count">
          {completedCount} of {allTasks.length} tasks completed
        </p>

        {roadmapError && (
          <div className="assessment-error">
            {roadmapError}
          </div>
        )}

        {saveStatus && (
          <span className="save-status">
            <CheckCircle size={15} />
            {saveStatus}
          </span>
        )}

        {saveError && (
          <span className="save-status save-error">
            {saveError}
          </span>
        )}

        {assessment.recommendations.map((item) => {
          const completed = item.learning_tasks.filter(
            (_, index) => completedTasks[`${item.skill}-${index}`]
          ).length;

          const progress = item.learning_tasks.length
            ? Math.round(
                (completed / item.learning_tasks.length) * 100
              )
            : 0;

          return (
            <article className="roadmap-card" key={item.skill}>
              <div className="roadmap-card-heading">
                <div>
                  <h3>{item.title}</h3>
                  <span className={`assessment-level ${item.level}`}>
                    {item.level}
                  </span>
                </div>

                <strong>{progress}%</strong>
              </div>

              <p className="roadmap-action">{item.action}</p>

              <div className="assessment-progress">
                <div
                  className="assessment-progress-fill"
                  style={{ width: `${progress}%` }}
                />
              </div>

              <h4>Learning tasks</h4>

              <div className="roadmap-tasks">

                {item.learning_tasks.map((task, index) => {
                  const taskId = `${item.skill}-${index}`;

                  return (
                    <label className="roadmap-task" key={taskId}>
                      <input
                        type="checkbox"
                        checked={!!completedTasks[taskId]}
                        onChange={() => toggleTask(taskId)}
                      />

                      <span
                        className={
                          completedTasks[taskId]
                            ? "task-completed"
                            : ""
                        }
                      >
                        {task}
                      </span>
                    </label>
                  );
                })}
              </div>

              <div className="roadmap-project">
                <h4><Briefcase size={17} /> Portfolio project</h4>
                <p>{item.portfolio_project}</p>
              </div>

              <div className="roadmap-goal">
                <h4><Target size={17} /> Completion goal</h4>
                <p>{item.completion_goal}</p>
              </div>

              <p className="roadmap-task-count">
                {completed} of {item.learning_tasks.length} tasks completed
              </p>

            </article>
          );
        })}
        {isRoadmapComplete && (
          <div className="roadmap-completion-banner">
            <Trophy size={24} />
            <div>
              <h3>Congratulations! 🎉</h3>
              <p>
                You've completed your entire learning roadmap.
                Keep building on your skills and achievements!
              </p>
            </div>
          </div>
        )}
      </section>

      <section className="assessment-section">
        <h2><Lightbulb size={21} /> Personalized recommendations</h2>

        <div className="assessment-recommendations">
          {assessment.recommendations.map((item) => (
            <article
              className="assessment-recommendation"
              key={item.skill}
            >
              <div className="assessment-recommendation-heading">
                <h3>{item.title}</h3>
                <span className={`assessment-level ${item.level}`}>
                  {item.level}
                </span>
              </div>

              <p>{item.action}</p>

              <div className="practice-challenge">
                <h4>
                  <Target size={17} /> Recommended practice challenge
                </h4>
                <p>{item.practice_challenge}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      <footer className="assessment-footer">
        <Link to="/simulation" className="assessment-primary-button">
          Try another simulation
        </Link>

        <Link to="/dashboard" className="assessment-secondary-button">
          Return to dashboard
        </Link>
      </footer>
    </main>
  );
}
