from pathlib import Path

import httpx2
import pytest

from arcreel_market_core.video_backend_contract import VideoGenerationRequest
from lib.backends.image_backends.base import ImageGenerationRequest, ReferenceImage
from lib.custom_provider.builtin_definitions import builtin_definitions
from lib.custom_provider.declarative_backend import DeclarativeVideoBackend
from lib.custom_provider.declarative_image_backend import DeclarativeImageBackend
from tests.factories import image_bytes
from tests.fakes import PNG_BYTES, bounded_poll_clock
from tests.http_capture import capture_http, only_request, request_json

BASE = "https://relay.test"


@pytest.mark.parametrize("name", ["qwen", "minimax", "moss"])
async def test_image_submission_and_signed_result(tmp_path: Path, name: str):
    definition = builtin_definitions()[f"rainnexus-{name}-image"]
    model = definition["meta"]["hints"]["suggested_models"][0]["id"]
    ref = tmp_path / "example.png"
    ref.write_bytes(image_bytes(1))
    request = ImageGenerationRequest(
        prompt="a river",
        output_path=tmp_path / "out.png",
        aspect_ratio="16:9",
        image_size="1K",
        reference_images=[] if name == "moss" else [ReferenceImage(path=str(ref))],
    )
    with capture_http() as router, bounded_poll_clock():
        submit = router.post(BASE + "/api/v1/images/generations").mock(
            return_value=httpx2.Response(200, json={"code": 200, "data": [{"task_id": "img"}]})
        )
        router.get(BASE + "/api/v1/tasks/img").mock(
            return_value=httpx2.Response(
                200, json={"data": {"status": "completed", "result": {"images": [{"url": BASE + "/signed"}]}}}
            )
        )
        download = router.get(BASE + "/signed").mock(return_value=httpx2.Response(200, content=PNG_BYTES))
        await DeclarativeImageBackend(
            api_key="example", base_url=BASE, model=model, definition=definition, provider="custom-1"
        ).generate(request)
    body = request_json(only_request(submit))
    assert body["resolution"] == "1k"
    assert ("images" in body) == (name != "moss")
    assert "Authorization" not in only_request(download).headers
    assert request.output_path.read_bytes() == PNG_BYTES


@pytest.mark.parametrize("frames", [False, True])
async def test_enhanced_h3(tmp_path: Path, frames: bool):
    definition = builtin_definitions()["rainnexus-h3-video"]
    root = BASE + "/api/minimaxh3-video/v1"
    frame = tmp_path / "ref.png"
    frame.write_bytes(image_bytes(1))
    request = VideoGenerationRequest(
        prompt="moon",
        output_path=tmp_path / "out.mp4",
        aspect_ratio="16:9",
        duration_seconds=5,
        resolution="720p",
        start_image=frame if frames else None,
    )
    with capture_http() as router, bounded_poll_clock():
        submit = router.post(root + "/videos").mock(return_value=httpx2.Response(200, json={"data": {"id": "job"}}))
        router.get(root + "/predictions/job/result").mock(
            return_value=httpx2.Response(200, json={"data": {"status": "completed", "outputs": [BASE + "/out"]}})
        )
        download = router.get(BASE + "/out").mock(return_value=httpx2.Response(200, content=b"video"))
        await DeclarativeVideoBackend(
            api_key="example", base_url=BASE, model="minimaxh3-video-tela", definition=definition, provider="custom-1"
        ).generate(request)
    sent = only_request(submit)
    assert sent.headers["Idempotency-Key"]
    if frames:
        assert b'name="first_frame"' in sent.content
        assert b'name="parameters"' in sent.content
    else:
        assert request_json(sent)["duration"] == 5
    assert "Authorization" not in only_request(download).headers


async def test_index_tts_path_and_preset(tmp_path: Path):
    from lib.backends.audio_backends.base import AudioSynthesisRequest
    from lib.custom_provider.backends import CustomAudioBackend
    from lib.custom_provider.endpoints import ProviderConnectionSnapshot, get_endpoint_spec

    backend = get_endpoint_spec("openai-tts").build_backend(
        ProviderConnectionSnapshot(1, "custom-1", BASE, "example"),
        "IndexTTS-2.5",
        {"generate": "/api/indextts/audio/speech"},
    )
    assert isinstance(backend, CustomAudioBackend)
    voice = backend.list_voices()[0].id
    assert voice == "xiaohe"
    with capture_http() as router:
        route = router.post(BASE + "/api/indextts/audio/speech").mock(
            return_value=httpx2.Response(200, content=b"audio", headers={"Content-Type": "audio/wav"})
        )
        await backend.synthesize(
            AudioSynthesisRequest(text="hello", voice=voice, output_path=tmp_path / "out.wav", speed=1)
        )
        assert request_json(only_request(route))["response_format"] == "wav"
