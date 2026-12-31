from typing import Optional
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from ..models.schemas import CheckoutSessionRequest, UserResponse, VerifySessionRequest
from ..services.billing_service import billing_service
from .auth import get_optional_user_id, require_authenticated_user

router = APIRouter(prefix="/billing", tags=["Billing & Stripe Payments"])


@router.get("/status", response_model=dict, summary="Get active subscription plan and invoice history")
def get_billing_status(user_id: str = Depends(get_optional_user_id)):
    return billing_service.get_billing_status(user_id)


@router.post("/create-checkout-session", response_model=dict, summary="Create a Stripe Checkout session for Premium")
def create_checkout_session(
    payload: CheckoutSessionRequest,
    user: UserResponse = Depends(require_authenticated_user),
):
    try:
        return billing_service.create_checkout_session(
            user_id=user.id,
            user_email=user.email,
            plan=payload.plan,
            success_url=payload.success_url,
            cancel_url=payload.cancel_url,
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_PLAN", "message": str(ve)},
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"code": "STRIPE_ERROR", "message": str(exc)},
        )


@router.post("/verify-session", response_model=dict, summary="Verify a completed Stripe Checkout session")
def verify_checkout_session(
    payload: VerifySessionRequest,
    user: UserResponse = Depends(require_authenticated_user),
):
    try:
        return billing_service.verify_checkout_session(user.id, payload.session_id)
    except PermissionError as pe:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": str(pe)},
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "PAYMENT_INCOMPLETE", "message": str(ve)},
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"code": "STRIPE_ERROR", "message": str(exc)},
        )


@router.post("/demo-upgrade", response_model=dict, summary="Simulate Premium upgrade in local test mode (no Stripe key)")
def demo_upgrade(user: UserResponse = Depends(require_authenticated_user)):
    try:
        return billing_service.demo_upgrade(user.id)
    except PermissionError as pe:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "DEMO_DISABLED", "message": str(pe)},
        )


@router.post("/cancel", response_model=dict, summary="Cancel active Premium subscription and revert to Free")
def cancel_subscription(user: UserResponse = Depends(require_authenticated_user)):
    return billing_service.cancel_subscription(user.id)


@router.post("/webhook", response_model=dict, summary="Stripe Webhook receiver")
async def stripe_webhook(
    request: Request,
    stripe_signature: Optional[str] = Header(None, alias="Stripe-Signature"),
):
    payload = await request.body()
    try:
        return billing_service.handle_webhook(payload, stripe_signature)
    except RuntimeError as re_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "WEBHOOK_UNCONFIGURED", "message": str(re_err)},
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "WEBHOOK_ERROR", "message": str(exc)},
        )
