from dataclasses import dataclass
from pathlib import Path
import csv


@dataclass(frozen=True)
class CoinAnswer:
    file_name: str
    n_10: int
    n_50: int
    n_100: int
    n_500: int
    count: int
    total_won: int
    note: str


def load_coin_answers(csv_path: str | Path) -> list[CoinAnswer]:
    path = Path(csv_path)

    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {
            "file",
            "n_10",
            "n_50",
            "n_100",
            "n_500",
            "count",
            "total_won",
            "note",
        }
        if reader.fieldnames is None:
            raise ValueError("동전 정답 CSV의 헤더가 없습니다.")

        missing_columns = required_columns.difference(reader.fieldnames)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"동전 정답 CSV에 필요한 컬럼이 없습니다: {missing}")

        answers: list[CoinAnswer] = []
        for row in reader:
            answer = CoinAnswer(
                file_name=row["file"],
                n_10=int(row["n_10"]),
                n_50=int(row["n_50"]),
                n_100=int(row["n_100"]),
                n_500=int(row["n_500"]),
                count=int(row["count"]),
                total_won=int(row["total_won"]),
                note=row["note"],
            )

            coin_count = answer.n_10 + answer.n_50 + answer.n_100 + answer.n_500
            if coin_count != answer.count:
                raise ValueError(
                    f"{answer.file_name}: 종류별 개수 합계가 count와 다릅니다."
                )

            calculated_total = (
                answer.n_10 * 10
                + answer.n_50 * 50
                + answer.n_100 * 100
                + answer.n_500 * 500
            )
            if calculated_total != answer.total_won:
                raise ValueError(
                    f"{answer.file_name}: 종류별 금액 합계가 total_won과 다릅니다."
                )

            answers.append(answer)

    return answers


def load_example_images(
    image_directory: str | Path,
    csv_path: str | Path,
) -> list[tuple[CoinAnswer, Path]]:
    directory = Path(image_directory)
    answers = load_coin_answers(csv_path)
    examples: list[tuple[CoinAnswer, Path]] = []

    for answer in answers:
        image_path = directory / answer.file_name
        if not image_path.is_file():
            raise FileNotFoundError(f"예제 이미지가 없습니다: {image_path}")
        examples.append((answer, image_path))

    return examples
