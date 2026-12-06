import logging
import hashlib
import json
import time
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.rate_limiter import limiter
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.career_goal import CareerGoal
from app.models.simulation import SimulationSession
from app.models.assessment import Assessment
from app.models.learning_activity import LearningActivity

from app.schemas.learning_activity import (
    LearningActivityCreate,
    LearningActivityUpdate,
    LearningActivityResponse,
)
from app.services.ai_service import generate_career_coaching
from app.modules.simulations.scenario_catalog import SCENARIOS


def resolve_career_slug(career_role: str) -> str | None:
    """Match a user-entered career goal to a simulation catalog career."""
    normalized_role = " ".join(career_role.lower().strip().split())

    aliases = {
        "ai engineer": "ai-ml-engineer",
        "machine learning engineer": "ai-ml-engineer",
        "ai/machine learning engineer": "ai-ml-engineer",
        "artificial intelligence engineer": "ai-ml-engineer",
    }

    if normalized_role in aliases:
        return aliases[normalized_role]

    for scenario in SCENARIOS.values():
        catalog_role = " ".join(
            scenario["career"].lower().strip().split()
        )

        if normalized_role == catalog_role:
            return scenario["career_slug"]

    return None


router = APIRouter()
logger = logging.getLogger(__name__)
COACHING_CACHE = {}
COACHING_CACHE_TTL = 600  # 10 minutes

def get_coaching_cache_key(user_id: int, context: dict) -> str:
    context_json = json.dumps(context, sort_keys=True, default=str)
    context_hash = hashlib.sha256(context_json.encode()).hexdigest()
    return f"{user_id}:{context_hash}"


