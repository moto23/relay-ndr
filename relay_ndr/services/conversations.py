"""Shared customer/evaluator workflow. Transport delivery and TMS dispatch are independent."""

import logging
import re
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from uuid import UUID, uuid4, uuid5
from zoneinfo import ZoneInfo

from sqlalchemy import Connection, Engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from relay_ndr.domain.address import (
    PIN,
    address_issue,
    bundled_address,
    correction,
    disputed_field,
    partial_address,
    pincode_reply,
    unit_number,
    valid_address_text,
)
from relay_ndr.domain.chat import (
    DAYS,
    NO,
    PROMISE,
    RESTRICTED,
    SLOTS,
    WEEKDAYS,
    Agent,
    BrandPolicy,
    Interpretation,
    Language,
    contextual_timing,
    language_hint,
    mask,
    normalize,
    private_material,
    resolved_timing,
    slot_values,
    valid_day,
    wants_stop,
    words,
)
from relay_ndr.domain.chat_copy import LANGS, say
from relay_ndr.domain.intent import (
    PAYMENT_CUES,
    REFUSAL_CUES,
    asks_to_pause,
    disposition,
    information_request,
    repeat_request,
    without_declined_perk,
)
from relay_ndr.domain.recovery import ChangeDisposition, CorrectAddress, Reattempt, State
from relay_ndr.domain.safety import acknowledgement, affirmative, needs_human, wrong_recipient
from relay_ndr.integrations.inference_usage import capture_usage
from relay_ndr.integrations.recovery_agent import AgentUnavailable, configured_agent
from relay_ndr.persistence.chat import (
    AddressSnapshot,
    ChatTurn,
    Contact,
    Conversation,
    EvaluationChat,
    OperatorReply,
    WorkflowDecision,
)
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.services.voice import VoiceReminders
from relay_ndr.services.writeback import cancel_unsent, submit_in_session

REASONS = {
    "ADDRESS_ISSUE",
    "FUTURE_DELIVERY_REQUESTED",
    "CUSTOMER_NOT_REACHABLE",
    "COD_NOT_READY",
    "CUSTOMER_REFUSED",
}
ACTIVE = {"open", "slot", "line", "landmark", "pin", "confirm"}
ACTION = {
    "refusal": "return_to_origin",
    "prepaid": "prepaid",
    "correct_address": "correct_address",
    "reattempt": "reattempt",
}


def _utcnow() -> datetime:
    return datetime.now(UTC)


def grounded_prediction(
    prediction: Interpretation, stage: str, masked: str, language: Language
) -> Interpretation:
    """A model may suggest a proposal, never confirm, change a draft or supply values."""
    intent = prediction.intent
    if intent == "stop":  # Only unmasked, deterministic scope checks can suppress a contact.
        return Interpretation(intent="unclear", language=language)
    if intent in {"abuse", "promise"}:
        return prediction
    cues = set(masked.split())
    denied_order = bool(
        cues & {"order", "ordered", "ऑर्डर", "ஆர்டர்"}
        and cues & {"not", "never", "didn't", "nahi", "nahin", "नहीं", "செய்யவில்லை"}
    )
    # A relative day alone can refer to another topic. Bare date and slot
    # replies have already been handled deterministically by explicit_request.
    address_cues = {
        "address",
        "landmark",
        "pata",
        "पता",
        "முகவரி",
        "house",
        "घर",
        "வீடு",
        "ghar",
        "पिनकोड",
    }
    timing_cues = {
        "delivery",
        "deliver",
        "reschedule",
        "schedule",
        "later",
        "time",
        "slot",
        "retry",
        "available",
        "again",
        "दोबारा",
        "फिर",
        "மீண்டும்",
        "दुबारा",
    }
    if (
        stage == "confirm"
        or (stage == "open" and intent == "detail")
        or (
            stage != "open" and intent in ACTION and not (stage == "slot" and intent == "reattempt")
        )
        or (intent == "correct_address" and not cues & address_cues)
        or (intent == "reattempt" and not cues & timing_cues)
        or (intent == "prepaid" and not cues & PAYMENT_CUES)
        or (intent == "refusal" and not (denied_order or cues & REFUSAL_CUES))
    ):
        return Interpretation(intent="unclear", language=language)
    return prediction


