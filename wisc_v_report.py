# -*- coding: utf-8 -*-
"""
대치코드 WISC-V 인지학습 프로필 분석 시스템
임상심리전문가의 웩슬러 아동·청소년 지능검사(WISC-V) 결과를 기반으로
인지학습 프로필을 분석하고, 입시전문컨설턴트의 학습설계를 위한
맞춤형 학습전략 리포트를 생성합니다.
"""

import os
import sys
import math
import datetime
import webbrowser
import html as html_module

# ─────────────────────────────────────────────
# 1. 상수 및 데이터 정의
# ─────────────────────────────────────────────

INDEX_NAMES = {
    "VCI": "언어이해",
    "VSI": "시공간",
    "FRI": "유동추론",
    "WMI": "작업기억",
    "PSI": "처리속도",
}

INDEX_ORDER = ["VCI", "VSI", "FRI", "WMI", "PSI"]

SCORE_RANGES = [
    (130, 160, "매우 우수", "#1a6b3c", "상위 2% 이내"),
    (120, 129, "우수", "#2e8b57", "상위 2~9%"),
    (110, 119, "평균 상", "#5bb584", "상위 9~25%"),
    (90, 109, "평균", "#4a90d9", "25~75%"),
    (80, 89, "평균 하", "#e6a23c", "하위 9~25%"),
    (70, 79, "경계선", "#e57c23", "하위 2~9%"),
    (40, 69, "매우 낮음", "#d94444", "하위 2% 이내"),
]

INDEX_COLORS = {
    "VCI": "#4a90d9",
    "VSI": "#50c878",
    "FRI": "#e6a23c",
    "WMI": "#9b59b6",
    "PSI": "#e74c3c",
}

# ─────────────────────────────────────────────
# 지표별 상세 해석
# ─────────────────────────────────────────────

INDEX_DESCRIPTIONS = {
    "VCI": {
        "full": "언어이해 지표 (Verbal Comprehension Index)",
        "desc": "어휘력, 언어적 추론, 언어적 개념 형성, 언어를 통한 지식 습득 및 표현 능력을 측정합니다.",
        "high": "풍부한 어휘력과 언어적 추론 능력을 가지고 있으며, 언어를 활용한 학습과 의사소통에 강점을 보입니다. 복잡한 언어적 개념을 쉽게 이해하고, 자신의 생각을 말과 글로 효과적으로 표현할 수 있습니다.",
        "avg": "일반적인 수준의 언어 이해력과 표현력을 갖추고 있습니다. 일상적인 의사소통과 학습에 필요한 어휘력과 언어적 추론은 적절하나, 더 복잡한 언어적 과제에서는 추가 지원이 도움될 수 있습니다.",
        "low": "어휘력과 언어적 추론 능력에 어려움이 있어, 언어를 통한 학습과 자기표현에 제한이 있을 수 있습니다. 체계적인 어휘 학습과 언어적 사고력 훈련이 필요합니다.",
    },
    "VSI": {
        "full": "시공간 지표 (Visual Spatial Index)",
        "desc": "시각적 정보의 분석과 통합, 공간적 관계 파악, 부분과 전체의 관계 이해 능력을 측정합니다.",
        "high": "시각적 정보를 빠르고 정확하게 분석하며, 공간적 관계를 잘 파악합니다. 도형, 지도, 그래프 등 시각적 자료를 활용한 학습에 강점을 보이며, 부분과 전체의 관계를 효과적으로 이해합니다.",
        "avg": "일반적인 수준의 시공간 능력을 갖추고 있습니다. 기본적인 시각적 분석과 공간 지각은 적절하나, 복잡한 시공간적 과제에서는 추가적인 연습이 도움될 수 있습니다.",
        "low": "시각적 정보의 분석과 공간적 관계 파악에 어려움이 있습니다. 도형이나 그래프 해석, 공간적 추론이 필요한 과제에서 추가 지원이 필요하며, 구체적 조작 활동을 통한 훈련이 권장됩니다.",
    },
    "FRI": {
        "full": "유동추론 지표 (Fluid Reasoning Index)",
        "desc": "새로운 상황에서의 논리적 사고, 패턴 인식, 규칙 발견, 귀납적·연역적 추론 능력을 측정합니다.",
        "high": "논리적 사고력과 문제해결 능력이 뛰어나며, 새로운 상황에서도 패턴과 규칙을 빠르게 파악합니다. 복잡한 추론 과제를 효과적으로 수행하며, 창의적 문제해결에 강점을 보입니다.",
        "avg": "일반적인 수준의 추론 능력을 갖추고 있습니다. 기본적인 논리적 사고와 패턴 인식은 적절하나, 높은 수준의 추상적 추론이나 복잡한 문제 상황에서는 체계적인 접근법 훈련이 도움될 수 있습니다.",
        "low": "논리적 추론과 패턴 인식에 어려움이 있어, 새로운 유형의 문제나 복잡한 상황에서 해결 방법을 찾는 데 시간이 더 필요합니다. 단계적 사고 훈련과 구체적인 문제해결 전략 교육이 권장됩니다.",
    },
    "WMI": {
        "full": "작업기억 지표 (Working Memory Index)",
        "desc": "정보를 일시적으로 저장하고 조작하는 능력, 주의집중력, 정신적 계산 능력을 측정합니다.",
        "high": "정보를 효율적으로 저장하고 처리하는 능력이 우수합니다. 여러 정보를 동시에 다루면서 복잡한 인지적 과제를 수행할 수 있으며, 학습 내용의 이해와 기억에 강점을 보입니다.",
        "avg": "일반적인 수준의 작업기억 용량을 갖추고 있습니다. 기본적인 정보 처리와 주의집중은 적절하나, 많은 양의 정보를 동시에 처리해야 하는 상황에서는 보조 전략이 도움될 수 있습니다.",
        "low": "정보를 일시적으로 유지하고 조작하는 데 어려움이 있어, 복잡한 지시 따르기나 암산, 독해 등에서 제한이 있을 수 있습니다. 정보를 외부화하는 전략(메모, 시각적 보조자료)과 반복 연습이 필요합니다.",
    },
    "PSI": {
        "full": "처리속도 지표 (Processing Speed Index)",
        "desc": "간단한 시각적 정보를 빠르고 정확하게 처리하는 능력, 인지적 효율성, 시각-운동 협응 속도를 측정합니다.",
        "high": "정보를 빠르고 정확하게 처리하며, 인지적 효율성이 높습니다. 시간 제한이 있는 과제에서도 안정적인 수행을 보이며, 반복적인 과제를 효율적으로 완수할 수 있습니다.",
        "avg": "일반적인 수준의 처리속도를 보입니다. 기본적인 과제 수행 속도는 적절하나, 시간 압박이 있는 상황에서 정확성이 다소 저하될 수 있습니다.",
        "low": "정보 처리 속도가 느려, 시간 제한이 있는 과제나 빠른 반응이 필요한 상황에서 어려움을 겪을 수 있습니다. 충분한 시간 제공과 과제 분할, 자동화 훈련이 필요합니다.",
    },
}

# ─────────────────────────────────────────────
# 과목별 학습전략 데이터 (지표 × 과목 × 고/저)
# ─────────────────────────────────────────────