@router.get("/insights")
@limiter.limit("5/minute")
async def get_career_coaching(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    goal = db.query(CareerGoal).filter(
        CareerGoal.user_id == current_user.id
    ).first()

    if not goal:
        raise HTTPException(
            status_code=404,
            detail="Please create a career goal before requesting coaching.",
        )

    career_slug = resolve_career_slug(goal.career_role)
    if not career_slug:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Career '{goal.career_role}' is not currently supported "
                "by the simulation catalog. Please use one of the available "
                "career tracks."
            ),
        )

    assessment_rows = (
        db.query(Assessment, SimulationSession)
        .join(
            SimulationSession,
            Assessment.session_id == SimulationSession.id,
        )
        .filter(
            SimulationSession.user_id == current_user.id,
            SimulationSession.status == "completed",
            SimulationSession.career_slug == career_slug,
        )
        .order_by(
            SimulationSession.completed_at.asc().nullslast(),
            Assessment.created_at.asc(),
        )
        .all()
    )

    completed_simulations = db.query(SimulationSession).filter(
        SimulationSession.user_id == current_user.id,
        SimulationSession.status == "completed",
        SimulationSession.career_slug == career_slug,
    ).count()

    current_xp = current_user.total_xp or 0

    assessments = []
    assessment_source_careers = []

    career_names = {
        scenario["career_slug"]: scenario["career"]
        for scenario in SCENARIOS.values()
    }

    for assessment, session in assessment_rows:
        source_career = career_names.get(
            session.career_slug,
            session.career_slug or "Unknown",
        )

        if source_career not in assessment_source_careers:
            assessment_source_careers.append(source_career)

        assessments.append({
            "session_id": session.id,
            "career": source_career,
            "overall_percentage": assessment.percentage,
            "skill_scores": assessment.skill_scores or {},
            "strengths": assessment.strengths or [],
            "improvement_areas": assessment.improvement_areas or [],
            "recommendations": assessment.recommendations or [],
            "completed_at": session.completed_at or assessment.created_at,
        })

    # Calculate verified overall performance.
    overall_scores = [
        item["overall_percentage"]
        for item in assessments
        if item["overall_percentage"] is not None
    ]

    average_overall = (
        round(sum(overall_scores) / len(overall_scores), 2)
        if overall_scores else None
    )

    latest_overall = (
        overall_scores[-1] if overall_scores else None
    )

    # Calculate verified skill performance.
    skill_history = {}

    for assessment in assessments:
        for skill, details in assessment["skill_scores"].items():
            if not isinstance(details, dict):
                continue

            percentage = details.get("percentage")

            if percentage is None:
                continue

            if skill not in skill_history:
                skill_history[skill] = {
                    "label": details.get("label", skill),
                    "scores": [],
                }

            skill_history[skill]["scores"].append(percentage)

    skill_insights = []

    for skill, data in skill_history.items():
        scores = data["scores"]

        if not scores:
            continue

        first_score = scores[0]
        latest_score = scores[-1]

        average_score = round(
            sum(scores) / len(scores), 2
        )

        change = round(latest_score - first_score, 2)

        if change > 0:
            trend = "improving"
        elif change < 0:
            trend = "declining"
        else:
            trend = "stable"

        skill_insights.append({
            "skill": skill,
            "label": data["label"],
            "average_score": average_score,
            "first_score": first_score,
            "latest_score": latest_score,
            "change": change,
            "trend": trend,
            "assessment_count": len(scores),
        })

    # Compare the two most recent assessments.
    recent_progress = {
        "has_previous_assessment": len(assessments) >= 2,
        "latest_assessment_score": None,
        "previous_assessment_score": None,
        "overall_score_change": None,
        "improved_skills": [],
        "declined_skills": [],
    }

    if assessments:
        latest_assessment = assessments[-1]

        recent_progress["latest_assessment_score"] = (
            latest_assessment["overall_percentage"]
        )

    if len(assessments) >= 2:
        previous_assessment = assessments[-2]

        latest_score = latest_assessment["overall_percentage"]
        previous_score = previous_assessment["overall_percentage"]

        if latest_score is not None and previous_score is not None:
            recent_progress["previous_assessment_score"] = previous_score
            recent_progress["overall_score_change"] = round(
                latest_score - previous_score, 2
            )

        previous_skills = previous_assessment["skill_scores"]
        latest_skills = latest_assessment["skill_scores"]

        for skill, latest_details in latest_skills.items():
            previous_details = previous_skills.get(skill)

            if not isinstance(latest_details, dict):
                continue

            if not isinstance(previous_details, dict):
                continue

            latest_percentage = latest_details.get("percentage")
            previous_percentage = previous_details.get("percentage")

            if latest_percentage is None or previous_percentage is None:
                continue

            change = round(latest_percentage - previous_percentage, 2)

            if change > 0:
                recent_progress["improved_skills"].append({
                    "skill": latest_details.get("label", skill),
                    "change": change,
                })
            elif change < 0:
                recent_progress["declined_skills"].append({
                    "skill": latest_details.get("label", skill),
                    "change": change,
                })

    # Identify priority skills using their latest verified scores.
    priority_skills = sorted(
        skill_insights,
        key=lambda item: item["latest_score"],
    )

    # Collect recommendations from actual completed assessments.
    learning_recommendations = []

    for assessment in assessments:
        for recommendation in assessment["recommendations"]:
            if (
                recommendation
                and recommendation not in learning_recommendations
            ):
                learning_recommendations.append(recommendation)

    simulation_target = goal.target_simulations or 0
    xp_target = goal.target_xp or 0

    simulation_progress = (
        min(
            100,
            round(completed_simulations / simulation_target * 100),
        )
        if simulation_target > 0
        else 0
    )

    xp_progress = (
        min(
            100,
            round(current_xp / xp_target * 100, 1),
        )
        if xp_target > 0
        else 0
    )

    context = {
        # The career the user wants to pursue.
        "target_career": goal.career_role,

        # Careers represented by the actual completed simulations.
        "assessment_source_careers": assessment_source_careers,

        "progress": {
            "completed_simulations": completed_simulations,
            "target_simulations": simulation_target,
            "current_xp": current_xp,
            "target_xp": xp_target,
            "simulation_progress": simulation_progress,
            "xp_progress": xp_progress,
        },
        "assessment_count": len(assessments),
        "assessment_history": assessments,
        "recent_progress": recent_progress,
        "learning_recommendations": learning_recommendations,
        "verified_performance": {
            "average_overall_score": average_overall,
            "latest_overall_score": latest_overall,
            "skill_insights": skill_insights,
            "priority_skills": [
                {
                    "skill": item["label"],
                    "latest_score": item["latest_score"],
                    "average_score": item["average_score"],
                    "trend": item["trend"],
                    "change": item["change"],
                }
                for item in priority_skills
            ],
        },
    }

    now = time.time()

    expired_keys = [
        key
        for key, entry in COACHING_CACHE.items()
        if now - entry["timestamp"] >= COACHING_CACHE_TTL
    ]

    for key in expired_keys:
        del COACHING_CACHE[key]

    cache_key = get_coaching_cache_key(current_user.id, context)
    cached_coaching = COACHING_CACHE.get(cache_key)

    if cached_coaching and time.time() - cached_coaching["timestamp"] < COACHING_CACHE_TTL:
        logger.info("Career coaching cache HIT for user_id=%s", current_user.id)
        coaching = cached_coaching["value"]
    else:
        logger.info("Career coaching cache MISS for user_id=%s", current_user.id)
        coaching = await generate_career_coaching(context)

        COACHING_CACHE[cache_key] = {
            "value": coaching,
            "timestamp": time.time(),
        }

    return {
        "career_role": goal.career_role,
        "assessment_source_careers": assessment_source_careers,
        "assessment_count": len(assessments),
        "completed_simulations": completed_simulations,
        "current_xp": current_xp,
        "coaching": coaching,
    }


