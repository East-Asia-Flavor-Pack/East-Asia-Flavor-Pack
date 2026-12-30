# 같은 메시의 색과 무늬 바꾸기

`game/`은 빅토리아 3 1.15.3의 `game` 폴더, `mod/`는 동아시아 플레이버 팩 저장소 뿌리다. 옷과 모자에 모두 적용된다. 색이 기본 텍스처에 들어 있는 모델은 이 자료 대신 DDS를 고친다. DDS 제작은 [3D 모델링](../../victoria-3-3d-modeling/SKILL.md)에 맡긴다.

1. **원래 물건을 남기려면 엔티티를 하나 더 만든다.** `game/gfx/portraits/accessory_variations/asian.txt`의 `male_outfit_japanese_common_01`과 `male_outfit_japanese_common_01_seishisai`를 대조한다. 두 옷의 `.asset`은 [원문 발췌](outfit-chains.md#메시와-색상)에 있다. 새 `entity`에서 원래 `pdxmesh`, 체형 연결과 `pattern_mask`를 재사용하고 `game_data` 안의 `portrait_entity_user_data`, 그 안의 `portrait_accessory`에서 `variation`만 바꾼다. 새 엔티티를 고를 액세서리와 유전자 목록도 연결한다.
2. **배색만 바꿀지 무늬도 바꿀지 정한다.**
   - 있는 배색을 쓰면 그 `variation`의 `name`을 지정한다.
   - 배색을 새로 조합하면 `mod/gfx/portraits/accessory_variations/my_clothes.txt`에 새 `variation`을 두고 원래 `pattern`을 유지한 채 `color_palette`의 `texture`를 바꾼다. 모드에는 아직 `accessory_variations` 폴더가 없다.
   - 무늬도 바꾸려면 `pattern`의 `weight` 아래 `r`, `g`, `b`, `a`별로 `textures`에는 `pattern_textures` 이름, `layout`에는 `pattern_layout` 이름을 넣는다. 예를 들어 `generic_cotton_standard_fine_01`의 `colormask`, `normal`, `properties`와 `plain_fabric_layout`의 `scale`, `rotation`, `offset`을 확인한다.
3. **셰이더가 무늬를 읽는지 확인한다.** `game/../jomini/gfx/FX/jomini/portrait.shader`에서 `MainCode PS_attachment`와 각 `Effect`를 본다. `portrait_attachment_pattern`과 `portrait_attachment_pattern_alpha_to_coverage`는 무늬를 적용하고 `portrait_attachment`는 적용하지 않는다. `mod/gfx/models/portraits/attachments/male_outfits/korean/01_low/male_outfit_korean_01_low.asset`은 바닐라와 같은 경로에 `variation`을 남겨 두고 이 일반 셰이더를 쓴다. 색이 그대로라면 바닐라 원본과 모드 파일의 `shader`부터 비교한다.
4. **팔레트는 16열로 읽는다.** `game/gfx/portraits/accessory_variations/example.txt` 주석은 폭을 4로 설명하지만 `game/../jomini/gfx/FX/jomini/portrait_accessory_variation.fxh`의 `ApplyPattern`은 16열을 쓴다. 부위 마스크의 빨강·초록·파랑·알파에 네 열씩 배정하고, 각 묶음의 네 열은 무늬 `colormask`의 네 채널에 대응한다.
5. **UV와 색이 정해지는 방식을 구분한다.** `ApplyVariationPatterns`는 첫 UV로 옷의 부위 마스크를, 둘째 UV로 무늬를 읽는다. 한 인스턴스에서 같은 난수로 팔레트 행을 정하고 기본색에 무늬 색과 재질의 음영을 곱한다. 옷 한 벌을 지정해도 팔레트 행까지 고정되지는 않는다.