SUBJECT_STRATEGIES = {
    "국어": {
        "VCI": {
            "high": [
                "심화 독서 프로그램: 다양한 장르의 고전 문학과 비문학 텍스트를 통한 비판적 읽기 훈련",
                "토론 및 발표 활동: 언어적 강점을 활용한 논증적 글쓰기와 구술 발표 능력 신장",
                "창작 활동: 시, 소설, 에세이 등 다양한 형태의 글쓰기를 통한 표현력 극대화",
                "어원 탐구 학습: 한자어, 외래어의 어원을 분석하며 어휘력을 체계적으로 확장",
            ],
            "low": [
                "기초 어휘 강화: 교과서 핵심 어휘를 카드 학습과 반복 노출로 체계적 습득",
                "그림·영상 연계 독해: 시각 자료와 함께 텍스트를 읽어 의미 파악을 지원",
                "구조화된 읽기 전략: SQ3R(훑어보기-질문-읽기-암송-복습) 같은 체계적 독해법 적용",
                "일상 어휘 확장: 일상생활 속 언어 경험을 활용한 자연스러운 어휘 학습",
            ],
        },
        "VSI": {
            "high": [
                "마인드맵 독해: 글의 구조를 시각적으로 도식화하여 텍스트 이해력 향상",
                "그래픽 오거나이저 활용: 벤다이어그램, 순서도 등으로 글의 논리 구조 분석",
                "시각적 노트 정리: 코넬 노트, 스케치노트 등 시각 기반 필기법 적용",
                "공간 배치 글쓰기: 글의 구조를 공간적으로 배치하여 개요 작성 능력 향상",
            ],
            "low": [
                "청각 기반 독해: 텍스트를 소리 내어 읽거나 오디오로 들으며 이해력 보완",
                "단순화된 도식: 복잡한 시각 자료 대신 간단한 목록과 순서 정리 활용",
                "텍스트 구조 명시적 교수: 글의 구조(서론-본론-결론)를 직접적으로 안내",
                "단계별 읽기: 한 단락씩 나누어 읽고 핵심 문장 밑줄긋기로 집중력 유지",
            ],
        },
        "FRI": {
            "high": [
                "추론적 독해 훈련: 행간의 의미 파악, 글쓴이 의도 추론 등 심층 독해 활동",
                "비교·분석 글쓰기: 두 텍스트의 공통점과 차이점을 논리적으로 분석하는 활동",
                "논리적 글쓰기: 주장-근거-예시의 논증 구조를 활용한 체계적 글쓰기 훈련",
                "문학 작품 분석: 작품의 주제, 상징, 구조를 논리적으로 분석하는 심화 활동",
            ],
            "low": [
                "명시적 독해 지도: 글에 직접 드러난 정보를 정확히 파악하는 사실적 독해 우선",
                "틀 기반 글쓰기: 문장 시작 표현, 접속사 등을 제공하여 글쓰기 구조 지원",
                "단계적 추론 훈련: '왜?'라는 질문을 반복하며 점진적으로 추론 능력 향상",
                "구체적 예시 학습: 추상적 개념 대신 구체적 사례를 통해 이해력 구축",
            ],
        },
        "WMI": {
            "high": [
                "복합 텍스트 독해: 여러 자료를 동시에 비교·종합하는 고차원적 읽기 활동",
                "장편 독서 도전: 긴 텍스트를 끝까지 읽으며 전체 맥락을 파악하는 훈련",
                "멀티태스킹 글쓰기: 자료 조사와 글쓰기를 동시에 수행하는 보고서 작성 활동",
                "암기 기반 학습: 시 암송, 명문 외우기 등 작업기억 강점을 활용한 학습",
            ],
            "low": [
                "분절 학습법: 긴 텍스트를 짧은 단위로 나누어 하나씩 처리하는 방식",
                "체크리스트 활용: 글쓰기 과정을 단계별 체크리스트로 분해하여 관리",
                "외부 기억 보조: 메모, 형광펜, 포스트잇 등 외부 도구를 적극 활용",
                "반복 읽기 전략: 같은 텍스트를 2~3회 반복하여 이해도를 점진적으로 높이기",
            ],
        },
        "PSI": {
            "high": [
                "속독 훈련: 빠른 처리속도를 활용한 속독 기술 습득과 독서량 확대",
                "타이밍 글쓰기: 시간 제한 내 글쓰기 연습으로 시험 대비 능력 강화",
                "빠른 노트 정리: 수업 중 실시간 필기와 핵심 내용 빠른 정리 능력 활용",
                "다독 전략: 처리속도 강점을 살려 다양한 텍스트에 폭넓게 노출",
            ],
            "low": [
                "시간 연장 전략: 충분한 시간을 확보하고, 정확성에 초점을 맞춘 학습",
                "핵심 문장 선별: 전체를 빠르게 읽기보다 핵심 문장을 선별하여 깊이 읽기",
                "사전 개요 제공: 읽기 전에 글의 구조와 핵심 내용을 미리 안내하여 부담 경감",
                "음성 지원 학습: TTS(텍스트 음성 변환) 등을 활용하여 읽기 속도 보완",
            ],
        },
    },
    "수학": {
        "VCI": {
            "high": [
                "서술형 문제 해결: 언어적 강점을 활용한 문장제 문제 풀이 전략 강화",
                "수학적 용어 체계화: 수학 개념을 언어로 정확하게 설명하는 훈련",
                "풀이 과정 서술: 문제 풀이 과정을 말이나 글로 논리적으로 설명하기",
                "수학 읽기 자료 활용: 수학 관련 도서, 수학사 등 텍스트 기반 학습 병행",
            ],
            "low": [
                "시각적 문제 제시: 문장제 문제를 그림이나 도표로 변환하여 이해 지원",
                "핵심 용어 사전 만들기: 수학 용어를 그림과 함께 개인 사전으로 정리",
                "단순한 언어 사용: 문제를 쉬운 말로 바꾸어 재진술하는 연습",
                "조작 활동 우선: 언어 대신 구체물 조작과 시각적 모델로 개념 학습",
            ],
        },
        "VSI": {
            "high": [
                "도형·기하 영역 강화: 시공간 강점을 살려 도형, 측정, 기하 영역에서 심화 학습",
                "그래프 분석 훈련: 다양한 종류의 그래프를 해석하고 작성하는 능력 극대화",
                "시각적 모델링: 수학 개념을 그림, 도형, 모델로 표현하는 활동 강화",
                "공간 추론 문제: 전개도, 회전체, 좌표 등 공간적 사고가 필요한 문제 도전",
            ],
            "low": [
                "구체물 → 그림 → 추상 단계적 학습: CRA(구체-표상-추상) 접근법 적용",
                "격자 노트 사용: 모눈종이를 활용한 수 배열과 도형 그리기 연습",
                "단순화된 도형 학습: 복잡한 도형을 기본 도형으로 분해하여 단계적 이해",
                "촉각 학습 도구: 실제 블록, 타일 등 만질 수 있는 교구로 공간 개념 학습",
            ],
        },
        "FRI": {
            "high": [
                "사고력 수학: 복잡한 문제를 다양한 전략으로 해결하는 고난도 문제 도전",
                "패턴과 규칙 탐구: 수열, 함수, 규칙성 영역의 심화 학습과 일반화 훈련",
                "증명과 논증: 수학적 사실을 논리적으로 증명하는 연역적 추론 활동",
                "실생활 문제 해결: 실생활 맥락의 복잡한 문제를 수학적으로 모델링하기",
            ],
            "low": [
                "알고리즘 기반 학습: 문제 유형별 풀이 절차를 명시적으로 교수하고 반복 연습",
                "유사 문제 반복: 같은 유형의 문제를 난이도를 점진적으로 높이며 반복 훈련",
                "시각적 사고 도구: 그림 그리기, 표 만들기 등 보조 전략을 활용한 문제 접근",
                "단계 분할 풀이: 복잡한 문제를 작은 단계로 나누어 하나씩 해결하기",
            ],
        },
        "WMI": {
            "high": [
                "암산 능력 강화: 우수한 작업기억을 활용한 암산 훈련과 수 감각 발달",
                "다단계 문제 해결: 여러 단계를 거치는 복합 문제를 머릿속으로 계획하고 풀기",
                "수학적 토론: 여러 풀이 방법을 비교하며 최적의 해법을 찾는 메타인지 활동",
                "연속 연산 훈련: 긴 연산 과정을 정확하게 수행하는 능력 강화",
            ],
            "low": [
                "풀이 과정 기록: 모든 중간 단계를 종이에 기록하며 풀기(암산 최소화)",
                "공식 카드 참조: 주요 공식과 절차를 카드에 적어 참고하며 문제 풀기",
                "한 단계씩 풀기: 한 번에 하나의 연산만 수행하고, 결과를 적은 후 다음 단계로",
                "색상 코딩: 서로 다른 단계나 연산을 색으로 구분하여 혼동 방지",
            ],
        },
        "PSI": {
            "high": [
                "연산 유창성 강화: 빠른 처리속도를 활용한 기초 연산 자동화 및 정확성 향상",
                "시간 제한 연습: 수학 경시대회 스타일의 제한 시간 문제 풀이 훈련",
                "반복 연습 효율화: 처리속도 강점으로 많은 양의 연습 문제를 효율적으로 소화",
                "시험 전략 훈련: 시간 배분과 빠른 문제 파악 능력을 활용한 시험 전략 개발",
            ],
            "low": [
                "시간 연장 배려: 충분한 시간을 확보하고 정확성에 초점을 맞춘 학습 설계",
                "계산기 활용 허용: 기초 연산보다 수학적 사고에 집중할 수 있도록 도구 지원",
                "핵심 문제 선별: 모든 문제를 풀기보다 핵심 유형의 문제에 집중 연습",
                "자동화 훈련: 기초 연산(구구단, 덧셈/뺄셈)의 자동화를 위한 매일 짧은 훈련",
            ],
        },
    },
    "영어": {
        "VCI": {
            "high": [
                "고급 영어 원서 읽기: 언어적 강점을 활용한 영어 원서 독해와 어휘 확장",
                "영어 에세이 작성: 영어로 논리적 글쓰기를 연습하며 표현력 신장",
                "영한 비교 학습: 한국어와 영어의 어휘·문법 구조 비교를 통한 심층 이해",
                "영어 토론/발표: 언어적 능력을 영어 의사소통에 전이하는 활동",
            ],
            "low": [
                "시각적 어휘 학습: 그림 카드, 이미지 연상법으로 영어 단어 습득",
                "패턴 기반 문법: 규칙을 언어로 설명하기보다 반복 패턴으로 문법 체득",
                "멀티미디어 활용: 영상, 노래, 게임 등 다감각적 방법으로 영어 노출 극대화",
                "청크(Chunk) 학습: 개별 단어보다 자주 쓰는 구(phrase)와 표현 덩어리로 학습",
            ],
        },
        "VSI": {
            "high": [
                "시각적 영어 학습: 마인드맵, 어휘 지도, 그래픽 오거나이저로 영어 개념 정리",
                "그림 기반 독해: 그림, 차트, 인포그래픽과 함께 영어 텍스트 이해력 향상",
                "필기 기반 학습: 영어 문장 구조를 도식화하고 시각적으로 분석하는 활동",
                "공간 기억법: 장소법(Method of Loci) 등 공간적 기억 전략으로 영어 어휘 암기",
            ],
            "low": [
                "청각 중심 영어 학습: 듣기와 말하기 활동을 중심으로 한 영어 학습",
                "반복 듣기 훈련: 같은 영어 음원을 반복 청취하여 청각적으로 언어 패턴 습득",
                "단순한 시각 자료: 복잡한 도식 대신 명확한 목록과 표를 활용한 문법 정리",
                "음성 기반 복습: 학습 내용을 녹음하고 반복 들으며 복습하는 전략",
            ],
        },
        "FRI": {
            "high": [
                "영문법 논리적 분석: 문법 규칙의 원리를 논리적으로 이해하고 적용하는 학습",
                "영어 추론 독해: 영어 지문의 함축적 의미를 추론하는 고급 독해 훈련",
                "비교 문법 학습: 다양한 문법 구조를 비교·분석하여 규칙 일반화 능력 강화",
                "맥락 기반 어휘 추론: 문맥에서 모르는 단어의 의미를 추론하는 전략 훈련",
            ],
            "low": [
                "규칙 명시적 교수: 영문법 규칙을 간단명료하게 제시하고 반복 적용 연습",
                "유형별 연습: 문법·독해·어휘를 유형별로 분류하여 체계적으로 연습",
                "모델 문장 학습: 핵심 문형을 모델 문장으로 외우고 변형하는 패턴 학습",
                "번역 연습: 한국어→영어, 영어→한국어 번역을 통한 구조적 이해 훈련",
            ],
        },
        "WMI": {
            "high": [
                "멀티 스킬 통합: 듣기·읽기·말하기·쓰기를 동시에 활용하는 통합적 영어 활동",
                "딕테이션(받아쓰기): 우수한 작업기억을 활용한 영어 받아쓰기 훈련",
                "즉각 변환 훈련: 영어 문장을 듣고 바로 한국어로, 또는 그 반대로 변환하기",
                "암기 기반 학습: 영어 대화문, 명문장을 통째로 외워 언어 감각 향상",
            ],
            "low": [
                "분절 학습: 영어 학습 내용을 작은 단위로 나누어 하나씩 집중 학습",
                "시각적 보조: 문법 규칙표, 어휘 목록 등을 항상 눈에 보이게 비치",
                "반복 노출 전략: 같은 내용을 간격을 두고 반복 학습(간격 반복법)",
                "기록 습관화: 새로운 단어와 표현을 즉시 노트에 기록하는 습관 형성",
            ],
        },
        "PSI": {
            "high": [
                "빠른 영어 읽기: 속독 기술을 영어 텍스트에 적용하여 독해 효율성 향상",
                "타이밍 연습: 영어 시험 대비 시간 제한 연습으로 실전 감각 강화",
                "플래시카드 빠른 복습: 처리속도 강점으로 많은 어휘를 빠르게 반복 학습",
                "실시간 듣기 반응: 영어 듣기 중 빠른 정보 처리로 핵심 내용 포착",
            ],
            "low": [
                "충분한 시간 확보: 영어 과제 수행 시 시간적 여유를 제공",
                "사전 학습: 수업 전 새로운 어휘와 표현을 미리 접하여 수업 시 부담 경감",
                "핵심 내용 표시: 텍스트에서 핵심 부분에 밑줄이나 형광펜으로 표시하며 학습",
                "자기 속도 학습: 자신만의 속도로 학습할 수 있는 자기주도 학습 환경 조성",
            ],
        },
    },
}

# ─────────────────────────────────────────────
# 약점 강화 프로그램
# ─────────────────────────────────────────────

WEAKNESS_PROGRAMS = {
    "VCI": {
        "title": "언어이해 강화 프로그램",
        "activities": [
            {"name": "일일 어휘 학습", "desc": "매일 새로운 단어 3~5개를 그림과 예문과 함께 학습하고, 그 단어를 사용한 문장 만들기", "freq": "매일 15분"},
            {"name": "소리 내어 읽기", "desc": "관심 분야의 책이나 기사를 소리 내어 읽고, 읽은 내용을 자기 말로 요약하기", "freq": "매일 20분"},
            {"name": "끝말잇기·스무고개", "desc": "어휘력과 범주화 능력을 키우는 언어 게임 활동", "freq": "주 3회 15분"},
            {"name": "일기·독서록 쓰기", "desc": "매일 짧은 글쓰기를 통해 어휘 사용과 표현력 연습", "freq": "매일 10분"},
            {"name": "듣기 이해 훈련", "desc": "팟캐스트, 오디오북 등을 듣고 핵심 내용 정리하기", "freq": "주 3회 20분"},
        ],
    },
    "VSI": {
        "title": "시공간 강화 프로그램",
        "activities": [
            {"name": "퍼즐·블록 활동", "desc": "지그소 퍼즐, 레고, 텐그램 등 공간 조작 활동으로 시공간 능력 훈련", "freq": "매일 15분"},
            {"name": "그림 그리기·따라하기", "desc": "관찰 대상을 보고 그리기, 도형 따라 그리기, 대칭 그림 완성하기", "freq": "주 3회 20분"},
            {"name": "지도·길 찾기 활동", "desc": "지도 읽기, 미로 찾기, 보물찾기 등 공간 탐색 활동", "freq": "주 2회 20분"},
            {"name": "접기·만들기 활동", "desc": "종이접기, 전개도 접기, 3D 모델 만들기 등 입체적 조작 활동", "freq": "주 3회 15분"},
            {"name": "시각적 기억 게임", "desc": "카드 짝 맞추기, 틀린 그림 찾기 등 시각적 기억력 훈련", "freq": "매일 10분"},
        ],
    },
    "FRI": {
        "title": "유동추론 강화 프로그램",
        "activities": [
            {"name": "패턴 찾기 활동", "desc": "수열, 도형 패턴, 색상 패턴 등에서 규칙을 발견하고 다음 항 예측하기", "freq": "매일 15분"},
            {"name": "분류·범주화 게임", "desc": "다양한 기준으로 사물을 분류하고 그 이유를 설명하기", "freq": "주 3회 15분"},
            {"name": "논리 퍼즐", "desc": "스도쿠, 논리 퍼즐, 추리 게임 등을 통한 논리적 사고 훈련", "freq": "매일 10분"},
            {"name": "원인·결과 분석", "desc": "일상생활의 사건이나 이야기에서 원인과 결과를 찾아 연결하기", "freq": "주 3회 15분"},
            {"name": "전략 게임", "desc": "체스, 오목, 보드게임 등 전략적 사고가 필요한 게임 활동", "freq": "주 2회 30분"},
        ],
    },
    "WMI": {
        "title": "작업기억 강화 프로그램",
        "activities": [
            {"name": "숫자·단어 따라하기", "desc": "불러주는 숫자나 단어 목록을 듣고 따라 말하기, 점차 길이를 늘리기", "freq": "매일 10분"},
            {"name": "역순 따라하기", "desc": "숫자나 단어를 거꾸로 말하기, 역순으로 동작 수행하기", "freq": "매일 10분"},
            {"name": "n-back 훈련", "desc": "연속된 자극에서 n개 전의 자극과 같은지 판단하기 (처음에는 1-back부터 시작)", "freq": "매일 15분"},
            {"name": "다중 지시 따르기", "desc": "2~3단계 지시를 듣고 순서대로 수행하기, 점차 단계를 늘리기", "freq": "주 3회 15분"},
            {"name": "시각적 메모 전략", "desc": "기억해야 할 정보를 그림이나 색상으로 코딩하여 기억하는 전략 연습", "freq": "주 3회 15분"},
        ],
    },
    "PSI": {
        "title": "처리속도 강화 프로그램",
        "activities": [
            {"name": "시각 탐색 훈련", "desc": "숨은 그림 찾기, 같은 그림 찾기 등 빠른 시각 탐색 활동", "freq": "매일 10분"},
            {"name": "빠른 이름대기 훈련", "desc": "색상, 글자, 숫자, 그림의 이름을 빠르게 말하기 연습", "freq": "매일 10분"},
            {"name": "코딩·기호 쓰기 연습", "desc": "기호를 보고 대응하는 숫자/글자를 빠르게 적는 활동", "freq": "매일 10분"},
            {"name": "타이핑 훈련", "desc": "컴퓨터 타이핑 연습으로 시각-운동 협응 속도 향상", "freq": "매일 15분"},
            {"name": "시간 제한 과제", "desc": "쉬운 과제에 시간 제한을 두고, 점차 시간을 줄이며 속도 향상", "freq": "주 3회 15분"},
        ],
    },
}

