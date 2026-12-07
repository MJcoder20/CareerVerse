from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.rate_limiter import limiter
from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.achievement import UserAchievement
from app.models.user import User
from app.models.simulation import SimulationSession
from app.models.career_goal import CareerGoal

from app.services.ai_service import generate_manager_dialogue
from app.modules.simulations.scenario_catalog import get_scenario
from app.modules.simulations.assessment_service import generate_assessment
from app.models.assessment import Assessment
from app.schemas.simulation import (
    SimulationStartRequest,
    DecisionRequest,
    SimulationResponse,
)

from app.schemas.simulation import SimulationHistoryItem
from app.modules.simulations.service import (
    start_simulation,
    submit_decision,
    build_response,
)
from app.models.simulation_event import SimulationEvent


router = APIRouter()


@router.post("/start", response_model=SimulationResponse)
@limiter.limit("5/minute")
def start(
    request: Request,
    data: SimulationStartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return start_simulation(
        db,
        current_user.id,
        data.career_slug,
        data.scenario_id,
    )

@router.get("/history", response_model=list[SimulationHistoryItem])
def get_simulation_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(SimulationSession)
        .filter(SimulationSession.user_id == current_user.id)
        .order_by(SimulationSession.created_at.desc())
        .all()
    )

    history = []

    for session in sessions:
        scenario = get_scenario(session.scenario_id)

        history.append({
            "session_id": session.id,
            "career": scenario["career"],
            "scenario": scenario["title"],
            "status": session.status,
            "score": session.score,
            "created_at": session.created_at,
        })

    return history

ACHIEVEMENT_CATALOG = {
    "first_simulation": {
        "title": "First Steps",
        "description": "Complete your first career simulation.",
        "target": 1,
        "type": "simulations",
        "xp_reward": 50,
    },
    "career_explorer_3": {
        "title": "Career Explorer",
        "description": "Complete 3 career simulations.",
        "target": 3,
        "type": "simulations",
        "xp_reward": 100,
    },
    "rising_professional_5": {
        "title": "Rising Professional",
        "description": "Complete 5 career simulations.",
        "target": 5,
        "type": "simulations",
        "xp_reward": 150,
    },
    "high_performer_27": {
        "title": "High Performer",
        "description": "Score at least 27 points in a simulation.",
        "target": 27,
        "type": "score",
        "xp_reward": 75,
    },
    "career_goal_25": {
        "title": "Goal Starter",
        "description": "Reach 25% overall progress on your career goal.",
        "target": 25,
        "type": "career_goal",
        "xp_reward": 50,
    },
    "career_goal_50": {
        "title": "Halfway Hero",
        "description": "Reach 50% overall progress on your career goal.",
        "target": 50,
        "type": "career_goal",
        "xp_reward": 100,
    },
    "career_goal_75": {
        "title": "Almost There",
        "description": "Reach 75% overall progress on your career goal.",
        "target": 75,
        "type": "career_goal",
        "xp_reward": 150,
    },
    "career_goal_100": {
        "title": "Goal Achiever",
        "description": "Complete 100% of your career goal.",
        "target": 100,
        "type": "career_goal",
        "xp_reward": 200,
    },
}


