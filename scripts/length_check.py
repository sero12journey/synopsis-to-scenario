"""
STEP 8 개고 전후 분량 비교
사용법: python scripts/length_check.py <project_name>

1고와 최종 시나리오의 씬 수, 공백 제외 글자 수, 씬당 글자 수를 출력합니다.
종료 코드: 0 = 분량 유지/증가, 1 = 분량 감소, 2 = 입력 오류.
"""

import argparse
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
SCENE_HEADING = re.compile(r"^[#*\s]*S#\d+")


def measure_text(text: str) -> tuple[int, int, float]:
    scenes = sum(bool(SCENE_HEADING.match(line)) for line in text.splitlines())
    characters = sum(not character.isspace() for character in text)
    per_scene = characters / scenes if scenes else 0.0
    return scenes, characters, per_scene


def check_length(project_name: str) -> int:
    if (not project_name.strip() or project_name in {".", ".."}
            or any(c in project_name for c in ('/', '\\', '\0'))
            or Path(project_name).is_absolute()):
        raise ValueError("프로젝트 이름은 경로가 아닌 하나의 폴더 이름이어야 합니다.")
    output_dir = ROOT_DIR / "projects" / project_name / "output"
    paths = (output_dir / "step_07_first_draft_full.md",
             output_dir / "final_screenplay.md")
    missing = [path for path in paths if not path.is_file()]
    if missing:
        for path in missing:
            print(f"[!] 파일이 없습니다: {path}")
        return 2

    first, final = [measure_text(path.read_text(encoding="utf-8")) for path in paths]
    print(f"프로젝트: {project_name}")
    for label, (scenes, characters, per_scene) in zip(("1고", "최종"), (first, final)):
        print(f"{label}: {scenes}씬, 공백 제외 {characters:,}자, 씬당 {per_scene:,.2f}자")
    scene_change = final[0] - first[0]
    character_change = final[1] - first[1]
    per_scene_change = final[2] - first[2]
    print(f"변화: {scene_change:+d}씬, 공백 제외 {character_change:+,}자, "
          f"씬당 {per_scene_change:+,.2f}자")
    if character_change < 0:
        print(f"[경고] 최종 시나리오가 1고보다 공백 제외 {-character_change:,}자 줄었습니다.")
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    # Claude Code처럼 출력을 파이프로 받는 환경에서 한글이 깨지지 않게 한다 (Windows 기본은 cp949).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure") and not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="STEP 8 개고 전후 분량 비교")
    parser.add_argument("project_name", help="프로젝트 폴더 이름 (예: my-project, 첫-작품)")
    args = parser.parse_args(argv)
    try:
        return check_length(args.project_name)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