# ─────────────────────────────────────────────
# 연령대별 발달 고려사항
# ─────────────────────────────────────────────

AGE_STAGES = {
    "6-8": {
        "label": "초등 저학년 (6~8세)",
        "characteristics": [
            "구체적 조작기로, 눈에 보이는 사물을 통한 학습이 효과적입니다.",
            "주의집중 시간이 짧아(15~20분) 짧은 활동의 잦은 전환이 필요합니다.",
            "놀이 기반 학습이 가장 효과적인 시기입니다.",
            "읽기, 쓰기, 셈하기의 기초 기능이 형성되는 핵심 시기입니다.",
        ],
        "recommendations": [
            "게임과 놀이를 통한 학습 활동을 중심으로 프로그램을 구성하세요.",
            "한 가지 활동을 15분 이내로 제한하고, 다양한 활동을 번갈아 진행하세요.",
            "구체물(블록, 카드, 실물)을 적극적으로 활용하세요.",
            "칭찬과 격려를 통한 내적 동기 형성에 중점을 두세요.",
            "기초 학습(읽기, 쓰기, 연산) 능력의 안정적 발달을 최우선으로 하세요.",
        ],
    },
    "9-11": {
        "label": "초등 고학년 (9~11세)",
        "characteristics": [
            "구체적 조작에서 형식적 조작으로 전환되기 시작하는 시기입니다.",
            "자기주도 학습 능력이 발달하기 시작합니다.",
            "또래 관계와 학업 성취가 자아개념에 큰 영향을 미칩니다.",
            "추상적 사고의 기초가 형성되며, 학습 전략 습득이 가능해집니다.",
        ],
        "recommendations": [
            "학습 전략과 공부 방법을 명시적으로 가르치기 시작하세요.",
            "자기 점검 전략(스스로 확인하기, 계획 세우기)을 연습시키세요.",
            "학습에서의 성공 경험을 체계적으로 제공하여 자기효능감을 높이세요.",
            "또래와의 협력 학습 기회를 적절히 활용하세요.",
            "한 활동을 20~30분 정도 유지할 수 있으나, 과도한 학습량은 피하세요.",
        ],
    },
    "12-14": {
        "label": "중학생 (12~14세)",
        "characteristics": [
            "형식적 조작기에 접어들어 추상적 사고가 본격화됩니다.",
            "자아정체감 형성이 시작되며, 학업 동기와 정서가 밀접하게 연관됩니다.",
            "메타인지(자기 학습에 대한 인식) 능력이 발달합니다.",
            "교과 내용이 추상화되면서 학습 부담이 크게 증가하는 시기입니다.",
        ],
        "recommendations": [
            "메타인지 전략(자기 모니터링, 자기 평가)을 적극적으로 훈련하세요.",
            "학습 동기를 유지하기 위해 학습 목표 설정과 자기 관리를 지도하세요.",
            "추상적 개념 학습 시 구체적 예시에서 점차 추상화하는 단계적 접근을 하세요.",
            "학업 스트레스와 정서적 지원에도 관심을 기울이세요.",
            "자기만의 학습 스타일을 발견하고 효율적인 공부법을 확립하도록 안내하세요.",
        ],
    },
    "15-16": {
        "label": "고등학생 (15~16세)",
        "characteristics": [
            "추상적·가설적 사고 능력이 성숙해지는 시기입니다.",
            "진로와 연계된 학습 동기가 중요해집니다.",
            "자기주도 학습 능력이 상당히 발달하지만, 개인차가 큽니다.",
            "대입 준비와 관련된 학업 스트레스가 증가합니다.",
        ],
        "recommendations": [
            "진로 목표와 연계하여 학습 동기를 부여하세요.",
            "자기주도 학습 계획 수립과 실행 능력을 강화하세요.",
            "시험 전략과 시간 관리 기술을 체계적으로 지도하세요.",
            "약점 영역은 기본 개념부터 다시 다지는 보충 학습을 병행하세요.",
            "스트레스 관리와 건강한 학습 습관(수면, 운동)에도 관심을 기울이세요.",
        ],
    },
    "17+": {
        "label": "후기 청소년 및 성인 (17세 이상)",
        "characteristics": [
            "인지적 성숙이 거의 완성된 단계입니다.",
            "자기 인식이 높아져 자신의 강점과 약점을 잘 파악할 수 있습니다.",
            "목표 지향적 학습이 가능하며, 자기 관리 능력이 상대적으로 높습니다.",
            "직업적 역량 개발과 연계된 학습이 중요해집니다.",
        ],
        "recommendations": [
            "자신의 인지적 강점을 활용한 전략적 학습법을 확립하세요.",
            "약점 영역은 보상 전략(기술 도구, 외부 지원)을 적극 활용하세요.",
            "목표에 맞는 선택적·효율적 학습에 집중하세요.",
            "자기 학습에 대한 메타인지적 모니터링을 생활화하세요.",
            "필요시 전문 상담이나 코칭을 통해 학습 전략을 최적화하세요.",
        ],
    },
}

# ─────────────────────────────────────────────
# 학년별 학습 발달 가이드
# ─────────────────────────────────────────────

GRADE_STAGES = {
    "유치원": {
        "label": "유치원 과정",
        "characteristics": [
            "전조작기에서 구체적 조작기로의 전환이 이루어지는 시기로, 직접적 감각 경험을 통한 학습이 가장 효과적인 것으로 분석됩니다.",
            "주의집중 지속 시간이 10~15분 내외로 짧아, 짧은 활동의 빈번한 전환이 요구되는 것으로 사료됩니다.",
            "놀이 중심의 학습 방식이 인지 발달에 가장 적합한 것으로 판단됩니다.",
            "기초 학습 준비도(한글 인식, 수 개념, 기초 언어 능력)가 형성되는 핵심 시기입니다.",
        ],
        "recommendations": [
            "놀이와 체험 활동 중심으로 학습 프로그램을 구성하는 것이 바람직합니다.",
            "한 가지 활동은 10~15분 이내로 제한하고, 다양한 활동을 번갈아 진행하는 것이 효과적입니다.",
            "구체물(블록, 카드, 실물)을 적극 활용하여 감각적 경험을 제공하는 것이 권장됩니다.",
            "학습에 대한 긍정적 태도 형성이 가장 중요한 시기이므로, 칭찬과 격려를 통한 내적 동기 부여에 중점을 두는 것이 바람직합니다.",
            "초등 입학 준비를 위한 기초 학습 습관(앉아서 집중하기, 지시 따르기)을 자연스럽게 형성하는 것이 권장됩니다.",
        ],
        "curriculum_context": "누리과정 5개 영역(신체운동·건강, 의사소통, 사회관계, 예술경험, 자연탐구)에 기반한 통합적 발달이 이루어지는 시기입니다. 초등학교 입학을 앞두고 기본 생활습관과 학습 준비도를 확인하는 것이 중요합니다.",
    },
    "초등저": {
        "label": "초등학교 1~2학년",
        "characteristics": [
            "구체적 조작기로, 눈에 보이는 사물과 직접적 경험을 통한 학습이 효과적인 것으로 분석됩니다.",
            "주의집중 시간이 15~20분 내외로, 짧은 활동의 적절한 전환이 필요한 것으로 사료됩니다.",
            "읽기, 쓰기, 기초 셈하기의 핵심 기능이 형성되는 결정적 시기입니다.",
            "학교생활 적응과 기본 학습 습관 형성이 학업 성취의 기반이 되는 시기입니다.",
        ],
        "recommendations": [
            "한글 읽기·쓰기의 완전 습득과 기초 수 연산의 자동화에 최우선적으로 집중하는 것이 바람직합니다.",
            "구체물과 조작 활동을 적극 활용하여 수학적 개념을 형성하는 것이 효과적입니다.",
            "매일 짧은 시간(15~20분)의 규칙적인 독서 습관을 형성하는 것이 권장됩니다.",
            "학습 결과보다 과정과 노력에 초점을 맞추어 격려하는 것이 학습 동기 형성에 중요합니다.",
            "기초 영어 노출(파닉스, 기본 어휘)을 놀이 형태로 시작하는 것이 적합합니다.",
        ],
        "curriculum_context": "2022 개정 교육과정 기준, 국어·수학 중심의 기초 문해력과 수리력을 확립하는 시기입니다. 통합교과(바른 생활, 슬기로운 생활, 즐거운 생활)를 통해 기본 생활습관과 탐구 능력을 기르게 됩니다.",
    },
    "초등중": {
        "label": "초등학교 3~4학년",
        "characteristics": [
            "구체적 조작기가 안정화되며, 논리적 사고의 기초가 형성되기 시작하는 것으로 분석됩니다.",
            "교과목이 세분화되어 국어, 수학, 사회, 과학, 영어 등 본격적인 교과 학습이 이루어지는 시기입니다.",
            "학습량이 증가하고 추상적 개념이 등장하기 시작하여, 학습 격차가 나타나기 시작하는 것으로 사료됩니다.",
            "자기주도 학습 능력의 기초가 형성되기 시작하는 시기입니다.",
        ],
        "recommendations": [
            "교과별 핵심 개념을 구체적 사례와 연결하여 이해시키는 것이 효과적입니다.",
            "학습 전략(밑줄 긋기, 요약하기, 노트 정리)을 명시적으로 지도하기 시작하는 것이 바람직합니다.",
            "영어 학습의 체계적 시작(기초 문법, 기본 독해)이 이루어지는 것이 적합합니다.",
            "독서의 양과 질을 점진적으로 확대하여 어휘력과 배경지식을 축적하는 것이 권장됩니다.",
            "학습 습관의 자기 관리(숙제 확인, 준비물 챙기기)를 점진적으로 연습시키는 것이 바람직합니다.",
        ],
        "curriculum_context": "3학년부터 영어, 사회, 과학 교과가 신설되어 학습량이 크게 증가합니다. '초등 3학년 학습 전환기'로서 이 시기의 학습 적응이 이후 학업 성취에 중대한 영향을 미치는 것으로 분석됩니다.",
    },
    "초등고": {
        "label": "초등학교 5~6학년",
        "characteristics": [
            "구체적 조작에서 형식적 조작으로 전환되기 시작하여, 추상적 사고의 기초가 형성되는 것으로 분석됩니다.",
            "자기주도 학습 능력이 발달하기 시작하며, 학습 전략의 효율성이 학업 성취에 중요한 영향을 미치는 시기입니다.",
            "또래 관계와 학업 성취가 자아개념에 큰 영향을 미치는 것으로 사료됩니다.",
            "중학교 진학을 앞두고 학습 기반을 다지는 중요한 시기입니다.",
        ],
        "recommendations": [
            "학습 전략과 공부 방법을 명시적으로 지도하고, 자기 점검 전략(스스로 확인하기, 계획 세우기)을 연습시키는 것이 바람직합니다.",
            "중학교 교과 과정을 대비한 기초 개념의 완전 습득에 집중하는 것이 권장됩니다.",
            "논리적 사고력과 추론 능력을 강화하는 심화 학습 활동을 도입하는 것이 효과적입니다.",
            "또래와의 협력 학습 기회를 적절히 활용하되, 학습에서의 성공 경험을 체계적으로 제공하는 것이 중요합니다.",
            "학습 시간 관리와 자기주도 학습 계획 수립을 연습시키는 것이 중학교 진학 준비에 필수적입니다.",
        ],
        "curriculum_context": "초등 교육과정의 심화 단계로, 분수·소수 연산, 비와 비율 등 추상적 수학 개념과 사회·과학 교과의 탐구 활동이 본격화됩니다. 중학교 진학 전 교과별 기초 역량을 완성하는 것이 매우 중요합니다.",
    },
    "중학교": {
        "label": "중학교 과정",
        "characteristics": [
            "형식적 조작기에 접어들어 추상적 사고가 본격화되는 것으로 분석됩니다.",
            "교과 내용이 크게 추상화되고 학습량이 급증하여, 학습 부담이 상당히 증가하는 시기입니다.",
            "자아정체감 형성이 시작되며, 학업 동기와 정서가 밀접하게 연관되는 것으로 사료됩니다.",
            "메타인지(자기 학습에 대한 인식) 능력이 발달하여, 효과적인 학습 전략의 활용이 가능해지는 시기입니다.",
        ],
        "recommendations": [
            "메타인지 전략(자기 모니터링, 자기 평가)을 적극적으로 훈련하는 것이 바람직합니다.",
            "고등학교 진학을 고려한 내신 관리와 학습 기반 구축에 집중하는 것이 권장됩니다.",
            "추상적 개념 학습 시 구체적 예시에서 점차 추상화하는 단계적 접근을 적용하는 것이 효과적입니다.",
            "학습 동기를 유지하기 위해 학습 목표 설정과 자기 관리 능력을 강화하는 것이 중요합니다.",
            "학업 스트레스 관리와 정서적 안정에도 충분한 관심을 기울이는 것이 바람직합니다.",
        ],
        "curriculum_context": "자유학기제를 포함한 중학교 교육과정에서 교과 학습의 깊이가 심화됩니다. 수학의 방정식·함수, 영어의 문법·독해, 국어의 문학·비문학 분석 등 추상적 사고력이 본격적으로 요구됩니다. 고입 또는 특목고 준비를 위한 전략적 학습 설계가 필요한 시기입니다.",
    },
    "기타": {
        "label": "기타",
        "characteristics": [
            "개별 학습자의 발달 수준과 교육적 맥락에 따른 맞춤형 접근이 필요한 것으로 분석됩니다.",
            "인지적 성숙 수준과 현재 학습 환경을 종합적으로 고려하여 전략을 수립하는 것이 바람직합니다.",
        ],
        "recommendations": [
            "인지 프로필의 강점 영역을 최대한 활용한 학습 전략을 수립하는 것이 효과적입니다.",
            "약점 영역에 대해서는 보상 전략과 체계적 훈련을 병행하는 것이 권장됩니다.",
            "개인의 학습 목표와 현재 수준에 맞는 맞춤형 학습 계획을 수립하는 것이 바람직합니다.",
        ],
        "curriculum_context": "학습자의 개별 상황에 맞는 교육과정 분석이 필요합니다. 대치코드 입시전문컨설턴트와의 상담을 통해 구체적인 학습 로드맵을 수립하시기 바랍니다.",
    },
}