@router.get("/progress")
def get_user_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    completed_count = (
        db.query(SimulationSession)
        .filter(
            SimulationSession.user_id == current_user.id,
            SimulationSession.status == "completed",
        )
        .count()
    )

    achievements = (
        db.query(UserAchievement)
        .filter(UserAchievement.user_id == current_user.id)
        .order_by(UserAchievement.unlocked_at.desc())
        .all()
    )

    career_goal = (
        db.query(CareerGoal)
        .filter(CareerGoal.user_id == current_user.id)
        .first()
    )

    career_goal_progress = 0

    if career_goal:
        simulation_progress = min(
            100,
            round(completed_count / career_goal.target_simulations * 100),
        )

        xp_progress = min(
            100,
            round(
                current_user.total_xp / career_goal.target_xp * 100,
            ),
        )

        career_goal_progress = round(
            (simulation_progress + xp_progress) / 2
        )
    total_xp = current_user.total_xp
    level = (total_xp // 500) + 1
    xp_in_level = total_xp % 500

    return {
        "total_xp": total_xp,
        "level": level,
        "xp_in_level": xp_in_level,
        "xp_to_next_level": 500 - xp_in_level,
        "level_progress": (xp_in_level / 500) * 100,
        "completed_simulations": completed_count,
        "achievements": [
            {
                "key": key,
                **details,
                "unlocked": any(
                    achievement.achievement_key == key
                    for achievement in achievements
                ),
                "unlocked_at": next(
                    (
                        achievement.unlocked_at
                        for achievement in achievements
                        if achievement.achievement_key == key
                    ),
                    None,
                ),
                "progress": (
                    min(completed_count, details["target"])
                    if details["type"] == "simulations"
                    else (
                        min(career_goal_progress, details["target"])
                        if details["type"] == "career_goal"
                        else (
                            details["target"]
                            if any(
                                achievement.achievement_key == key
                                for achievement in achievements
                            )
                            else 0
                        )
                    )
                ),
            }
            for key, details in ACHIEVEMENT_CATALOG.items()
        ],
    }


@router.get("/analytics")
def get_simulation_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Retrieve assessments belonging to the authenticated user.
    assessment_rows = (
        db.query(Assessment, SimulationSession)
        .join(
            SimulationSession,
            Assessment.session_id == SimulationSession.id,
        )
        .filter(SimulationSession.user_id == current_user.id)
        .order_by(
            SimulationSession.completed_at.asc().nullslast(),
            Assessment.created_at.asc(),
        )
        .all()
    )

    history = [
        {
            "session_id": assessment.session_id,
            "career_slug": session.career_slug,
            "percentage": assessment.percentage,
            "overall_score": assessment.overall_score,
            "max_score": assessment.max_score,
            "completed_at": session.completed_at or assessment.created_at,
        }
        for assessment, session in assessment_rows
    ]

    scores = [
        (item["overall_score"] / item["max_score"]) * 100
        for item in history
        if item["max_score"] > 0
    ]

    # Analyze skill performance across assessment history.
    skill_history = {}

    for assessment, session in assessment_rows:
        for skill, details in (assessment.skill_scores or {}).items():
            if skill not in skill_history:
                skill_history[skill] = {
                    "label": details.get("label", skill.replace("_", " ").title()),
                    "scores": [],
                }

            skill_history[skill]["scores"].append({
                "session_id": assessment.session_id,
                "percentage": details.get("percentage", 0),
                "completed_at": session.completed_at or assessment.created_at,
            })

    skill_insights = []

    for skill, data in skill_history.items():
        scores_for_skill = data["scores"]

        first_score = scores_for_skill[0]["percentage"]
        latest_skill_score = scores_for_skill[-1]["percentage"]

        average_skill_score = round(
            sum(item["percentage"] for item in scores_for_skill)
            / len(scores_for_skill),
            2,
        )

        change = latest_skill_score - first_score

        if change > 0:
            trend = "improving"
        elif change < 0:
            trend = "declining"
        else:
            trend = "stable"

        skill_insights.append({
            "skill": skill,
            "label": data["label"],
            "average_score": average_skill_score,
            "first_score": first_score,
            "latest_score": latest_skill_score,
            "change": change,
            "trend": trend,
            "assessment_count": len(scores_for_skill),
            "history": scores_for_skill,
        })

    # Count completed simulations for each career.
    career_rows = (
        db.query(
            SimulationSession.career_slug,
            func.count(SimulationSession.id).label("completed_count"),
        )
        .filter(
            SimulationSession.user_id == current_user.id,
            SimulationSession.status == "completed",
        )
        .group_by(SimulationSession.career_slug)
        .all()
    )

    return {
        "total_assessments": len(history),
        "average_score": round(sum(scores) / len(scores), 2) if scores else 0,
        "highest_score": round(max(scores), 2) if scores else 0,
        "latest_score": round(scores[-1], 2) if scores else None,
        "score_history": history,
        "skill_insights": skill_insights,
        "completed_simulations_by_career": [
            {
                "career_slug": career_slug,
                "completed_count": completed_count,
            }
            for career_slug, completed_count in career_rows
        ],
    }


@router.get("/{session_id}", response_model=SimulationResponse)
def get_simulation(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(SimulationSession).filter(
        SimulationSession.id == session_id,
        SimulationSession.user_id == current_user.id,
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Simulation session not found.",
        )

    return build_response(session)



@router.post(
    "/{session_id}/decisions",
    response_model=SimulationResponse,
)
@limiter.limit("10/minute")
async def make_decision(
    request: Request,
    session_id: int,
    data: DecisionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(SimulationSession)
        .filter(
            SimulationSession.id == session_id,
            SimulationSession.user_id == current_user.id,
        )
        .with_for_update()
        .first()
    )

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Simulation session not found.",
        )

    if session.status != "in_progress":
        raise HTTPException(
            status_code=400,
            detail="This simulation has already been completed.",
        )

    # Capture the selected option before advancing the session.
    scenario = get_scenario(session.scenario_id)
    step = scenario["steps"].get(session.current_step)

    if not step:
        raise HTTPException(
            status_code=400,
            detail="Invalid simulation step.",
        )
    selected_option = next(
        (
            option for option in step["options"]
            if option["id"] == data.option_id
        ),
        None,
    )

    if not selected_option:
        raise HTTPException(
            status_code=400,
            detail="Invalid decision option.",
        )

    # Backend remains responsible for decisions and scoring.

    result = submit_decision(db, session, data.option_id)

    # Build the incident history from previously recorded decisions.
    incident_history = []

    events = (
        db.query(SimulationEvent)
        .filter(
            SimulationEvent.session_id == session.id,
            SimulationEvent.event_type == "decision_submitted",
        )
        .order_by(SimulationEvent.id.asc())
        .all()
    )

    for event in events[:-1]:
        payload = event.payload or {}

        incident_history.append(
            f"Step {payload.get('step')}: "
            f"Decision: {payload.get('option_id')}. "
            f"Outcome: {payload.get('feedback', '')}"
        )

    # AI generates contextual dialogue after the decision is validated.
    result["manager_dialogue"] = await generate_manager_dialogue(
        career=result["career"],
        scenario=result["scenario"],
        decision=selected_option["label"],
        decision_feedback=result.get("feedback") or "",
        next_situation=result["message"],
        employee_name=current_user.full_name,
        incident_history=incident_history,
    )

    return result



@router.get("/{session_id}/assessment")
def get_simulation_assessment(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(SimulationSession).filter(
        SimulationSession.id == session_id,
        SimulationSession.user_id == current_user.id,
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Simulation session not found.",
        )

    assessment = generate_assessment(db, session)

    decision_events = (
        db.query(SimulationEvent)
        .filter(
            SimulationEvent.session_id == session.id,
            SimulationEvent.event_type == "decision_submitted",
        )
        .order_by(SimulationEvent.id.asc())
        .all()
    )

    decision_performance = [
        {
            "step": event.payload.get("step"),
            "option_id": event.payload.get("option_id"),
            "score_awarded": event.payload.get("score_awarded", 0),
            "feedback": event.payload.get("feedback", ""),
        }
        for event in decision_events
    ]

    return {
        "session_id": assessment.session_id,
        "overall_score": assessment.overall_score,
        "max_score": assessment.max_score,
        "percentage": assessment.percentage,
        "skill_scores": assessment.skill_scores,
        "strengths": assessment.strengths,
        "improvement_areas": assessment.improvement_areas,
        "recommendations": assessment.recommendations,
        "summary": assessment.summary,
        "decision_performance": decision_performance,
        "created_at": assessment.created_at,
    }