def explicit_request(
    clean: str, stage: str, language: Language, today: date
) -> Interpretation | None:
    """Recognize grounded requests before consulting the masked classifier."""
    tokens = set(words(clean))
    if RESTRICTED.search(clean):
        return Interpretation(intent="off_topic", language=language)
    timing = slot_values(clean, today)
    address = bool(bundled_address(clean) or address_issue(clean) or correction(clean))
    intent = disposition(resolved_timing(clean), bool(timing))
    if timing and re.search(r"\bsend\b.{0,50}\bback\b", clean):
        return Interpretation(intent="unclear", language=language)
    if address:
        if (
            intent
            or timing
            or tokens & (PAYMENT_CUES | REFUSAL_CUES)
            or re.search(
                r"\b(?:not|don't|dont|ignore|instead|if|stop changing|said|says|maybe|mat)\b", clean
            )
        ):
            return Interpretation(intent="unclear", language=language)
        return Interpretation(intent="correct_address", language=language)
    if intent:
        return Interpretation(intent=intent, language=language)
    if not timing and re.search(
        r"\b(?:don't|dont|not|never|avoid|mat|maybe|nahi)\b|^stop\b", clean
    ):
        return Interpretation(intent="unclear", language=language)
    if clean == "address":
        return Interpretation(intent="correct_address", language=language)
    if stage == "pin" and pincode_reply(clean):
        return Interpretation(intent="detail", language=language)
    days = {term for terms in (*DAYS.values(), *WEEKDAYS) for term in terms}
    available = tokens & {
        "home",
        "available",
        "anytime",
        "fine",
        "free",
        "bhejna",
        "aana",
        "actually",
    }
    date_reply = resolved_timing(clean) in days or clean in ("any time", "anytime")
    dated_request = bool(timing) and bool(
        re.search(
            r"\b(?:aana|vaanga|bhejo|bhejna|send|days? from|works|tomorrow|venum)\b|"
            r"शुक्रवार|भेज|வர|வாங்க|கொண்டு",
            resolved_timing(clean),
        )
    )
    slots = {term for terms in SLOTS.values() for term in terms}
    if (
        date_reply
        or dated_request
        or clean in slots
        or {"day", "slot"} <= timing.keys()
        or (
            timing
            and (
                stage in {"slot", "confirm"}
                or available
                or tokens & {"deliver", "reschedule", "schedule"}
            )
        )
        or (re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?: (?:morning|afternoon|evening))?", clean))
    ):
        return Interpretation(intent="reattempt", language=language)
    if stage in {"line", "landmark", "pin"} and not tokens & (
        REFUSAL_CUES | PAYMENT_CUES | {"order", "ordered", "ऑर्डर", "ஆர்டர்"}
    ):
        return Interpretation(intent="detail", language=language)
    return None


def revises_pending_operation(clean: str, language: Language, today: date, command: dict) -> bool:
    """Detect a grounded correction or withdrawal, without authorizing a new command."""
    if re.fullmatch(
        r"(?:please )?(?:never mind|forget (?:it|that)|leave it|rehne do|रहने दो|வேண்டாம்)",
        clean,
    ):
        return True
    request = explicit_request(clean, "confirm", language, today)
    if request is None or request.intent not in ACTION:
        return False
    action = ACTION[request.intent]
    if action != command["kind"]:
        return True
    if action == "reattempt":
        values = slot_values(clean, today)
        return any(
            value != "invalid" and value != command.get(field) for field, value in values.items()
        )
    return action == "correct_address"


def disputes_update(clean: str) -> bool:
    """A disagreement prompts review only. Never infer a replacement instruction."""
    if re.search(r'["“”‘]|(?<!\w)\'|\b(?:said|says|told|not wrong|nothing wrong)\b', clean):
        return False
    return bool(
        re.search(
            r"\b(?:wrong|incorrect|mistake|not what i (?:asked|wanted)|"
            r"didn'?t (?:request|confirm|approve)|(?:doesn'?t|won'?t) work|"
            r"undo (?:it|that)|cancel (?:the |my )?(?:booking|slot)|"
            r"galat|sahi nahi|badal do)\b|गलत|सही नहीं|बदल दीजिए|"
            r"தவறு|தப்பா|சரியில்லை|மாற்றுங்கள்|\b(?:thappu|maathunga)\b",
            clean,
        )
    )


class RetryTurn(Exception):
    """Another turn committed while the agent was processing. Replay this delivery ID."""


