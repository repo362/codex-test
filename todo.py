#!/usr/bin/env python3
"""간단한 Todo CLI 프로그램."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TypedDict

DEFAULT_DB_PATH = Path.home() / ".todo_cli.json"


class Todo(TypedDict):
    id: int
    text: str
    done: bool


def _is_valid_todo(item: object) -> bool:
    if not isinstance(item, dict):
        return False
    return (
        isinstance(item.get("id"), int)
        and isinstance(item.get("text"), str)
        and isinstance(item.get("done"), bool)
    )


def load_todos(db_path: Path) -> list[Todo]:
    if not db_path.exists():
        return []

    try:
        data = json.loads(db_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"경고: 잘못된 JSON 파일입니다: {db_path}", file=sys.stderr)
        return []

    if not isinstance(data, list):
        print(f"경고: 데이터 형식이 올바르지 않습니다: {db_path}", file=sys.stderr)
        return []

    todos: list[Todo] = []
    for item in data:
        if _is_valid_todo(item):
            todos.append(item)

    return todos


def save_todos(db_path: Path, todos: list[Todo]) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.write_text(
        json.dumps(todos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def add_todo(db_path: Path, text: str) -> int:
    todos = load_todos(db_path)
    next_id = max((todo["id"] for todo in todos), default=0) + 1
    todos.append({"id": next_id, "text": text, "done": False})
    save_todos(db_path, todos)
    print(f"추가됨: [{next_id}] {text}")
    return 0


def list_todos(db_path: Path, status_filter: str) -> int:
    todos = load_todos(db_path)

    if status_filter == "done":
        todos = [todo for todo in todos if todo["done"]]
    elif status_filter == "pending":
        todos = [todo for todo in todos if not todo["done"]]

    if not todos:
        print("할 일이 없습니다.")
        return 0

    for todo in sorted(todos, key=lambda t: t["id"]):
        status = "✅" if todo["done"] else "⬜"
        print(f"{status} {todo['id']}: {todo['text']}")
    return 0


def mark_done(db_path: Path, todo_id: int, done: bool) -> int:
    todos = load_todos(db_path)
    for todo in todos:
        if todo["id"] == todo_id:
            todo["done"] = done
            save_todos(db_path, todos)
            message = "완료 처리" if done else "미완료 처리"
            print(f"{message}: {todo_id}")
            return 0

    print(f"ID {todo_id}를 찾을 수 없습니다.", file=sys.stderr)
    return 1


def delete_todo(db_path: Path, todo_id: int) -> int:
    todos = load_todos(db_path)
    filtered = [todo for todo in todos if todo["id"] != todo_id]

    if len(filtered) == len(todos):
        print(f"ID {todo_id}를 찾을 수 없습니다.", file=sys.stderr)
        return 1

    save_todos(db_path, filtered)
    print(f"삭제됨: {todo_id}")
    return 0


def clear_todos(db_path: Path) -> int:
    save_todos(db_path, [])
    print("모든 할 일을 삭제했습니다.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="간단한 Todo CLI")
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"할 일 저장 경로 (기본값: {DEFAULT_DB_PATH})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="할 일 추가")
    add_parser.add_argument("text", nargs="+", help="할 일 내용")

    list_parser = subparsers.add_parser("list", help="할 일 목록 보기")
    list_parser.add_argument(
        "--status",
        choices=["all", "done", "pending"],
        default="all",
        help="목록 필터 (기본값: all)",
    )

    done_parser = subparsers.add_parser("done", help="할 일 완료 처리")
    done_parser.add_argument("id", type=int, help="완료할 할 일 ID")

    undone_parser = subparsers.add_parser("undone", help="할 일 미완료 처리")
    undone_parser.add_argument("id", type=int, help="미완료 처리할 할 일 ID")

    delete_parser = subparsers.add_parser("delete", help="할 일 삭제")
    delete_parser.add_argument("id", type=int, help="삭제할 할 일 ID")

    subparsers.add_parser("clear", help="모든 할 일 삭제")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        return add_todo(args.db, " ".join(args.text))
    if args.command == "list":
        return list_todos(args.db, args.status)
    if args.command == "done":
        return mark_done(args.db, args.id, True)
    if args.command == "undone":
        return mark_done(args.db, args.id, False)
    if args.command == "delete":
        return delete_todo(args.db, args.id)
    if args.command == "clear":
        return clear_todos(args.db)

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
