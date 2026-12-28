# Data Pseudonymization

`Python 3.12`　[핵심 코드](transform.py) · [검증](test_transform.py) · [실행 결과](example-output.txt)

## 앞자리 0이 사라져도 같은 사람을 연결할 수 있을까?

9자리 ID 규칙을 적용해 중복 방문은 보존하고, 가명 매핑에 실패한 행에서는 원본 ID와 날짜를 내보내지 않습니다.

## 일괄 중단과 행 단위 보류

매핑표가 비었거나 원본 ID와 별칭이 일대일로 대응하지 않으면 전체 작업을 중단합니다. 개별 행의 오류는 그 행만 비우고 다음 행을 처리합니다.

| 입력 예시 | 결과 별칭 | 상태 |
|---|---|---|
| 12, 000000012 | STUDY-0001 | 두 행 모두 mapped |
| 77 | 빈 값 | unmapped |
| X | 빈 값 | invalid |
| 12와 존재하지 않는 날짜 | 빈 값 | invalid_date |

마지막 행은 별도 테스트 사례입니다. 기본 데모에서 날짜는 유지합니다. 정수 `shift_days`로 날짜를 이동할 수 있고, 윤년과 날짜 범위 초과를 검사합니다. 출력 필드는 행 번호, 별칭, 날짜, 상태로 제한합니다.

## Excel 및 CSV 변환

[tabular.py](tabular.py)는 첫 워크시트 또는 CSV에서 `id`와 `date` 열을 읽습니다. 날짜가 Excel 날짜 형식이어도 처리합니다. 합성 파일을 준비한 뒤 다음처럼 사용할 수 있습니다.

```python
from pathlib import Path
from tabular import export

export(Path("sample.xlsx"), Path("result.csv"), header=2)
```

[입출력 테스트](test_tabular.py)는 CP949 CSV와 Excel의 두 번째 행 헤더를 검증합니다. 매핑표를 생략하면 유효한 고유 ID를 섞어 실행 단위로 가명번호를 발급합니다. 같은 별칭을 여러 파일에서 유지하려면 동일한 `pairs`를 전달하세요. 매핑표는 출력하지 않습니다.

## 실행 방법

Python 3.11 이상에서 저장소 최상위 폴더를 열고 실행합니다. 데모는 외부 데이터 없이 실행됩니다.

```bash
python -m pip install -r requirements.txt
python demo.py
python -m unittest -v
```

## 적용 범위

일괄 파일 변환은 메모리에 올릴 수 있는 파일과 최대 9,999개의 유효 ID를 가정합니다. 키 보관, 자유 텍스트의 식별정보 탐지, 재식별 위험 평가는 다루지 않습니다.