# ─────────────────────────────────────────────
# 2. 분석 함수
# ─────────────────────────────────────────────

def classify_score(score):
    """점수를 7등급으로 분류"""
    for low, high, label, color, percentile in SCORE_RANGES:
        if low <= score <= high:
            return label, color, percentile
    return "분류 불가", "#999", ""


def get_interpretation_level(score):
    """해석 수준 반환 (high/avg/low)"""
    if score >= 110:
        return "high"
    elif score >= 90:
        return "avg"
    else:
        return "low"


def get_age_stage(age):
    """연령대별 발달 단계 반환"""
    if isinstance(age, str):
        import re
        m = re.search(r'\d+', age)
        age = int(m.group()) if m else 10
    if age <= 8:
        return "6-8"
    elif age <= 11:
        return "9-11"
    elif age <= 14:
        return "12-14"
    elif age <= 16:
        return "15-16"
    else:
        return "17+"


def age_to_grade(age):
    """나이로부터 학년과 학습 발달 단계를 추론"""
    if age <= 6:
        return "유치원", "유치원"
    elif age <= 8:
        return f"초{age - 6}", "초등저"
    elif age <= 10:
        return f"초{age - 6}", "초등중"
    elif age <= 12:
        return f"초{age - 6}", "초등고"
    elif age <= 15:
        return f"중{age - 12}", "중학교"
    else:
        return "기타", "기타"


def get_grade_stage(grade):
    """학년을 학습 발달 단계 키로 변환"""
    if grade == "유치원":
        return "유치원"
    elif grade in ("초1", "초2"):
        return "초등저"
    elif grade in ("초3", "초4"):
        return "초등중"
    elif grade in ("초5", "초6"):
        return "초등고"
    elif grade in ("중1", "중2", "중3"):
        return "중학교"
    else:
        return "기타"


def generate_learning_environment(scores, profile):
    """맞춤 학습환경 추천 분석"""
    mean = profile["mean"]

    environments = [
        {"name": "1:1 개인 맞춤 수업", "desc": "전담 교사가 학습자의 인지 프로필에 맞춰 개별 커리큘럼을 설계하는 환경", "stars": 2, "reasons": []},
        {"name": "소그룹 수업 (2~4명)", "desc": "소수 정예 환경에서 개별 피드백과 또래 상호작용을 병행하는 환경", "stars": 2, "reasons": []},
        {"name": "강의식 수업 (10명 이상)", "desc": "체계적 커리큘럼에 따른 일제식 강의 환경", "stars": 2, "reasons": []},
        {"name": "토론·하브루타식 수업", "desc": "질문과 토론을 통해 사고력을 심화하는 대화 중심 학습 환경", "stars": 2, "reasons": []},
        {"name": "실험·프로젝트 기반 학습", "desc": "직접 관찰, 실험, 만들기 등 체험 중심의 탐구 학습 환경", "stars": 2, "reasons": []},
        {"name": "자기주도 학습", "desc": "학습자가 스스로 계획하고 실행하는 자율적 학습 환경", "stars": 2, "reasons": []},
    ]

    # WMI 낮음: 1:1 또는 소그룹 권고
    if scores["WMI"] < 90:
        environments[0]["stars"] = 3
        environments[0]["reasons"].append("작업기억(WMI)이 낮아 개별 맞춤 지도가 효과적인 것으로 분석됩니다")
        environments[1]["stars"] = 3
        environments[1]["reasons"].append("소규모 환경에서 주의집중 유지에 유리한 것으로 판단됩니다")
        environments[2]["stars"] = 1
        environments[2]["reasons"].append("다량의 정보를 동시 처리해야 하는 강의식 수업은 부담이 될 수 있습니다")
        environments[5]["stars"] = 1
        environments[5]["reasons"].append("자기주도 학습 시 과제 관리에 어려움이 예상됩니다")

    # PSI 낮음: 자기 속도 학습
    if scores["PSI"] < 90:
        environments[0]["stars"] = max(environments[0]["stars"], 3)
        environments[0]["reasons"].append("개인 속도에 맞춘 진도 조절이 가능한 환경이 적합합니다")
        environments[2]["stars"] = min(environments[2]["stars"], 1)
        environments[2]["reasons"].append("수업 속도를 따라가기 어려울 수 있는 것으로 사료됩니다")
        if environments[5]["stars"] >= 2:
            environments[5]["stars"] = max(environments[5]["stars"], 2)
            environments[5]["reasons"].append("자기 속도로 학습할 수 있어 처리속도 부담이 경감됩니다")

    # VCI 높음 + FRI 높음: 토론식 적합
    if scores["VCI"] >= 110 and scores["FRI"] >= 110:
        environments[3]["stars"] = 3
        environments[3]["reasons"].append("언어이해(VCI)와 유동추론(FRI)이 모두 우수하여 토론·하브루타식 수업에 적합한 것으로 분석됩니다")

    # VSI 높음: 프로젝트 기반 적합
    if scores["VSI"] >= 110:
        environments[4]["stars"] = 3
        environments[4]["reasons"].append("시공간(VSI) 능력이 우수하여 실험·프로젝트 기반 학습에 적합한 것으로 판단됩니다")

    # 전체 높음(120+): 영재원/심화 추천
    if mean >= 120:
        environments.append({
            "name": "영재원·심화 프로그램",
            "desc": "상위 수준의 학습자를 대상으로 한 심화·확장 학습 프로그램",
            "stars": 3,
            "reasons": ["전반적 인지 능력이 우수(평균 {:.0f}점)하여 심화 프로그램에 적합한 것으로 분석됩니다".format(mean)],
        })
        environments[3]["stars"] = max(environments[3]["stars"], 3)
        if not environments[3]["reasons"] or "토론" not in environments[3]["reasons"][0]:
            environments[3]["reasons"].append("높은 인지 능력을 활용한 토론·탐구 활동이 효과적입니다")
        environments[5]["stars"] = max(environments[5]["stars"], 3)
        environments[5]["reasons"].append("높은 인지 능력으로 자기주도 학습이 효과적인 것으로 판단됩니다")

    # 전체 평균 이하: 기초 보강 소규모
    if mean < 90:
        environments[0]["stars"] = 3
        environments[0]["reasons"].append("기초 보강이 필요하여 1:1 맞춤 지도가 효과적인 것으로 분석됩니다")
        environments[1]["stars"] = 3
        environments[1]["reasons"].append("소규모 환경에서 기초부터 체계적 보강이 가능합니다")
        environments[2]["stars"] = 1
        environments[2]["reasons"].append("강의식 수업에서 이해도 격차가 발생할 우려가 있습니다")

    return environments


def analyze_profile(scores):
    """프로필 패턴 분석"""
    values = [scores[k] for k in INDEX_ORDER]
    mean_score = sum(values) / len(values)
    max_score = max(values)
    min_score = min(values)
    score_range = max_score - min_score

    strengths = []
    weaknesses = []

    for key in INDEX_ORDER:
        s = scores[key]
        if s >= mean_score + 10:
            strengths.append(key)
        elif s <= mean_score - 10:
            weaknesses.append(key)

    if not strengths:
        best = max(INDEX_ORDER, key=lambda k: scores[k])
        strengths.append(best)
    if not weaknesses:
        worst = min(INDEX_ORDER, key=lambda k: scores[k])
        weaknesses.append(worst)

    significant_diffs = []
    for i, k1 in enumerate(INDEX_ORDER):
        for k2 in INDEX_ORDER[i + 1:]:
            diff = abs(scores[k1] - scores[k2])
            if diff >= 15:
                higher = k1 if scores[k1] > scores[k2] else k2
                lower = k2 if higher == k1 else k1
                significant_diffs.append((higher, lower, diff))

    flat_profile = score_range <= 10
    uneven_profile = score_range >= 23

    return {
        "mean": mean_score,
        "max": max_score,
        "min": min_score,
        "range": score_range,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "significant_diffs": significant_diffs,
        "flat": flat_profile,
        "uneven": uneven_profile,
    }


# ─────────────────────────────────────────────
# 3. SVG 차트 생성
# ─────────────────────────────────────────────

