from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MissionStatus:
    state: str
    reason: str
    goal_id: str


class MissionStateMachine:
    """Explicit LUPEX-style rover mission state machine."""

    IDLE = "IDLE"
    PLAN = "PLAN"
    DRIVE = "DRIVE"
    OBSERVE = "OBSERVE"
    RETURN = "RETURN"
    PAUSED = "PAUSED"
    SAFE_STOP = "SAFE_STOP"
    OPERATOR_REVIEW = "OPERATOR_REVIEW"

    def __init__(self) -> None:
        self.state = self.IDLE
        self.reason = "initial state"
        self.goal_id = ""
        self.previous_state = self.IDLE
        self.route_ready = False
        self.safety_ok = False
        self.hard_limit_violation = False
        self.stop_reason = ""

    def status(self) -> MissionStatus:
        return MissionStatus(
            state=self.state,
            reason=self.reason,
            goal_id=self.goal_id,
        )

    def set_route_ready(self, ready: bool) -> None:
        self.route_ready = ready
        self._update_automatic_transition()

    def update_safety(
        self,
        *,
        safe_to_drive: bool,
        safe_to_observe: bool,
        safe_to_return: bool,
        hard_limit_violation: bool,
        stop_reason: str,
    ) -> None:
        self.safety_ok = safe_to_drive
        self.hard_limit_violation = hard_limit_violation
        self.stop_reason = stop_reason

        if hard_limit_violation:
            self._transition(
                self.SAFE_STOP,
                stop_reason or "hard safety limit",
            )
            return

        if self.state == self.OBSERVE and not safe_to_observe:
            self._transition(
                self.SAFE_STOP,
                "observation safety limit",
            )
            return

        if self.state == self.RETURN and not safe_to_return:
            self._transition(
                self.SAFE_STOP,
                "return safety limit",
            )
            return

        self._update_automatic_transition()

    def handle_command(
        self,
        command: str,
        goal_id: str = "",
    ) -> None:
        command = command.strip().upper()
        if goal_id:
            self.goal_id = goal_id

        if command == "START":
            self.route_ready = False
            self._transition(self.PLAN, "mission started")
        elif command == "PAUSE":
            if self.state not in (self.IDLE, self.SAFE_STOP):
                self.previous_state = self.state
                self._transition(self.PAUSED, "operator pause")
        elif command == "RESUME":
            if self.state == self.PAUSED:
                self._transition(self.previous_state, "operator resume")
        elif command == "STOP":
            self._transition(self.SAFE_STOP, "operator stop")
        elif command == "OBSERVE":
            if self.state in (self.PLAN, self.DRIVE):
                self._transition(self.OBSERVE, "observation requested")
        elif command == "RETURN":
            self._transition(self.RETURN, "return requested")
        elif command == "COMPLETE":
            if self.state == self.OBSERVE:
                self._transition(self.PLAN, "observation complete")
            elif self.state == self.RETURN:
                self._transition(self.IDLE, "return complete")
        elif command == "OPERATOR_REVIEW":
            self._transition(self.OPERATOR_REVIEW, "operator review requested")
        else:
            self.reason = f"unknown command: {command}"

    def _update_automatic_transition(self) -> None:
        if self.state == self.PLAN and self.route_ready and self.safety_ok:
            self._transition(self.DRIVE, "route ready and safe")

    def _transition(self, state: str, reason: str) -> None:
        self.state = state
        self.reason = reason