@router.post(
    "/activities",
    response_model=LearningActivityResponse,
    status_code=201,
)
def create_learning_activity(
    activity_data: LearningActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    goal = db.query(CareerGoal).filter(
        CareerGoal.user_id == current_user.id
    ).first()

    if not goal:
        raise HTTPException(
            status_code=404,
            detail="Please create a career goal first.",
        )

    activity = LearningActivity(
        user_id=current_user.id,
        career_goal_id=goal.id,
        title=activity_data.title,
        description=activity_data.description,
        skill=activity_data.skill,
        status="pending",
    )

    db.add(activity)
    db.commit()
    db.refresh(activity)

    return activity

@router.get(
    "/activities",
    response_model=list[LearningActivityResponse],
)
def get_learning_activities(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    activities = (
        db.query(LearningActivity)
        .filter(
            LearningActivity.user_id == current_user.id
        )
        .order_by(LearningActivity.created_at.desc())
        .all()
    )

    return activities

@router.get("/activities/progress")
def get_learning_activity_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    activities = (
        db.query(LearningActivity)
        .filter(
            LearningActivity.user_id == current_user.id
        )
        .all()
    )

    total = len(activities)
    completed = sum(
        1 for activity in activities
        if activity.status == "completed"
    )
    in_progress = sum(
        1 for activity in activities
        if activity.status == "in_progress"
    )
    pending = sum(
        1 for activity in activities
        if activity.status == "pending"
    )

    completion_percentage = (
        round((completed / total) * 100, 1)
        if total > 0
        else 0
    )

    return {
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "pending": pending,
        "completion_percentage": completion_percentage,
    }

@router.patch(
    "/activities/{activity_id}",
    response_model=LearningActivityResponse,
)
def update_learning_activity(
    activity_id: int,
    activity_data: LearningActivityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    activity = (
        db.query(LearningActivity)
        .filter(
            LearningActivity.id == activity_id,
            LearningActivity.user_id == current_user.id,
        )
        .first()
    )

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Learning activity not found.",
        )

    update_data = activity_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(activity, field, value)

    if "status" in update_data:
        if update_data["status"] == "completed":
            activity.completed_at = datetime.now(timezone.utc)
        else:
            activity.completed_at = None

    db.commit()
    db.refresh(activity)

    return activity


@router.delete("/activities/{activity_id}")
def delete_learning_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    activity = (
        db.query(LearningActivity)
        .filter(
            LearningActivity.id == activity_id,
            LearningActivity.user_id == current_user.id,
        )
        .first()
    )

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Learning activity not found.",
        )

    db.delete(activity)
    db.commit()

    return {
        "message": "Learning activity deleted successfully."
    }