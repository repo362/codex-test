# codex-test

간단한 Python Todo CLI 예제입니다.

## 실행 방법

```bash
python3 todo.py --help
```

## 사용 예시

```bash
# 할 일 추가
python3 todo.py add "우유 사기"

# 목록 보기 (전체)
python3 todo.py list

# 목록 보기 (완료만)
python3 todo.py list --status done

# 완료 처리
python3 todo.py done 1

# 미완료 처리
python3 todo.py undone 1

# 삭제
python3 todo.py delete 1

# 전체 삭제
python3 todo.py clear
```

## 저장 파일

- 기본 저장 파일: `~/.todo_cli.json`
- `--db` 옵션으로 저장 경로를 변경할 수 있습니다.
