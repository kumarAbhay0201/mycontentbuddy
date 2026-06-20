from datetime import datetime, timezone

from postgrest.exceptions import APIError

from app.services.supabase_service import get_supabase
from app.config import get_settings

class UsageLimitExceeded(Exception):
    pass

class UsageTracker:
    def _get_user_plan(self, user_id: str) -> str:
        settings = get_settings()
        supabase = get_supabase()

        plan_columns = [
            settings.subscription_plan_column,
            "subscription_plan",
            "tier",
            "role",
        ]

        for plan_column in plan_columns:
            try:
                response = (
                    supabase.table(settings.subscription_table)
                    .select(plan_column)
                    .eq(settings.subscription_user_id_column, user_id)
                    .limit(1)
                    .execute()
                )
            except APIError:
                continue

            rows = response.data or []
            if not rows:
                continue

            plan_value = rows[0].get(plan_column)
            if plan_value:
                return str(plan_value).strip().lower()

        return settings.free_plan_name

    def _is_free_plan(self, plan: str) -> bool:
        settings = get_settings()
        return plan == settings.free_plan_name.lower()

    def _month_start(self) -> str:
        now = datetime.now(timezone.utc)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return month_start.isoformat()

    def get_generation_state(self, user_id: str | None) -> dict:
        settings = get_settings()

        if not user_id or user_id == "anonymous":
            return {
                "is_logged_in": False,
                "plan": None,
                "usage_count": 0,
                "limit": settings.monthly_free_script_limit,
                "limit_reached": False,
                "can_generate": True,
                "message": None,
            }

        plan = self._get_user_plan(user_id)
        if not self._is_free_plan(plan):
            return {
                "is_logged_in": True,
                "plan": plan,
                "usage_count": 0,
                "limit": settings.monthly_free_script_limit,
                "limit_reached": False,
                "can_generate": True,
                "message": None,
            }

        usage_count = 0
        limit_reached = False
        try:
            supabase = get_supabase()
            response = (
                supabase.table(settings.usage_logs_table)
                .select("id", count="exact")
                .eq(settings.usage_logs_user_id_column, user_id)
                .gte("created_at", self._month_start())
                .execute()
            )
            usage_count = response.count if response.count is not None else 0
            limit_reached = usage_count >= settings.monthly_free_script_limit
        except APIError:
            usage_count = 0
            limit_reached = False

        return {
            "is_logged_in": True,
            "plan": plan,
            "usage_count": usage_count,
            "limit": settings.monthly_free_script_limit,
            "limit_reached": limit_reached,
            "can_generate": not limit_reached,
            "message": (
                "You have hit the limit of the month. You can wait for next month or you can buy Pro plan."
                if limit_reached
                else None
            ),
        }

    def consume(self, user_id: str) -> None:
        """
        Check and consume usage for a user.
        user_id should be the Supabase user UUID for logged-in users.
        """
        settings = get_settings()
        supabase = get_supabase()

        if not user_id or user_id == "anonymous":
            raise UsageLimitExceeded("Please log in to generate scripts.")

        try:
            plan = self._get_user_plan(user_id)
        except Exception:
            plan = settings.free_plan_name
        if not self._is_free_plan(plan):
            return

        state = self.get_generation_state(user_id)
        usage_count = state["usage_count"]

        if usage_count >= settings.monthly_free_script_limit:
            raise UsageLimitExceeded(
                "You have hit the limit of the month. You can wait for next month or you can buy Pro plan."
            )

        try:
            supabase.table(settings.usage_logs_table).insert(
                {settings.usage_logs_user_id_column: user_id}
            ).execute()
        except APIError as exc:
            raise UsageLimitExceeded(
                f"Usage tracking is not configured correctly. Check the '{settings.usage_logs_table}' table."
            ) from exc

usage_tracker = UsageTracker()