def generate_bar_chart_svg(scores):
    """SVG 바 차트 생성"""
    width = 700
    height = 380
    margin_left = 100
    margin_right = 30
    margin_top = 40
    margin_bottom = 60
    chart_w = width - margin_left - margin_right
    chart_h = height - margin_top - margin_bottom
    bar_gap = 18
    n = len(INDEX_ORDER)
    bar_h = (chart_h - bar_gap * (n + 1)) / n

    min_val = 40
    max_val = 160

    svg = f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:{width}px;height:auto;">\n'
    svg += '<defs><linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">'
    svg += '<stop offset="0%" stop-color="#f8f9fa"/><stop offset="100%" stop-color="#e9ecef"/>'
    svg += '</linearGradient></defs>\n'
    svg += f'<rect width="{width}" height="{height}" fill="url(#bgGrad)" rx="12"/>\n'

    # Grid lines and labels
    for val in [40, 60, 70, 80, 90, 100, 110, 120, 130, 160]:
        x = margin_left + (val - min_val) / (max_val - min_val) * chart_w
        svg += f'<line x1="{x}" y1="{margin_top}" x2="{x}" y2="{margin_top + chart_h}" stroke="#dee2e6" stroke-width="1" stroke-dasharray="4,4"/>\n'
        svg += f'<text x="{x}" y="{margin_top + chart_h + 20}" text-anchor="middle" fill="#6c757d" font-size="11" font-family="sans-serif">{val}</text>\n'

    # Average reference line
    x100 = margin_left + (100 - min_val) / (max_val - min_val) * chart_w
    svg += f'<line x1="{x100}" y1="{margin_top - 5}" x2="{x100}" y2="{margin_top + chart_h + 5}" stroke="#495057" stroke-width="2"/>\n'
    svg += f'<text x="{x100}" y="{margin_top - 10}" text-anchor="middle" fill="#495057" font-size="12" font-weight="bold" font-family="sans-serif">평균(100)</text>\n'

    # Bars
    for i, key in enumerate(INDEX_ORDER):
        val = scores[key]
        label, color, _ = classify_score(val)
        y = margin_top + bar_gap + i * (bar_h + bar_gap)
        bar_width = (val - min_val) / (max_val - min_val) * chart_w

        # Label
        svg += f'<text x="{margin_left - 10}" y="{y + bar_h / 2 + 5}" text-anchor="end" fill="#212529" font-size="13" font-weight="bold" font-family="sans-serif">{key}</text>\n'

        # Bar shadow
        svg += f'<rect x="{margin_left + 2}" y="{y + 2}" width="{bar_width}" height="{bar_h}" fill="rgba(0,0,0,0.1)" rx="6"/>\n'

        # Bar
        svg += f'<rect x="{margin_left}" y="{y}" width="{bar_width}" height="{bar_h}" fill="{INDEX_COLORS[key]}" rx="6" opacity="0.9"/>\n'

        # Value text
        txt_x = margin_left + bar_width + 8
        svg += f'<text x="{txt_x}" y="{y + bar_h / 2 + 5}" fill="#212529" font-size="13" font-weight="bold" font-family="sans-serif">{val} ({label})</text>\n'

    # X-axis label
    svg += f'<text x="{margin_left + chart_w / 2}" y="{height - 5}" text-anchor="middle" fill="#6c757d" font-size="12" font-family="sans-serif">표준 점수</text>\n'

    svg += '</svg>'
    return svg


def generate_radar_chart_svg(scores):
    """SVG 레이더(오각형) 차트 생성"""
    size = 420
    cx, cy = size / 2, size / 2 + 10
    max_r = 160
    radius = 160

    svg = f'<svg viewBox="0 0 {size} {size + 20}" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:{size}px;height:auto;">\n'
    svg += f'<rect width="{size}" height="{size + 20}" fill="#f8f9fa" rx="12"/>\n'

    angles = []
    for i in range(5):
        a = -90 + i * 72
        angles.append(math.radians(a))

    # Concentric pentagons (grid)
    for level in [40, 70, 100, 130, 160]:
        r = (level / max_r) * radius
        points = []
        for a in angles:
            px = cx + r * math.cos(a)
            py = cy + r * math.sin(a)
            points.append(f"{px:.1f},{py:.1f}")
        color = "#dee2e6" if level != 100 else "#adb5bd"
        sw = "1" if level != 100 else "1.5"
        svg += f'<polygon points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="{sw}"/>\n'
        # Level label
        lx = cx + r * math.cos(angles[0]) + 5
        ly = cy + r * math.sin(angles[0]) - 5
        svg += f'<text x="{lx}" y="{ly}" fill="#868e96" font-size="10" font-family="sans-serif">{level}</text>\n'

    # Axes
    for a in angles:
        ex = cx + radius * math.cos(a)
        ey = cy + radius * math.sin(a)
        svg += f'<line x1="{cx}" y1="{cy}" x2="{ex}" y2="{ey}" stroke="#dee2e6" stroke-width="1"/>\n'

    # Data polygon
    data_points = []
    for i, key in enumerate(INDEX_ORDER):
        val = scores[key]
        r = (val / max_r) * radius
        px = cx + r * math.cos(angles[i])
        py = cy + r * math.sin(angles[i])
        data_points.append((px, py, key, val))

    pts_str = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in data_points)
    svg += f'<polygon points="{pts_str}" fill="rgba(74,144,217,0.25)" stroke="#4a90d9" stroke-width="2.5"/>\n'

    # Data points and labels
    for px, py, key, val in data_points:
        svg += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{INDEX_COLORS[key]}" stroke="white" stroke-width="2"/>\n'
        # Label position
        lx = cx + (radius + 25) * math.cos(angles[INDEX_ORDER.index(key)])
        ly = cy + (radius + 25) * math.sin(angles[INDEX_ORDER.index(key)])
        anchor = "middle"
        if lx < cx - 10:
            anchor = "end"
        elif lx > cx + 10:
            anchor = "start"
        svg += f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" fill="#212529" font-size="12" font-weight="bold" font-family="sans-serif">{key}\n'
        svg += f'<tspan x="{lx:.1f}" dy="14" font-size="11" font-weight="normal" fill="#495057">({INDEX_NAMES[key]})</tspan>\n'
        svg += f'<tspan x="{lx:.1f}" dy="14" font-size="12" font-weight="bold" fill="{INDEX_COLORS[key]}">{val}</tspan></text>\n'

    svg += '</svg>'
    return svg


# ─────────────────────────────────────────────
# 4. HTML 리포트 생성
# ─────────────────────────────────────────────

def generate_html_report(name, age, grade, scores, test_date=None):
    """전체 HTML 리포트 생성"""
    profile = analyze_profile(scores)
    age_key = get_age_stage(age)
    grade_key = get_grade_stage(grade)
    grade_info = GRADE_STAGES[grade_key]
    today = datetime.date.today().strftime("%Y년 %m월 %d일")
    display_name = html_module.escape(name) if name else "미기재"
    display_grade = html_module.escape(grade) if grade else "미기재"
    display_test_date = html_module.escape(test_date) if test_date else today

    bar_svg = generate_bar_chart_svg(scores)
    radar_svg = generate_radar_chart_svg(scores)

    # ── CSS ──
    css = """
    :root {
        --primary: #1a365d;
        --accent: #c9a84c;
        --accent2: #2ecc71;
        --warn: #e67e22;
        --danger: #e74c3c;
        --bg: #f0f2f5;
        --card: #ffffff;
        --text: #1a365d;
        --text-light: #6c757d;
        --border: #e0e0e0;
    }
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
        font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
        background: var(--bg);
        color: var(--text);
        line-height: 1.7;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
    }
    .container {
        max-width: 900px;
        margin: 0 auto;
        padding: 20px;
    }
    .header {
        background: linear-gradient(135deg, #0a1628, #1a365d, #1e3a5f);
        color: white;
        padding: 50px 40px;
        border-radius: 16px;
        margin-bottom: 30px;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.15);
    }
    .header .brand-en {
        font-size: 13px;
        letter-spacing: 6px;
        color: #c9a84c;
        text-transform: uppercase;
        margin-bottom: 2px;
    }
    .header .brand-kr {
        font-size: 14px;
        color: #c9a84c;
        margin-bottom: 16px;
    }
    .header h1 {
        font-size: 28px;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
    }
    .header .subtitle {
        font-size: 15px;
        opacity: 0.85;
        margin-bottom: 20px;
    }
    .header .info-row {
        display: flex;
        justify-content: center;
        gap: 40px;
        margin-top: 20px;
        font-size: 14px;
    }
    .header .info-item {
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .header .info-label {
        opacity: 0.7;
    }
    .section {
        background: var(--card);
        border-radius: 14px;
        padding: 36px;
        margin-bottom: 24px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        border: 1px solid var(--border);
    }
    .section-title {
        font-size: 20px;
        font-weight: 700;
        color: var(--primary);
        margin-bottom: 6px;
        padding-bottom: 12px;
        border-bottom: 3px solid #c9a84c;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .section-num {
        background: #c9a84c;
        color: white;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 14px;
        font-weight: 700;
        flex-shrink: 0;
    }
    .section-desc {
        color: var(--text-light);
        font-size: 14px;
        margin-bottom: 24px;
        margin-top: 8px;
    }
    .charts-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 24px;
        align-items: start;
    }
    .chart-box {
        text-align: center;
    }
    .chart-box h3 {
        font-size: 15px;
        margin-bottom: 12px;
        color: var(--primary);
    }
    .score-table {
        width: 100%;
        border-collapse: collapse;
        margin: 16px 0;
        font-size: 14px;
    }
    .score-table th {
        background: #f1f3f5;
        padding: 12px 16px;
        text-align: left;
        font-weight: 600;
        border-bottom: 2px solid var(--border);
    }
    .score-table td {
        padding: 11px 16px;
        border-bottom: 1px solid #f1f3f5;
    }
    .score-table tr:hover td {
        background: #f8f9fa;
    }
    .score-badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        color: white;
    }
    .index-detail {
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 18px;
        background: #fdfdfe;
    }
    .index-detail h3 {
        font-size: 16px;
        margin-bottom: 4px;
    }
    .index-detail .score-line {
        font-size: 22px;
        font-weight: 700;
        margin: 8px 0;
    }
    .index-detail .desc {
        font-size: 13px;
        color: var(--text-light);
        margin-bottom: 12px;
        line-height: 1.6;
    }
    .index-detail .interp {
        font-size: 14px;
        line-height: 1.7;
        padding: 14px 18px;
        border-radius: 8px;
        background: #f8f9fa;
    }
    .strength-weakness {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 20px;
        margin: 16px 0;
    }
    .sw-box {
        border-radius: 12px;
        padding: 22px;
    }
    .sw-box.strength {
        background: #e8f5e9;
        border: 1px solid #a5d6a7;
    }
    .sw-box.weakness {
        background: #fff3e0;
        border: 1px solid #ffcc80;
    }
    .sw-box h4 {
        font-size: 15px;
        margin-bottom: 10px;
    }
    .sw-box ul {
        list-style: none;
        padding: 0;
    }
    .sw-box ul li {
        padding: 5px 0;
        font-size: 14px;
    }
    .diff-item {
        background: #fff8e1;
        border: 1px solid #ffe082;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 8px 0;
        font-size: 14px;
    }
    .subject-section {
        margin-bottom: 16px;
    }
    .subject-header {
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 16px;
        padding: 12px 20px;
        border-radius: 10px;
        color: white;
    }
    .subject-header.korean { background: linear-gradient(135deg, #667eea, #764ba2); }
    .subject-header.math { background: linear-gradient(135deg, #f093fb, #f5576c); }
    .subject-header.english { background: linear-gradient(135deg, #4facfe, #00f2fe); color: #1a1a2e; }
    .strategy-group {
        margin-bottom: 14px;
        padding: 16px 20px;
        border-radius: 10px;
        background: #fafbfc;
        border: 1px solid #eee;
    }
    .strategy-group h4 {
        font-size: 14px;
        font-weight: 600;
        margin-bottom: 10px;
        color: var(--primary);
    }
    .strategy-group .index-tag {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
        color: white;
        margin-right: 6px;
        vertical-align: middle;
    }
    .strategy-group ul {
        margin: 0;
        padding-left: 22px;
    }
    .strategy-group ul li {
        font-size: 13.5px;
        padding: 4px 0;
        line-height: 1.6;
    }
    .program-card {
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 22px;
        margin-bottom: 16px;
        background: #fdfdfe;
    }
    .program-card h4 {
        font-size: 16px;
        margin-bottom: 14px;
        color: var(--primary);
    }
    .activity-item {
        display: grid;
        grid-template-columns: 140px 1fr 100px;
        gap: 12px;
        padding: 10px 0;
        border-bottom: 1px solid #f1f3f5;
        font-size: 13.5px;
        align-items: start;
    }
    .activity-item:last-child {
        border-bottom: none;
    }
    .activity-name {
        font-weight: 600;
        color: var(--accent);
    }
    .activity-freq {
        text-align: right;
        color: var(--text-light);
        font-size: 12px;
        white-space: nowrap;
    }
    .age-box {
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 24px;
        background: #fdfdfe;
    }
    .age-box h3 {
        font-size: 17px;
        margin-bottom: 16px;
        color: var(--primary);
    }
    .age-box h4 {
        font-size: 14px;
        font-weight: 600;
        margin: 14px 0 8px;
        color: var(--text);
    }
    .age-box ul {
        padding-left: 22px;
        margin: 0;
    }
    .age-box ul li {
        font-size: 13.5px;
        padding: 4px 0;
        line-height: 1.6;
    }
    .guide-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 20px;
    }
    .guide-box {
        border-radius: 12px;
        padding: 24px;
    }
    .guide-box.parent {
        background: #e3f2fd;
        border: 1px solid #90caf9;
    }
    .guide-box.teacher {
        background: #f3e5f5;
        border: 1px solid #ce93d8;
    }
    .guide-box h4 {
        font-size: 15px;
        margin-bottom: 12px;
    }
    .guide-box ul {
        padding-left: 20px;
        margin: 0;
    }
    .guide-box ul li {
        font-size: 13.5px;
        padding: 4px 0;
        line-height: 1.6;
    }
    .summary-box {
        background: linear-gradient(135deg, #f5f7fa, #e8eef7);
        border-radius: 14px;
        padding: 30px;
        margin-top: 10px;
    }
    .summary-box h3 {
        font-size: 17px;
        margin-bottom: 16px;
    }
    .summary-box ul {
        padding-left: 22px;
    }
    .summary-box ul li {
        font-size: 14px;
        padding: 5px 0;
        line-height: 1.7;
    }
    .footer {
        text-align: center;
        padding: 30px;
        color: var(--text-light);
        font-size: 12px;
        line-height: 1.8;
    }
    .disclaimer {
        background: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 10px;
        padding: 18px 22px;
        margin: 20px 0;
        font-size: 13px;
        line-height: 1.7;
        color: #856404;
    }
    @media (max-width: 768px) {
        .charts-grid, .strength-weakness, .guide-grid {
            grid-template-columns: 1fr;
        }
        .activity-item {
            grid-template-columns: 1fr;
            gap: 4px;
        }
        .activity-freq { text-align: left; }
        .header { padding: 30px 20px; }
        .header .info-row { flex-direction: column; gap: 10px; }
        .section { padding: 24px; }
    }
    @media print {
        body { background: white; }
        .container { max-width: 100%; padding: 0; }
        .section { break-inside: avoid; box-shadow: none; border: 1px solid #ddd; }
        .header { break-after: avoid; }
    }
    """

    # Start building HTML
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>대치코드 WISC-V 인지학습 프로필 분석 리포트 - {display_name}</title>
<style>{css}</style>
</head>
<body>
<div class="container">
"""

    # ── Section: Header ──
    html += f"""
