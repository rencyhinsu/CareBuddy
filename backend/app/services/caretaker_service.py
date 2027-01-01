"""Business logic for Caretaker/Nurse search, registration with ID check, and requests."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.data.sample_caretakers import SAMPLE_CARETAKERS
from app.models.caretaker import CareConnectionRequest, CaretakerProfile
from app.models.user import User
from app.repositories.caretaker_repository import CaretakerRepository
from app.repositories.family_repository import FamilyRepository
from app.schemas.caretaker import (
    CareConnectionRequestCreatePayload,
    CareConnectionRequestDetail,
    CaretakerDashboardDetail,
    CaretakerOverviewResponse,
    CaretakerPublicCard,
    CaretakerRegisterPayload,
    CaretakerUpdatePayload,
    mask_government_id,
)
from app.utils.time import utcnow
from app.utils.validators import mask_identifier


def _clean_opt(val: str | None) -> str | None:
    if val is None:
        return None
    stripped = val.strip()
    return stripped or None


class CaretakerService:
    """Coordinates Nurse/Caretaker onboarding, identity verification, search, and connections."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = CaretakerRepository(db)
        self.family_repo = FamilyRepository(db)

    def _to_public_card(
        self,
        profile: CaretakerProfile,
        *,
        viewer_user_id: uuid.UUID,
    ) -> CaretakerPublicCard:
        return CaretakerPublicCard(
            id=str(profile.id),
            source="registered",
            role=profile.role,  # type: ignore[arg-type]
            full_name=profile.full_name,
            workplace_name=profile.workplace_name,
            city=profile.city,
            area=profile.area,
            experience_years=profile.experience_years,
            specialties=profile.specialties,
            languages=profile.languages,
            shift_availability=profile.shift_availability,
            daily_rate_inr=profile.daily_rate_inr,
            bio=profile.bio,
            avatar_url=profile.avatar_url,
            id_type=profile.id_type,
            verification_status=profile.verification_status,
            is_verified=profile.verification_status == "verified",
            is_available=profile.is_available,
            rating=profile.rating,
            phone_masked=mask_identifier("sms", profile.phone),
            is_own_profile=profile.user_id == viewer_user_id,
        )

    def _to_request_detail(
        self,
        req: CareConnectionRequest,
        *,
        contact_phone: str | None = None,
    ) -> CareConnectionRequestDetail:
        return CareConnectionRequestDetail(
            id=req.id,
            patient_name=req.patient_name,
            target_caretaker_id=req.target_caretaker_id,
            caretaker_name=req.caretaker_name,
            caretaker_role=req.caretaker_role,
            caretaker_workplace=req.caretaker_workplace,
            preferred_shift=req.preferred_shift,
            start_date=req.start_date,
            notes=req.notes,
            status=req.status,  # type: ignore[arg-type]
            contact_phone=contact_phone,
            responded_at=req.responded_at,
            created_at=req.created_at,
        )

    async def get_my_dashboard(self, user: User) -> CaretakerDashboardDetail | None:
        profile = await self.repo.get_by_user_id(user.id)
        if profile is None:
            return None
        incoming = await self.repo.list_incoming_requests(user.id)
        return CaretakerDashboardDetail(
            id=profile.id,
            role=profile.role,  # type: ignore[arg-type]
            full_name=profile.full_name,
            phone=profile.phone,
            workplace_name=profile.workplace_name,
            city=profile.city,
            area=profile.area,
            experience_years=profile.experience_years,
            specialties=profile.specialties,
            languages=profile.languages,
            shift_availability=profile.shift_availability,
            daily_rate_inr=profile.daily_rate_inr,
            bio=profile.bio,
            avatar_url=profile.avatar_url,
            id_type=profile.id_type,
            id_number_masked=profile.id_number_masked,
            id_document_url=profile.id_document_url,
            license_number=profile.license_number,
            verification_status=profile.verification_status,
            is_available=profile.is_available,
            rating=profile.rating,
            incoming_requests=[self._to_request_detail(r) for r in incoming],
            created_at=profile.created_at,
            updated_at=profile.updated_at,
        )

    async def register_or_replace_profile(
        self,
        user: User,
        payload: CaretakerRegisterPayload,
    ) -> CaretakerDashboardDetail:
        existing = await self.repo.get_by_user_id(user.id)
        masked_id = mask_government_id(payload.id_number)

        if existing is None:
            profile = CaretakerProfile(
                user_id=user.id,
                role=payload.role,
                full_name=payload.full_name.strip(),
                phone=payload.phone,
                workplace_name=payload.workplace_name.strip(),
                city=payload.city.strip(),
                area=_clean_opt(payload.area),
                experience_years=payload.experience_years,
                specialties=payload.specialties,
                languages=payload.languages,
                shift_availability=payload.shift_availability,
                daily_rate_inr=payload.daily_rate_inr,
                bio=_clean_opt(payload.bio),
                avatar_url=_clean_opt(payload.avatar_url),
                id_type=payload.id_type,
                id_number_masked=masked_id,
                id_document_url=payload.id_document_url.strip(),
                license_number=_clean_opt(payload.license_number),
                verification_status="verified",
                is_available=payload.is_available,
            )
            self.db.add(profile)
        else:
            existing.role = payload.role
            existing.full_name = payload.full_name.strip()
            existing.phone = payload.phone
            existing.workplace_name = payload.workplace_name.strip()
            existing.city = payload.city.strip()
            existing.area = _clean_opt(payload.area)
            existing.experience_years = payload.experience_years
            existing.specialties = payload.specialties
            existing.languages = payload.languages
            existing.shift_availability = payload.shift_availability
            existing.daily_rate_inr = payload.daily_rate_inr
            existing.bio = _clean_opt(payload.bio)
            existing.avatar_url = _clean_opt(payload.avatar_url)
            existing.id_type = payload.id_type
            existing.id_number_masked = masked_id
            existing.id_document_url = payload.id_document_url.strip()
            existing.license_number = _clean_opt(payload.license_number)
            existing.verification_status = "verified"
            existing.is_available = payload.is_available

        await self.db.commit()
        dashboard = await self.get_my_dashboard(user)
        assert dashboard is not None
        return dashboard

    async def update_my_profile(
        self,
        user: User,
        payload: CaretakerUpdatePayload,
    ) -> CaretakerDashboardDetail:
        profile = await self.repo.get_by_user_id(user.id)
        if profile is None:
            raise AppException(
                code="CARETAKER_NOT_FOUND",
                message="You have not registered as a Caretaker or Nurse yet.",
                status_code=404,
            )

        updates = payload.model_dump(exclude_unset=True)
        if "role" in updates and updates["role"] is not None:
            profile.role = updates["role"]
        if "full_name" in updates and updates["full_name"] is not None:
            profile.full_name = updates["full_name"].strip()
        if "phone" in updates and updates["phone"] is not None:
            profile.phone = updates["phone"]
        if "workplace_name" in updates and updates["workplace_name"] is not None:
            profile.workplace_name = updates["workplace_name"].strip()
        if "city" in updates and updates["city"] is not None:
            profile.city = updates["city"].strip()
        if "area" in updates:
            profile.area = _clean_opt(updates["area"])
        if "experience_years" in updates and updates["experience_years"] is not None:
            profile.experience_years = updates["experience_years"]
        if "specialties" in updates and updates["specialties"] is not None:
            profile.specialties = updates["specialties"]
        if "languages" in updates and updates["languages"] is not None:
            profile.languages = updates["languages"]
        if "shift_availability" in updates and updates["shift_availability"] is not None:
            profile.shift_availability = updates["shift_availability"]
        if "daily_rate_inr" in updates:
            profile.daily_rate_inr = updates["daily_rate_inr"]
        if "bio" in updates:
            profile.bio = _clean_opt(updates["bio"])
        if "avatar_url" in updates:
            profile.avatar_url = _clean_opt(updates["avatar_url"])
        if "id_type" in updates and updates["id_type"] is not None:
            profile.id_type = updates["id_type"]
        if "id_number" in updates and updates["id_number"] is not None:
            profile.id_number_masked = mask_government_id(updates["id_number"])
        if "id_document_url" in updates and updates["id_document_url"] is not None:
            profile.id_document_url = updates["id_document_url"].strip()
        if "license_number" in updates:
            profile.license_number = _clean_opt(updates["license_number"])
        if "is_available" in updates and updates["is_available"] is not None:
            profile.is_available = updates["is_available"]

        if profile.role == "nurse" and not profile.license_number:
            raise AppException(
                code="LICENSE_REQUIRED",
                message="Registered nurses must have a Nursing Council / License number.",
                status_code=422,
            )

        await self.db.commit()
        dashboard = await self.get_my_dashboard(user)
        assert dashboard is not None
        return dashboard

    async def get_overview(
        self,
        user: User,
        *,
        search: str = "",
        role: str = "all",
        city: str = "all",
        specialty: str = "all",
        shift: str = "all",
        only_available: bool = True,
        sort_by: str = "rating",
    ) -> CaretakerOverviewResponse:
        my_dashboard = await self.get_my_dashboard(user)
        registered_rows = await self.repo.list_verified_profiles()

        combined: list[CaretakerPublicCard] = [
            self._to_public_card(row, viewer_user_id=user.id) for row in registered_rows
        ]
        sample_cards = [
            CaretakerPublicCard.model_validate(item) for item in SAMPLE_CARETAKERS
        ]
        combined.extend(sample_cards)

        all_cities = sorted({card.city for card in combined})
        all_specialties = sorted({spec for card in combined for spec in card.specialties})

        q = search.strip().lower()
        city_norm = city.strip().lower()
        spec_norm = specialty.strip().lower()
        shift_norm = shift.strip().lower()

        filtered: list[CaretakerPublicCard] = []
        for card in combined:
            if only_available and not card.is_available:
                continue
            if role in {"nurse", "caretaker"} and card.role != role:
                continue
            if city_norm and city_norm != "all" and city_norm not in card.city.lower():
                continue
            if spec_norm and spec_norm != "all":
                if not any(spec_norm in s.lower() for s in card.specialties):
                    continue
            if (
                shift_norm
                and shift_norm != "all"
                and shift_norm not in card.shift_availability.lower()
            ):
                continue
            if q:
                haystack = " ".join(
                    [
                        card.full_name,
                        card.workplace_name,
                        card.city,
                        card.area or "",
                        *card.specialties,
                        *card.languages,
                    ]
                ).lower()
                if q not in haystack:
                    continue
            filtered.append(card)

        if sort_by == "experience":
            filtered.sort(key=lambda c: (-c.experience_years, -c.rating))
        elif sort_by == "rate_low":
            filtered.sort(key=lambda c: (c.daily_rate_inr or 999999, -c.rating))
        else:
            filtered.sort(
                key=lambda c: (0 if c.source == "registered" else 1, -c.rating, -c.experience_years)
            )

        sent_rows = await self.repo.list_sent_requests(user.id)
        reg_phone_map = {str(r.id): r.phone for r in registered_rows}
        sample_phone_map = {item["id"]: item.get("contact_phone") for item in SAMPLE_CARETAKERS}

        sent_details: list[CareConnectionRequestDetail] = []
        for req in sent_rows:
            revealed_phone = None
            if req.status == "accepted":
                revealed_phone = reg_phone_map.get(req.target_caretaker_id) or sample_phone_map.get(
                    req.target_caretaker_id
                )
            sent_details.append(self._to_request_detail(req, contact_phone=revealed_phone))

        return CaretakerOverviewResponse(
            my_profile=my_dashboard,
            directory=filtered,
            available_cities=all_cities,
            available_specialties=all_specialties,
            sent_requests=sent_details,
        )

    async def create_connection_request(
        self,
        user: User,
        payload: CareConnectionRequestCreatePayload,
    ) -> CareConnectionRequestDetail:
        membership = await self.family_repo.ensure_primary_family(user)
        patient_name = (payload.patient_name or "").strip()
        if payload.care_profile_id is not None:
            found = await self.family_repo.get_profile_with_membership(
                payload.care_profile_id,
                user.id,
            )
            if found is None:
                raise AppException(
                    code="PROFILE_NOT_FOUND",
                    message="Selected family member profile not found.",
                    status_code=404,
                )
            patient_name = found[0].full_name

        if not patient_name:
            patient_name = user.full_name or "Family Member"

        target_user_id: uuid.UUID | None = None
        caretaker_name = ""
        caretaker_role = ""
        caretaker_workplace = ""
        initial_status = "pending"
        contact_phone: str | None = None

        sample_match = next(
            (item for item in SAMPLE_CARETAKERS if item["id"] == payload.target_caretaker_id),
            None,
        )
        if sample_match is not None:
            caretaker_name = sample_match["full_name"]
            caretaker_role = sample_match["role"]
            caretaker_workplace = sample_match["workplace_name"]
            # Sample directory entries auto-confirm so users can view demo contact details.
            initial_status = "accepted"
            contact_phone = sample_match.get("contact_phone")
        else:
            try:
                target_uuid = uuid.UUID(payload.target_caretaker_id)
            except ValueError as exc:
                raise AppException(
                    code="CARETAKER_NOT_FOUND",
                    message="Caretaker or Nurse listing not found.",
                    status_code=404,
                ) from exc

            target_profile = await self.repo.get_by_id(target_uuid)
            if target_profile is None or target_profile.verification_status != "verified":
                raise AppException(
                    code="CARETAKER_NOT_FOUND",
                    message="Caretaker or Nurse profile not found.",
                    status_code=404,
                )
            if target_profile.user_id == user.id:
                raise AppException(
                    code="CANNOT_REQUEST_SELF",
                    message="You cannot send a care request to your own Caretaker/Nurse profile.",
                    status_code=400,
                )
            target_user_id = target_profile.user_id
            caretaker_name = target_profile.full_name
            caretaker_role = target_profile.role
            caretaker_workplace = target_profile.workplace_name

        req = CareConnectionRequest(
            requester_user_id=user.id,
            family_id=membership.family_id,
            care_profile_id=payload.care_profile_id,
            patient_name=patient_name,
            target_caretaker_id=payload.target_caretaker_id,
            target_caretaker_user_id=target_user_id,
            caretaker_name=caretaker_name,
            caretaker_role=caretaker_role,
            caretaker_workplace=caretaker_workplace,
            preferred_shift=payload.preferred_shift,
            start_date=payload.start_date,
            notes=_clean_opt(payload.notes),
            status=initial_status,
            responded_at=utcnow() if initial_status == "accepted" else None,
        )
        self.db.add(req)
        await self.db.commit()
        await self.db.refresh(req)
        return self._to_request_detail(req, contact_phone=contact_phone)

    async def respond_to_request(
        self,
        user: User,
        request_id: uuid.UUID,
        status: str,
    ) -> CareConnectionRequestDetail:
        req = await self.repo.get_request_by_id(request_id)
        if req is None or req.target_caretaker_user_id != user.id:
            raise AppException(
                code="REQUEST_NOT_FOUND",
                message="Connection request not found.",
                status_code=404,
            )

        req.status = status
        req.responded_at = utcnow()
        await self.db.commit()
        await self.db.refresh(req)
        return self._to_request_detail(req)
