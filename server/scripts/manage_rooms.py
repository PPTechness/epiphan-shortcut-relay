from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import select  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db import initialise_database, make_engine, make_session_factory  # noqa: E402
from app.models import ControlMode, RoomMapping, normalise_computer_name  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage QUB Epiphan relay room mappings.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add = subparsers.add_parser("add", help="Add or update a room mapping.")
    add.add_argument("--computer-name", required=True)
    add.add_argument("--epiphan-ip", required=True)
    add.add_argument("--recorder-id", required=True)
    add.add_argument("--control-mode", choices=[mode.value for mode in ControlMode], default=ControlMode.CMS_FIRST.value)
    add.add_argument("--expected-subject")
    add.add_argument("--expected-serial")
    add.add_argument("--disabled", action="store_true")

    update = subparsers.add_parser("update", help="Update selected fields for a room mapping.")
    update.add_argument("--computer-name", required=True)
    update.add_argument("--epiphan-ip")
    update.add_argument("--recorder-id")
    update.add_argument("--control-mode", choices=[mode.value for mode in ControlMode])
    update.add_argument("--expected-subject")
    update.add_argument("--expected-serial")
    update.add_argument("--enabled", choices=["true", "false"])

    disable = subparsers.add_parser("disable", help="Disable a room mapping.")
    disable.add_argument("--computer-name", required=True)

    subparsers.add_parser("list", help="List room mappings.")

    import_csv = subparsers.add_parser("import-csv", help="Import or update room mappings from CSV.")
    import_csv.add_argument("path")

    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = get_settings()
    engine = make_engine(settings)
    initialise_database(engine)
    session_factory = make_session_factory(engine)

    with session_factory() as session:
        if args.command == "add":
            room = upsert_room(
                session,
                computer_name=args.computer_name,
                epiphan_ip=args.epiphan_ip,
                recorder_id=args.recorder_id,
                control_mode=args.control_mode,
                expected_subject=args.expected_subject,
                expected_serial=args.expected_serial,
                enabled=not args.disabled,
            )
            session.commit()
            print(f"Saved mapping for {room.computer_name}")
        elif args.command == "update":
            room = get_room(session, args.computer_name)
            if args.epiphan_ip is not None:
                room.epiphan_ip = args.epiphan_ip
            if args.recorder_id is not None:
                room.epiphan_recorder_id = args.recorder_id
            if args.control_mode is not None:
                room.control_mode = ControlMode(args.control_mode)
            if args.expected_subject is not None:
                room.expected_client_subject = args.expected_subject
            if args.expected_serial is not None:
                room.expected_client_serial = args.expected_serial
            if args.enabled is not None:
                room.enabled = args.enabled == "true"
            session.commit()
            print(f"Updated mapping for {room.computer_name}")
        elif args.command == "disable":
            room = get_room(session, args.computer_name)
            room.enabled = False
            session.commit()
            print(f"Disabled mapping for {room.computer_name}")
        elif args.command == "list":
            list_rooms(session)
        elif args.command == "import-csv":
            import_csv(session, Path(args.path))
            session.commit()


def get_room(session, computer_name: str) -> RoomMapping:
    mapped_name = normalise_computer_name(computer_name)
    room = session.scalar(select(RoomMapping).where(RoomMapping.computer_name == mapped_name))
    if room is None:
        raise SystemExit(f"No mapping found for {mapped_name}")
    return room


def upsert_room(
    session,
    *,
    computer_name: str,
    epiphan_ip: str,
    recorder_id: str,
    control_mode: str,
    expected_subject: str | None,
    expected_serial: str | None,
    enabled: bool,
) -> RoomMapping:
    mapped_name = normalise_computer_name(computer_name)
    room = session.scalar(select(RoomMapping).where(RoomMapping.computer_name == mapped_name))
    if room is None:
        room = RoomMapping(computer_name=mapped_name, epiphan_ip=epiphan_ip, epiphan_recorder_id=recorder_id)
        session.add(room)
    room.epiphan_ip = epiphan_ip
    room.epiphan_recorder_id = recorder_id
    room.control_mode = ControlMode(control_mode)
    room.expected_client_subject = expected_subject
    room.expected_client_serial = expected_serial
    room.enabled = enabled
    return room


def list_rooms(session) -> None:
    rooms = session.scalars(select(RoomMapping).order_by(RoomMapping.computer_name)).all()
    if not rooms:
        print("No room mappings found.")
        return
    print("ComputerName           EpiphanIP            Recorder  Mode       Enabled  Certificate identity")
    print("---------------------  -------------------  --------  ---------  -------  --------------------")
    for room in rooms:
        identity = room.expected_client_serial or room.expected_client_subject or "(subject contains computer name)"
        print(
            f"{room.computer_name:<21}  {room.epiphan_ip:<19}  {room.epiphan_recorder_id:<8}  "
            f"{room.control_mode.value:<9}  {str(room.enabled):<7}  {identity}"
        )


def import_csv(session, path: Path) -> None:
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            room = upsert_room(
                session,
                computer_name=row["computer_name"],
                epiphan_ip=row["epiphan_ip"],
                recorder_id=row["epiphan_recorder_id"],
                control_mode=row.get("control_mode") or ControlMode.CMS_FIRST.value,
                expected_subject=row.get("expected_client_subject") or None,
                expected_serial=row.get("expected_client_serial") or None,
                enabled=(row.get("enabled", "true").lower() != "false"),
            )
            print(f"Imported {room.computer_name}")


if __name__ == "__main__":
    main()