<div class="header">
    <div class="brand-en">DAECHI CODE</div>
    <div class="brand-kr">대치코드</div>
    <h1>WISC-V 인지학습 프로필 분석 리포트</h1>
    <div class="subtitle">Cognitive-Academic Profile Analysis Report</div>
    <div class="info-row">
        <div class="info-item"><span class="info-label">이름</span> <strong>{display_name}</strong></div>
        <div class="info-item"><span class="info-label">연령</span> <strong>{age}세</strong></div>
        <div class="info-item"><span class="info-label">학년</span> <strong>{display_grade}</strong></div>
        <div class="info-item"><span class="info-label">검사일</span> <strong>{display_test_date}</strong></div>
        <div class="info-item"><span class="info-label">분석일</span> <strong>{today}</strong></div>
    </div>
</div>
"""

    # ── Section 1: 인지 프로필 요약 ──
    html += f"""
<div class="section">
    <div class="section-title"><span class="section-num">1</span> 인지 프로필 요약</div>
    <div class="section-desc">WISC-V 검사 결과에 기반한 귀 자녀의 인지 프로필 요약입니다.</div>
    <div class="disclaimer">
        <strong>안내:</strong> 본 리포트는 대치코드의 WISC-V 인지학습 분석 시스템에 의해 생성되었으며,
        임상심리전문가의 검사 결과를 기반으로 학습전략을 제안합니다.
        보다 구체적인 학습 로드맵은 대치코드 입시전문컨설턴트와의 상담을 통해 수립하시기 바랍니다.
    </div>
    <table class="score-table">
        <thead>
            <tr><th>지표</th><th>영문 약어</th><th>점수</th><th>분류</th><th>백분위 범위</th></tr>
        </thead>
        <tbody>
"""
    for key in INDEX_ORDER:
        val = scores[key]
        label, color, pct = classify_score(val)
        html += f"""            <tr>
                <td><strong>{INDEX_NAMES[key]}</strong></td>
                <td>{key}</td>
                <td style="font-weight:700;font-size:16px;">{val}</td>
                <td><span class="score-badge" style="background:{color}">{label}</span></td>
                <td>{pct}</td>
            </tr>\n"""

    # 한줄 총평 생성
    _mean = profile['mean']
    if _mean >= 120:
        _one_line = "전반적으로 우수한 인지 능력을 보유하고 있는 것으로 분석됩니다."
    elif _mean >= 110:
        _one_line = "평균 이상의 양호한 인지 능력을 보유하고 있는 것으로 분석됩니다."
    elif _mean >= 90:
        _one_line = "전반적으로 평균 수준의 인지 능력을 보이고 있는 것으로 분석됩니다."
    elif _mean >= 80:
        _one_line = "평균 하 수준의 인지 능력으로, 체계적 학습 지원이 필요한 것으로 사료됩니다."
    else:
        _one_line = "전반적으로 낮은 인지 능력 수준으로, 집중적인 학습 지원이 필요한 것으로 사료됩니다."

    html += f"""        </tbody>
    </table>
    <p style="font-size:13px;color:var(--text-light);margin-top:8px;">
        평균 점수: <strong>{profile['mean']:.1f}</strong> | 점수 범위: <strong>{profile['min']}~{profile['max']}</strong> (편차: {profile['range']}점)
    </p>
    <p style="font-size:14px;margin-top:12px;padding:12px 16px;background:#f8f9fa;border-left:4px solid #c9a84c;border-radius:4px;">
        <strong>총평:</strong> {_one_line}
    </p>
</div>
"""

    # ── Section 2: 점수 프로필 차트 ──
    html += f"""
<div class="section">
    <div class="section-title"><span class="section-num">2</span> 점수 프로필 차트</div>
    <div class="section-desc">5개 인지 지표 점수의 시각적 비교입니다. 표준 점수 100이 평균이며, 15점이 1 표준편차에 해당합니다.</div>
    <div class="charts-grid">
        <div class="chart-box">
            <h3>지표 점수 비교 (바 차트)</h3>
            {bar_svg}
        </div>
        <div class="chart-box">
            <h3>인지 프로필 (레이더 차트)</h3>
            {radar_svg}
        </div>
    </div>
</div>
"""

    # ── Section 3: 지표별 상세 해석 ──
    html += """
<div class="section">
    <div class="section-title"><span class="section-num">3</span> 지표별 상세 해석</div>
    <div class="section-desc">각 인지 지표의 의미와 귀 자녀의 현재 수준에 대한 분석 소견입니다.</div>
"""
    for key in INDEX_ORDER:
        val = scores[key]
        label, color, pct = classify_score(val)
        level = get_interpretation_level(val)
        info = INDEX_DESCRIPTIONS[key]
        interp_text = info[level]

        html += f"""
    <div class="index-detail">
        <h3 style="color:{INDEX_COLORS[key]}">{info['full']}</h3>
        <div class="desc">{info['desc']}</div>
        <div class="score-line" style="color:{color}">{val}점 — <span class="score-badge" style="background:{color}">{label}</span> <span style="font-size:13px;font-weight:400;color:var(--text-light)">({pct})</span></div>
        <div class="interp">{interp_text}</div>
    </div>
"""
    html += "</div>\n"

    # ── Section 4: 종합 프로필 분석 ──
    html += """
<div class="section">
    <div class="section-title"><span class="section-num">4</span> 인지 강약점 분석</div>
    <div class="section-desc">인지 지표 간의 상대적 강점과 약점, 유의미한 차이에 대한 분석 소견입니다.</div>
"""

    # 프로필 특성
    if profile["flat"]:
        html += '<p style="margin-bottom:16px;font-size:14px;">전반적으로 <strong>균일한 인지 프로필</strong>을 보이는 것으로 분석됩니다. 지표 간 편차가 {}점으로 작아, 인지 능력이 비교적 고르게 발달되어 있는 것으로 판단됩니다.</p>\n'.format(profile["range"])
    elif profile["uneven"]:
        html += '<p style="margin-bottom:16px;font-size:14px;">지표 간 <strong>상당한 편차</strong>가 관찰됩니다({}점 차이). 인지 능력의 영역별 발달 수준에 뚜렷한 차이가 있는 것으로 분석되며, 강점을 활용하고 약점을 보완하는 맞춤형 전략의 수립이 특히 중요한 것으로 사료됩니다.</p>\n'.format(profile["range"])
    else:
        html += '<p style="margin-bottom:16px;font-size:14px;">지표 간 <strong>적절한 수준의 편차</strong>를 보이고 있는 것으로 분석됩니다({}점 차이). 영역별 특성을 고려한 차별화된 학습 전략이 효과적인 것으로 판단됩니다.</p>\n'.format(profile["range"])

    html += '<div class="strength-weakness">\n'
    # Strengths
    html += '<div class="sw-box strength"><h4>상대적 강점 영역</h4><ul>\n'
    for key in profile["strengths"]:
        label, color, _ = classify_score(scores[key])
        html += f'<li><strong style="color:{INDEX_COLORS[key]}">{key}({INDEX_NAMES[key]})</strong>: {scores[key]}점 ({label})</li>\n'
    html += '</ul></div>\n'
    # Weaknesses
    html += '<div class="sw-box weakness"><h4>상대적 약점 영역</h4><ul>\n'
    for key in profile["weaknesses"]:
        label, color, _ = classify_score(scores[key])
        html += f'<li><strong style="color:{INDEX_COLORS[key]}">{key}({INDEX_NAMES[key]})</strong>: {scores[key]}점 ({label})</li>\n'
    html += '</ul></div>\n</div>\n'

    # Significant differences
    if profile["significant_diffs"]:
        html += '<h4 style="margin:18px 0 10px;font-size:15px;">유의미한 지표 간 차이</h4>\n'
        for higher, lower, diff in profile["significant_diffs"]:
            html += f'<div class="diff-item"><strong>{higher}({INDEX_NAMES[higher]})</strong> {scores[higher]}점 vs <strong>{lower}({INDEX_NAMES[lower]})</strong> {scores[lower]}점 — <strong>{diff}점 차이</strong> (유의미한 차이로, 학습에서 이 영역들 간의 불균형을 고려한 전략이 필요합니다)</div>\n'

    html += "</div>\n"

    # ── Sections 5, 6, 7: 과목별 학습전략 ──
    subject_info = [
        ("국어", "korean", 5),
        ("수학", "math", 6),
        ("영어", "english", 7),
    ]

    for subj_name, subj_class, sec_num in subject_info:
        html += f"""
<div class="section">
    <div class="section-title"><span class="section-num">{sec_num}</span> {subj_name} 학습전략</div>
    <div class="section-desc">귀 자녀의 인지 프로필을 분석한 결과, {subj_name} 과목에서 다음과 같은 학습전략이 효과적인 것으로 사료됩니다.</div>
    <div class="subject-header {subj_class}">{subj_name} 과목 — 인지 프로필 기반 학습전략</div>
"""
        for key in INDEX_ORDER:
            val = scores[key]
            level = "high" if val >= 100 else "low"
            label_text = "강점 활용 전략" if level == "high" else "보완 및 지원 전략"
            strategies = SUBJECT_STRATEGIES[subj_name][key][level]
            _, color, _ = classify_score(val)

            html += f"""    <div class="strategy-group">
        <h4><span class="index-tag" style="background:{INDEX_COLORS[key]}">{key}</span> {INDEX_NAMES[key]} ({val}점) — {label_text}</h4>
        <ul>
"""
            for strat in strategies:
                html += f"            <li>{strat}</li>\n"
            html += "        </ul>\n    </div>\n"

        html += "</div>\n"

    # ── Section 8: 약점 강화 프로그램 ──
    html += """
<div class="section">
    <div class="section-title"><span class="section-num">8</span> 인지 강화 훈련 프로그램</div>
    <div class="section-desc">상대적 약점 영역을 체계적으로 강화하기 위한 구체적인 훈련 프로그램을 제안합니다.</div>
