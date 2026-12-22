# 조선 장교 구군복 착용 검사

이 폴더의 `build.py`와 구군복 콘셉트 파일은 별도로 보관한다. 게임에서 사용하는 구군복은 `gfx/models/portraits/attachments/male_outfits/korean/gugunbok` 아래의 기본 메시와 체형별 메시 6개다. 소매의 안감과 둥근 끝단, 어깨 이음매, 팔꿈치와 손목의 가중치는 7개 메시가 동일한 정점 순서를 유지하도록 함께 생성한다.

## 메시 재생성

저장소 루트에서 Python과 NumPy로 실행한다. `$src`는 커밋 `888d95d8`의 구군복 메시 7개와 전립, 등채 메시를 한곳에 모은 폴더다. `$dst`는 별도 출력 폴더다. 전립 스크립트는 모드의 전립 파일을 직접 갱신한다. 수정된 파일을 원본으로 다시 사용하면 안 된다.

```powershell
python -B docs/art/Gugunbok/fit_io.py $src $dst
python -B docs/art/Gugunbok/baton.py fit "$src/eafp_prop_deungchae.mesh" "$dst/eafp_prop_deungchae.mesh"
python -B docs/art/Gugunbok/jeonrip/build.py "$src/male_headgear_korean_eafp_04.mesh"
```

## 바닐라 모델로 검사

아래 명령은 모드에 반영된 메시를 읽는다. `$game`은 Victoria 3 설치 경로의 `game` 폴더, `$out`은 게임과 모드 밖의 새 미리보기 폴더다. Blender 4.5에서 실행했다. 비교 렌더는 위의 원본 폴더를 사용한다.

```powershell
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/check_fit.py -- $game --all --strict
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/check_fit.py -- $game --officer --strict
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/jeonrip/check_fit.py -- $game
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/baton.py -- check $game
blender -b --factory-startup --python-exit-code 1 -P docs/art/Gugunbok/try_on.py -- $game $out --scene --original $src --views officer comparison poses reverse cuffs builds
```

- `--all`은 바닐라 대기 동작의 처음, 중간, 끝을 6체형으로 검사한다. `--officer`는 장교의 등채 동작 두 개를 15프레임 간격으로 검사하고 중간과 끝도 포함한다.
- `--strict`는 소매 입구 외에 옷이나 신발을 뚫고 보이는 피부가 있으면 실패한다. 손과 옷의 교차는 별도 집계한다. 팔짱 동작인 `idle8`에서는 손이 반대쪽 소매와 겹칠 수 있다. 장교의 등채 동작은 `idle2`를 사용한다.
- 전립 검사는 머리, 모자용 머리카락, 옷과의 교차를 확인한다. 등채 검사는 기본 체형에서 왼손이 등채를 놓치거나 다른 부위가 등채와 겹치는지 매 프레임 확인한다.
- `Officer.blend`는 바닐라 모델에 복장을 입힌 한 자세를 저장한다. 미리보기의 조명과 재질은 Blender용이며 게임 화면과 차이가 있을 수 있다.
