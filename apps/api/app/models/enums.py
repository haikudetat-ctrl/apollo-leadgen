from __future__ import annotations

from enum import Enum


class Vertical(str, Enum):
    ROOFING = "roofing"
    RESTAURANTS = "restaurants"


class PipelineStatus(str, Enum):
    NEW = "NEW"
    QUALIFIED = "QUALIFIED"
    REVIEWING = "REVIEWING"
    READY_TO_CONTACT = "READY_TO_CONTACT"
    CONTACTED = "CONTACTED"
    RESPONDED = "RESPONDED"
    CLOSED_WON = "CLOSED_WON"
    CLOSED_LOST = "CLOSED_LOST"
    DISQUALIFIED = "DISQUALIFIED"


class ActivityType(str, Enum):
    IMPORT = "IMPORT"
    STATUS_CHANGE = "STATUS_CHANGE"
    ASSIGNMENT = "ASSIGNMENT"
    NOTE = "NOTE"
    SCORE = "SCORE"


class JobType(str, Enum):
    APOLLO_IMPORT = "apollo-import"
    SCORE_LEADS = "score-leads"
    DAILY_DIGEST = "daily-digest"


class JobRunStatus(str, Enum):
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class LeadActionType(str, Enum):
    APPROVE_FOR_OUTREACH = "APPROVE_FOR_OUTREACH"
    REJECT = "REJECT"
    REQUEST_MORE_INFO = "REQUEST_MORE_INFO"
    MARK_CONTACTED = "MARK_CONTACTED"
    MARK_RESPONDED = "MARK_RESPONDED"
    ADD_NOTE = "ADD_NOTE"


class CommunicationType(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    LINKEDIN = "linkedin"
    CALL = "call"
    NOTE = "note"


class CommunicationDirection(str, Enum):
    OUTBOUND = "outbound"
    INBOUND = "inbound"


class FollowupStatus(str, Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    CANCELED = "CANCELED"


class FollowupType(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    LINKEDIN = "linkedin"
    CALL = "call"
    NOTE = "note"
