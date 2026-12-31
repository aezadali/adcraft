import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import stripe

from ..config import settings
from ..db.database import get_connection

PREMIUM_PRICE_CENTS = 1900  # $19.00/month
FREE_MONTHLY_LIMIT = 5


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _is_stripe_configured() -> bool:
    key = (settings.STRIPE_SECRET_KEY or "").strip()
    return bool(key) and not key.startswith("sk_test_your_")


class BillingService:
    def _configure_stripe(self):
        stripe.api_key = settings.STRIPE_SECRET_KEY.strip()

    def is_user_premium(self, user_id: str) -> bool:
        conn = get_connection()
        sub = conn.execute(
            "SELECT plan, status FROM subscriptions WHERE user_id = ?", (user_id,)
        ).fetchone()
        conn.close()
        return bool(sub and sub["plan"] == "premium" and sub["status"] == "active")

    def get_monthly_project_count(self, user_id: str) -> int:
        month_prefix = datetime.now(timezone.utc).strftime("%Y-%m")
        conn = get_connection()
        count = conn.execute(
            "SELECT COUNT(*) FROM projects WHERE user_id = ? AND created_at LIKE ?",
            (user_id, f"{month_prefix}%"),
        ).fetchone()[0]
        conn.close()
        return int(count)

    def assert_can_create_project(self, user_id: str) -> None:
        if self.is_user_premium(user_id):
            return
        used = self.get_monthly_project_count(user_id)
        if used >= FREE_MONTHLY_LIMIT:
            raise PermissionError(
                f"Free plan monthly limit reached ({used}/{FREE_MONTHLY_LIMIT} ad sets used this month). "
                "Upgrade to Premium for unlimited ad sets."
            )

    def get_billing_status(self, user_id: str) -> Dict[str, Any]:
        conn = get_connection()
        cursor = conn.cursor()

        sub = cursor.execute(
            "SELECT * FROM subscriptions WHERE user_id = ?", (user_id,)
        ).fetchone()

        month_prefix = datetime.now(timezone.utc).strftime("%Y-%m")
        project_count = cursor.execute(
            "SELECT COUNT(*) FROM projects WHERE user_id = ? AND created_at LIKE ?",
            (user_id, f"{month_prefix}%"),
        ).fetchone()[0]

        payment_rows = cursor.execute(
            """
            SELECT id, stripe_session_id, amount_cents, currency, plan, status, description, created_at
            FROM payments
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 20
            """,
            (user_id,),
        ).fetchall()
        conn.close()

        plan = sub["plan"] if sub else "free"
        status = sub["status"] if sub else "active"
        period_end = sub["current_period_end"] if sub else ""
        is_premium = plan == "premium" and status == "active"

        return {
            "plan": "premium" if is_premium else "free",
            "status": status,
            "current_period_end": period_end,
            "monthly_usage_current": project_count,
            "monthly_usage_limit": None if is_premium else FREE_MONTHLY_LIMIT,
            "stripe_configured": _is_stripe_configured(),
            "payments": [
                {
                    "id": r["id"],
                    "stripe_session_id": r["stripe_session_id"] or "",
                    "amount_cents": r["amount_cents"],
                    "currency": r["currency"],
                    "plan": r["plan"],
                    "status": r["status"],
                    "description": r["description"] or "",
                    "created_at": r["created_at"],
                }
                for r in payment_rows
            ],
        }

    def activate_premium(
        self,
        user_id: str,
        session_id: str,
        amount_cents: int = PREMIUM_PRICE_CENTS,
        currency: str = "usd",
        stripe_customer_id: str = "",
        stripe_subscription_id: str = "",
        payment_status: str = "paid",
        description: str = "AdCraft AI Premium Plan (Monthly)",
    ) -> Dict[str, Any]:
        now = _now_iso()
        period_end = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO subscriptions (
                user_id, plan, status, stripe_customer_id, stripe_subscription_id, current_period_end, updated_at
            ) VALUES (?, 'premium', 'active', ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                plan = 'premium',
                status = 'active',
                stripe_customer_id = CASE WHEN excluded.stripe_customer_id != '' THEN excluded.stripe_customer_id ELSE subscriptions.stripe_customer_id END,
                stripe_subscription_id = CASE WHEN excluded.stripe_subscription_id != '' THEN excluded.stripe_subscription_id ELSE subscriptions.stripe_subscription_id END,
                current_period_end = excluded.current_period_end,
                updated_at = excluded.updated_at
            """,
            (user_id, stripe_customer_id, stripe_subscription_id, period_end, now),
        )

        # Idempotent invoice log
        existing = cursor.execute(
            "SELECT id FROM payments WHERE stripe_session_id = ?", (session_id,)
        ).fetchone()
        if not existing:
            cursor.execute(
                """
                INSERT INTO payments (id, user_id, stripe_session_id, amount_cents, currency, plan, status, description, created_at)
                VALUES (?, ?, ?, ?, ?, 'premium', ?, ?, ?)
                """,
                (
                    f"pay_{uuid.uuid4().hex[:10]}",
                    user_id,
                    session_id,
                    amount_cents,
                    currency.lower(),
                    payment_status,
                    description,
                    now,
                ),
            )
            cursor.execute(
                """
                INSERT INTO notifications (id, user_id, type, title, message, read, link, created_at)
                VALUES (?, ?, 'billing', 'Upgraded to Premium', 'Your AdCraft AI Premium subscription is now active.', 0, '/billing', ?)
                """,
                (str(uuid.uuid4()), user_id, now),
            )

        conn.commit()
        conn.close()
        return self.get_billing_status(user_id)

    def create_checkout_session(
        self,
        user_id: str,
        user_email: str,
        plan: str = "premium",
        success_url: Optional[str] = None,
        cancel_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        if plan != "premium":
            raise ValueError("Only the 'premium' plan supports Stripe Checkout.")

        if not _is_stripe_configured():
            return {
                "mode": "unconfigured",
                "checkout_url": None,
                "session_id": None,
                "message": "STRIPE_SECRET_KEY is not configured in backend/.env. Add a Stripe test key (sk_test_...) or use local Demo Upgrade for testing.",
            }

        self._configure_stripe()
        base_front = (settings.FRONTEND_URL or "http://localhost:3000").rstrip("/")
        s_url = success_url or f"{base_front}/?screen=billing&checkout=success&session_id={{CHECKOUT_SESSION_ID}}"
        c_url = cancel_url or f"{base_front}/?screen=billing&checkout=cancel"

        if settings.STRIPE_PRICE_ID_PREMIUM:
            line_item = {"price": settings.STRIPE_PRICE_ID_PREMIUM, "quantity": 1}
        else:
            line_item = {
                "price_data": {
                    "currency": "usd",
                    "unit_amount": PREMIUM_PRICE_CENTS,
                    "recurring": {"interval": "month"},
                    "product_data": {
                        "name": "AdCraft AI Premium",
                        "description": "Unlimited ad sets, Brand Kit fonts, priority generation & high-resolution exports",
                    },
                },
                "quantity": 1,
            }

        session = stripe.checkout.Session.create(
            mode="subscription",
            customer_email=user_email,
            line_items=[line_item],
            success_url=s_url,
            cancel_url=c_url,
            client_reference_id=user_id,
            metadata={"user_id": user_id, "plan": "premium"},
        )

        return {
            "mode": "stripe",
            "checkout_url": session.url,
            "session_id": session.id,
            "message": "Stripe Checkout session created.",
        }

    def verify_checkout_session(self, user_id: str, session_id: str) -> Dict[str, Any]:
        if session_id.startswith("cs_demo_"):
            return self.get_billing_status(user_id)

        if not _is_stripe_configured():
            raise RuntimeError("Stripe is not configured on this server.")

        self._configure_stripe()
        session = stripe.checkout.Session.retrieve(session_id)
        meta_user = (session.metadata or {}).get("user_id") or session.client_reference_id
        if meta_user and meta_user != user_id:
            raise PermissionError("This checkout session does not belong to your account.")

        if session.payment_status not in ("paid", "no_payment_required"):
            raise ValueError(f"Payment not completed yet (status: {session.payment_status}).")

        return self.activate_premium(
            user_id=user_id,
            session_id=session.id,
            amount_cents=session.amount_total or PREMIUM_PRICE_CENTS,
            currency=session.currency or "usd",
            stripe_customer_id=str(session.customer or ""),
            stripe_subscription_id=str(session.subscription or ""),
            payment_status="paid",
            description="AdCraft AI Premium Plan (Stripe Checkout)",
        )

    def handle_webhook(self, payload: bytes, sig_header: Optional[str]) -> Dict[str, Any]:
        if not settings.STRIPE_WEBHOOK_SECRET:
            raise RuntimeError("STRIPE_WEBHOOK_SECRET is not configured.")

        self._configure_stripe()
        event = stripe.Webhook.construct_event(
            payload=payload,
            sig_header=sig_header or "",
            secret=settings.STRIPE_WEBHOOK_SECRET,
        )

        event_type = event["type"]
        data_obj = event["data"]["object"]

        if event_type == "checkout.session.completed":
            user_id = (data_obj.get("metadata") or {}).get("user_id") or data_obj.get("client_reference_id")
            if user_id:
                self.activate_premium(
                    user_id=user_id,
                    session_id=data_obj.get("id", f"evt_{uuid.uuid4().hex[:10]}"),
                    amount_cents=data_obj.get("amount_total") or PREMIUM_PRICE_CENTS,
                    currency=data_obj.get("currency") or "usd",
                    stripe_customer_id=str(data_obj.get("customer") or ""),
                    stripe_subscription_id=str(data_obj.get("subscription") or ""),
                    payment_status="paid",
                    description="AdCraft AI Premium Plan (Stripe Webhook)",
                )

        elif event_type == "customer.subscription.deleted":
            sub_id = str(data_obj.get("id") or "")
            if sub_id:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE subscriptions SET plan = 'free', status = 'canceled', updated_at = ? WHERE stripe_subscription_id = ?",
                    (_now_iso(), sub_id),
                )
                conn.commit()
                conn.close()

        return {"received": True, "event_type": event_type}

    def demo_upgrade(self, user_id: str) -> Dict[str, Any]:
        if _is_stripe_configured() or settings.ENVIRONMENT.lower() == "production":
            raise PermissionError("Demo upgrade is only available in local development when Stripe keys are not set.")
        return self.activate_premium(
            user_id=user_id,
            session_id=f"cs_demo_{uuid.uuid4().hex[:12]}",
            amount_cents=PREMIUM_PRICE_CENTS,
            currency="usd",
            payment_status="simulated",
            description="AdCraft AI Premium Plan (Local Test Mode)",
        )

    def cancel_subscription(self, user_id: str) -> Dict[str, Any]:
        conn = get_connection()
        cursor = conn.cursor()
        sub = cursor.execute(
            "SELECT stripe_subscription_id FROM subscriptions WHERE user_id = ?", (user_id,)
        ).fetchone()

        if sub and sub["stripe_subscription_id"] and _is_stripe_configured():
            try:
                self._configure_stripe()
                stripe.Subscription.cancel(sub["stripe_subscription_id"])
            except Exception as e:
                print(f"[BillingService] Stripe cancel warning: {e}")

        cursor.execute(
            """
            INSERT INTO subscriptions (user_id, plan, status, stripe_customer_id, stripe_subscription_id, current_period_end, updated_at)
            VALUES (?, 'free', 'canceled', '', '', '', ?)
            ON CONFLICT(user_id) DO UPDATE SET
                plan = 'free',
                status = 'canceled',
                updated_at = excluded.updated_at
            """,
            (user_id, _now_iso()),
        )
        conn.commit()
        conn.close()
        return self.get_billing_status(user_id)


billing_service = BillingService()
