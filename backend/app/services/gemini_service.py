import os
import json
import re
from typing import List, Dict, Any, Optional

from ..config import settings
from ..models.schemas import AdCopyRequest, AdCopyVariation, AdCopyResponse

class GeminiService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY

    def generate_ad_copies(self, req: AdCopyRequest) -> AdCopyResponse:
        """
        Generates 10 distinct marketing copy variations tailored to the product.
        Attempts Gemini API if key is present; otherwise falls back to the deterministic
        advertising framework engine.
        """
        api_key = self.api_key or os.getenv("GEMINI_API_KEY", "")

        if api_key and api_key.strip():
            try:
                variations, model_used = self._call_gemini_api(api_key, req)
                if variations and len(variations) >= 5:
                    return AdCopyResponse(
                        success=True,
                        variations=variations,
                        model_used=model_used,
                        product_name=req.product_name,
                        message=f"Generated {len(variations)} variations via Google Gemini API ({model_used})"
                    )
            except Exception as e:
                print(f"[GeminiService] Gemini API call failed or timed out: {e}. Falling back to internal engine.")

        # Fallback to internal advertising framework prompt pipeline
        fallback_variations = self._generate_framework_copies(req)
        return AdCopyResponse(
            success=True,
            variations=fallback_variations,
            model_used="adcraft-framework-v1 (fallback)",
            product_name=req.product_name,
            message="Generated 10 variations via Advertising Framework Engine"
        )

    def _call_gemini_api(self, api_key: str, req: AdCopyRequest) -> tuple[List[AdCopyVariation], str]:
        """
        Calls Google Gemini API via REST endpoint using current active Flash models.
        """
        prompt = f"""
You are an elite direct-response advertising copywriter. Generate 10 distinct social media advertising copy variations for the following product:

Product Name: {req.product_name}
Brand: {req.brand or 'Brand'}
Price: {req.price or 'Affordable'}
Description: {req.product_description}
Key Features: {', '.join(req.product_features)}
Target Audience: {req.target_audience or 'General consumers'}
Tone: {req.brand_tone or 'Confident & modern'}
Language: {req.language or 'English (US)'}
Call to Action: {req.call_to_action or 'Shop Now'}

You MUST output an array of 10 JSON objects. Each object MUST have exactly these keys:
- "angle": One of ["Problem–Solution", "FOMO", "Testimonial", "Benefits-focused", "Emotional appeal", "Social proof", "Promotional offer", "Curiosity", "Feature-focused", "Direct response"]
- "headline": Punchy, short headline suitable for a banner graphic (max 8-10 words).
- "body": Persuasive primary ad text (1-2 sentences).
- "cta": Short call to action button text (e.g. "Shop Now", "Get Offer", "Learn More").
- "supporting_text": One crisp benefit subline.

Write all copy strictly in {req.language or 'English (US)'}.
Respond ONLY with valid JSON (array of 10 objects), with no markdown formatting or extra commentary.
"""
        import requests
        primary_model = (getattr(settings, "GEMINI_TEXT_MODEL", "") or os.getenv("GEMINI_TEXT_MODEL", "") or "gemini-3.5-flash-lite").strip()
        candidate_models = [primary_model]
        for m in ("gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.1-flash-lite"):
            if m not in candidate_models:
                candidate_models.append(m)

        headers = {"Content-Type": "application/json"}
        temp = max(0.2, min(1.2, float(req.creativity if req.creativity is not None else 0.7)))
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": temp,
                "topP": 0.9,
                "maxOutputTokens": 2048,
                "responseMimeType": "application/json"
            }
        }

        last_err = None
        for model_name in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            resp = requests.post(url, headers=headers, json=payload, timeout=18)
            if resp.status_code == 404:
                last_err = f"Model {model_name} returned 404"
                continue
            if resp.status_code != 200:
                raise RuntimeError(f"Gemini API returned status {resp.status_code}: {resp.text}")

            res_data = resp.json()
            raw_text = res_data["candidates"][0]["content"]["parts"][0]["text"]
            
            # Clean any backticks if present
            clean_text = re.sub(r"^```json\s*", "", raw_text.strip(), flags=re.MULTILINE)
            clean_text = re.sub(r"```$", "", clean_text.strip(), flags=re.MULTILINE)
            
            parsed = json.loads(clean_text)
            if isinstance(parsed, dict) and "variations" in parsed:
                parsed = parsed["variations"]

            variations = []
            for idx, item in enumerate(parsed):
                variations.append(AdCopyVariation(
                    id=idx + 1,
                    angle=item.get("angle", f"Angle {idx+1}"),
                    headline=item.get("headline", req.product_name),
                    body=item.get("body", req.product_description),
                    cta=item.get("cta", req.call_to_action or "Shop Now"),
                    supporting_text=item.get("supporting_text", "")
                ))

            return variations, model_name

        raise RuntimeError(last_err or "No Gemini text model succeeded")

    def _generate_framework_copies(self, req: AdCopyRequest) -> List[AdCopyVariation]:
        """
        Built-in 10-Angle Advertising Framework Engine.
        Synthesizes persuasive, high-converting social media ad copy based on the product's attributes.
        """
        pname = req.product_name
        brand = (req.brand or "").strip()
        if brand.lower() in ("no brand", "nobrand", "none", "null", "undefined", "store brand", "brand"):
            brand = ""
        subject = brand if brand else pname
        f1 = req.product_features[0] if req.product_features else "engineered for effortless daily excellence"
        f2 = req.product_features[1] if len(req.product_features) > 1 else "cutting-edge craftsmanship"
        price_clause = f" Starting at {req.price}." if req.price else ""
        cta = req.call_to_action or "Shop Now"
        tone = (req.brand_tone or "Confident & modern").lower()

        if "playful" in tone or "energetic" in tone:
            lead_tag = "Ready to turn heads?"
            style_note = "Bold, fun, and built for everyday hype."
            direct_h = f"Say yes to {pname}!"
        elif "premium" in tone or "refined" in tone:
            lead_tag = "Refined without compromise."
            style_note = "Quiet luxury crafted for discerning tastes."
            direct_h = f"Elevate your ritual with {pname}."
        else:
            lead_tag = "Tired of settling?"
            style_note = "Built for peak everyday performance."
            direct_h = f"Upgrade to {pname} today."

        audience_clause = f" Made for {req.target_audience}." if req.target_audience else ""

        angle_templates = [
            (
                "Problem–Solution",
                f"{lead_tag} Meet {pname}.",
                f"Stop compromising on quality. {subject} delivers {f1} with zero friction.{audience_clause}",
                style_note
            ),
            (
                "FOMO",
                f"The upgrade everyone is talking about.",
                f"Limited stock available. Join thousands switching to {pname} today.{price_clause}",
                "Don't miss the standout pick of the season."
            ),
            (
                "Testimonial",
                f"“I can’t imagine my routine without it.”",
                f"Verified buyers love the everyday reliability and {f1} of {pname}.",
                "Designed for real life. Loved daily."
            ),
            (
                "Benefits-focused",
                f"More results. Less friction.",
                f"Get {f1} and {f2} in one thoughtfully engineered package.",
                "Everything you need, nothing you don't."
            ),
            (
                "Emotional appeal",
                f"Make space for what matters most.",
                f"Some moments deserve your best. {pname} brings out every detail effortlessly.",
                "Feel the craft in every moment."
            ),
            (
                "Social proof",
                f"The new standard for smart shoppers.",
                f"Trusted by 10,000+ happy customers who choose {pname} for {f2}.",
                "Rated 4.9/5 by verified buyers."
            ),
            (
                "Promotional offer",
                f"Signature craft. Special launch price.",
                f"Order {pname} this week and enjoy exclusive savings with fast delivery.{price_clause}",
                "Grab yours while the offer lasts."
            ),
            (
                "Curiosity",
                f"What makes {pname} different?",
                f"Discover how {f1} transforms the way you experience everyday essentials.",
                "See why shoppers make the switch."
            ),
            (
                "Feature-focused",
                f"Engineered with {f1}.",
                f"{subject} pairs {f2} with durable build quality for serious everyday reliability.",
                "Smart design. Effortless performance."
            ),
            (
                "Direct response",
                direct_h,
                f"Don't wait. Get {pname} now with fast shipping and hassle-free returns.{price_clause}",
                "Order today with fast nationwide delivery."
            )
        ]

        variations = []
        for idx, (ang, h, b, supp) in enumerate(angle_templates):
            variations.append(AdCopyVariation(
                id=idx + 1,
                angle=ang,
                headline=h,
                body=b,
                cta=cta,
                supporting_text=supp
            ))

        return variations

gemini_service = GeminiService()
