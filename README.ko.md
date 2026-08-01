<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="icon256.png" alt="CS2 CFG Vault" width="120">
</p>

<h1 align="center">CS2 CFG Vault</h1>

<p align="center">여러 CS2 계정의 CFG 설정 파일을 관리하는 데스크톱 도구</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
</p>

## 소개

CS2 CFG Vault는 Python + PyQt6로 만든 데스크톱 도구로, 여러 CS2 계정의 CFG 설정 파일을 관리합니다. 계정이나 용도별로 분류를 만들고, CFG 파일을 저장·편집·검색할 수 있으며, 원할 때 한 번의 클릭으로 클립보드에 복사하거나 ZIP으로 백업해 다른 기기로 옮길 수 있습니다.

## 기능

- 분류 관리: 분류 생성·이름 변경·삭제, 메모 지원. 첫 실행 시 샘플 분류 자동 생성
- 파일 관리: 다중 선택 가져오기, 이름 변경, 삭제, 파일 정보 보기. 폴더를 끌어다 놓으면 ZIP으로 자동 압축 저장
- 빠른 복사: 단일 CFG 파일 내용 복사, 또는 분류 전체를 합쳐 클립보드에 복사
- 내장 편집기: 고정 폭 글꼴, 줄 번호, CS2 CFG 구문 강조, 저장 및 취소 지원
- 전체 검색: 파일 이름과 파일 내용 모두 검색
- 가져오기/내보내기: 분류를 ZIP으로 내보내고, ZIP을 가져와 복원

## 사용 흐름

```mermaid
flowchart TD
    A[CS2 CFG Vault 실행] --> B[분류 만들기 또는 선택]
    B --> C[CFG 파일 가져오기]
    B --> C2[폴더를 드롭하여 ZIP으로 자동 압축]
    C --> D[편집, 이름 변경, 검색, 파일 관리]
    C2 --> D
    D --> E[클립보드에 복사]
    E --> F[CS2 cfg 폴더에 붙여넣기]
    D --> G[분류 ZIP 내보내기]
    G --> H[백업 또는 다른 기기로 공유]
    H --> I[다른 기기에서 ZIP 가져오기]
    I --> B
```

## 사용 방법

### 처음 실행 시

1. 실행하면 `configs/cfg_vault.db`와 샘플 분류(主号, 小号1, 小号2, 训练, 测试)가 자동으로 생성됩니다
2. 샘플 분류를 삭제하고 직접 만들 수 있습니다

### 분류 만들기

1. 왼쪽의 “+ 新建分类”(새 분류)을 클릭
2. 분류 이름을 입력하고, 필요하면 메모를 추가
3. 분류가 왼쪽 목록에 표시되며 폴더는 `configs/<분류 이름>/`입니다

### CFG 가져오기

1. 왼쪽에서 분류를 선택
2. 중간 영역의 “导入 CFG”(CFG 가져오기)을 클릭
3. `.cfg` 파일을 하나 이상 선택
4. 파일은 분류 폴더로 복사되어 데이터베이스에 기록됩니다. 이름이 같으면 번호가 자동으로 붙습니다

폴더 전체를 중간 파일 목록에 끌어다 놓을 수도 있습니다. ZIP으로 자동 압축되어 `configs/<분류 이름>/zips/`에 저장됩니다.

### CFG 편집

1. CFG 파일을 선택
2. 파일을 더블클릭하거나 오른쪽의 “编辑文件”(파일 편집)을 클릭
3. 줄 번호와 구문 강조가 있는 편집기에서 수정
4. “保存”(저장) 또는 “取消”(취소)를 클릭

### CFG 복사

1. CFG 파일을 선택
2. “复制文件”(파일 복사)을 클릭하면 내용이 클립보드에 복사됩니다
3. Steam 라이브러리의 CS2 `cfg` 폴더에 붙여넣으면 적용됩니다

“复制整个分类”(분류 전체 복사)을 클릭하면 모든 파일이 `// === 파일 이름 ===` 구분자와 함께 합쳐져 복사됩니다.

### 검색

1. 상단 검색창에 키워드를 입력
2. 파일 이름과 파일 내용이 모두 검색됩니다
3. 검색창을 비우면 현재 분류로 돌아갑니다

### ZIP 내보내기 및 가져오기

내보내기:

1. 분류를 선택
2. 오른쪽의 “导出 ZIP”(ZIP 내보내기)을 클릭
3. 저장 위치를 선택하여 모든 CFG 파일이 포함된 ZIP을 생성

가져오기:

1. “导入 ZIP”(ZIP 가져오기)을 클릭하거나 메뉴 “文件 -> 导入 ZIP...”(파일 -> ZIP 가져오기...)을 사용
2. 이전에 내보낸 ZIP 파일을 선택
3. ZIP 파일 이름으로 분류가 만들어지고 파일이 복원됩니다. 이름이 겹치면 가져오기 표시가 추가됩니다

## 요구 사항

- Python 3.12+
- PyQt6

## 설치 및 실행

```bash
git clone https://github.com/antisali996-dot/CS2-CFG-Vault.git
cd CS2-CFG-Vault
pip install -r requirements.txt
python main.py
```

## EXE 빌드

`build_exe.bat`을 실행하면 의존성 설치, 아이콘 생성, PyInstaller 패키징, 바탕화면 바로가기 생성까지 자동으로 진행됩니다.

수동으로 빌드할 수도 있습니다:

```bash
pip install pyinstaller
pyinstaller CS2_CFG_Vault.spec
```

## 프로젝트 구조

```
CS2_CFG_Vault
├── main.py              # 프로그램 진입점
├── ui/
│   ├── main_window.py   # 메인 창
│   └── widgets.py       # 사용자 정의 위젯
├── core/
│   ├── cfg_manager.py   # 설정 관리 로직
│   └── file_manager.py  # 파일 작업
├── database/
│   └── database.py      # SQLite 데이터베이스 계층
├── configs/             # CFG 저장 위치(실행 시 자동 생성)
├── resources/           # 리소스 파일
├── generate_icon.py     # 아이콘 생성 스크립트
├── requirements.txt     # 의존성
└── README.md            # 이 문서
```

## 데이터 저장

- SQLite 데이터베이스: `configs/cfg_vault.db`
- CFG 파일: `configs/<분류 이름>/`
- 드롭한 폴더의 ZIP: `configs/<분류 이름>/zips/`

## 라이선스

이 프로젝트는 [MIT License](LICENSE)로 공개되었습니다.