class ConversationService:
    def __init__(
        self,
        engine: Engine | Connection,
        agent: Agent | None = None,
        *,
        reminder_delay: timedelta,
        handoff_delay: timedelta,
        serviceable: Callable[[str], bool | None] | None = None,
        clock: Callable[[], datetime] = _utcnow,
    ) -> None:
        if min(reminder_delay, handoff_delay) <= timedelta(0):
            raise ValueError("Expected positive delays")
        self.engine = engine
        self.agent = configured_agent() if agent is None else agent
        self.clock = clock
        self.reminder_delay = reminder_delay
        self.handoff_delay = handoff_delay
        self.serviceable = serviceable

    def record(
        self,
        db: Session,
        row: Conversation,
        outcome: str,
        subject: str,
        *,
        origin: str = "automation",
        at: datetime | None = None,
    ) -> None:
        db.add(
            WorkflowDecision(
                chat_id=row.id,
                at=at or self.clock(),
                origin=origin,
                language=row.language,
                outcome=outcome,
                subject=subject,
            )
        )

    def opening_rows(
        self,
        source: str,
        ndr_id: str,
        contact_ref: UUID,
        reason: str,
        preferred: Language,
        policy: BrandPolicy,
        *,
        stopped: bool,
        opened: datetime,
    ) -> tuple[dict, dict, dict]:
        """Construct the same initial state for locked contacts and fresh synthetic contacts."""
        if reason not in REASONS:
            raise ValueError("Unknown NDR reason")
        lang = preferred if preferred in policy.languages else policy.languages[0]
        identity = uuid4()
        conversation = dict(
            id=identity,
            source=source,
            ndr_id=ndr_id,
            contact_ref=contact_ref,
            opened_at=opened,
            reason=reason,
            policy=policy.model_dump(mode="json"),
            language=lang,
            stage="stopped" if stopped else "open",
            version=0,
            draft={},
            answered=False,
            reminded=False,
            deadline=None if stopped else opened + self.reminder_delay,
        )
        if stopped:
            return conversation, {}, {}
        decision = dict(
            chat_id=identity,
            at=opened,
            origin="automation",
            language=lang,
            outcome="opening",
            subject=reason,
        )
        turn = dict(
            chat_id=identity,
            delivery_id=uuid5(identity, "open"),
            outbound=say(policy.tone, lang) + " " + say(reason, lang),
        )
        return conversation, decision, turn

    def start(
        self,
        source: str,
        ndr_id: str,
        contact_ref: UUID,
        reason: str,
        preferred: Language,
        policy: BrandPolicy,
        *,
        evaluation: bool = False,
    ) -> tuple[UUID, list[str]]:
        with Session(self.engine) as db, db.begin():
            db.execute(
                insert(Contact)
                .values(source=source, ref=contact_ref, stopped=False)
                .on_conflict_do_nothing()
            )
            contact = db.get_one(Contact, (source, contact_ref), with_for_update=True)
            chat, decision, turn = self.opening_rows(
                source,
                ndr_id,
                contact_ref,
                reason,
                preferred,
                policy,
                stopped=contact.stopped,
                opened=self.clock(),
            )
            identity = chat["id"]
            created = db.scalar(
                insert(Conversation)
                .values(**chat)
                .on_conflict_do_nothing()
                .returning(Conversation.id)
            )
            if created is None:
                existing = db.scalars(
                    select(Conversation).where(
                        Conversation.source == source, Conversation.ndr_id == ndr_id
                    )
                ).one()
                if existing.contact_ref != contact_ref:
                    raise ValueError("Conversation contact mismatch")
                if evaluation:
                    db.execute(
                        insert(EvaluationChat).values(chat_id=existing.id).on_conflict_do_nothing()
                    )
                    # The contact lock also serializes replies, takeover and STOP.
                    # Replay only the stored opening to this new evaluator capability.
                    if (
                        not contact.stopped
                        and existing.stage == "open"
                        and not existing.answered
                        and not existing.operation
                        and not existing.taken_over_at
                    ):
                        opening = db.scalar(
                            select(ChatTurn.outbound).where(
                                ChatTurn.chat_id == existing.id,
                                ChatTurn.delivery_id == uuid5(existing.id, "open"),
                            )
                        )
                        if opening:
                            return existing.id, [opening]
                return existing.id, []
            if evaluation:
                db.add(EvaluationChat(chat_id=identity))
            if contact.stopped:
                return identity, []
            db.add(WorkflowDecision(**decision))
            db.add(ChatTurn(**turn))
            return identity, [turn["outbound"]]

    @staticmethod
    def _locked(db: Session, chat_id: UUID) -> tuple[Conversation, Contact]:
        ref = db.execute(
            select(Conversation.source, Conversation.contact_ref).where(Conversation.id == chat_id)
        ).one()
        contact = db.get_one(Contact, tuple(ref), with_for_update=True)
        return db.get_one(Conversation, chat_id, with_for_update=True), contact

    def history(self, chat_id: UUID) -> list[tuple[str, str]]:
        with Session(self.engine) as db:
            turns = db.execute(
                select(ChatTurn, OperatorReply.turn_id)
                .outerjoin(OperatorReply, OperatorReply.turn_id == ChatTurn.id)
                .where(ChatTurn.chat_id == chat_id)
                .order_by(ChatTurn.id)
            )
            return [
                (role, text)
                for turn, reply_id in turns
                for role, text in (
                    ("customer", turn.inbound),
                    ("operator" if reply_id else "assistant", turn.outbound),
                )
                if text
            ]

    def due(self) -> list[UUID]:
        with Session(self.engine) as db:
            return list(
                db.scalars(
                    select(Conversation.id)
                    .where(Conversation.deadline <= self.clock())
                    .order_by(Conversation.deadline)
                )
            )

    def verified_update(self, chat_id: UUID) -> list[str]:
        with Session(self.engine) as db, db.begin():
            row, contact = self._locked(db, chat_id)
            if contact.stopped or row.stage != "submitted" or row.operation is None:
                return []
            if db.get_one(LedgerEntry, row.operation).state != State.VERIFIED:
                return []
            msg = say("verified", row.language)
            row.stage = "verified"
            row.version += 1
            db.add(
                ChatTurn(
                    chat_id=chat_id, delivery_id=uuid5(row.operation, "verified"), outbound=msg
                )
            )
            return [msg]

    def tick(self, chat_id: UUID, *, voice: VoiceReminders | None = None) -> list[str]:
        with Session(self.engine) as db, db.begin():
            row, contact = self._locked(db, chat_id)
            if contact.stopped:
                row.deadline = None
                return []
            if (
                row.answered
                or row.stage != "open"
                or not row.deadline
                or row.deadline > self.clock()
            ):
                return []
            row.version += 1
            if row.reminded:
                row.stage = "handoff"
                row.deadline = None
                self.record(db, row, "silent_handoff", "no_response")
                return []
            row.reminded = True
            row.deadline = self.clock() + self.handoff_delay
            msg = say("reminder", row.language)
            self.record(db, row, "reminder", "no_response")
            db.add(ChatTurn(chat_id=chat_id, delivery_id=uuid5(chat_id, "reminder"), outbound=msg))
            version = row.version
            reserved = voice is not None and voice.reserve(self, db, row)
        if reserved and voice is not None:
            voice.dispatch(self, chat_id, version)
        return [msg]

    def receive(
        self,
        chat_id: UUID,
        delivery_id: UUID,
        text: str,
        *,
        access_digest: str | None = None,
        serviceable_lookup: Callable[[str], bool] | None = None,
        existing_address: dict[str, str] | None = None,
    ) -> list[str]:
        if not 0 < len(text.strip()) <= 2000:
            raise ValueError("Expected a nonempty customer turn up to 2000 characters")
        stop = wants_stop(text)
        recipient = not stop and wrong_recipient(text)
        suppress = stop or recipient
        clean = without_declined_perk(normalize(text))
        # Snapshot first. The contact lock and version check below fence slow model responses.
        with Session(self.engine) as db:
            row = db.get_one(Conversation, chat_id)
            version, stage = row.version, row.stage
            if row.draft.get("action") == "correct_address":
                # A newer draft always takes precedence over the opening snapshot.
                existing_address = dict(row.draft)
            lang = language_hint(text, row.language)
            already = db.scalar(
                select(ChatTurn.id).where(
                    ChatTurn.chat_id == chat_id, ChatTurn.delivery_id == delivery_id
                )
            )
            stopped = db.get_one(Contact, (row.source, row.contact_ref)).stopped
            consent = affirmative(text, row.draft.get("action") if stage == "confirm" else None)
            pending = row.draft.get("action") if stage == "confirm" else None
            if (
                pending == "correct_address"
                and not consent
                and not any(mark in text for mark in ("?", "？", "؟"))
            ):
                repeated = re.fullmatch(
                    r"(?:yes|हाँ|हां|ஆம்|ஆமாம்)[, ]+(?:flat |unit |door )?([0-9]{1,5})[, ]+"
                    r"(?:is (?:right|correct)(?:[.!] please (?:change|update) it)?|सही है|தான்|சரி)",
                    normalize(text),
                )
                consent = repeated is not None and repeated[1] == unit_number(row.draft["line"])
            revised_text = contextual_timing(
                text,
                row.draft.get("day")
                if pending == "reattempt" and row.draft.get("expires", 0) > self.clock().timestamp()
                else None,
                row.draft.get("rejected_day")
                if stage == "slot" and row.draft.get("rejected_until", 0) > self.clock().timestamp()
                else None,
            )
            if pending == "reattempt" and not consent:
                # Explicit assent with a repeated slot binds only to the current summary.
                repeated = re.fullmatch(r"(?:yes|हाँ|हां|haan|ஆம்|ஆமா)[, ]+(.+)", normalize(text))
                consent = (
                    not any(mark in text for mark in ("?", "？", "؟"))
                    and repeated is not None
                    and repeated[1] in SLOTS[row.draft["slot"]]
                )
            expires = row.draft.get("expires", 0)
            paused_until = row.draft.get("paused_until", 0)
            pin = row.draft.get("pin") if row.draft.get("action") == "correct_address" else None
        lookup = serviceable_lookup or self.serviceable
        serviceable = None
        if (
            pin
            and stage == "confirm"
            and consent
            and expires > self.clock().timestamp()
            and not (already or stopped)
            and lookup
        ):
            try:
                serviceable = lookup(pin)
            except Exception:
                serviceable = None
        result = None
        provenance = "local"
        origin = "rules"
        ambiguous = False
        escalate = needs_human(clean)
        promise = any(term in clean for term in PROMISE) or bool(
            re.search(r"\b(?:coupon|knock off|cashback)\b", clean)
        )
        abandon = bool(
            re.search(
                r"\b(?:never mind|forget (?:it|that)|leave it|"
                r"ghar (?:hi )?rehne do|keep (?:my |the )?(?:original|old) address)\b",
                clean,
            )
        )
        # A prefix cannot override a trailing correction, condition or withdrawal.
        neutral = stage == "confirm" and acknowledgement(text)
        retain = stage == "confirm" and (
            neutral
            or repeat_request(clean)
            or bool(
                re.fullmatch(
                    r"rest (?:is )?(?:unchanged|same)|"
                    r"(?:baaki|baki|बाकी) (?:(?:sab|सब|address|पता|details) )?"
                    r"(?:same|वही)(?: (?:hai|है|रहेगा|rahega))?",
                    clean,
                )
            )
        )
        hesitant = stage == "confirm" and clean in {"हम्म", "हूँ", "hmm", "umm"}
        pause = pending == "reattempt" and asks_to_pause(clean)
        resume = (
            stage == "open"
            and paused_until
            and (
                repeat_request(clean)
                or clean in {"same slot", "same time", "wahi slot", "वही समय", "அதே நேரம்"}
            )
        )
        patch = {}
        conversational = information_request(clean, stage)
        if (
            pending == "prepaid"
            and not consent
            and re.match(r"^(?:yes|yep|haan?|ji|हाँ|ஆம்|aama)\s", clean)
            and set(words(clean)) & {"order", "parcel", "package", "ऑर्डर", "ஆர்டர்"}
        ):
            # Agreement about the shipment is not payment-switch consent.
            conversational = "payment_clarify"
        if not (
            suppress
            or stopped
            or already
            or stage not in ACTIVE
            or promise
            or escalate
            or abandon
            or retain
            or hesitant
            or pause
            or resume
            or conversational
            or (consent or clean in NO)
        ):
            patch = partial_address(text, existing_address)
            if patch:
                if (
                    slot_values(text, self._today())
                    or disposition(clean, False)
                    or (set(words(text)) & (PAYMENT_CUES | REFUSAL_CUES))
                ):
                    patch = {}
                    result = Interpretation(intent="unclear", language=lang)
                else:
                    result = Interpretation(intent="correct_address", language=lang)
            else:
                result = explicit_request(
                    normalize(revised_text) if revised_text != text else clean,
                    stage,
                    lang,
                    self._today(),
                )
            if result is None and private_material(text):
                result = Interpretation(intent="unclear", language=lang)
            ambiguous = result is not None and result.intent == "unclear"
            if result is None:
                masked = mask(text)
                try:
                    with capture_usage() as attempts:
                        prediction = self.agent.interpret(masked=masked, stage=stage, language=lang)
                    result = grounded_prediction(prediction, stage, masked, lang)
                    provenance = "classifier" if result == prediction else "policy_override"
                    if attempts and attempts[-1].outcome == "validated":
                        origin = "llm_assisted" if result == prediction else "llm_overruled"
                    else:
                        origin = (
                            "local_classifier" if result == prediction else "classifier_overruled"
                        )
                except AgentUnavailable:
                    provenance = "unavailable"
                    origin = "rules_fallback"
                    result = None
        with Session(self.engine) as db, db.begin():
            row, contact = self._locked(db, chat_id)
            if access_digest is not None and row.customer_digest != access_digest:
                raise PermissionError("Customer access changed")
            prior = db.scalar(
                select(ChatTurn).where(
                    ChatTurn.chat_id == chat_id, ChatTurn.delivery_id == delivery_id
                )
            )
            if prior:
                if prior.inbound != text:
                    raise ValueError("Delivery ID reused for different input")
                # A delayed retry must not redisplay a superseded offer or resume a takeover.
                if contact.stopped or row.stage in {"human", "closed"}:
                    return []
                if row.stage == "handoff" and prior.outbound in {
                    say("queued", lang) for lang in LANGS
                }:
                    return []
                if prior.outbound and any(
                    prior.outbound.endswith(say("confirm", lang)) for lang in LANGS
                ):
                    if (
                        row.stage != "confirm"
                        or row.draft.get("expires", 0) <= self.clock().timestamp()
                        or prior.outbound != self._summary(row)
                    ):
                        return []
                return [prior.outbound] if prior.outbound else []
            if contact.stopped:
                # Local suppression (e.g. wrong number) may precede explicit carrier opt-out.
                if stop and row.stage == "optout_review":
                    self._optout(db, row)
                    row.version += 1
                    self.record(db, row, "suppressed", "opt_out", origin="rules")
                    db.add(ChatTurn(chat_id=chat_id, delivery_id=delivery_id, inbound=text))
                return []
            if version != row.version and not suppress and consent:
                # A late "yes" cannot approve a proposal changed by a concurrent turn.
                msg = self._summary(row) if row.stage == "confirm" else None
                self.record(db, row, "stale_confirmation", "confirmation", origin="rules")
                db.add(
                    ChatTurn(chat_id=chat_id, delivery_id=delivery_id, inbound=text, outbound=msg)
                )
                return [msg] if msg else []
            if version != row.version and not suppress:
                raise RetryTurn("Replay this delivery")
            policy = BrandPolicy.model_validate(row.policy)
            detected = lang
            if result and lang == row.language and lang not in {"hi", "ta", "hinglish"}:
                detected = result.language
            previous = row.language
            row.language = detected if detected in policy.languages else policy.languages[0]
            decided_at = self.clock()
            if detected != previous or detected != row.language:
                self.record(
                    db,
                    row,
                    "language_detected" if detected == row.language else "language_fallback",
                    detected,
                    origin="rules" if lang != previous else origin,
                    at=decided_at,
                )
            subject = result.intent if result else "message"
            if paused_until and not resume:
                row.draft = {k: v for k, v in row.draft.items() if k != "paused_until"}
            row.version += 1
            row.answered = True
            row.deadline = None
            operation = (
                db.get_one(LedgerEntry, row.operation, with_for_update=True)
                if stage in {"submitted", "verified"} and row.operation
                else None
            )
            if suppress:
                row.draft = {}
                outcome, subject = "suppressed", "opt_out"
                contact.stopped = True
                row.stage = "stopped"
                if stop:
                    self._optout(db, row)
                else:
                    if recipient:
                        subject = "wrong_recipient"
                    row.stage = "optout_review"
                msg = None
            elif operation and (
                operation.state in (State.ESCALATED, State.REJECTED)
                or escalate
                or disputes_update(clean)
                or revises_pending_operation(clean, row.language, self._today(), operation.command)
            ):
                if operation.state == State.VERIFIED:
                    notice = "dispute"
                elif operation.state in (State.ESCALATED, State.REJECTED):
                    notice = "write_review"
                elif cancel_unsent(db, operation.key):
                    row.operation = None
                    notice = "pending_cancelled"
                else:
                    notice = "pending_conflict"
                msg = say(notice, row.language)
                row.stage, row.draft = "handoff", {}
                outcome, subject = "desk_handoff", notice
            elif stage not in ACTIVE:
                outcome = "automation_paused"
                msg = None
            elif escalate:
                outcome, subject = "desk_handoff", "customer_request"
                row.stage, row.draft = "handoff", {}
                msg = say("handoff", row.language)
            elif abandon:
                outcome, subject = "declined", "message"
                row.stage, row.draft = "open", {}
                msg = say("help", row.language)
            elif pause:
                row.stage = "open"
                row.draft = {k: v for k, v in row.draft.items() if k != "expires"} | {
                    "paused_until": expires
                }
                outcome, subject = "clarify", "reattempt"
                msg = say("timing_paused", row.language)
            elif resume and not promise:
                outcome, subject = "clarify", "reattempt"
                if paused_until > decided_at.timestamp() and valid_day(
                    row.draft["day"], self._today()
                ):
                    row.stage = "confirm"
                    row.draft = {k: v for k, v in row.draft.items() if k != "paused_until"}
                    row.draft = {**row.draft, "expires": paused_until}
                    msg = self._summary(row)
                else:
                    row.draft = {}
                    msg = say("slot", row.language)
            elif hesitant:
                # Keep the draft but revoke authority after a hesitant acknowledgement.
                outcome, subject = "clarify", row.draft["action"]
                row.stage = "open"
                row.draft = {k: v for k, v in row.draft.items() if k != "expires"}
                msg = say(
                    "address_paused" if subject == "correct_address" else "help", row.language
                )
            elif retain and not promise and expires <= decided_at.timestamp():
                row.stage, row.draft = "open", {}
                outcome, subject = "clarify", "message"
                msg = say("help", row.language)
            elif neutral and pending != "reattempt":
                # Acknowledging financial, return or address details is not accepting them.
                # Keep the draft but require a fresh request before a later yes.
                outcome, subject = "clarify", pending
                row.stage = "open"
                row.draft = {k: v for k, v in row.draft.items() if k != "expires"}
                key = {
                    "prepaid": "payment_clarify",
                    "correct_address": "address_paused",
                    "return_to_origin": "return_paused",
                }[pending]
                msg = say(key, row.language)
            elif retain and not promise:
                # Never extend a proposal lease for context or an acknowledgement.
                outcome, subject = "clarify", row.draft["action"]
                msg = self._summary(row)
            elif promise or (result and result.intent == "promise"):
                outcome, subject = "promise_refused", "promise"
                row.stage, row.draft = "open", {}
                msg = say("promise", row.language)
            elif result and result.intent == "abuse":
                outcome = "conversation_closed"
                row.stage, row.draft = "closed", {}
                msg = say("close", row.language)
            elif patch:
                if not self.allows(policy, row.reason, "correct_address"):
                    row.stage, row.draft = "open", {}
                    outcome, subject = "policy_blocked", "correct_address"
                    msg = say("help", row.language)
                else:
                    msg = self._merge_address(row, patch)
                    outcome = "confirmation_requested" if row.stage == "confirm" else "collecting"
                    subject = "correct_address"
            elif conversational:
                # Keep details but never let a greeting renew consent or consume a failure.
                outcome, subject = "clarify", "message"
                if row.stage == "confirm":
                    row.stage = "open"
                    row.draft = {k: v for k, v in row.draft.items() if k != "expires"}
                if conversational == "payment_help" and not self.allows(
                    policy, row.reason, "prepaid"
                ):
                    conversational = "help"
                msg = say(conversational, row.language)
            elif stage == "confirm" and consent:
                subject = row.draft["action"]
                msg = self._submit(db, row, policy, serviceable)
                outcome = "customer_confirmed" if row.stage == "submitted" else "recheck_required"
            elif stage == "confirm" and clean in NO:
                outcome, subject = "declined", row.draft["action"]
                row.stage, row.draft = "open", {}
                msg = say("help", row.language)
            elif (result is None or ambiguous) and not consent and clean not in NO:
                # Drop disputed timing even when another field is still missing.
                if ambiguous and row.draft.get("action") == "reattempt":
                    disputed = slot_values(clean, self._today())
                    row.draft = {k: v for k, v in row.draft.items() if k not in disputed}
                if stage in {"slot", "line", "landmark", "pin"}:
                    msg = say(stage, row.language)
                elif row.draft.get("clarified"):
                    row.stage = "provider_unavailable" if result is None else "handoff"
                    msg = say("handoff", row.language)
                else:
                    # Invalidate stale confirmation, but allow a clear follow-up.
                    row.stage = "open"
                    row.draft = {k: v for k, v in row.draft.items() if k != "expires"} | {
                        "clarified": True
                    }
                    choices = set(words(clean))
                    conflict = (
                        stage == "open"
                        and ambiguous
                        and (
                            bool(choices & PAYMENT_CUES)
                            + bool(choices & REFUSAL_CUES)
                            + bool(address_issue(clean))
                            + bool(slot_values(clean, self._today()))
                            >= 2
                        )
                    )
                    msg = say("choice" if conflict else "help", row.language)
                outcome = (
                    "desk_handoff"
                    if row.stage in {"handoff", "provider_unavailable"}
                    else "clarify"
                )
            else:
                msg, outcome, subject = self._collect(row, policy, result, revised_text)
            self.record(db, row, outcome, subject, origin=origin, at=decided_at)
            logging.getLogger("uvicorn.error.recovery").info("turn_decision origin=%s", provenance)
            db.add(ChatTurn(chat_id=chat_id, delivery_id=delivery_id, inbound=text, outbound=msg))
            return [msg] if msg else []

    def _optout(self, db: Session, row: Conversation) -> None:
        key = uuid5(row.id, "opt_out")
        try:
            submit_in_session(db, key, row.source, row.ndr_id, ChangeDisposition(kind="opt_out"))
        except ValueError:
            row.stage = "optout_pending"
        else:
            row.operation = key
            row.stage = "stopped"

    def retry_optout(self, chat_id: UUID) -> None:
        with Session(self.engine) as db, db.begin():
            row, contact = self._locked(db, chat_id)
            if contact.stopped and row.stage == "optout_pending":
                self._optout(db, row)

    def _today(self) -> date:
        return self.clock().astimezone(ZoneInfo("Asia/Kolkata")).date()

    @staticmethod
    def allows(policy: BrandPolicy, reason: str, action: str) -> bool:
        return action in policy.actions and (action != "prepaid" or reason == "COD_NOT_READY")

    def _collect(
        self, row: Conversation, policy: BrandPolicy, result: Interpretation | None, text: str
    ) -> tuple[str, str, str]:
        intent = result.intent if result else "unclear"
        if normalize(text) in NO and row.stage == "open" and row.reason == "CUSTOMER_REFUSED":
            intent = "refusal"
        action = ACTION.get(intent)
        if action and not self.allows(policy, row.reason, action):
            row.stage, row.draft = "open", {}
            return say("help", row.language), "policy_blocked", action
        msg = self._collect_fields(row, intent, text)
        outcome = (
            "confirmation_requested"
            if row.stage == "confirm"
            else (
                "policy_allowed" if action else "clarify" if row.stage == "open" else "collecting"
            )
        )
        return msg, outcome, action or row.draft.get("action") or intent

    def _merge_address(self, row: Conversation, patch: dict[str, str]) -> str:
        draft = {"action": "correct_address"}
        if row.draft.get("action") == "correct_address" and "line" not in patch:
            draft.update({k: row.draft[k] for k in ("line", "landmark", "pin") if k in row.draft})
        draft.update(patch)
        if "pin" in draft and not PIN.fullmatch(draft["pin"]):
            draft.pop("pin")
        row.draft = draft
        for field in ("line", "landmark", "pin"):
            if field not in draft:
                row.stage = field
                return say(field, row.language)
        return self._confirm(row)

    def _collect_fields(self, row: Conversation, intent: str, text: str) -> str:
        lang = row.language
        address = bundled_address(text) if intent == "correct_address" else {}
        action = ACTION.get(intent)
        draft = {
            k: v for k, v in row.draft.items() if k not in {"clarified", "expires", "paused_until"}
        }
        if action:
            if draft.get("action") != action:
                draft = {"action": action}
            row.draft = draft
            if action in ("prepaid", "return_to_origin"):
                return self._confirm(row)
            if action == "reattempt":
                row.stage = "slot"
            elif address:
                row.draft = {
                    "action": action,
                    "line": address["line"],
                    "landmark": address["landmark"],
                }
                if PIN.fullmatch(address["pin"]):
                    row.draft["pin"] = address["pin"]
                    return self._confirm(row)
                row.stage = "pin"
                return say("pin", lang)
            elif len(draft) > 1 and (field := disputed_field(text)) and not correction(text):
                row.stage = field
                row.draft = {k: v for k, v in draft.items() if k != field}
                return say(field, lang)
            elif update := correction(text):
                field, text = update
                draft.pop(field, None)
                row.draft = dict(draft)
                row.stage = field
            else:
                # A new complaint without a replacement cannot confirm the old address.
                row.draft = {"action": action}
                row.stage = "line"
                return say("line", lang)
        elif row.stage in ("open", "confirm"):
            row.stage, row.draft = "open", {}
            return say("help", lang)
        elif intent in {"unclear", "off_topic"}:
            return say(row.stage, lang)
        if row.stage == "slot":
            draft.update(slot_values(text, self._today()))
            draft.pop("rejected_day", None)
            draft.pop("rejected_until", None)
            if draft.get("slot") == "invalid":
                draft.pop("slot")
            if not valid_day(draft.get("day", ""), self._today()):
                rejected = draft.pop("day", None)
                if rejected and rejected != "invalid":
                    requested = date.fromisoformat(rejected)
                    alternative = requested + timedelta(days=1)
                    if requested.weekday() == 6 and requested >= self._today():
                        draft["rejected_day"] = rejected
                        draft["rejected_until"] = (self.clock() + timedelta(minutes=30)).timestamp()
                        row.draft = dict(draft)
                        if valid_day(alternative.isoformat(), self._today()):
                            offer = say("alternative", lang)
                            return f"{offer} {alternative.isoformat()}. {say('slot', lang)}"
            row.draft = dict(draft)
            return self._confirm(row) if {"day", "slot"} <= draft.keys() else say("slot", lang)
        if row.stage in ("line", "landmark", "pin"):
            field = row.stage
            value = text.strip()
            if intent not in ("detail", "correct_address"):
                return say(field, lang)
            if field == "pin":
                value = pincode_reply(value) or ""
                if not PIN.fullmatch(value):
                    return say("pin", lang)
            elif not valid_address_text(value, house=field == "line"):
                return say(field, lang)
            draft[field] = value
            row.draft = dict(draft)
            for missing in ("line", "landmark", "pin"):
                if missing not in draft:
                    row.stage = missing
                    return say(missing, lang)
            return self._confirm(row)
        return say("help", lang)

    def _confirm(self, row: Conversation) -> str:
        row.stage = "confirm"
        row.draft = {**row.draft, "expires": (self.clock() + timedelta(minutes=30)).timestamp()}
        return self._summary(row)

    @staticmethod
    def _summary(row: Conversation) -> str:
        draft = row.draft
        summary = say(draft["action"], row.language)
        if draft["action"] == "reattempt":
            summary += " — " + draft["day"] + " " + say(draft["slot"], row.language)
        if draft["action"] == "correct_address":
            summary += " — " + ", ".join(draft[k] for k in ("line", "landmark", "pin"))
        return summary + ". " + say("confirm", row.language)

    def _submit(
        self, db: Session, row: Conversation, policy: BrandPolicy, serviceable: bool | None
    ) -> str:
        draft = row.draft
        action = draft["action"]
        if not self.allows(policy, row.reason, action):
            row.stage = "handoff"
            return say("handoff", row.language)
        if draft.get("expires", 0) <= self.clock().timestamp():
            if action == "reattempt" and not valid_day(draft["day"], self._today()):
                row.stage, row.draft = "slot", {"action": action}
                return say("slot", row.language)
            row.stage, row.draft = "open", {}
            return say("help", row.language)
        if action == "reattempt":
            if not valid_day(draft["day"], self._today()):
                row.stage, row.draft = "slot", {"action": action}
                return say("slot", row.language)
            cmd = Reattempt(kind=action, day=date.fromisoformat(draft["day"]), slot=draft["slot"])
        elif action == "correct_address":
            if serviceable is False:
                row.stage = "pin"
                row.draft = {k: v for k, v in draft.items() if k != "pin"}
                return say("pin_unserviceable", row.language)
            if serviceable is not True:
                row.stage = "handoff"
                return say("pin_unavailable", row.language)
            cmd = CorrectAddress(kind=action, address_ref=uuid4())
        else:
            cmd = ChangeDisposition(kind=action)
        key = uuid5(row.id, "confirmed-recovery")
        try:
            submit_in_session(db, key, row.source, row.ndr_id, cmd)
        except ValueError:
            row.stage = "handoff"
            return say("handoff", row.language)
        if isinstance(cmd, CorrectAddress):
            db.add(
                AddressSnapshot(
                    id=cmd.address_ref,
                    chat_id=row.id,
                    line=draft["line"],
                    landmark=draft["landmark"],
                    pincode=draft["pin"],
                )
            )
        row.stage, row.operation, row.draft = "submitted", key, {}
        return say("queued", row.language)
