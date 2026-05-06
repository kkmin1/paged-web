# HTML Pagination Tools

- HTML 파일에 A4 페이지 매김 기능을 추가하는 도구입니다.
- html 웹페이지 인쇄할 때 편리

<br>

### 실행방법


```bash
python paginate_html.py <input_html> [-o <output_html>] [--top-mm mm] [--bottom-mm mm] [--side-mm mm]
```

#### 파라미터

| 파라미터 | 기본값 | 설명 |
|----------|--------|------|
| `input_html` | 필수 | 원본 HTML 파일 경로 |
| `-o, --output` | `<input>-paged.html` | 출력 파일 경로 |
| `--top-mm` | 25.0 | 상단 여백 (mm) |
| `--bottom-mm` | 25.0 | 하단 여백 (mm) |
| `--side-mm` | 12.0 | 좌우 여백 (mm) |

#### 예제

```bash
# 기본 사용
python paginate_html.py random_sentences.html

# 출력 파일 지정
python paginate_html.py IC.html -o IC_paginated.html

# 여백 설정
python paginate_html.py input.html -o output.html --top-mm 20 --bottom-mm 20 --side-mm 15
```

## 결과물 사용법

생성된 paginated HTML 파일을 브라우저에서 열어 확인합니다.

- 화면: A4 크기 페이지가 세로로 표시됨
- 인쇄: 자동으로 페이지마다 분할됨

## 파일 설명

| 파일 | 설명 |
|------|------|
| `make_html.py` | Lorem ipsum HTML 생성 스크립트 |
| `paginate_html.py` | HTML에 페이지 매김 기능 injected |
| `lorem.pdf` |pdf로 인쇄본|
| `*.html` | 생성된 HTML 파일들 |