"""
    for key in profile["weaknesses"]:
        prog = WEAKNESS_PROGRAMS[key]
        html += f"""    <div class="program-card">
        <h4 style="color:{INDEX_COLORS[key]}">{prog['title']} ({key}: {scores[key]}점)</h4>
"""
        for act in prog["activities"]:
            html += f"""        <div class="activity-item">
            <div class="activity-name">{act['name']}</div>
            <div>{act['desc']}</div>
            <div class="activity-freq">{act['freq']}</div>
        </div>
"""
        html += "    </div>\n"

    # Also show programs for any index below 90, even if not in weaknesses list
    below_90 = [k for k in INDEX_ORDER if scores[k] < 90 and k not in profile["weaknesses"]]
    if below_90:
        html += '<h4 style="margin:20px 0 12px;font-size:15px;">추가 보완 영역 (평균 하 이하 지표)</h4>\n'
        for key in below_90:
            prog = WEAKNESS_PROGRAMS[key]
            html += f"""    <div class="program-card">
        <h4 style="color:{INDEX_COLORS[key]}">{prog['title']} ({key}: {scores[key]}점)</h4>
"""
            for act in prog["activities"]:
                html += f"""        <div class="activity-item">
            <div class="activity-name">{act['name']}</div>
            <div>{act['desc']}</div>
            <div class="activity-freq">{act['freq']}</div>
        </div>
"""
            html += "    </div>\n"

    html += "</div>\n"

    # ── Section 9: 학년별 학습 발달 가이드 ──
    html += f"""
<div class="section">
    <div class="section-title"><span class="section-num">9</span> 학년별 학습 발달 가이드</div>
    <div class="section-desc">현재 학년 단계에 따른 발달 특성과 한국 교육과정 맥락에서의 학습 지도 소견입니다.</div>
    <div class="age-box">
        <h3>{grade_info['label']} — {display_grade} ({age}세)</h3>
        <h4>발달 특성</h4>
        <ul>
"""
    for char in grade_info["characteristics"]:
        html += f"            <li>{char}</li>\n"
    html += """        </ul>
        <h4>학습 지도 권고사항</h4>
        <ul>
"""
    for rec in grade_info["recommendations"]:
        html += f"            <li>{rec}</li>\n"
    html += f"""        </ul>
        <div style="margin-top:16px;padding:14px 18px;background:#f0f4f8;border-radius:8px;border-left:4px solid #c9a84c;font-size:13.5px;line-height:1.7;">
            <strong>교육과정 맥락:</strong> {grade_info['curriculum_context']}
        </div>
    </div>
</div>
"""

    # ── Section 10: 학부모 코칭 가이드 ──
    parent_tips = generate_parent_coaching_tips(scores, profile, grade_key)

    html += """
<div class="section">
    <div class="section-title"><span class="section-num">10</span> 학부모 코칭 가이드</div>
    <div class="section-desc">귀 자녀의 인지적 특성을 고려하여 가정에서 실천하실 수 있는 코칭 방안입니다.</div>
    <div class="guide-box parent" style="background:#e8eef7;border:1px solid #b8c9e0;">
        <h4 style="color:#1a365d;">가정 내 코칭 가이드</h4>
        <ul>
"""
    for tip in parent_tips:
        html += f"            <li>{tip}</li>\n"
    html += """        </ul>
    </div>
</div>
"""

    # ── Section 11: 맞춤 학습환경 추천 ──
    env_list = generate_learning_environment(scores, profile)
    star_display = {3: "★★★", 2: "★★☆", 1: "★☆☆"}

    html += """
<div class="section">
    <div class="section-title"><span class="section-num">11</span> 맞춤 학습환경 추천</div>
    <div class="section-desc">귀 자녀의 인지 프로필 점수 조합에 따라 분석한 학습환경별 적합도입니다.</div>
"""
    for env in env_list:
        stars_str = star_display.get(env["stars"], "★★☆")
        star_color = "#c9a84c" if env["stars"] == 3 else ("#888" if env["stars"] == 1 else "#b8860b")
        border_color = "#c9a84c" if env["stars"] == 3 else ("#e0e0e0" if env["stars"] == 1 else "#d4c088")
        html += f"""    <div style="border:1px solid {border_color};border-radius:12px;padding:18px 22px;margin-bottom:14px;background:#fdfdfe;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
            <h4 style="font-size:15px;margin:0;color:#1a365d;">{env['name']}</h4>
            <span style="font-size:18px;color:{star_color};letter-spacing:2px;">{stars_str}</span>
        </div>
        <p style="font-size:13px;color:#6c757d;margin-bottom:8px;">{env['desc']}</p>
"""
        if env["reasons"]:
            html += '        <ul style="margin:0;padding-left:20px;">\n'
            for reason in env["reasons"]:
                html += f'            <li style="font-size:13px;padding:2px 0;line-height:1.6;">{reason}</li>\n'
            html += "        </ul>\n"
        html += "    </div>\n"

    html += "</div>\n"

    # ── Section 12: 종합 소견 및 권고 ──
    summary_points = generate_summary(scores, profile, age, grade_key)
    html += """
<div class="section">
    <div class="section-title"><span class="section-num">12</span> 종합 소견 및 권고</div>
    <div class="section-desc">전체 분석 결과를 종합한 대치코드 분석 소견 및 권고사항입니다.</div>
    <div class="summary-box">
        <h3>분석 소견</h3>
        <ul>
"""
    for pt in summary_points:
        html += f"            <li>{pt}</li>\n"
    html += """        </ul>
    </div>
    <div class="disclaimer" style="margin-top:20px;">
        <strong>안내:</strong> 본 리포트의 학습전략은 WISC-V 인지 프로필에 기반한 분석 소견입니다.
        개별 아동의 정서적 특성, 학습 환경, 동기, 건강 상태 등 다양한 요인이 학습에 영향을 미칩니다.
        보다 구체적인 학습 로드맵은 대치코드 입시전문컨설턴트와의 상담을 통해 수립하시기 바랍니다.
    </div>
</div>
"""

    # ── Footer ──
    html += f"""
<div class="footer">
    대치코드 DAECHI CODE | WISC-V 인지학습 프로필 분석 리포트<br>
    본 분석 리포트는 대치코드 인지학습 분석 시스템에 의해 생성되었습니다.<br>
    &copy; 대치코드. All rights reserved.
