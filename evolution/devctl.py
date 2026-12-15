"""Host validation for fixed-size, unfragmented devctl request contracts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Command:
    direction: str
    device_class: str
    subtype: str
    payload_bytes: int


def request_status(
    expected: Command,
    received: Command,
    declared_bytes: int,
    message_bytes: int,
    header_bytes: int,
) -> str:
    """Check symbolic command identity and the actual request payload extent.

    The caller supplies verified lengths and command descriptors. A from-device
    request must carry output capacity in nbytes and zero incoming payload bytes
    under this strict profile. Segmentation and variable payloads are unsupported.
    """
    directions = {"none", "to", "from", "both"}
    for command in (expected, received):
        if (
            not isinstance(command, Command)
            or command.direction not in directions
            or not isinstance(command.device_class, str)
            or not command.device_class
            or not isinstance(command.subtype, str)
            or not command.subtype
            or type(command.payload_bytes) is not int
            or not 0 <= command.payload_bytes <= 65535
            or (command.direction == "none" and command.payload_bytes != 0)
        ):
            return "UNKNOWN"
    if any(
        type(count) is not int or count < 0
        for count in (declared_bytes, message_bytes, header_bytes)
    ):
        return "UNKNOWN"
    if expected != received or message_bytes < header_bytes:
        return "FAIL"
    incoming = expected.payload_bytes if expected.direction in {"to", "both"} else 0
    return (
        "PASS"
        if declared_bytes == expected.payload_bytes
        and message_bytes - header_bytes == incoming
        else "FAIL"
    )
