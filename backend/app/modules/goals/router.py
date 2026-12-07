from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.career_goal import CareerGoal
from app.models.simulation import SimulationSession
from app.models.assessment import Assessment
from app.models.learning_activity import LearningActivity
from app.schemas.career_goal import CareerGoalCreate
from app.modules.simulations.service import check_career_goal_milestones


router = APIRouter()

CAREER_ROLE_SLUGS = {
    "software engineer": "software-engineer",
    "data analyst": "data-analyst",
    "architect": "architect",
    "ai / machine learning engineer": "ai-ml-engineer",
    "ai engineer": "ai-ml-engineer",
    "machine learning engineer": "ai-ml-engineer",
    "cybersecurity analyst": "cybersecurity-analyst",
    "ui/ux designer": "ui-ux-designer",
    "graphic designer": "graphic-designer",
    "digital marketing specialist": "digital-marketing-specialist",
    "data scientist": "data-scientist",
    "medical doctor": "medical-doctor",
    "nurse": "nurse",
}



@router.get("")
def get_career_goal(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    goals = db.query(CareerGoal).filter(
        CareerGoal.user_id == current_user.id
    ).order_by(CareerGoal.created_at.desc()).all()

    results = []

    for goal in goals:
        career_slug = CAREER_ROLE_SLUGS.get(
            goal.career_role.strip().lower()
        )

        career_sessions = (
            db.query(SimulationSession)
            .filter(
                SimulationSession.user_id == current_user.id,
                SimulationSession.career_slug == career_slug,
            )
            .all()
        ) if career_slug else []

        completed_simulations = sum(
            1 for session in career_sessions
            if session.status == "completed"
        )

        current_xp = sum(
            100 for session in career_sessions
            if session.status == "completed" and session.xp_awarded
        )

        assessments = (
            db.query(Assessment)
            .join(
                SimulationSession,
                Assessment.session_id == SimulationSession.id,
            )
            .filter(
                SimulationSession.user_id == current_user.id,
                SimulationSession.career_slug == career_slug,
            )
            .order_by(Assessment.created_at.desc())
            .all()
        ) if career_slug else []

        completed_roadmap_tasks = 0
        total_roadmap_tasks = 0
        roadmap_session_id = None

        for assessment in assessments:
            progress = assessment.roadmap_progress or {}
            has_incomplete_tasks = False

            for recommendation in assessment.recommendations or []:
                tasks = recommendation.get("learning_tasks", [])
                skill = recommendation.get("skill")

                if not skill:
                    continue

                total_roadmap_tasks += len(tasks)

                for index, _ in enumerate(tasks):
                    task_id = f"{skill}-{index}"

                    if progress.get(task_id, False):
                        completed_roadmap_tasks += 1
                    else:
                        has_incomplete_tasks = True

            if has_incomplete_tasks and roadmap_session_id is None:
                roadmap_session_id = assessment.session_id

        roadmap_progress = (
            min(
                100,
                round(
                    completed_roadmap_tasks / total_roadmap_tasks * 100
                ),
            )
            if total_roadmap_tasks
            else 0
        )

        results.append({
            "id": goal.id,
            "career_role": goal.career_role,
            "target_simulations": goal.target_simulations,
            "target_xp": goal.target_xp,
            "completed_simulations": completed_simulations,
            "current_xp": current_xp,
            "completed_roadmap_tasks": completed_roadmap_tasks,
            "total_roadmap_tasks": total_roadmap_tasks,
            "roadmap_progress": roadmap_progress,
            "roadmap_session_id": roadmap_session_id,
            "simulation_progress": min(
                100,
                round(
                    completed_simulations / goal.target_simulations * 100
                ),
            ),
            "xp_progress": min(
                100,
                round(current_xp / goal.target_xp * 100),
            ),
            "is_completed": (
                completed_simulations >= goal.target_simulations
                and current_xp >= goal.target_xp
            ),
            "created_at": goal.created_at,
            "updated_at": goal.updated_at,
        })

    return results



@router.post("", status_code=status.HTTP_201_CREATED)
def create_career_goal(
    goal_data: CareerGoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    goal = CareerGoal(
        user_id=current_user.id,
        career_role=goal_data.career_role,
        target_simulations=goal_data.target_simulations,
        target_xp=goal_data.target_xp,
    )

    try:
        db.add(goal)
        check_career_goal_milestones(db, current_user.id)
        db.commit()
        db.refresh(goal)
    except Exception:
        db.rollback()
        raise

    return goal



@router.put("/{goal_id}")
def update_career_goal(
    goal_id: int,
    goal_data: CareerGoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    goal = db.query(CareerGoal).filter(
        CareerGoal.id == goal_id,
        CareerGoal.user_id == current_user.id,
    ).first()

    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No career goal found. Create one first.",
        )

    goal.career_role = goal_data.career_role
    goal.target_simulations = goal_data.target_simulations
    goal.target_xp = goal_data.target_xp

    check_career_goal_milestones(db, current_user.id)
    db.commit()
    db.refresh(goal)

    return goal


@router.delete("/{goal_id}")
def delete_career_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    goal = db.query(CareerGoal).filter(
        CareerGoal.id == goal_id,
        CareerGoal.user_id == current_user.id,
    ).first()

    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career goal not found.",
        )

    try:
        # Preserve learning activities by unlinking them first.
        db.query(LearningActivity).filter(
            LearningActivity.career_goal_id == goal_id,
            LearningActivity.user_id == current_user.id,
        ).update(
            {LearningActivity.career_goal_id: None},
            synchronize_session=False,
        )

        db.delete(goal)
        db.commit()

        return {"message": "Career goal deleted successfully."}

    except Exception:
        db.rollback()
        raise
