import azure.cognitiveservices.speech as speechsdk


def get_available_voices(subscription_key: str, region: str) -> list[dict]:
    speech_config = speechsdk.SpeechConfig(subscription=subscription_key, region=region)
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=None)
    result = synthesizer.get_voices_async().get()

    if result.reason != speechsdk.ResultReason.VoicesListRetrieved:
        raise RuntimeError(f"音声リストの取得に失敗しました: {result.reason}")

    return [
        {
            "name": v.short_name,
            "display_name": v.local_name,
            "locale": v.locale,
            "gender": v.gender.name,
        }
        for v in result.voices
    ]


DEFAULT_LOCALE = "ja-JP"


def _locale_from_voice_name(voice_name: str) -> str:
    """音声名からロケールを取り出す。

    ja-JP-NanamiNeural               -> ja-JP
    ja-JP-Sakura:MAI-Voice-2-Flash   -> ja-JP  (":" 以降のモデル名にもハイフンが含まれる)
    """
    parts = voice_name.split(":", 1)[0].split("-")
    if len(parts) < 3:
        return DEFAULT_LOCALE
    return "-".join(parts[:2])


def synthesize_speech(
    text: str,
    subscription_key: str,
    region: str,
    voice_name: str,
    output_path: str,
    speed: str = "+0%",
    pitch: str = "+0%",
) -> tuple[bool, str]:
    speech_config = speechsdk.SpeechConfig(subscription=subscription_key, region=region)
    speech_config.speech_synthesis_voice_name = voice_name
    audio_config = speechsdk.audio.AudioOutputConfig(filename=output_path)
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config, audio_config=audio_config
    )

    locale = _locale_from_voice_name(voice_name)
    escaped = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )
    ssml = (
        f"<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis'"
        f" xml:lang='{locale}'>"
        f"<voice name='{voice_name}'>"
        f"<prosody rate='{speed}' pitch='{pitch}'>{escaped}</prosody>"
        f"</voice></speak>"
    )

    result = synthesizer.speak_ssml_async(ssml).get()

    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        return True, "音声の生成が完了しました"

    if result.reason == speechsdk.ResultReason.Canceled:
        details = result.cancellation_details
        return False, f"{details.reason}: {details.error_details}"

    return False, "不明なエラーが発生しました"