</div>
</div>
</body>
</html>"""

    return html


# ─────────────────────────────────────────────
# 보조 생성 함수
# ─────────────────────────────────────────────

def generate_parent_coaching_tips(scores, profile, grade_key):
    """학부모 코칭 가이드 생성"""
    tips = []

    # 강점 활용
    strength_names = ", ".join(f"{k}({INDEX_NAMES[k]})" for k in profile["strengths"])
    tips.append(f"귀 자녀의 인지적 강점인 <strong>{strength_names}</strong> 영역을 학습의 주요 통로로 활용하시는 것이 바람직합니다. 강점을 통한 성공 경험이 전반적인 학습 동기를 높이는 데 효과적인 것으로 분석됩니다.")

    # 약점 지원
    weakness_names = ", ".join(f"{k}({INDEX_NAMES[k]})" for k in profile["weaknesses"])
    tips.append(f"상대적 약점인 <strong>{weakness_names}</strong> 영역에 대해서는 충분한 인내심을 갖고 지원해 주시기 바랍니다. 부족한 부분에 대한 지적보다 작은 진전에 대한 격려가 더 효과적인 것으로 사료됩니다.")

    if scores["WMI"] < 90:
        tips.append("작업기억(WMI)이 낮은 경우, 한 번에 한 가지 지시만 전달하시고, 중요한 내용은 메모로 남기는 습관을 형성해 주시는 것이 권장됩니다. 학습 시 체크리스트, 타이머 등 외부 기억 보조 도구를 활용하시는 것도 효과적입니다.")
    if scores["PSI"] < 90:
        tips.append("처리속도(PSI)가 낮은 경우, 시간적 압박 없이 자기 속도로 학습할 수 있는 환경을 조성해 주시는 것이 바람직합니다. 처리속도가 느린 것은 능력이 부족한 것이 아니라 인지적 처리 방식의 차이인 것으로 이해해 주시기 바랍니다.")
    if scores["VCI"] < 90:
        tips.append("언어이해(VCI)가 낮은 경우, 일상에서 다양한 어휘에 자연스럽게 노출될 수 있도록 하시고, 함께 책을 읽으며 대화하는 시간을 가지시는 것이 권장됩니다.")

    tips.append("가정에서의 규칙적인 학습 루틴을 수립하되, 과도한 학습량은 지양하시고 충분한 휴식과 놀이 시간을 보장해 주시는 것이 바람직합니다.")
    tips.append("학습 결과보다 과정과 노력에 초점을 맞추어 격려해 주시는 것이 귀 자녀의 학습 동기 유지에 효과적입니다.")

    if grade_key in ("유치원", "초등저", "초등중"):
        tips.append("현재 학년에서는 학업 성적보다 학습에 대한 긍정적 태도와 기본 학습 습관 형성이 더 중요한 것으로 사료됩니다.")
    if grade_key in ("초등고", "중학교"):
        tips.append("자기주도 학습 습관의 형성을 위해, 학습 계획 수립과 자기 점검을 함께 연습하시는 것이 권장됩니다.")

    tips.append("보다 구체적인 가정 내 코칭 전략은 대치코드 입시전문컨설턴트와의 상담을 통해 안내받으실 수 있습니다.")

    return tips


def generate_summary(scores, profile, age, grade_key):
    """종합 소견 생성"""
    points = []

    # 전반적 수준
    mean = profile["mean"]
    if mean >= 120:
        level_desc = "전반적으로 우수한 인지 능력"
    elif mean >= 110:
        level_desc = "평균 이상의 양호한 인지 능력"
    elif mean >= 90:
        level_desc = "전반적으로 평균 수준의 인지 능력"
    elif mean >= 80:
        level_desc = "평균 하 수준의 인지 능력으로, 체계적 학습 지원이 필요한 수준"
    else:
        level_desc = "전반적으로 낮은 인지 능력으로, 집중적인 학습 지원이 필요한 수준"
    points.append(f"전체 평균 {mean:.1f}점으로, <strong>{level_desc}</strong>을 보이고 있는 것으로 분석됩니다.")

    # 강점
    for key in profile["strengths"]:
        label, _, _ = classify_score(scores[key])
        points.append(f"<strong>{key}({INDEX_NAMES[key]}) {scores[key]}점({label})</strong>이 상대적 강점으로, 이를 학습의 주요 통로로 적극 활용하는 것이 효과적인 것으로 사료됩니다.")

    # 약점
    for key in profile["weaknesses"]:
        label, _, _ = classify_score(scores[key])
        points.append(f"<strong>{key}({INDEX_NAMES[key]}) {scores[key]}점({label})</strong>이 상대적 약점으로, 체계적인 강화 프로그램과 보상 전략을 병행하여 지원하는 것이 필요한 것으로 분석됩니다.")

    # 프로필 패턴
    if profile["uneven"]:
        points.append(f"지표 간 {profile['range']}점의 유의미한 편차가 관찰되어, <strong>영역별 차별화된 접근</strong>이 특히 중요한 것으로 판단됩니다.")

    # 학년 관련
    grade_info = GRADE_STAGES.get(grade_key, GRADE_STAGES["기타"])
    points.append(f"현재 {age}세({grade_info['label']})의 발달 특성 및 교육과정 맥락을 고려한 학습 설계가 필요한 것으로 사료됩니다.")

    # 핵심 권고
    points.append("강점 영역을 통한 학습 접근과 약점 영역의 보상 전략을 균형 있게 적용하여, 전반적인 학업 성취와 자기효능감을 높여가는 것이 바람직한 것으로 사료됩니다.")
    points.append("정기적으로(6개월~1년) 학습 전략의 효과를 점검하고, 대치코드 입시전문컨설턴트와의 상담을 통해 학습 로드맵을 조정하는 것이 권장됩니다.")

    return points


# ─────────────────────────────────────────────
# 5. 웹 서버 (입력 폼 + 리포트 생성)
# ─────────────────────────────────────────────

from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs
import threading
import json


class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

INPUT_FORM_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>대치코드 WISC-V 인지학습 분석 시스템</title>
<style>
:root {
    --primary: #1a365d;
    --accent: #c9a84c;
    --bg: #f0f2f5;
    --card: #ffffff;
    --text: #1a365d;
    --text-light: #6c757d;
    --border: #e0e0e0;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.7;
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 30px 20px;
}
.wrap {
    width: 100%;
    max-width: 640px;
}
.header {
    background: linear-gradient(135deg, #0a1628, #1a365d, #1e3a5f);
    color: white;
    padding: 40px 36px 32px;
    border-radius: 16px 16px 0 0;
    text-align: center;
}
.header .brand-en { font-size: 12px; letter-spacing: 5px; color: #c9a84c; text-transform: uppercase; margin-bottom: 2px; }
.header .brand-kr { font-size: 13px; color: #c9a84c; margin-bottom: 14px; }
.header h1 { font-size: 22px; margin-bottom: 6px; }
.header p { font-size: 13px; opacity: 0.8; }
.card {
    background: var(--card);
    padding: 36px;
    border-radius: 0 0 16px 16px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.10);
    border: 1px solid var(--border);
    border-top: none;
}
.field { margin-bottom: 20px; }
.field label {
    display: block;
    font-size: 13px;
    font-weight: 600;
    color: var(--text);
    margin-bottom: 6px;
}
.field .hint {
    font-size: 11.5px;
    color: var(--text-light);
    margin-bottom: 6px;
}
.field input[type="text"],
.field input[type="number"] {
    width: 100%;
    padding: 11px 14px;
    border: 1.5px solid var(--border);
    border-radius: 10px;
    font-size: 15px;
    font-family: inherit;
    outline: none;
    transition: border-color 0.2s;
}
.field input:focus, .field select:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(201,168,76,0.15);
}
.scores-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px 20px;
}
.scores-grid .field { margin-bottom: 0; }
.score-input-wrap {
    position: relative;
}
.score-input-wrap input {
    padding-right: 50px;
}
.score-input-wrap .badge {
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 10px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 10px;
    color: white;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.2s;
    white-space: nowrap;
}
.divider {
    height: 1px;
    background: var(--border);
    margin: 24px 0;
}
.btn {
    display: block;
    width: 100%;
    padding: 14px;
    font-size: 16px;
    font-weight: 700;
    font-family: inherit;
    color: white;
    background: linear-gradient(135deg, #1a365d, #0a1628);
    border: none;
    border-radius: 12px;
    cursor: pointer;
    transition: transform 0.1s, box-shadow 0.2s;
    box-shadow: 0 4px 14px rgba(26,54,93,0.3);
}
.btn:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(26,54,93,0.4); }
.btn:active { transform: translateY(0); }
.btn:disabled {
    background: #adb5bd;
    cursor: not-allowed;
    box-shadow: none;
    transform: none;
}
.error {
    color: #e74c3c;
    font-size: 12.5px;
    margin-top: 6px;
    display: none;
}
.preset-row {
    display: flex;
    gap: 8px;
    margin-bottom: 20px;
    flex-wrap: wrap;
}
.preset-btn {
    padding: 6px 14px;
    font-size: 12px;
    font-family: inherit;
    border: 1.5px solid var(--border);
    border-radius: 8px;
    background: white;
    cursor: pointer;
    color: var(--text);
    transition: all 0.15s;
}
.preset-btn:hover {
    border-color: var(--accent);
    background: #faf6ec;
    color: #a08930;
}
.field select {
    width: 100%;
    padding: 11px 14px;
    border: 1.5px solid var(--border);
    border-radius: 10px;
    font-size: 15px;
    font-family: inherit;
    outline: none;
    transition: border-color 0.2s;
    background: white;
    color: var(--text);
}
.spinner {
    display: none;
    width: 20px; height: 20px;
    border: 3px solid rgba(255,255,255,0.3);
    border-top: 3px solid white;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    margin: 0 auto;
}
@keyframes spin { to { transform: rotate(360deg); } }
@media (max-width: 500px) {
    .scores-grid { grid-template-columns: 1fr; }
    .header { padding: 28px 20px 22px; }
    .card { padding: 24px; }
}
</style>
</head>
<body>
<div class="wrap">
    <div class="header">
        <div class="brand-en">DAECHI CODE</div>
        <div class="brand-kr">대치코드</div>
        <h1>WISC-V 인지학습 분석 시스템</h1>
        <p>을지로 현장검사자 전용 혜택</p>
    </div>
    <form class="card" id="mainForm" method="POST" action="/generate" target="_blank">

        <div class="field">
            <label for="name">이름 (선택)</label>
            <input type="text" id="name" name="name" placeholder="이름을 입력하세요">
        </div>

        <div class="field">
            <label for="age">나이 *</label>
            <div class="hint">6~90세</div>
            <input type="number" id="age" name="age" min="6" max="90" required placeholder="예: 10">
            <div class="error" id="ageError">6~90 사이의 나이를 입력해 주세요.</div>
        </div>


        <div class="divider"></div>

        <div class="field" style="margin-bottom:10px;">
            <label>예시 데이터 불러오기</label>
            <div class="preset-row">
                <button type="button" class="preset-btn" onclick="fillPreset(105,88,115,92,78)">사례 A: 균형 발달형</button>
                <button type="button" class="preset-btn" onclick="fillPreset(130,125,128,118,110)">사례 B: 우수 발달형</button>
                <button type="button" class="preset-btn" onclick="fillPreset(85,92,78,82,88)">사례 C: 학습 지원형</button>
                <button type="button" class="preset-btn" onclick="fillPreset(135,85,120,90,75)">사례 D: 편차 분석형</button>
            </div>
        </div>

        <label style="font-size:13px;font-weight:600;margin-bottom:10px;display:block;">지표 점수 입력 * <span style="font-weight:400;color:var(--text-light);">(40~160)</span></label>
        <div class="scores-grid">
            <div class="field">
                <label for="VCI" style="color:#4a90d9;">VCI (언어이해)</label>
                <div class="score-input-wrap">
                    <input type="number" id="VCI" name="VCI" min="40" max="160" required placeholder="40~160" oninput="updateBadge(this)">
                    <span class="badge" id="VCI_badge"></span>
                </div>
            </div>
            <div class="field">
                <label for="VSI" style="color:#50c878;">VSI (시공간)</label>
                <div class="score-input-wrap">
                    <input type="number" id="VSI" name="VSI" min="40" max="160" required placeholder="40~160" oninput="updateBadge(this)">
                    <span class="badge" id="VSI_badge"></span>
                </div>
            </div>
            <div class="field">
                <label for="FRI" style="color:#e6a23c;">FRI (유동추론)</label>
                <div class="score-input-wrap">
                    <input type="number" id="FRI" name="FRI" min="40" max="160" required placeholder="40~160" oninput="updateBadge(this)">
                    <span class="badge" id="FRI_badge"></span>
                </div>
            </div>
            <div class="field">
                <label for="WMI" style="color:#9b59b6;">WMI (작업기억)</label>
                <div class="score-input-wrap">
                    <input type="number" id="WMI" name="WMI" min="40" max="160" required placeholder="40~160" oninput="updateBadge(this)">
                    <span class="badge" id="WMI_badge"></span>
                </div>
            </div>
            <div class="field" style="grid-column: 1 / -1; max-width: calc(50% - 10px);">
                <label for="PSI" style="color:#e74c3c;">PSI (처리속도)</label>
                <div class="score-input-wrap">
                    <input type="number" id="PSI" name="PSI" min="40" max="160" required placeholder="40~160" oninput="updateBadge(this)">
                    <span class="badge" id="PSI_badge"></span>
                </div>
            </div>
        </div>

        <div class="divider"></div>

        <button type="submit" class="btn" id="submitBtn">
            <span id="btnText">분석 리포트 생성</span>
            <div class="spinner" id="spinner"></div>
        </button>
    </form>
</div>

<script>
const RANGES = [
    [130,160,"매우 우수","#1a6b3c"],
    [120,129,"우수","#2e8b57"],
    [110,119,"평균 상","#5bb584"],
    [90,109,"평균","#4a90d9"],
    [80,89,"평균 하","#e6a23c"],
    [70,79,"경계선","#e57c23"],
    [40,69,"매우 낮음","#d94444"]
];

function classify(v) {
    for (const [lo,hi,label,color] of RANGES) {
        if (v >= lo && v <= hi) return {label, color};
    }
    return null;
}

function updateBadge(input) {
    const badge = document.getElementById(input.id + '_badge');
    const v = parseInt(input.value);
    if (isNaN(v) || v < 40 || v > 160) {
        badge.style.opacity = '0';
        return;
    }
    const c = classify(v);
    if (c) {
        badge.textContent = c.label;
        badge.style.background = c.color;
        badge.style.opacity = '1';
    }
}

function fillPreset(vci, vsi, fri, wmi, psi) {
    const vals = {VCI:vci, VSI:vsi, FRI:fri, WMI:wmi, PSI:psi};
    for (const [k,v] of Object.entries(vals)) {
        const el = document.getElementById(k);
        el.value = v;
        updateBadge(el);
    }
}

document.getElementById('mainForm').addEventListener('submit', function(e) {
    // validate age
    const age = parseInt(document.getElementById('age').value);
    if (isNaN(age) || age < 6 || age > 90) {
        e.preventDefault();
        document.getElementById('ageError').style.display = 'block';
        return;
    }
    document.getElementById('ageError').style.display = 'none';

    // validate scores
    for (const k of ['VCI','VSI','FRI','WMI','PSI']) {
        const v = parseInt(document.getElementById(k).value);
        if (isNaN(v) || v < 40 || v > 160) {
            e.preventDefault();
            alert(k + ' 점수를 40~160 사이로 입력해 주세요.');
            document.getElementById(k).focus();
            return;
        }
    }

    document.getElementById('btnText').style.display = 'none';
    document.getElementById('spinner').style.display = 'block';
    document.getElementById('submitBtn').disabled = true;

    // 새 탭으로 열리므로 1초 후 버튼 복원
    setTimeout(function() {
        document.getElementById('btnText').style.display = '';
        document.getElementById('spinner').style.display = 'none';
        document.getElementById('submitBtn').disabled = false;
    }, 1500);
});
</script>
</body>
</html>"""


class ReportHandler(BaseHTTPRequestHandler):
    """HTTP 요청 핸들러"""

    def do_GET(self):
        """입력 폼 페이지 반환"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(INPUT_FORM_HTML.encode("utf-8"))

    def do_POST(self):
        """폼 데이터를 받아 리포트 생성 후 반환"""
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        params = parse_qs(body)

        try:
            name = params.get("name", [""])[0].strip()
            age = int(params.get("age", ["0"])[0])
            if not (6 <= age <= 90):
                raise ValueError("나이 범위 초과")

            grade, _ = age_to_grade(age)

            scores = {}
            for key in INDEX_ORDER:
                val = int(params.get(key, ["0"])[0])
                if not (40 <= val <= 160):
                    raise ValueError(f"{key} 점수 범위 초과")
                scores[key] = val

            report_html = generate_html_report(name, age, grade, scores)

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(report_html.encode("utf-8"))

        except (ValueError, KeyError) as e:
            self.send_response(400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            error_html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">
<title>입력 오류</title></head><body style="font-family:sans-serif;display:flex;
align-items:center;justify-content:center;min-height:100vh;background:#f0f2f5;">
<div style="text-align:center;padding:40px;background:white;border-radius:16px;
box-shadow:0 4px 20px rgba(0,0,0,0.1);max-width:400px;">
<h2 style="color:#e74c3c;margin-bottom:12px;">입력 오류</h2>
<p style="color:#6c757d;margin-bottom:20px;">{html_module.escape(str(e))}</p>
<a href="/" style="display:inline-block;padding:10px 28px;background:#3498db;
color:white;border-radius:10px;text-decoration:none;font-weight:600;">다시 입력하기</a>
</div></body></html>"""
            self.wfile.write(error_html.encode("utf-8"))

    def log_message(self, format, *args):
        """서버 로그 간소화"""
        pass


def main():
    """웹 서버를 시작합니다."""
    port = int(os.environ.get("PORT", 8050))
    host = "0.0.0.0" if os.environ.get("RENDER") else "127.0.0.1"
    server = ThreadingHTTPServer((host, port), ReportHandler)
    url = f"http://127.0.0.1:{port}"

    print("=" * 56)
    print("  DAECHI CODE | 대치코드")
    print("  WISC-V 인지학습 프로필 분석 시스템")
    print("=" * 56)
    print()
    print(f"  서버 시작: {host}:{port}")
    print(f"  종료하려면 Ctrl+C 를 누르세요.")
    print()

    # 로컬 실행 시에만 브라우저 자동 열기
    if not os.environ.get("RENDER"):
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n서버를 종료합니다.")
        server.server_close()


if __name__ == "__main__":
    main()
