# VTuber Hair Production Skill

**v1.4.5 · 3D VTuber / Blender / VRoid / VRM 1.0**

[한국어](#한국어) · [English](#english) · [Agent instructions](SKILL.md) · [Validation](VALIDATION.md)

## 한국어

기존 3D VTuber 아바타의 얼굴·인체·표정·리깅을 보존하면서 애니메이션풍 헤어를 제작, 이식, 점검하는 에이전트 스킬입니다. [VTuber Production Skill](https://github.com/Michael09011/vtuber-production-skill)의 2D/Live2D 제작 기능과 별도로 사용할 수 있습니다.

### 주요 기능

- 디자인 우선의 헤어 에셋 선정 및 라이선스 검토
- VRoid 헤어 이식, Blender 국소 조형과 커브 기반 모발 제작
- 정수리·가르마·UV·법선·모근·메시 교차 진단
- 실제 three-vrm MToon 재질 비교 및 알파 보존 색상 조정
- 기존 모델 데이터 동결 검증 및 Spring Bone 안정화 검사
- 실기기 방송 검증 체크리스트와 재현 가능한 합성 테스트

### 설치 (Codex)

```sh
git clone https://github.com/Michael09011/vtuber-hair-production-skill.git ~/.codex/skills/vtuber-hair-production
```

기존 설치가 있는 경우 덮어쓰지 말고 백업한 후 갱신해 주세요. `SKILL.md`가 진입점이며, Codex를 재실행하여 스킬을 확인할 수 있습니다. 필요한 도구와 테스트 명령은 [INTEGRATION.md](INTEGRATION.md)를 참고해 주세요.

스킬은 캐릭터 제작을 지원하는 도구이며, 자동으로 상용 품질이나 모든 방송 프로그램 호환성을 보장하지 않습니다. 모델 및 외부 에셋은 포함하지 않습니다.

## English

An asset-free agent skill for selecting, transferring, shaping and validating stylized anime hair on existing Blender/VRM humanoids. It is a companion to the separate 2D/Live2D VTuber Production Skill.

- Design-first donor selection and rights checks
- VRoid-to-Blender transfer, local mesh editing, artist-authored curves
- Crown, root, UV, normal and mesh diagnostics
- Actual MToon diagnostic material modes and alpha-preserving tint
- Frozen-data audits, spring-only changes and broadcast test handoff

Install by cloning the repository into a directory named `vtuber-hair-production` inside your Codex skills directory (see the command above). Use [SKILL.md](SKILL.md) as the entry point and [INTEGRATION.md](INTEGRATION.md) for requirements and tests.

### Evidence and scope

The v1.4.5 synthetic suite has previously passed 26 Python checks, five Blender fixture suites, a CLI integration check and six MToon material modes. See [VALIDATION.md](VALIDATION.md) for versions and caveats. Test against your own authorized avatar; a local check is not a guarantee of artistic quality or real-device broadcast stability.

### License and dependencies

The skill source is distributed under [Apache-2.0](LICENSE), consistent with its companion project. No character model, artwork, textures, proprietary asset, vendor add-on or bundled dependencies are distributed. See [THIRD_PARTY.md](THIRD_PARTY.md) for dependency and asset boundaries.
