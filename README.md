# 가윗밥체 Gawitbap 1.000

![가윗밥체](images/og.png)

색종이 한 장을 곧은 가위질로만 오려 낸 듯한 글꼴입니다. 글자에는 곡선도, 꼭 맞는 직각도 쓰지 않았습니다. 가위질 한 번에 맞닿은 두 조각의 가장자리가 함께 생기게 해서, 선은 저마다 기울어도 조각 사이의 틈은 나란하게 남습니다.

손으로 오리면 같은 글자도 조금씩 다르게 나옵니다. 그래서 자주 쓰는 2,350자는 두 벌을 더 그려 두고, 같은 글자가 가까이 되풀이되면 다른 모양으로 저절로 바뀌도록 했습니다.

소개와 써 보기: https://notjust.co.kr/gawitbap/

## 내려받기

[Gawitbap.zip](https://github.com/foldedpress/gawitbap/releases/latest/download/Gawitbap.zip): OTF, 웹용 WOFF2, 라이선스 전문

1.000은 여러 차례 고친 뒤 처음 공개하는 판입니다. 맥의 크롬 브라우저와 인디자인에서 확인했습니다. 종이에 찍어 보거나 일러스트레이터, 포토샵, 윈도에서 써 보지는 못했습니다. 한자와 가나는 넣지 않았습니다.

## 견본

![큰 글줄](images/styles.png)

![이어 쓴 글](images/text.png)

## 규칙

- 가위질 한 번에 두 조각이 나옵니다. 맞닿은 두 조각의 가장자리를 같은 선에서 그어, 기울어도 나란하게 했습니다.
- 속은 쐐기로 오려 냈습니다. 좁은 속은 두 번 잘라 뾰족하게, 넓은 속은 세 번 잘라 뭉툭하게 끝맺었습니다.
- 같은 글자도 조금씩 다릅니다. 되풀이되는 글자는 다르게 오린 모양으로 바뀝니다. 한 모양만 쓰려면 오픈타입 기능 calt를 끄면 됩니다.

## 글자

한글 11,172자를 모두 넣었습니다. 여기에 한글 낱자, 로마자와 유럽 글자, 숫자, 문장부호와 기호, 수식에 쓰는 그리스 글자를 더해 모두 12,447자입니다. 한자와 가나, 키릴 글자는 넣지 않았습니다.

## 쓰는 법

- 권장 크기와 행간: 24px 이상 제목과 표지. 행간 125~145%
- 한글과 로마자에 커닝을 넣었으니, 쓰는 프로그램에서 커닝을 '메트릭'으로 두세요.
- 한글 바로 뒤에 오는 문장부호는 한글 높이에 맞춘 모양으로 바뀝니다(`calt`). 세로쓰기(`vert`), 폭이 같은 숫자(`tnum`), 분수(`frac`), 위첨자와 아래첨자(`sups`, `subs`), 대문자 높이에 맞춘 부호(`case`)도 준비했습니다.
- 되풀이되는 글자를 다른 모양으로 바꾸는 기능은 `calt`입니다. 늘 켜져 있고, 끄면 한 모양만 나옵니다. 다른 두 모양을 골라 쓰려면 `ss01`, `ss02`를 켜면 됩니다.

## 라이선스

[SIL 오픈 폰트 라이선스 1.1](OFL.txt)을 따릅니다. 인쇄, 웹, 영상, 로고에 무료로 쓸 수 있고, 고치거나 다시 나눠도 됩니다. 글꼴 파일만 따로 팔 수는 없습니다. 고친 글꼴을 나눌 때는 같은 라이선스를 붙여야 합니다.

## AI 활용

이 글꼴은 AI(Claude)를 써서 만들었습니다. 글자를 그리는 스크립트와 글꼴 파일, 검사, 소개 페이지와 이 문서를 Claude와 함께 작업했습니다. 글꼴의 방향을 잡고 시안을 고르고 고칠 곳을 짚은 사람은 한하람입니다.

이미지 생성 AI는 쓰지 않았습니다. 글자의 윤곽은 모두 [build](build/BUILD.md)의 스크립트로 계산했습니다.

## 함께 만든 여덟 벌

- [귀얄체](https://github.com/foldedpress/gwiyal): 납작한 붓 하나를 한 각도로 쥐고 쓴 글꼴
- **가윗밥체**: 곧은 가위질로만 오려 낸 글꼴
- [실뜨기체](https://github.com/foldedpress/siltteugi): 줄 하나를 구부리고 엮은 글꼴
- [바람떡체](https://github.com/foldedpress/baramtteok): 속에 바람이 꽉 찬 글꼴
- [탱자명조](https://github.com/foldedpress/taengja): 짧은 획이 가시로 돋은 명조
- [다릿돌체](https://github.com/foldedpress/daritdol): 자와 컴퍼스로 그린 덩어리를 세로 틈으로 끊은 글꼴
- [댕기체](https://github.com/foldedpress/daenggi): 앞뒤가 다른 띠를 접어 만든 글꼴
- [솟대체](https://github.com/foldedpress/sotdae): 허리를 낮추고 하늘로 뻗은 글꼴

## 만든 곳

접힌프레스, 한하람디자인스튜디오 (https://notjust.co.kr)

## English

Hangul cut out of paper with straight snips only. There are no curves and no exact right angles, and a repeated syllable is cut again in a slightly different shape.

- All 11,172 modern Hangul syllables, Latin with European accents, figures, punctuation and symbols: 12,447 characters
- One style: Regular
- 1.000 is the first public release, after several rounds of revision. It has been checked in Chrome and InDesign on macOS, but not in print, Illustrator, Photoshop or on Windows. No hanja or kana.
- Free for commercial use under the SIL Open Font License 1.1

This font was made with AI. Claude was used for the drawing scripts, font production, checks, web page and this document. Han Haram set the direction, chose between versions and pointed out what to fix. No image-generation AI was used.
